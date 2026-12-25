"""Relato pronto para a Defesa Civil: o que dizer no 199 ou mandar por mensagem.

Quem liga nervoso esquece o número da casa e o ponto de referência, e a equipe perde tempo para
achar o lugar. A página monta o relato com endereço, referência, o que a pessoa viu (os mesmos
sinais de sinais.html), desde quando, quantas pessoas moram ali e quem precisa de ajuda para sair.
Nada é enviado sozinho: a pessoa copia, manda ou lê ao telefone.
"""

from __future__ import annotations

import json
from html import escape

from .sinais import SAIR, SINAIS

_TEXTO = {i: t for i, _, t in SINAIS}
_TIPO = {i: tp for i, tp, _ in SINAIS}

CAMPOS: list[tuple[str, str, str]] = [
    ("endereco", "Endereço com número", "Ex.: Rua das Flores, 120"),
    ("referencia", "Ponto de referência", "Ex.: ao lado da escola, portão verde"),
    ("bairro", "Bairro e cidade", "Ex.: Jardim Zaíra, Mauá"),
    ("desde", "Desde quando notou", "Ex.: depois da chuva de ontem à noite"),
    ("pessoas", "Quantas pessoas moram aí", "Ex.: 4, uma acamada"),
    ("telefone", "Telefone para retorno", ""),
]


def texto_relato(d: dict) -> str:
    sinais = [s for s in d.get("sinais", []) if s in _TEXTO]
    urgente = any(_TIPO[s] == SAIR for s in sinais)
    linhas = [
        "URGENTE: sinais de movimento do terreno." if urgente else "Pedido de vistoria da Defesa Civil."
    ]
    for campo, rotulo, _ in CAMPOS:
        valor = str(d.get(campo, "")).strip()
        if valor:
            linhas.append(f"{rotulo}: {valor}")
    if sinais:
        linhas.append("O que eu vi:")
        linhas += [f"- {_TEXTO[s]}" for s in sinais]
    if urgente:
        linhas.append("A família " + ("já saiu de casa." if d.get("saiu") else "ainda está em casa."))
    if d.get("fotos"):
        linhas.append("Tenho fotos e posso mandar.")
    return "\n".join(linhas)


def pagina_relato() -> str:
    campos = "".join(
        f'<label for="r-{c}">{escape(r)}</label><input id="r-{c}" name="{c}" type="{"tel" if c == "telefone" else "text"}"'
        f' placeholder="{escape(p)}" autocomplete="off">'
        for c, r, p in CAMPOS
    )
    caixas = "".join(
        f'<label class="op"><input type="checkbox" name="sinais" value="{i}"> {escape(t)}</label>'
        for i, _, t in SINAIS
    )
    dados = json.dumps(
        {"texto": _TEXTO, "tipo": _TIPO, "sair": SAIR, "campos": [[c, r] for c, r, _ in CAMPOS]},
        ensure_ascii=False,
    )
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relato para a Defesa Civil · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} a{{color:#0b4fb3}}
label{{display:block;font-weight:700;margin-top:12px}} .op{{font-weight:400;display:flex;gap:8px;align-items:flex-start;margin:6px 0}}
.op input{{width:24px;height:24px;flex:none}}
input[type=text],input[type=tel]{{font:inherit;width:100%;box-sizing:border-box;padding:8px;border:2px solid #555;border-radius:6px}}
fieldset{{border:1px solid #bbb;border-radius:8px;margin:12px 0;min-width:0}} legend{{font-weight:700}}
.botao,button{{font:inherit;font-weight:700;background:#0b4fb3;color:#fff;border:0;border-radius:8px;padding:12px 16px;margin:8px 8px 0 0;cursor:pointer;display:inline-block;text-decoration:none;min-height:44px}}
.ligar{{background:#b91c1c}}
pre{{white-space:pre-wrap;background:#f6f7f8;padding:12px;border-radius:8px;font:inherit}}
</style></head><body><main>
<p><a href="index.html">← Painel</a></p>
<h1>Relato para a Defesa Civil</h1>
<p>Preencha e leia ao telefone no 199, ou mande por mensagem. Endereço e ponto de referência fazem a equipe chegar mais rápido.
Se viu sinal de movimento do terreno, saia de casa antes de preencher.</p>
<form id="relato">
{campos}
<fieldset><legend>O que você viu</legend>{caixas}</fieldset>
<label class="op"><input type="checkbox" name="saiu"> A família já saiu de casa</label>
<label class="op"><input type="checkbox" name="fotos"> Tirei fotos</label>
</form>
<h2>Seu relato</h2>
<pre id="texto" aria-live="polite"></pre>
<p><a class="botao ligar" href="tel:199">Ligar 199</a><button type="button" id="copiar">Copiar</button>
<a class="botao" id="whats" href="#">Mandar no WhatsApp</a></p>
<p>Nada é guardado nem enviado sozinho.</p>
</main>
<script>
const D={dados};
const f=document.getElementById("relato");
function texto(){{
 const sinais=[...f.querySelectorAll("input[name=sinais]:checked")].map(x=>x.value).filter(s=>D.texto[s]);
 const urgente=sinais.some(s=>D.tipo[s]===D.sair);
 const l=[urgente?"URGENTE: sinais de movimento do terreno.":"Pedido de vistoria da Defesa Civil."];
 for(const [c,r] of D.campos){{const v=f.elements[c].value.trim();if(v)l.push(`${{r}}: ${{v}}`);}}
 if(sinais.length){{l.push("O que eu vi:");sinais.forEach(s=>l.push(`- ${{D.texto[s]}}`));}}
 if(urgente)l.push("A família "+(f.elements.saiu.checked?"já saiu de casa.":"ainda está em casa."));
 if(f.elements.fotos.checked)l.push("Tenho fotos e posso mandar.");
 return l.join("\\n");
}}
function mostrar(){{const t=texto();document.getElementById("texto").textContent=t;document.getElementById("whats").href="https://wa.me/?text="+encodeURIComponent(t);}}
f.addEventListener("input",mostrar);f.addEventListener("change",mostrar);
document.getElementById("copiar").addEventListener("click",async()=>{{await navigator.clipboard.writeText(texto());document.getElementById("copiar").textContent="Copiado";}});
mostrar();
</script></body></html>"""
