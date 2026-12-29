"""Página do kit de 72 horas: lista para marcar, salva só no celular de quem usa."""

from __future__ import annotations

from html import escape

# Itens de referência das orientações de Defesa Civil para emergências (kit para 3 dias).
ITENS: list[tuple[str, list[str]]] = [
    (
        "Água e comida",
        [
            "Água potável: cerca de 4 litros por pessoa por dia, para 3 dias",
            "Comida que não estraga e não precisa cozinhar (enlatados, biscoito, castanhas)",
            "Abridor de latas",
        ],
    ),
    (
        "Saúde",
        [
            "Remédios de uso contínuo para pelo menos 3 dias, com as receitas",
            "Kit de primeiros socorros",
            "Máscaras, álcool em gel e itens de higiene",
        ],
    ),
    (
        "Documentos e dinheiro",
        [
            "Documentos (RG, CPF, cartão do SUS) num saco plástico fechado",
            "Dinheiro trocado",
            "Lista de telefones importantes escrita em papel",
        ],
    ),
    (
        "Luz e comunicação",
        [
            "Lanterna e pilhas extras",
            "Carregador portátil de celular carregado",
            "Rádio a pilha",
            "Apito, para pedir socorro",
        ],
    ),
    (
        "Roupas",
        ["Uma muda de roupa e agasalho por pessoa", "Calçado fechado", "Capa de chuva"],
    ),
    (
        "Quem precisa de mais",
        [
            "Fraldas, leite e mamadeira, se houver bebê",
            "Óculos, aparelho auditivo e bengala de reserva, se houver idoso",
            "Ração, água e coleira, se houver animal",
        ],
    ),
]


def total_itens() -> int:
    return sum(len(lista) for _, lista in ITENS)


def pagina_kit() -> str:
    grupos = []
    n = 0
    for titulo, lista in ITENS:
        caixas = []
        for item in lista:
            n += 1
            caixas.append(f'<li><label><input type="checkbox" data-item="{n}"> {escape(item)}</label></li>')
        grupos.append(f"<h2>{escape(titulo)}</h2><ul>{''.join(caixas)}</ul>")
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kit de 72 horas · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} ul{{list-style:none;padding:0}}
li{{padding:8px 0;border-top:1px solid #ddd}} label{{display:flex;gap:10px;align-items:flex-start;cursor:pointer}}
input{{width:24px;height:24px;flex:none;margin-top:2px}} a{{color:#0b4fb3}}
.progresso{{background:#fff4d6;padding:12px;border-radius:8px;font-weight:700}}
@media print{{.nao-imprimir{{display:none}}}}
</style></head><body><main>
<p class="nao-imprimir"><a href="index.html">← Painel</a></p>
<h1>Kit de 72 horas</h1>
<p>Uma mochila pronta para sair de casa às pressas e passar 3 dias fora. Monte com calma, num dia sem chuva.
Marque o que já tem: fica salvo só neste celular.</p>
<p class="progresso" id="progresso" role="status">0 de {n} itens prontos</p>
{"".join(grupos)}
<p>Revise a cada 6 meses: validade da comida e dos remédios, pilhas e roupas das crianças.
Emergência: <a href="tel:199">Defesa Civil 199</a>, <a href="tel:193">Bombeiros 193</a>.</p>
<p class="nao-imprimir"><button type="button" onclick="window.print()">Imprimir a lista</button></p>
</main>
<script>
const caixas=[...document.querySelectorAll("input[data-item]")];
const salvo=JSON.parse(localStorage.getItem("kit72")||"[]");
const atualizar=()=>{{const feitos=caixas.filter(c=>c.checked).map(c=>c.dataset.item);
 localStorage.setItem("kit72",JSON.stringify(feitos));
 document.getElementById("progresso").textContent=`${{feitos.length}} de ${{caixas.length}} itens prontos`+(feitos.length===caixas.length?". Kit completo!":"");}};
caixas.forEach(c=>{{c.checked=salvo.includes(c.dataset.item);c.addEventListener("change",atualizar);}});
atualizar();
</script></body></html>"""
