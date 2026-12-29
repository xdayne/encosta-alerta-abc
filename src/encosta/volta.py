"""Depois da chuva: quando é seguro voltar para casa e o que registrar.

Muita gente se machuca na volta: o solo continua encharcado por dias e a casa pode ter sido
abalada. A regra é simples: só volta com a área liberada pela Defesa Civil, de dia, sem sinal de
movimento no terreno. Orientações de Defesa Civil e do SGB/CPRM. Fotos e o laudo da Defesa Civil
ajudam a pedir aluguel social e o saque do FGTS por calamidade (Lei 8.036/1990, art. 20, XVI),
quando a cidade tem situação de emergência reconhecida.
"""

from __future__ import annotations

import json
from html import escape

NAO = "nao"
CUIDADO = "cuidado"

MENSAGENS = {
    "movimento": (
        "Não volte. Rachadura, trinca ou degrau novo é sinal de terreno se movendo. "
        "Ligue 199 e espere a vistoria."
    ),
    "sem_liberacao": (
        "Ainda não. Espere a Defesa Civil liberar a área: o solo continua encharcado por dias "
        "depois da chuva. Ligue 199 para saber."
    ),
    "chovendo": "Ainda não. Espere parar de chover, mesmo com a área liberada.",
    CUIDADO: (
        "Pode voltar com cuidado, de dia e acompanhado. Siga a lista abaixo antes de entrar "
        "e saia na hora se notar algo diferente."
    ),
}


def pode_voltar(liberado: bool, chovendo: bool, sinais_de_movimento: bool) -> tuple[str, str]:
    if sinais_de_movimento:
        return NAO, MENSAGENS["movimento"]
    if not liberado:
        return NAO, MENSAGENS["sem_liberacao"]
    if chovendo:
        return NAO, MENSAGENS["chovendo"]
    return CUIDADO, MENSAGENS[CUIDADO]


AO_ENTRAR = [
    "Olhe a casa por fora antes: trinca nova, parede estufada ou telhado cedendo, não entre.",
    "Se entrou água, desligue o disjuntor geral antes de acender a luz e seque bem antes de religar.",
    "Sentiu cheiro de gás? Não acenda nada, abra as janelas, saia e ligue 193.",
    "Não beba água da torneira nem da caixa até a companhia de água confirmar que está boa.",
    "Lave com água e água sanitária tudo o que a lama tocou. Use bota e luva: lama pode ter leptospirose.",
]

FOTOGRAFAR = [
    "A fachada e a rua, mostrando o endereço.",
    "Cada trinca com uma régua ou caneta ao lado, para mostrar o tamanho.",
    "Cada cômodo, de mais de um ângulo, e o nível onde a água chegou.",
    "Móveis, eletrodomésticos e documentos perdidos (e as notas fiscais, se tiver).",
]


def pagina_volta() -> str:
    ao_entrar = "".join(f"<li>{escape(x)}</li>" for x in AO_ENTRAR)
    fotos = "".join(f"<li>{escape(x)}</li>" for x in FOTOGRAFAR)
    mensagens = json.dumps(MENSAGENS, ensure_ascii=False)

    def pergunta(nome: str, texto: str) -> str:
        return (
            f"<fieldset><legend>{escape(texto)}</legend>"
            f'<label><input type="radio" name="{nome}" value="1"> Sim</label> '
            f'<label><input type="radio" name="{nome}" value="0"> Não</label></fieldset>'
        )

    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Depois da chuva · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} a{{color:#0b4fb3}}
fieldset{{border:1px solid #bbb;border-radius:8px;margin:12px 0;min-width:0}} legend{{font-weight:700}}
fieldset label{{display:inline-flex;gap:8px;align-items:center;margin-right:16px;min-height:44px}}
input{{width:24px;height:24px}}
#decisao{{padding:14px;border-radius:10px;font-weight:700;background:#f6f7f8}}
#decisao.nao{{background:#fde4e4;color:#7f1414;border:3px solid #b91c1c}}
#decisao.cuidado{{background:#fff4d6;color:#6b4700;border:3px solid #b7791f}}
</style></head><body><main>
<p><a href="index.html">← Painel</a></p>
<h1>Depois da chuva: posso voltar para casa?</h1>
<p>Muita gente se machuca na volta, com o solo ainda encharcado. Responda as 3 perguntas.</p>
<form id="volta">
{pergunta("liberado", "A Defesa Civil já liberou a sua área?")}
{pergunta("chovendo", "Ainda está chovendo?")}
{pergunta("movimento", "Viu rachadura, trinca ou degrau novo no terreno ou na casa?")}
</form>
<div id="decisao" role="status" aria-live="polite">Responda as perguntas acima.</div>
<h2>Antes de entrar</h2><ol>{ao_entrar}</ol>
<h2>Fotografe antes de limpar</h2>
<p>As fotos e o laudo da Defesa Civil ajudam a pedir aluguel social e, quando a cidade tem situação de
emergência reconhecida, o saque do FGTS por calamidade.</p>
<ol>{fotos}</ol>
<p>Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>, <a href="tel:192">SAMU 192</a>.</p>
</main>
<script>
const M={mensagens};
const f=document.getElementById("volta");
f.addEventListener("change",()=>{{
 const v=n=>{{const r=f.querySelector(`input[name=${{n}}]:checked`);return r?r.value==="1":null;}};
 const l=v("liberado"),c=v("chovendo"),m=v("movimento");
 let tipo="",msg="Responda as perguntas acima.";
 if(m){{tipo="nao";msg=M.movimento;}}
 else if(l===false){{tipo="nao";msg=M.sem_liberacao;}}
 else if(c){{tipo="nao";msg=M.chovendo;}}
 else if(l&&c===false&&m===false){{tipo="cuidado";msg=M.cuidado;}}
 const d=document.getElementById("decisao");d.className=tipo;d.textContent=msg;
}});
</script></body></html>"""
