"""Sinais de alerta no terreno: o que o morador vê e a chuva medida não vê.

Lista baseada nas orientações de Defesa Civil e do Serviço Geológico do Brasil (SGB/CPRM)
sobre deslizamentos. Qualquer sinal de movimento do terreno manda sair e ligar 199;
os sinais de "terreno vulnerável" pedem vistoria (gratuita) da Defesa Civil.
"""

from __future__ import annotations

import json
from html import escape

SAIR = "sair"
VISTORIA = "vistoria"

SINAIS: list[tuple[str, str, str]] = [
    ("rachadura-chao", SAIR, "Rachaduras novas no chão, no quintal ou no barranco"),
    ("trinca-parede", SAIR, "Trincas novas nas paredes, ou porta e janela que começaram a emperrar"),
    ("inclinando", SAIR, "Árvore, poste ou muro inclinando"),
    ("agua-barrenta", SAIR, "Água barrenta minando do barranco ou no pé da encosta"),
    ("degrau", SAIR, "Degrau ou afundamento novo no terreno"),
    ("barulho", SAIR, "Estalos ou barulho de terra se mexendo"),
    ("lixo", VISTORIA, "Lixo ou entulho jogado na encosta"),
    ("vazamento", VISTORIA, "Cano ou esgoto vazando no terreno"),
    ("corte", VISTORIA, "Barranco cortado reto, sem muro de arrimo"),
    ("enxurrada", VISTORIA, "Água da chuva descendo pela encosta, sem canaleta"),
]

MENSAGENS = {
    SAIR: (
        "Pode ser o terreno se movendo. Saia de casa agora com a família, para um lugar seguro "
        "longe da encosta, e ligue 199 (Defesa Civil). Não volte para buscar coisas."
    ),
    VISTORIA: (
        "Seu terreno tem pontos que aumentam o risco quando chove. Ligue 199 e peça uma vistoria: "
        "é gratuita. Enquanto isso, fique de olho nos sinais de movimento."
    ),
    "nada": "Nenhum sinal marcado. Olhe de novo depois de cada chuva forte.",
}


def avaliar(marcados: list[str]) -> tuple[str, str]:
    tipos = {t for id_, t, _ in SINAIS if id_ in set(marcados)}
    nivel = SAIR if SAIR in tipos else VISTORIA if VISTORIA in tipos else "nada"
    return nivel, MENSAGENS[nivel]


def pagina_sinais() -> str:
    def caixas(tipo: str) -> str:
        return "".join(
            f'<li><label><input type="checkbox" value="{id_}"> {escape(texto)}</label></li>'
            for id_, t, texto in SINAIS
            if t == tipo
        )

    tipos = json.dumps({id_: t for id_, t, _ in SINAIS})
    mensagens = json.dumps(MENSAGENS, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sinais de alerta no terreno · Encosta Alerta ABC</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111;font-size:18px;line-height:1.5}}
main{{max-width:640px;margin:0 auto;padding:16px}} ul{{list-style:none;padding:0}}
li{{padding:8px 0;border-top:1px solid #ddd}} label{{display:flex;gap:10px;align-items:flex-start;cursor:pointer}}
input{{width:24px;height:24px;flex:none;margin-top:2px}} a{{color:#0b4fb3}}
#resultado{{padding:14px;border-radius:10px;font-weight:700;background:#f6f7f8}}
#resultado.sair{{background:#fde4e4;color:#7f1414;border:3px solid #b91c1c}}
#resultado.vistoria{{background:#fff4d6;color:#6b4700;border:3px solid #b7791f}}
.ligar{{display:inline-block;margin-top:8px;background:#b91c1c;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none}}
</style></head><body><main>
<p><a href="index.html">← Painel</a></p>
<h1>Sinais de alerta no terreno</h1>
<p>O pluviômetro mede a chuva, mas quem vê o terreno é você. Depois de uma chuva forte, dê uma volta
pela casa e pelo quintal e marque o que encontrar. Nada é enviado: a conta é feita aqui no celular.</p>
<h2>O terreno está se mexendo?</h2><ul>{caixas(SAIR)}</ul>
<h2>O terreno está frágil?</h2><ul>{caixas(VISTORIA)}</ul>
<div id="resultado" role="status" aria-live="polite">{escape(MENSAGENS["nada"])}</div>
<p><a class="ligar" href="tel:199">Ligar 199 (Defesa Civil)</a></p>
<p>Sinais da lista do Serviço Geológico do Brasil e da Defesa Civil. Em perigo imediato, ligue 193 (Bombeiros).</p>
</main>
<script>
const TIPOS={tipos}, MSG={mensagens};
const caixas=[...document.querySelectorAll("input[type=checkbox]")], res=document.getElementById("resultado");
const avaliar=()=>{{const t=new Set(caixas.filter(c=>c.checked).map(c=>TIPOS[c.value]));
 const n=t.has("sair")?"sair":t.has("vistoria")?"vistoria":"nada"; res.className=n; res.textContent=MSG[n];}};
caixas.forEach(c=>c.addEventListener("change",avaliar));
</script></body></html>"""
