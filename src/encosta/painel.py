"""Gera o site estático: mapa, lista de áreas por nível e boatos checados."""

from __future__ import annotations

import json
from datetime import datetime
from html import escape
from pathlib import Path

from .areas import Area
from .boatos import VEREDITOS, Boato
from .risco import ORIENTACOES, Avaliacao, Nivel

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


def feed_atom(dados: list[dict], agora: datetime, minimo: int = 2) -> str:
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
        "<id>tag:encosta-alerta-abc,2026:alertas</id>"
        "<title>Encosta Alerta ABC: áreas em Atenção ou mais</title>"
        f"<updated>{quando}</updated><author><name>Encosta Alerta ABC</name></author>"
        '<link rel="self" href="alertas.xml"/>' + "".join(entradas) + "</feed>\n"
    )


def montar(
    areas: list[Area], avaliacoes: dict[str, Avaliacao], boatos: list[Boato], agora: datetime, destino: Path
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
            "motivo": avaliacoes[a.id].motivo,
            "geometria": a.geometria,
        }
        for a in areas
    ]
    dados.sort(key=lambda d: (-d["valor"], d["cidade"], d["nome"]))
    (destino / "alertas.xml").write_text(feed_atom(dados, agora), encoding="utf-8")
    (destino / "dados.json").write_text(
        json.dumps({"atualizado": agora.isoformat(), "areas": dados}, ensure_ascii=False), encoding="utf-8"
    )

    linhas = "".join(
        f'<li style="border-left:8px solid {d["cor"]}"><strong>{escape(d["nome"])}</strong> · {escape(d["cidade"])}'
        f'<br><span class="nivel">{d["nivel"]}</span> · {escape(d["motivo"])}</li>'
        for d in dados
    )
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
.orientacao{{background:#fff4d6;padding:12px;border-radius:8px;font-weight:600}}
.v{{font-weight:800;padding:2px 6px;border-radius:4px;color:#fff}} .falso,.enganoso,.antigo{{background:#b71c1c}}
.verdadeiro{{background:#2e7d32}} footer{{font-size:.85rem;color:#444;padding:16px;text-align:center}}
</style></head><body>
<header><h1>Encosta Alerta ABC</h1>
<p>Atualizado em {agora.strftime("%d/%m/%Y às %H:%M")}. Não substitui os alertas oficiais: cadastre seu CEP enviando SMS
para 40199. Emergência: Defesa Civil 199, Bombeiros 193.</p></header>
<main>
<p class="orientacao">{escape(orientacao)}</p>
<div id="mapa" role="img" aria-label="Mapa das áreas monitoradas coloridas pelo nível de risco">{mapa_svg(dados)}</div>
<h2>Áreas monitoradas</h2><ul>{linhas}</ul>
<h2>Boatos checados</h2><ul>{lista_boatos or "<li>Nenhum boato registrado.</li>"}</ul>
</main>
<footer>Chuva: Open-Meteo. Limiares iniciais: Mendes et al. (2020), USP. Código aberto.</footer>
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
</script></body></html>"""
    (destino / "index.html").write_text(html, encoding="utf-8")
