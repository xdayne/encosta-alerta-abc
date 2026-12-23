"""Vizinhos que precisam de ajuda para sair: a rede da rua, combinada antes da chuva.

Nos deslizamentos, morre mais quem não consegue sair sozinho: pessoa acamada, cadeirante, idoso
que anda devagar, criança que fica sozinha. A página guarda a lista só no celular de quem preenche
(localStorage) e monta um texto para o grupo de WhatsApp da rua, com quem precisa de ajuda primeiro
no topo e quem ficou de ajudar cada um. A ideia segue o que a Defesa Civil chama de NUPDEC (núcleo
comunitário de proteção e defesa civil).
"""

from __future__ import annotations

import json
from html import escape

# (id, rótulo). A ordem é a prioridade: quem depende mais de outra pessoa vem antes.
NECESSIDADES: list[tuple[str, str]] = [
    ("acamado", "acamado(a), precisa ser carregado(a)"),
    ("cadeira", "usa cadeira de rodas ou muleta"),
    ("oxigenio", "usa oxigênio ou aparelho na tomada"),
    ("devagar", "idoso(a) ou anda devagar"),
    ("crianca", "criança que fica sozinha em casa"),
    ("surdo_cego", "não ouve ou não enxerga o alerta"),
    ("remedio", "remédio de uso contínuo que não pode faltar"),
    ("animal", "tem animais para levar"),
]
_ORDEM = {n: i for i, (n, _) in enumerate(NECESSIDADES)}
_ROTULO = dict(NECESSIDADES)

CABECALHO = "Rede da rua: quem precisa de ajuda para sair quando a Defesa Civil mandar (199)."
RODAPE = "Na hora: primeiro quem está no topo. Ninguém volta para buscar coisas."


def _prioridade(v: dict) -> int:
    return min((_ORDEM[n] for n in v.get("precisa", []) if n in _ORDEM), default=len(_ORDEM))


def ordenar(vizinhos: list[dict]) -> list[dict]:
    """Quem tem a necessidade mais pesada vem primeiro; empate fica na ordem em que foi anotado."""
    return sorted((v for v in vizinhos if v.get("nome", "").strip()), key=_prioridade)


def texto_rede(vizinhos: list[dict]) -> str:
    linhas = [CABECALHO]
    for i, v in enumerate(ordenar(vizinhos), 1):
        onde = f" ({v['onde'].strip()})" if v.get("onde", "").strip() else ""
        precisa = ", ".join(_ROTULO[n] for n in v.get("precisa", []) if n in _ROTULO)
        ajuda = v.get("ajuda", "").strip()
        linhas.append(
            f"{i}. {v['nome'].strip()}{onde}: {precisa or 'precisa de ajuda'}."
            + (f" Quem ajuda: {ajuda}." if ajuda else " Falta alguém para ajudar.")
        )
    linhas.append(RODAPE)
    return "\n".join(linhas)


def pagina_vizinhos() -> str:
    caixas = "".join(
        f'<label class="op"><input type="checkbox" name="precisa" value="{n}"> {escape(r)}</label>'
        for n, r in NECESSIDADES
    )
    dados = json.dumps(
        {
            "ordem": [n for n, _ in NECESSIDADES],
            "rotulo": dict(NECESSIDADES),
            "cabecalho": CABECALHO,
            "rodape": RODAPE,
        },
        ensure_ascii=False,
    )
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vizinhos que precisam de ajuda · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} a{{color:#0b4fb3}}
label{{display:block;font-weight:700;margin-top:12px}} .op{{font-weight:400;display:flex;gap:8px;align-items:flex-start;margin:6px 0}}
.op input{{width:24px;height:24px;flex:none}} input[type=text],input[type=tel]{{font:inherit;width:100%;box-sizing:border-box;padding:8px;border:2px solid #555;border-radius:6px}}
fieldset{{border:1px solid #bbb;border-radius:8px;margin:12px 0;min-width:0}} legend{{font-weight:700}}
button,.botao{{font:inherit;font-weight:700;background:#0b4fb3;color:#fff;border:0;border-radius:8px;padding:12px 16px;margin:8px 8px 0 0;cursor:pointer;display:inline-block;text-decoration:none;min-height:44px}}
button.sec{{background:#fff;color:#0b4fb3;border:2px solid #0b4fb3}}
pre{{white-space:pre-wrap;background:#f6f7f8;padding:12px;border-radius:8px;font:inherit}}
@media print{{form,button,.botao,.nav{{display:none}}}}
</style></head><body><main>
<p class="nav"><a href="index.html">← Painel</a></p>
<h1>Vizinhos que precisam de ajuda para sair</h1>
<p>Na chuva forte, quem mais corre risco é quem não sai sozinho. Anote com calma quem na sua rua precisa de ajuda e
quem fica de ajudar cada um. A lista fica só neste celular; o texto pronto vai para o grupo da rua.</p>
<form id="form-vizinho">
<label for="v-nome">Nome ou apelido</label><input id="v-nome" name="nome" type="text" required autocomplete="off">
<label for="v-onde">Onde mora</label><input id="v-onde" name="onde" type="text" placeholder="Ex.: casa 12, portão azul" autocomplete="off">
<fieldset><legend>Do que precisa</legend>{caixas}</fieldset>
<label for="v-ajuda">Quem fica de ajudar (nome e telefone)</label><input id="v-ajuda" name="ajuda" type="text" autocomplete="off">
<button type="submit">Adicionar à lista</button>
</form>
<h2>Texto para o grupo da rua</h2>
<pre id="texto" aria-live="polite"></pre>
<p><a id="whats" class="botao" href="#">Mandar no WhatsApp</a><button type="button" class="sec" id="imprimir">Imprimir</button>
<button type="button" class="sec" id="limpar">Apagar a lista</button></p>
<p>Combine também com a Defesa Civil da sua cidade (199). Ela pode cadastrar quem precisa de ajuda para sair e
ajudar a rua a formar um NUPDEC, o núcleo de defesa civil do bairro.</p>
</main>
<script>
const D={dados};
const CHAVE="vizinhos";
const ler=()=>{{try{{return JSON.parse(localStorage.getItem(CHAVE))||[];}}catch(e){{return [];}}}};
const prio=v=>Math.min(...(v.precisa||[]).map(n=>D.ordem.indexOf(n)).filter(i=>i>=0),D.ordem.length);
function texto(lista){{
 const l=[D.cabecalho];
 lista.filter(v=>(v.nome||"").trim()).map((v,i)=>[v,i]).sort((a,b)=>prio(a[0])-prio(b[0])||a[1]-b[1]).forEach(([v],i)=>{{
  const onde=(v.onde||"").trim()?` (${{v.onde.trim()}})`:"";
  const precisa=(v.precisa||[]).filter(n=>D.rotulo[n]).map(n=>D.rotulo[n]).join(", ")||"precisa de ajuda";
  const ajuda=(v.ajuda||"").trim();
  l.push(`${{i+1}}. ${{v.nome.trim()}}${{onde}}: ${{precisa}}.`+(ajuda?` Quem ajuda: ${{ajuda}}.`:" Falta alguém para ajudar."));
 }});
 l.push(D.rodape);return l.join("\\n");
}}
function mostrar(){{const t=texto(ler());document.getElementById("texto").textContent=t;
 document.getElementById("whats").href="https://wa.me/?text="+encodeURIComponent(t);}}
document.getElementById("form-vizinho").addEventListener("submit",e=>{{e.preventDefault();const f=e.target;
 const v={{nome:f.nome.value,onde:f.onde.value,ajuda:f.ajuda.value,precisa:[...f.querySelectorAll("input[name=precisa]:checked")].map(x=>x.value)}};
 const l=ler();l.push(v);localStorage.setItem(CHAVE,JSON.stringify(l));f.reset();f.nome.focus();mostrar();}});
document.getElementById("imprimir").addEventListener("click",()=>print());
document.getElementById("limpar").addEventListener("click",()=>{{localStorage.removeItem(CHAVE);mostrar();}});
mostrar();
</script></body></html>"""
