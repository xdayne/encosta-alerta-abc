"""Página "Receba os alertas oficiais": o painel ajuda, mas quem avisa é a Defesa Civil.

São dois caminhos gratuitos. O alerta no celular (cell broadcast, "Defesa Civil Alerta") chega
sozinho para quem está na área de risco, sem cadastro, mas pode estar desligado nas configurações.
O SMS 40199 manda aviso para o CEP cadastrado, e vale cadastrar mais de um (casa dos pais, escola
das crianças). A lista de conferência fica salva só no celular de quem usa.
"""

from __future__ import annotations

from html import escape

PASSOS: list[tuple[str, str, list[str]]] = [
    (
        "alerta-celular",
        "Deixe o alerta de emergência ligado no celular",
        [
            "Android: Configurações > Segurança e emergência (ou Notificações) > Alertas de emergência "
            "sem fio. Deixe ligados os alertas extremos e graves.",
            "iPhone: Ajustes > Notificações > role até o fim > Alertas de Emergência ligado.",
            "Chega com som alto mesmo no silencioso, só para quem está na área de risco. Não precisa de cadastro.",
        ],
    ),
    (
        "sms-casa",
        "Cadastre o CEP de casa no 40199",
        [
            "Mande um SMS com o seu CEP, só os números, para 40199. É grátis.",
            "Você recebe uma resposta confirmando.",
        ],
    ),
    (
        "sms-outros",
        "Cadastre também os CEPs de quem você cuida",
        [
            "Mande outro SMS com o CEP da casa dos pais, da escola ou do trabalho.",
            "Para sair de um CEP, mande SAIR junto com o CEP para 40199.",
        ],
    ),
    (
        "familia",
        "Confira o celular de quem mora com você",
        [
            "Idosos e adolescentes costumam desligar os alertas sem querer. Repita os passos 1 e 2 nos celulares deles."
        ],
    ),
]


def pagina_receber() -> str:
    itens = []
    for i, (chave, titulo, textos) in enumerate(PASSOS, 1):
        paragrafos = "".join(f"<p>{escape(t)}</p>" for t in textos)
        itens.append(
            f'<li><label><input type="checkbox" data-passo="{chave}"> <strong>{i}. {escape(titulo)}</strong>'
            f"</label>{paragrafos}</li>"
        )
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Receba os alertas oficiais · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} ol{{list-style:none;padding:0}}
li{{padding:12px 0;border-top:1px solid #ddd}} li p{{margin:6px 0 0 34px}}
label{{display:flex;gap:10px;align-items:flex-start;cursor:pointer}}
input{{width:24px;height:24px;flex:none;margin-top:2px}} a{{color:#0b4fb3}}
.progresso{{background:#fff4d6;padding:12px;border-radius:8px;font-weight:700}}
.sms{{display:inline-block;background:#0b4fb3;color:#fff;font-weight:700;text-decoration:none;border-radius:8px;
padding:12px 16px;margin:6px 0 0 34px}}
</style></head><body><main>
<p><a href="index.html">← Painel</a></p>
<h1>Receba os alertas oficiais</h1>
<p>Este painel ajuda a acompanhar, mas quem manda sair de casa é a Defesa Civil. Faça os 4 passos num dia sem
chuva e marque o que já fez: fica salvo só neste celular.</p>
<p class="progresso" id="progresso" role="status">0 de {len(PASSOS)} passos feitos</p>
<ol>{"".join(itens)}</ol>
<p><a class="sms" href="sms:40199">Abrir o SMS para 40199</a></p>
<p>Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>.</p>
</main>
<script>
const caixas=[...document.querySelectorAll("input[data-passo]")];
let salvo=[];try{{salvo=JSON.parse(localStorage.getItem("alertas-oficiais")||"[]");}}catch(e){{}}
const atualizar=()=>{{const feitos=caixas.filter(c=>c.checked).map(c=>c.dataset.passo);
 try{{localStorage.setItem("alertas-oficiais",JSON.stringify(feitos));}}catch(e){{}}
 document.getElementById("progresso").textContent=`${{feitos.length}} de ${{caixas.length}} passos feitos`+(feitos.length===caixas.length?". Tudo pronto para receber os alertas.":"");}};
caixas.forEach(c=>{{c.checked=salvo.includes(c.dataset.passo);c.addEventListener("change",atualizar);}});
atualizar();
</script></body></html>"""
