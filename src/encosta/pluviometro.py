"""Pluviômetro caseiro: o morador mede a chuva no próprio quintal com uma garrafa PET.

A chuva muda de rua para rua, e nem todo morro tem um pluviômetro do Cemaden perto. A página
soma as leituras das últimas 72 h e usa os mesmos limites do painel (risco.PADRAO), sem previsão.
As leituras ficam só no celular. Montagem no modelo do projeto Cemaden Educação.
"""

from __future__ import annotations

import json
from html import escape

from .risco import ORIENTACOES, PADRAO, Nivel


def mm_de_chuva(altura_cm: float, boca_cm: float | None = None, corpo_cm: float | None = None) -> float:
    """Milímetros de chuva a partir da altura da água na garrafa.

    Com a boca (funil) do mesmo diâmetro do corpo, 1 cm de água = 10 mm de chuva. Se a boca for
    mais larga, a água sobe mais do que choveu: corrige pela razão das áreas.
    """
    if altura_cm < 0:
        raise ValueError("Altura não pode ser negativa.")
    mm = altura_cm * 10
    if boca_cm and corpo_cm:
        mm *= (corpo_cm / boca_cm) ** 2
    return round(mm, 1)


MONTAGEM = [
    "Corte uma garrafa PET de 2 litros, de paredes retas, a um palmo do gargalo.",
    "Encaixe a parte de cima de cabeça para baixo, como funil, e prenda com fita.",
    "Cole uma régua ou fita métrica do lado de fora, com o zero na altura do fundo reto (encha o fundo "
    "ondulado com um pouco de cimento ou areia e marque o zero em cima).",
    "Deixe num lugar aberto, longe de telhado, muro e árvore, firme para o vento não derrubar.",
    "Leia sempre no mesmo horário, anote aqui e esvazie a garrafa.",
]


def _rotulos() -> dict[int, dict[str, str]]:
    return {int(n): {"rotulo": n.rotulo, "cor": n.cor, "orientacao": ORIENTACOES[n]} for n in Nivel}


def pagina_pluviometro() -> str:
    passos = "".join(f"<li>{escape(p)}</li>" for p in MONTAGEM)
    limites = json.dumps({k: PADRAO[k] for k in ("observacao", "atencao", "alerta")})
    niveis = json.dumps(_rotulos(), ensure_ascii=False)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pluviômetro caseiro · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} a{{color:#0b4fb3}}
form{{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end}} form div{{display:flex;flex-direction:column;min-width:0}}
input{{font:inherit;padding:8px;border:1px solid #666;border-radius:6px;max-width:100%;box-sizing:border-box}}
button{{font:inherit;padding:10px 16px;min-height:44px}}
#nivel{{padding:12px;border-radius:8px;border-left:10px solid #2e7d32;background:#f4f4f4}}
table{{border-collapse:collapse;width:100%}} th,td{{text-align:left;padding:6px 4px;border-bottom:1px solid #ddd}}
</style></head><body><main>
<p><a href="index.html">← Painel</a></p>
<h1>Pluviômetro caseiro</h1>
<p>A chuva muda de rua para rua. Com uma garrafa PET você mede a do seu quintal, e esta página soma as
últimas 72 horas com os mesmos limites do painel. As leituras ficam só neste celular.</p>
<div id="nivel" role="status"></div>
<h2>Anotar uma leitura</h2>
<form id="leitura">
<div><label for="quando">Quando</label><input id="quando" name="quando" type="datetime-local" required></div>
<div><label for="cm">Água na garrafa (cm)</label><input id="cm" name="cm" type="number" min="0" max="50" step="0.1" inputmode="decimal" required></div>
<button type="submit">Anotar</button>
</form>
<h2>Leituras</h2>
<table><caption>Leituras anotadas</caption><thead><tr><th scope="col">Quando</th><th scope="col">Chuva</th></tr></thead><tbody id="lista"></tbody></table>
<p><button type="button" id="limpar">Apagar leituras</button></p>
<h2>Como montar</h2>
<ol>{passos}</ol>
<p>1 cm de água na garrafa = 10 mm de chuva. Medida caseira não substitui o alerta oficial: cadastre seu CEP
enviando SMS para 40199. Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>.</p>
</main>
<script>
const LIMITES={limites};
const NIVEIS={niveis};
const chave="pluviometro";
const ler=()=>JSON.parse(localStorage.getItem(chave)||"[]");
function classificar(mm){{return mm>=LIMITES.alerta?3:mm>=LIMITES.atencao?2:mm>=LIMITES.observacao?1:0;}}
function desenhar(){{
 const leituras=ler().sort((a,b)=>b.quando.localeCompare(a.quando));
 const limite=Date.now()-72*3600e3;
 const soma=leituras.filter(l=>new Date(l.quando).getTime()>=limite).reduce((t,l)=>t+l.mm,0);
 const n=NIVEIS[classificar(soma)];
 const caixa=document.getElementById("nivel");
 caixa.style.borderLeftColor=n.cor;
 caixa.innerHTML=`<strong>${{soma.toFixed(0)}} mm nas últimas 72 h: ${{n.rotulo}}.</strong> ${{n.orientacao}}`;
 document.getElementById("lista").innerHTML=leituras.map(l=>`<tr><td>${{new Date(l.quando).toLocaleString("pt-BR",{{dateStyle:"short",timeStyle:"short"}})}}</td><td>${{l.mm.toFixed(0)}} mm</td></tr>`).join("")||'<tr><td colspan="2">Nenhuma leitura ainda.</td></tr>';
}}
const agora=()=>new Date(Date.now()-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,16);
document.getElementById("quando").value=agora();
document.getElementById("leitura").addEventListener("submit",e=>{{e.preventDefault();
 const cm=parseFloat(String(document.getElementById("cm").value).replace(",","."));
 if(!(cm>=0))return;
 localStorage.setItem(chave,JSON.stringify([...ler(),{{quando:document.getElementById("quando").value,mm:Math.round(cm*100)/10}}]));
 document.getElementById("cm").value="";desenhar();}});
document.getElementById("limpar").addEventListener("click",()=>{{localStorage.removeItem(chave);desenhar();}});
desenhar();
</script></body></html>"""
