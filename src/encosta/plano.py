"""Plano de saída da família: quem faz o quê, para onde ir e quem avisar, pronto antes da chuva.

Na hora de sair de casa ninguém pensa direito. O plano é preenchido com calma, fica salvo só no
celular de quem usa e pode ser impresso para colar na geladeira.
"""

from __future__ import annotations

from html import escape

# (id, rótulo, dica, linhas) — linhas > 1 vira caixa de texto maior.
GRUPOS: list[tuple[str, list[tuple[str, str, str, int]]]] = [
    (
        "Quem mora na casa",
        [
            (
                "moradores",
                "Nomes e idades",
                "Inclua quem precisa de ajuda para sair: bebê, idoso, pessoa acamada ou com deficiência.",
                3,
            ),
        ],
    ),
    (
        "Quando sair",
        [
            (
                "sinal",
                "Saímos quando",
                "Ex.: alerta laranja no painel, SMS da Defesa Civil, rachadura nova ou barulho no barranco.",
                2,
            ),
        ],
    ),
    (
        "Para onde ir",
        [
            ("encontro_perto", "Ponto de encontro perto de casa", "Lugar alto e longe do barranco.", 1),
            ("encontro_longe", "Onde ficar se não der para voltar", "Casa de parente, amigo ou abrigo.", 1),
            ("caminho", "Caminho até lá", "Evite passar ao pé de encosta e na beira do córrego.", 2),
        ],
    ),
    (
        "Quem faz o quê",
        [
            ("criancas", "Quem busca as crianças", "Escola ou creche e quem está autorizado a buscar.", 1),
            ("ajuda", "Quem ajuda quem precisa de apoio", "", 1),
            ("casa", "Quem desliga a luz e fecha o gás", "Só se der tempo e for seguro.", 1),
            ("animais", "Quem leva os animais", "", 1),
            ("kit", "Quem pega o kit de 72 horas", "", 1),
        ],
    ),
    (
        "Quem avisar",
        [
            (
                "contato_fora",
                "Pessoa de fora da cidade que todos avisam",
                "Se a família se separar, cada um liga para ela e diz onde está.",
                1,
            ),
            ("telefones", "Telefones da família", "", 3),
        ],
    ),
]


def campos() -> list[str]:
    return [c[0] for _, lista in GRUPOS for c in lista]


def _campo(cid: str, rotulo: str, dica: str, linhas: int) -> str:
    desc = f' aria-describedby="d-{cid}"' if dica else ""
    ajuda = f'<span class="dica" id="d-{cid}">{escape(dica)}</span>' if dica else ""
    if linhas > 1:
        entrada = f'<textarea id="{cid}" name="{cid}" rows="{linhas}"{desc}></textarea>'
    else:
        entrada = f'<input type="text" id="{cid}" name="{cid}"{desc}>'
    return f'<div class="campo"><label for="{cid}">{escape(rotulo)}</label>{ajuda}{entrada}</div>'


def pagina_plano() -> str:
    grupos = "".join(
        f"<fieldset><legend>{escape(titulo)}</legend>{''.join(_campo(*c) for c in lista)}</fieldset>"
        for titulo, lista in GRUPOS
    )
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Plano de saída da família · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} a{{color:#0b4fb3}}
fieldset{{border:1px solid #bbb;border-radius:8px;margin:16px 0;padding:8px 12px;min-width:0}}
legend{{font-weight:700;font-size:1.1rem;padding:0 4px}}
.campo{{display:flex;flex-direction:column;margin:10px 0}} label{{font-weight:600}}
.dica{{font-size:.9rem;color:#444}}
input,textarea{{font:inherit;padding:8px;border:1px solid #666;border-radius:6px;width:100%;box-sizing:border-box}}
button{{font:inherit;padding:10px 16px;min-height:44px}}
.salvo{{background:#e5f4ea;padding:10px;border-radius:8px}}
@media print{{.nao-imprimir{{display:none}} body{{font-size:13px}} fieldset{{break-inside:avoid}}
 input,textarea{{border:none;border-bottom:1px solid #999;border-radius:0}}}}
</style></head><body><main>
<p class="nao-imprimir"><a href="index.html">← Painel</a></p>
<h1>Plano de saída da família</h1>
<p>Combine agora, num dia sem chuva, o que cada um faz se for preciso sair de casa às pressas.
O que você escrever fica salvo só neste celular. Imprima e cole na geladeira.</p>
<form id="plano">{grupos}</form>
<p class="salvo nao-imprimir" id="estado" role="status">Nada preenchido ainda.</p>
<p>Ensaie a saída uma vez com todo mundo, inclusive à noite. Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>.
Cadastre seu CEP para alertas por SMS: envie o CEP para 40199.</p>
<p class="nao-imprimir"><button type="button" onclick="window.print()">Imprimir o plano</button>
<a href="kit.html">Montar o kit de 72 horas</a></p>
</main>
<script>
const form=document.getElementById("plano");
const campos=[...form.querySelectorAll("input,textarea")];
const salvo=JSON.parse(localStorage.getItem("plano-familia")||"{{}}");
for(const [k,v] of Object.entries(salvo)){{const c=form.elements.namedItem(k);if(c)c.value=v;}}
const estado=()=>{{const n=campos.filter(c=>c.value.trim()).length;
 document.getElementById("estado").textContent=n?`${{n}} de ${{campos.length}} campos preenchidos. Salvo neste celular.`:"Nada preenchido ainda.";}};
form.addEventListener("input",()=>{{const d={{}};for(const c of campos)if(c.value)d[c.name]=c.value;
 localStorage.setItem("plano-familia",JSON.stringify(d));estado();}});
estado();
</script></body></html>"""
