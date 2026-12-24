"""Simulado de saída da família, com cronômetro.

A Defesa Civil faz simulados nas áreas de risco com sirene porque, na hora, quem já treinou sai mais
rápido. Aqui a família treina em casa: aperta "Começar", sai como se fosse de verdade até o ponto de
encontro do plano e aperta "Chegamos". A página guarda os tempos só no aparelho, compara com o
simulado anterior e dá uma dica para cada coisa que atrasou.
"""

from __future__ import annotations

import json
from html import escape

# (id, o que atrasou, dica)
TRAVAS: list[tuple[str, str, str]] = [
    (
        "documentos",
        "Procurar documentos e remédios",
        "Deixe documentos, remédios e carregador numa sacola perto da porta (veja o kit de 72 horas).",
    ),
    (
        "acordar",
        "Acordar e se vestir",
        "Deixe sapato e lanterna ao lado da cama nos dias de alerta.",
    ),
    (
        "caminho",
        "Alguém não sabia o caminho",
        "Façam o caminho juntos de dia e combinem um segundo caminho se o primeiro alagar.",
    ),
    (
        "ajuda",
        "Ajudar quem não anda sozinho",
        "Combine quem leva cada pessoa e anote na lista de vizinhos; treine o jeito de carregar.",
    ),
    (
        "animais",
        "Pegar os animais",
        "Deixe caixa de transporte ou guia num lugar fixo.",
    ),
    (
        "porta",
        "Chave, portão ou porta emperrada",
        "Deixe a chave sempre no mesmo gancho e teste o portão antes da época de chuva.",
    ),
]
_DICA = {t: d for t, _, d in TRAVAS}


def tempo(segundos: int) -> str:
    m, s = divmod(max(0, int(segundos)), 60)
    return f"{m} min {s:02d} s" if m else f"{s} s"


def resultado(segundos: int, anterior: int | None, travas: list[str]) -> dict:
    """Mensagem do simulado: o tempo, a comparação com o anterior e uma dica por trava."""
    partes = [f"Vocês saíram em {tempo(segundos)}."]
    if anterior is not None:
        dif = anterior - segundos
        if dif > 0:
            partes.append(f"{tempo(dif)} mais rápido que o simulado anterior.")
        elif dif < 0:
            partes.append(f"{tempo(-dif)} mais devagar que o simulado anterior.")
        else:
            partes.append("O mesmo tempo do simulado anterior.")
    dicas = [_DICA[t] for t in travas if t in _DICA]
    if not dicas:
        partes.append("Repita em outra hora do dia, de preferência à noite, quando é mais difícil.")
    return {"texto": " ".join(partes), "dicas": dicas}


def pagina_simulado() -> str:
    caixas = "".join(
        f'<label class="op"><input type="checkbox" name="trava" value="{t}"> {escape(r)}</label>'
        for t, r, _ in TRAVAS
    )
    dicas = json.dumps(_DICA, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulado de saída · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} a{{color:#0b4fb3}}
.relogio{{font-size:3rem;font-weight:800;font-variant-numeric:tabular-nums;margin:8px 0}}
button{{font:inherit;font-weight:700;background:#0b4fb3;color:#fff;border:0;border-radius:8px;padding:12px 16px;margin:8px 8px 0 0;cursor:pointer;min-height:44px}}
button:disabled{{background:#6b7280}}
fieldset{{border:1px solid #bbb;border-radius:8px;margin:12px 0;min-width:0}} legend{{font-weight:700}}
.op{{display:flex;gap:8px;align-items:flex-start;margin:6px 0}} .op input{{width:24px;height:24px;flex:none}}
#resultado{{background:#f6f7f8;padding:12px;border-radius:8px}}
</style></head><body><main>
<p><a href="index.html">← Painel</a></p>
<h1>Simulado de saída da família</h1>
<p>Quem treinou sai mais rápido na hora. Combinem o ponto de encontro no <a href="plano.html">plano da família</a>,
apertem "Começar" e saiam como se fosse de verdade. Apertem "Chegamos" no ponto de encontro.</p>
<p class="relogio" id="relogio" role="timer" aria-live="off">0 s</p>
<button type="button" id="comecar">Começar</button><button type="button" id="chegamos" disabled>Chegamos</button>
<fieldset><legend>O que atrasou? (marque depois de chegar)</legend>{caixas}</fieldset>
<div id="resultado" role="status" aria-live="polite">Nenhum simulado feito ainda.</div>
<h2>Simulados anteriores</h2><ol id="historico"></ol>
<p>Os tempos ficam só neste aparelho. Repitam a cada começo de época de chuva, inclusive à noite.</p>
</main>
<script>
const DICA={dicas};
const CHAVE="simulados";
const ler=()=>{{try{{return JSON.parse(localStorage.getItem(CHAVE))||[];}}catch(e){{return [];}}}};
const tempo=s=>{{s=Math.max(0,Math.floor(s));const m=Math.floor(s/60),r=s%60;return m?`${{m}} min ${{String(r).padStart(2,"0")}} s`:`${{r}} s`;}};
function resultado(seg,anterior,travas){{
 const p=[`Vocês saíram em ${{tempo(seg)}}.`];
 if(anterior!=null){{const d=anterior-seg;
  p.push(d>0?`${{tempo(d)}} mais rápido que o simulado anterior.`:d<0?`${{tempo(-d)}} mais devagar que o simulado anterior.`:"O mesmo tempo do simulado anterior.");}}
 const dicas=travas.filter(t=>DICA[t]).map(t=>DICA[t]);
 if(!dicas.length)p.push("Repita em outra hora do dia, de preferência à noite, quando é mais difícil.");
 return {{texto:p.join(" "),dicas}};
}}
let inicio=null,timer=null;
const rel=document.getElementById("relogio"),ini=document.getElementById("comecar"),fim=document.getElementById("chegamos");
function historico(){{document.getElementById("historico").innerHTML=ler().map(x=>`<li>${{x.data}}: ${{tempo(x.segundos)}}</li>`).join("");}}
ini.addEventListener("click",()=>{{inicio=Date.now();ini.disabled=true;fim.disabled=false;fim.focus();
 timer=setInterval(()=>rel.textContent=tempo((Date.now()-inicio)/1000),500);}});
fim.addEventListener("click",()=>{{clearInterval(timer);const seg=Math.round((Date.now()-inicio)/1000);
 const h=ler();const anterior=h.length?h[h.length-1].segundos:null;
 h.push({{data:new Date().toLocaleDateString("pt-BR"),segundos:seg}});localStorage.setItem(CHAVE,JSON.stringify(h));
 rel.textContent=tempo(seg);ini.disabled=false;fim.disabled=true;
 const travas=[...document.querySelectorAll("input[name=trava]:checked")].map(x=>x.value);
 const r=resultado(seg,anterior,travas);const el=document.getElementById("resultado");
 el.innerHTML="";const p=document.createElement("p");p.textContent=r.texto;el.appendChild(p);
 if(r.dicas.length){{const ul=document.createElement("ul");r.dicas.forEach(d=>{{const li=document.createElement("li");li.textContent=d;ul.appendChild(li);}});el.appendChild(ul);}}
 historico();}});
historico();
</script></body></html>"""
