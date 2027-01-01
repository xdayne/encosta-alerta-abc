"""Gera o site estático: mapa, lista de áreas por nível e boatos checados."""

from __future__ import annotations

import io
import json
import os
import re
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import quote

from .apoio import Ponto, secao_apoio
from .areas import Area
from .boatos import VEREDITOS, Boato
from .cap import alerta_cap
from .contatos import vcard
from .grafico import barras_chuva
from .kit import pagina_kit
from .plano import pagina_plano
from .pluviometro import pagina_pluviometro
from .receber import pagina_receber
from .relato import pagina_relato
from .risco import ORIENTACOES, Avaliacao, Nivel, margem
from .simulado import pagina_simulado
from .sinais import pagina_sinais
from .vizinhos import pagina_vizinhos
from .volta import pagina_volta

ORIENTACOES_POR_VALOR = {int(n): ORIENTACOES[n] for n in Nivel}


def mapa_svg(dados: list[dict], largura: int = 860, altura: int = 420) -> str:
    """Mapa simples em SVG, gerado no servidor. Aparece se o mapa interativo não carregar
    (sem internet, bloqueio de rede ou navegador antigo)."""
    if not dados:
        return ""
    lats = [d["lat"] for d in dados]
    lons = [d["lon"] for d in dados]
    margem = 0.01
    lat0, lat1 = min(lats) - margem, max(lats) + margem
    lon0, lon1 = min(lons) - margem, max(lons) + margem
    pad = 40

    def xy(lat: float, lon: float) -> tuple[float, float]:
        x = pad + (lon - lon0) / (lon1 - lon0) * (largura - 2 * pad)
        y = pad + (lat1 - lat) / (lat1 - lat0) * (altura - 2 * pad)
        return round(x, 1), round(y, 1)

    pontos = []
    for d in dados:
        x, y = xy(d["lat"], d["lon"])
        pontos.append(
            f"<g><title>{escape(d['nome'])}: {escape(d['nivel'])}</title>"
            f'<circle cx="{x}" cy="{y}" r="14" fill="{escape(d["cor"])}" fill-opacity=".75" stroke="#222"/>'
            + (
                f'<text x="{x - 18}" y="{y + 5}" font-size="14" text-anchor="end">'
                if x > largura * 0.6
                else f'<text x="{x + 18}" y="{y + 5}" font-size="14">'
            )
            + f"{escape(d['nome'])}</text></g>"
        )
    return (
        f'<svg class="mapa-simples" viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Mapa simplificado das áreas monitoradas, coloridas pelo nível de risco">'
        f'<rect width="100%" height="100%" fill="#eef3f0"/>'
        f'<text x="{largura - 10}" y="22" font-size="13" text-anchor="end">N ↑</text>'
        + "".join(pontos)
        + "</svg>"
    )


def feed_atom(
    dados: list[dict],
    agora: datetime,
    minimo: int = 2,
    titulo: str = "áreas em Atenção ou mais",
    arquivo: str = "alertas.xml",
) -> str:
    """Feed Atom com as áreas em Atenção ou mais, para seguir por leitor de RSS ou embutir em sites."""
    quando = agora.strftime("%Y-%m-%dT%H:%M:%S-03:00")
    entradas = []
    for d in dados:
        if d["valor"] < minimo:
            continue
        uid = f"tag:encosta-alerta-abc,2026:{d['id']}:{d['valor']}:{agora:%Y-%m-%d}"
        resumo = f"{d['motivo']} {ORIENTACOES_POR_VALOR[d['valor']]}"
        entradas.append(
            f"<entry><id>{escape(uid)}</id>"
            f"<title>[{escape(d['nivel'].upper())}] {escape(d['nome'])} ({escape(d['cidade'])})</title>"
            f"<updated>{quando}</updated><summary>{escape(resumo)}</summary></entry>"
        )
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="pt-BR">'
        f"<id>tag:encosta-alerta-abc,2026:{escape(arquivo)}</id>"
        f"<title>Encosta Alerta ABC: {escape(titulo)}</title>"
        f"<updated>{quando}</updated><author><name>Encosta Alerta ABC</name></author>"
        f'<link rel="self" href="{escape(arquivo)}"/>' + "".join(entradas) + "</feed>\n"
    )


def _slug(id_: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", id_.lower()).strip("-") or "area"


def qr_svg(url: str) -> str:
    import segno

    saida = io.BytesIO()
    segno.make(url, error="m").save(saida, kind="svg", scale=8, border=4, xmldecl=False, svgns=True)
    return saida.getvalue().decode("utf-8")


ROTULOS = ["Normal", "Observação", "Atenção", "Alerta", "Alerta máximo"]


def _historico_html(eventos: list[dict]) -> str:
    if not eventos:
        return ""
    itens = "".join(
        f'<li><time datetime="{escape(e["quando"])}">{datetime.fromisoformat(e["quando"]).strftime("%d/%m %H:%M")}</time>'
        f" · <strong>{ROTULOS[e['nivel']]}</strong> · {escape(e.get('motivo', ''))}</li>"
        for e in reversed(eventos[-10:])
    )
    return f'<section class="nao-imprimir"><h2>Últimas mudanças de nível</h2><ul class="historico">{itens}</ul></section>'


def mensagem_whatsapp(d: dict, agora: datetime, url: str = "") -> str:
    """Texto curto para encaminhar no grupo do bairro (WhatsApp, SMS), com o que fazer e onde ver mais."""
    linhas = [
        f"Encosta Alerta ABC: {d['nome']} ({d['cidade']}) está em *{d['nivel']}*.",
        ORIENTACOES_POR_VALOR[d["valor"]],
        f"Chuva em 72h: {d['acumulado_72h']:.0f} mm. Prevista para 24h: {d['previsto_24h']:.0f} mm.",
        f"Atualizado em {agora.strftime('%d/%m às %H:%M')}. Defesa Civil: 199. Bombeiros: 193.",
    ]
    if url:
        linhas.append(f"Acompanhe: {url}")
    return "\n".join(linhas)


def link_whatsapp(texto: str) -> str:
    """Link oficial de compartilhamento: abre o WhatsApp e deixa a pessoa escolher o contato ou grupo."""
    return "https://wa.me/?text=" + quote(texto, safe="")


def pagina_area(
    d: dict,
    agora: datetime,
    url_base: str = "",
    eventos: list[dict] | None = None,
    apoio: list[Ponto] | None = None,
) -> str:
    """Página de um bairro: nível, o que fazer, chuva, feed próprio e cartaz com QR Code para imprimir."""
    slug = _slug(d["id"])
    url = f"{url_base.rstrip('/')}/area/{slug}.html" if url_base else ""
    cartaz = (
        f'<section class="cartaz"><h2>Cartaz para o bairro</h2>'
        f"<p>Imprima e cole no posto de saúde, na escola ou na associação de moradores.</p>"
        f'<div role="img" aria-label="QR Code para esta página">{qr_svg(url)}</div>'
        f"<p>{escape(url)}</p></section>"
        if url
        else ""
    )
    mensagem = mensagem_whatsapp(d, agora, url)
    compartilhar = (
        f'<section class="nao-imprimir compartilhar"><h2>Avisar os vizinhos</h2>'
        f'<p><a class="botao-wpp" href="{escape(link_whatsapp(mensagem))}" rel="noopener" target="_blank">'
        f"Mandar no WhatsApp <small>(abre o WhatsApp)</small></a></p>"
        f"<details><summary>Ver a mensagem (para copiar em SMS ou outro app)</summary>"
        f"<pre>{escape(mensagem)}</pre></details></section>"
        if d["valor"] >= 1
        else ""
    )
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(d["nome"])} ({escape(d["cidade"])}) · Encosta Alerta ABC</title>
<link rel="alternate" type="application/atom+xml" title="Alertas de {escape(d["nome"])}" href="../alertas-{slug}.xml">
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} .nivel{{font-size:2rem;font-weight:800;margin:4px 0;
padding:12px 16px;border-radius:10px;border-left:14px solid {d["cor"]};background:#f6f7f8}}
.orientacao{{background:#fff4d6;padding:12px;border-radius:8px;font-weight:600}} a{{color:#0b4fb3}}
.cartaz{{text-align:center;margin-top:24px;border-top:2px dashed #999;padding-top:12px}} .cartaz svg{{width:min(300px,80vw);height:auto}}
.botao-wpp{{display:inline-block;background:#0b6b3a;color:#fff;font-weight:700;padding:12px 18px;border-radius:8px;text-decoration:none}}
.compartilhar pre{{white-space:pre-wrap;background:#f6f7f8;padding:10px;border-radius:8px;font:inherit}}
.ouvir{{font:inherit;font-weight:700;padding:10px 16px;min-height:44px}}
.chuva-dias ul{{list-style:none;padding:0}} .chuva-dias li{{margin:8px 0}} .barra{{display:block;height:14px;background:#0b4fb3;border-radius:4px;min-width:2px}}
.barra.prevista{{background:repeating-linear-gradient(45deg,#0b4fb3 0 6px,#9db8e0 6px 12px)}}
.historico{{list-style:none;padding:0}} .historico li{{padding:6px 0;border-top:1px solid #ddd}}
@media print{{.nao-imprimir{{display:none}}}}
</style></head><body><main>
<p class="nao-imprimir"><a href="../index.html">← Todas as áreas</a></p>
<h1>{escape(d["nome"])} <small>({escape(d["cidade"])})</small></h1>
<p class="nivel" aria-live="polite">{escape(d["nivel"])}</p>
{botao_ouvir(texto_falado(d, agora))}
<p class="orientacao">{escape(ORIENTACOES_POR_VALOR[d["valor"]])}</p>
<p>{escape(d["motivo"])}</p>
<p>Chuva nas últimas 72 horas: <strong>{d["acumulado_72h"]:.0f} mm</strong> · prevista para as próximas 24 horas:
<strong>{d["previsto_24h"]:.0f} mm</strong>.
<small>(1 mm de chuva é 1 litro de água em cada metro quadrado de chão.)</small></p>
{_margem_html(d)}
{barras_chuva(d.get("por_dia"), d.get("quando", ""))}
<p>Atualizado em {agora.strftime("%d/%m/%Y às %H:%M")}. Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>.
Alertas oficiais por SMS: envie seu CEP para 40199.</p>
<p class="nao-imprimir">Choveu forte? <a href="../sinais.html">Confira os sinais de alerta no seu terreno</a>.</p>
{secao_apoio(d["lat"], d["lon"], apoio) if apoio else ""}
{sobre_area(d)}
{compartilhar}
{_historico_html(eventos or [])}
<p class="nao-imprimir">Siga só este bairro num leitor de RSS: <a href="../alertas-{slug}.xml">alertas-{slug}.xml</a></p>
{secao_selo(d, url_base)}
{cartaz}
<script>try{{localStorage.setItem("meu-bairro",JSON.stringify({{href:"area/{slug}.html"}}))}}catch(e){{}}</script>
</main></body></html>"""


GRAUS = {
    "R1": "baixo (R1)",
    "R2": "médio (R2)",
    "R3": "alto (R3)",
    "R4": "muito alto (R4)",
}


def sobre_area(d: dict) -> str:
    """De onde vem a área e a diferença entre o grau do terreno e o nível de hoje.

    Quem vê "Normal" numa área R4 pode achar que o lugar é seguro; o grau é do terreno e não
    muda com o tempo, o nível muda com a chuva.
    """
    grau = GRAUS.get(d.get("grau", ""))
    if not grau:
        return ""
    partes = [f"Este trecho é de risco {grau} de deslizamento"]
    if d.get("setor"):
        partes.append(
            " no mapeamento oficial do Instituto Geológico de SP (revisão de 2023), "
            f"setor {escape(d['setor'])}"
        )
    texto = "".join(partes) + "."
    if d.get("moradias"):
        n = d["moradias"]
        texto += f" O mapeamento contou {n} moradia{'s' if n != 1 else ''} no setor."
    return (
        '<section class="sobre-area"><h2>Sobre esta área</h2>'
        f"<p>{texto}</p>"
        "<p>O grau é do terreno e não muda com o tempo. O nível lá em cima muda com a chuva: "
        "mesmo em Normal, a encosta continua sendo de risco. Obras e novas casas podem mudar o "
        "risco; a Defesa Civil da cidade tem a palavra final.</p></section>"
    )


def _margem_html(d: dict) -> str:
    texto = margem(d.get("acumulado_72h", 0.0), d["valor"], d.get("limiares"))
    return f'<p class="margem">{escape(texto)}</p>' if texto else ""


def codigo_selo(d: dict, url_base: str = "") -> str:
    """Código HTML para pôr o selo do bairro no site da escola, da igreja ou da associação."""
    base = url_base.rstrip("/") + "/" if url_base else ""
    titulo = f"Nível de risco de deslizamento: {d['nome']} ({d['cidade']})"
    return (
        f'<iframe src="{base}area/{_slug(d["id"])}-selo.html" title="{escape(titulo)}" '
        'width="320" height="130" style="border:0;max-width:100%" loading="lazy"></iframe>'
    )


def secao_selo(d: dict, url_base: str = "") -> str:
    return (
        '<details class="nao-imprimir"><summary>Pôr este aviso no site da escola, igreja ou associação</summary>'
        "<p>Copie o código abaixo e cole no site. Toda vez que alguém abre o site, o selo mostra o nível mais recente.</p>"
        f'<label for="codigo-selo">Código do selo</label><textarea id="codigo-selo" readonly rows="4" '
        f'style="width:100%;font:inherit">{escape(codigo_selo(d, url_base))}</textarea>'
        f'<p>Ver o selo: <a href="{_slug(d["id"])}-selo.html">{_slug(d["id"])}-selo.html</a></p></details>'
    )


def pagina_selo(d: dict, agora: datetime, url_base: str = "") -> str:
    """Selo pequeno do bairro, feito para ficar dentro de um iframe em outro site."""
    slug = _slug(d["id"])
    pagina = f"{url_base.rstrip('/')}/area/{slug}.html" if url_base else f"{slug}.html"
    destaque = d["valor"] >= 2  # Atenção ou mais: fundo na cor do nível
    claro = d["valor"] >= 4  # só o vermelho do Alerta máximo pede texto branco (contraste)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(d["nome"])}: {escape(d["nivel"])} · Encosta Alerta ABC</title>
<style>body{{margin:0;font:15px/1.35 system-ui,sans-serif}} a{{display:block;text-decoration:none;color:{"#fff" if claro else "#111"};
background:{d["cor"] if destaque else "#f6f7f8"};border-left:12px solid {d["cor"]};border-radius:8px;padding:10px 12px}}
h1{{font-size:1.25rem;margin:0}} small{{display:block;margin-top:4px}}</style></head>
<body><main><a href="{escape(pagina)}" target="_top"><span>{escape(d["nome"])} ({escape(d["cidade"])})</span>
<h1>{escape(d["nivel"])}</h1><span>{escape(ORIENTACOES_POR_VALOR[d["valor"]])}</span>
<small>Encosta Alerta ABC · {agora.strftime("%d/%m %H:%M")} · Emergência 199</small></a></main></body></html>"""


SW_JS = """// Funciona sem internet: guarda a última versão de cada página visitada.
// Rede primeiro (para ver o nível mais novo); sem rede, mostra a cópia guardada.
const CACHE = "encosta-v1";
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(["./", "index.html", "dados.json", "kit.html", "sinais.html", "plano.html", "pluviometro.html", "volta.html", "vizinhos.html", "simulado.html", "relato.html", "alertas-oficiais.html", "contatos.vcf"])));
  self.skipWaiting();
});
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;
  e.respondWith(
    fetch(e.request)
      .then((r) => {
        const copia = r.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copia));
        return r;
      })
      .catch(() => caches.match(e.request).then((r) => r || caches.match("index.html")))
  );
});
"""


DIAS_SEMANA = [
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
]
MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]  # fmt: skip


def _hora_falada(agora: datetime) -> str:
    h = agora.hour
    return f"{h} hora{'s' if h != 1 else ''}" + (f" e {agora.minute}" if agora.minute else "")


def texto_falado(d: dict, agora: datetime) -> str:
    """O que o botão "Ouvir" lê na página do bairro: frases curtas, unidades por extenso."""
    return (
        f"{d['nome']}, em {d['cidade']}. Nível {d['nivel'].lower()}. "
        f"{ORIENTACOES_POR_VALOR[d['valor']]} "
        f"Choveu {d['acumulado_72h']:.0f} milímetros nos últimos três dias, "
        f"e a previsão é de {d['previsto_24h']:.0f} milímetros até amanhã. "
        f"Atualizado às {_hora_falada(agora)}. Emergência: 199 ou 193."
    )


def botao_ouvir(texto: str) -> str:
    """Botão que lê o texto em voz alta com a voz do próprio celular (sem internet, sem servidor)."""
    return (
        f'<p class="nao-imprimir"><button type="button" class="ouvir" data-fala="{escape(texto)}" '
        'aria-pressed="false">🔊 Ouvir</button></p>'
        "<script>for(const b of document.querySelectorAll('button.ouvir')){"
        "if(!('speechSynthesis' in window)){b.hidden=true;continue;}"
        "b.addEventListener('click',()=>{if(speechSynthesis.speaking){speechSynthesis.cancel();"
        "b.setAttribute('aria-pressed','false');return;}"
        "const f=new SpeechSynthesisUtterance(b.dataset.fala);f.lang='pt-BR';f.rate=0.9;"
        "f.onend=()=>b.setAttribute('aria-pressed','false');"
        "b.setAttribute('aria-pressed','true');speechSynthesis.speak(f);});}</script>"
    )


def resumo_cidades(dados: list[dict]) -> list[dict]:
    """Quantas áreas em cada nível, por cidade, da cidade com a situação mais grave para a mais calma."""
    cidades: dict[str, dict] = {}
    for d in dados:
        c = cidades.setdefault(d["cidade"], {"cidade": d["cidade"], "niveis": [0] * len(ROTULOS), "pior": 0})
        c["niveis"][d["valor"]] += 1
        c["pior"] = max(c["pior"], d["valor"])
    return sorted(cidades.values(), key=lambda c: (-c["pior"], -sum(c["niveis"][1:]), c["cidade"]))


MAX_LISTA_COMPLETA = 30


def _item_area(d: dict, motivo: bool = True) -> str:
    texto = f" · {escape(d['motivo'])}" if motivo else ""
    return (
        f'<li style="border-left:8px solid {d["cor"]}"><a href="area/{_slug(d["id"])}.html">'
        f"<strong>{escape(d['nome'])}</strong></a> · {escape(d['cidade'])}"
        f'<br><span class="nivel">{d["nivel"]}</span>{texto}</li>'
    )


def _areas(n: int) -> str:
    return f"{n} área" if n == 1 else f"{n} áreas"


def lista_areas(dados: list[dict]) -> str:
    """Lista da página inicial.

    Com poucas áreas, mostra todas com o motivo. Com muitas (os setores oficiais passam de 200),
    as áreas em Atenção ou mais ficam abertas no topo e as outras ficam recolhidas por cidade,
    para a pessoa não rolar dezenas de telas até achar o próprio bairro. A busca abre as caixas.
    """
    if len(dados) <= MAX_LISTA_COMPLETA:
        return '<ul class="areas">' + "".join(_item_area(d) for d in dados) + "</ul>"
    urgentes = [d for d in dados if d["valor"] >= 2]
    calmas: dict[str, list[dict]] = {}
    for d in dados:
        if d["valor"] < 2:
            calmas.setdefault(d["cidade"], []).append(d)
    partes = []
    if urgentes:
        partes.append('<ul class="areas">' + "".join(_item_area(d) for d in urgentes) + "</ul>")
    else:
        partes.append('<p class="sem-urgencia">Nenhuma área em Atenção ou acima agora.</p>')
    for cidade in sorted(calmas):
        grupo = calmas[cidade]
        partes.append(
            f'<details class="cidade-areas"><summary>{escape(cidade)}: {_areas(len(grupo))} em '
            f'Normal ou Observação</summary><ul class="areas">'
            + "".join(_item_area(d, motivo=False) for d in grupo)
            + "</ul></details>"
        )
    return "".join(partes)


def _tabela_cidades(dados: list[dict]) -> str:
    cab = "".join(f'<th scope="col">{r}</th>' for r in ROTULOS)
    linhas = "".join(
        f'<tr><th scope="row">{escape(c["cidade"])}</th>'
        + "".join(f"<td>{n or '·'}</td>" for n in c["niveis"])
        + "</tr>"
        for c in resumo_cidades(dados)
    )
    return (
        '<h2>Por cidade</h2><div class="tabela" tabindex="0" role="region" aria-label="Áreas por cidade e nível">'
        f'<table><caption>Número de áreas monitoradas em cada nível</caption><thead><tr><th scope="col">Cidade</th>{cab}'
        f"</tr></thead><tbody>{linhas}</tbody></table></div>"
    )


def boletim_radio(dados: list[dict], agora: datetime) -> str:
    """Boletim para ser lido no ar por rádio comunitária, igreja ou carro de som.

    Escrito para o ouvido: frases curtas, unidades por extenso, bairros agrupados por nível
    (do mais grave para o mais leve) e os telefones repetidos no fim.
    """
    data = f"{DIAS_SEMANA[agora.weekday()]}, {agora.day} de {MESES[agora.month - 1]}"
    linhas = [f"Boletim das encostas do ABC. {data[0].upper() + data[1:]}, {_hora_falada(agora)}.", ""]
    em_risco = [d for d in dados if d["valor"] >= 1]
    if not em_risco:
        linhas.append("Nenhuma área monitorada em risco agora. Mesmo assim, se chover forte, fique atento.")
    for valor in sorted({d["valor"] for d in em_risco}, reverse=True):
        grupo = [d for d in em_risco if d["valor"] == valor]
        nomes = [f"{d['nome']}, em {d['cidade']}" for d in grupo]
        lista = nomes[0] if len(nomes) == 1 else "; ".join(nomes[:-1]) + "; e " + nomes[-1]
        linhas.append(f"Em {grupo[0]['nivel'].lower()}: {lista}.")
        linhas.append(ORIENTACOES_POR_VALOR[valor])
        maior = max(grupo, key=lambda d: d["acumulado_72h"])
        linhas.append(
            f"Choveu até {maior['acumulado_72h']:.0f} milímetros em três dias "
            f"{'nessa área' if len(grupo) == 1 else 'nessas áreas'}, "
            f"e a previsão é de mais {maior['previsto_24h']:.0f} milímetros até amanhã."
        )
        linhas.append("")
    linhas.append(
        "Em emergência, ligue 199, da Defesa Civil, ou 193, dos Bombeiros. "
        "Para receber alerta oficial por SMS, mande o seu CEP para 40199. Repetindo: 199, 193 e 40199."
    )
    return "\n".join(linhas).strip() + "\n"


def registrar_sw(caminho_sw: str) -> str:
    """Trecho que liga o modo sem internet e avisa quando a página veio da cópia guardada."""
    return (
        "<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('" + caminho_sw + "');"
        "addEventListener('load',()=>{if(!navigator.onLine){const p=document.createElement('p');"
        "p.className='offline';p.setAttribute('role','status');"
        "p.textContent='Sem internet: mostrando a última atualização guardada neste celular.';"
        "document.body.prepend(p);}});</script>"
        "<style>.offline{background:#1b1f24;color:#fff;margin:0;padding:8px 16px;font-weight:700}</style>"
    )


def montar(
    areas: list[Area],
    avaliacoes: dict[str, Avaliacao],
    boatos: list[Boato],
    agora: datetime,
    destino: Path,
    historico: dict[str, list[dict]] | None = None,
    apoio: list[Ponto] | None = None,
) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    dados = [
        {
            "id": a.id,
            "nome": a.nome,
            "cidade": a.cidade,
            "lat": a.lat,
            "lon": a.lon,
            "nivel": avaliacoes[a.id].nivel.rotulo,
            "cor": avaliacoes[a.id].nivel.cor,
            "valor": int(avaliacoes[a.id].nivel),
            "acumulado_72h": avaliacoes[a.id].acumulado_72h,
            "previsto_24h": avaliacoes[a.id].previsto_24h,
            "por_dia": avaliacoes[a.id].por_dia,
            "quando": avaliacoes[a.id].quando,
            "motivo": avaliacoes[a.id].motivo,
            "geometria": a.geometria,
            "limiares": a.limiares,
            "grau": a.grau,
            "setor": a.setor,
            "moradias": a.moradias,
        }
        for a in areas
    ]
    dados.sort(key=lambda d: (-d["valor"], d["cidade"], d["nome"]))
    (destino / "alertas.xml").write_text(feed_atom(dados, agora), encoding="utf-8")
    (destino / "contatos.vcf").write_bytes(vcard().encode("utf-8"))
    (destino / "kit.html").write_text(
        pagina_kit().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "alertas-oficiais.html").write_text(
        pagina_receber().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "plano.html").write_text(
        pagina_plano().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "pluviometro.html").write_text(
        pagina_pluviometro().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "relato.html").write_text(
        pagina_relato().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "simulado.html").write_text(
        pagina_simulado().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "vizinhos.html").write_text(
        pagina_vizinhos().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "volta.html").write_text(
        pagina_volta().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "sw.js").write_text(SW_JS, encoding="utf-8")
    (destino / "sinais.html").write_text(
        pagina_sinais().replace("</body>", registrar_sw("sw.js") + "</body>"), encoding="utf-8"
    )
    (destino / "boletim.txt").write_text(boletim_radio(dados, agora), encoding="utf-8")
    url_base = os.environ.get("PAINEL_URL", "")
    (destino / "area").mkdir(exist_ok=True)
    (destino / "cap").mkdir(exist_ok=True)
    for velho in (destino / "cap").glob("*.xml"):  # área que saiu de Atenção não deixa alerta velho
        velho.unlink()
    for d in dados:
        cap = alerta_cap(d, agora)
        if cap:
            (destino / "cap" / f"{_slug(d['id'])}.xml").write_text(cap, encoding="utf-8")
        slug = _slug(d["id"])
        (destino / "area" / f"{slug}.html").write_text(
            pagina_area(d, agora, url_base, (historico or {}).get(d["id"]), apoio).replace(
                "</body>", registrar_sw("../sw.js") + "</body>"
            ),
            encoding="utf-8",
        )
        (destino / "area" / f"{slug}-selo.html").write_text(pagina_selo(d, agora, url_base), encoding="utf-8")
        (destino / f"alertas-{slug}.xml").write_text(
            feed_atom(
                [d], agora, minimo=1, titulo=f"{d['nome']} ({d['cidade']})", arquivo=f"alertas-{slug}.xml"
            ),
            encoding="utf-8",
        )
    (destino / "dados.json").write_text(
        json.dumps({"atualizado": agora.isoformat(), "areas": dados}, ensure_ascii=False), encoding="utf-8"
    )

    linhas = lista_areas(dados)
    pior = max((avaliacoes[a.id].nivel for a in areas), default=None)
    orientacao = ORIENTACOES[pior] if pior is not None else ""
    lista_boatos = "".join(
        f'<li><span class="v {b.veredito}">{VEREDITOS[b.veredito]}</span> <strong>{escape(b.titulo)}</strong>'
        f" ({b.data.strftime('%d/%m/%Y')})<br>{escape(b.explicacao)} "
        f'<a href="{escape(b.fonte)}">Fonte</a></li>'
        for b in boatos[:20]
    )
    html = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Encosta Alerta ABC</title>
<link rel="alternate" type="application/atom+xml" title="Alertas" href="alertas.xml">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111}} header,main{{max-width:900px;margin:0 auto;padding:12px 16px}}
h1{{margin:8px 0 0}} #mapa{{height:420px;border-radius:10px;overflow:hidden}} .mapa-simples{{width:100%;height:100%}} ul{{list-style:none;padding:0}}
li{{padding:10px 12px;margin:8px 0;background:#f6f7f8;border-radius:8px}} .nivel{{font-weight:700}}
.areas{{padding:0;list-style:none}} .cidade-areas summary{{padding:12px;margin:8px 0;border:1px solid #bbb;border-radius:8px;cursor:pointer;font-weight:700;min-height:24px}}
.orientacao{{background:#fff4d6;padding:12px;border-radius:8px;font-weight:600}}
.v{{font-weight:800;padding:2px 6px;border-radius:4px;color:#fff}} .falso,.enganoso,.antigo{{background:#b71c1c}}
.tabela{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.95rem}}
th,td{{border:1px solid #ccc;padding:4px 8px;text-align:center}} tbody th{{text-align:left}} caption{{text-align:left;color:#444}}
.guias{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:0 16px}} .guias h2{{font-size:1.1rem;margin:12px 0 0}}
.links li{{background:none;padding:6px 0;margin:0;border-bottom:1px solid #e3e3e3;border-radius:0}}
#busca{{font:inherit;padding:10px;border:2px solid #555;border-radius:8px;width:100%;box-sizing:border-box;margin:4px 0 8px}}
label[for=busca]{{font-weight:700}}
.verdadeiro{{background:#2e7d32}} footer{{font-size:.85rem;color:#444;padding:16px;text-align:center}}
</style></head><body>
<header><h1>Encosta Alerta ABC</h1>
<p>Atualizado em {agora.strftime("%d/%m/%Y às %H:%M")}. Não substitui os alertas oficiais: cadastre seu CEP enviando SMS
para 40199. Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>.</p></header>
<main>
<p class="orientacao">{escape(orientacao)}</p>
{botao_ouvir(boletim_radio(dados, agora)).replace("🔊 Ouvir", "🔊 Ouvir o boletim")}
<p id="meu-bairro" class="orientacao" hidden></p>
<div class="guias">
<section><h2>Antes da chuva</h2><ul class="links">
<li><a href="alertas-oficiais.html">Receba os alertas oficiais no celular</a></li>
<li><a href="contatos.vcf" download>Salve os telefones de emergência no celular</a></li>
<li><a href="kit.html">Monte o kit de 72 horas</a></li>
<li><a href="plano.html">Combine o plano de saída da família</a></li>
<li><a href="simulado.html">Treine a saída com cronômetro</a></li>
<li><a href="vizinhos.html">Anote os vizinhos que precisam de ajuda</a></li>
</ul></section>
<section><h2>Chovendo</h2><ul class="links">
<li><a href="pluviometro.html">Meça a chuva com uma garrafa PET</a></li>
<li><a href="sinais.html">Confira os sinais no seu terreno</a></li>
<li><a href="relato.html">Monte o relato para a Defesa Civil</a></li>
</ul></section>
<section><h2>Depois</h2><ul class="links">
<li><a href="volta.html">Veja quando é seguro voltar para casa</a></li>
<li><a href="boletim.txt">Boletim para ler na rádio ou na igreja</a></li>
</ul></section>
</div>
<div id="mapa" role="img" aria-label="Mapa das áreas monitoradas coloridas pelo nível de risco">{mapa_svg(dados)}</div>
{_tabela_cidades(dados)}
<h2>Áreas monitoradas</h2>
<label for="busca">Procure seu bairro ou cidade</label>
<input id="busca" type="search" autocomplete="off" placeholder="Ex.: Montanhão, Mauá">
<p id="busca-vazia" hidden>Nenhuma área com esse nome. Talvez seu bairro ainda não seja monitorado.</p>
<div id="areas">{linhas}</div>
<h2>Boatos checados</h2><ul>{lista_boatos or "<li>Nenhum boato registrado.</li>"}</ul>
</main>
<footer>Chuva: Open-Meteo. Limiares iniciais: Mendes et al. (2020), USP. Código aberto.</footer>
<script>
const busca=document.getElementById("busca"),itens=[...document.querySelectorAll("#areas li")];
const tira=t=>t.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
busca.addEventListener("input",()=>{{const q=tira(busca.value.trim());let n=0;
 itens.forEach(li=>{{const ok=!q||tira(li.textContent).includes(q);li.hidden=!ok;n+=ok;}});
 document.querySelectorAll("#areas details").forEach(dt=>{{const vis=[...dt.querySelectorAll("li")].some(li=>!li.hidden);
  dt.hidden=!vis;dt.open=!!q&&vis;}});
 document.getElementById("busca-vazia").hidden=n>0;}});
try{{const m=JSON.parse(localStorage.getItem("meu-bairro")||"null");if(m){{const a=itens.find(li=>li.querySelector("a").getAttribute("href")===m.href);
 if(a){{const p=document.getElementById("meu-bairro");p.hidden=false;
 p.innerHTML=`Seu bairro: <a href="${{m.href}}">${{a.querySelector("strong").textContent}}</a>, ${{a.querySelector(".nivel").textContent}}.`;}}}}}}catch(e){{}}
</script>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const esc=t=>String(t).replace(/[&<>"']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}})[c]);
if(window.L)fetch("dados.json").then(r=>r.json()).then(d=>{{
 document.getElementById("mapa").innerHTML="";
 const m=L.map("mapa");L.tileLayer("https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png",{{attribution:"© OpenStreetMap"}}).addTo(m);
 const g=L.featureGroup();
 d.areas.forEach(a=>{{const opt={{color:a.cor,fillColor:a.cor,fillOpacity:.45,weight:2}};
  const camada=a.geometria&&a.geometria.type!=="Point"?L.geoJSON(a.geometria,{{style:opt}}):L.circleMarker([a.lat,a.lon],{{...opt,radius:12}});
  camada.bindPopup(`<b>${{esc(a.nome)}}</b><br>${{esc(a.nivel)}}<br>${{esc(a.motivo)}}`).addTo(g);}});
 g.addTo(m);m.fitBounds(g.getBounds().pad(0.2));}});
</script>{registrar_sw("sw.js")}</body></html>"""
    (destino / "index.html").write_text(html, encoding="utf-8")
