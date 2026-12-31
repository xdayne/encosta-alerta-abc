"""Chuva dia a dia: as 72 horas que contam para o risco, separadas em 3 dias, mais a previsão.

O número "72 mm em 72 horas" não diz se a chuva já passou ou se está apertando agora, e isso muda
a decisão: chuva concentrada nas últimas 24 horas com mais prevista é o pior quadro. As barras são
HTML simples (lista com o número escrito em cada linha), legíveis no leitor de tela e no papel.
"""

from __future__ import annotations

from html import escape

ROTULOS = ("Anteontem", "Ontem", "Últimas 24 horas", "Próximas 24 horas (previsão)")


def leitura(por_dia: tuple[float, float, float, float]) -> str:
    """Uma frase que resume o desenho da chuva."""
    a, b, c, prev = por_dia
    if a + b + c + prev < 1:
        return "Quase sem chuva nos últimos dias e sem chuva prevista."
    if c > a + b and prev >= c * 0.5 and c >= 10:
        return "A chuva está aumentando e deve continuar: é o momento de mais cuidado."
    if c >= max(a, b) and c >= 5:
        return "A chuva mais forte foi nas últimas 24 horas."
    if prev > max(a, b, c):
        return "Vem mais chuva do que caiu nos últimos dias."
    if c < 1 and prev < 1:
        return "A chuva parou, mas o solo continua molhado por alguns dias."
    return "A chuva está diminuindo."


def barras_chuva(por_dia: tuple[float, float, float, float] | None, quando: str = "") -> str:
    if not por_dia:
        return ""
    maximo = max(max(por_dia), 1.0)
    itens = []
    for rotulo, mm in zip(ROTULOS, por_dia, strict=True):
        largura = round(mm / maximo * 100)
        classe = "barra prevista" if "previsão" in rotulo else "barra"
        itens.append(
            f'<li><span class="dia">{escape(rotulo)}: <strong>{mm:.0f} mm</strong></span>'
            f'<span class="{classe}" style="width:{largura}%" aria-hidden="true"></span></li>'
        )
    extra = f" <strong>{escape(quando)}</strong>" if quando else ""
    return (
        '<section class="chuva-dias" aria-labelledby="t-chuva-dias">'
        '<h2 id="t-chuva-dias">Chuva dia a dia</h2>'
        f"<p>{escape(leitura(por_dia))}{extra}</p><ul>{''.join(itens)}</ul></section>"
    )
