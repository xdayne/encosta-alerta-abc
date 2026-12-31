"""Classificação do nível de risco a partir da chuva acumulada.

Os limiares padrão vêm de Mendes et al. (2020), que propõem, para São José dos Campos (planalto paulista),
Atenção a partir de 80 mm e Alerta a partir de 120 mm acumulados em 72 h. São valores iniciais:
cada área pode ter os seus, calibrados com a Defesa Civil local.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class Nivel(IntEnum):
    NORMAL = 0
    OBSERVACAO = 1
    ATENCAO = 2
    ALERTA = 3
    ALERTA_MAXIMO = 4

    @property
    def rotulo(self) -> str:
        return ["Normal", "Observação", "Atenção", "Alerta", "Alerta máximo"][self]

    @property
    def cor(self) -> str:
        return ["#2e7d32", "#1565c0", "#f9a825", "#ef6c00", "#b71c1c"][self]


PADRAO = {
    "observacao": 30.0,  # mm em 72 h, ou previstos em 24 h
    "atencao": 80.0,  # mm em 72 h
    "alerta": 120.0,  # mm em 72 h
    "maximo_previsto": 40.0,  # mm previstos em 24 h, já estando em Alerta
}


@dataclass(frozen=True)
class Avaliacao:
    nivel: Nivel
    acumulado_72h: float
    previsto_24h: float
    motivo: str
    por_dia: tuple[float, float, float, float] | None = None
    quando: str = ""


def classificar(acum72: float, prev24: float, limiares: dict[str, float] | None = None) -> Avaliacao:
    lim = {**PADRAO, **(limiares or {})}
    base = f"Choveu {acum72:.0f} mm nas últimas 72 h; previsão de {prev24:.0f} mm nas próximas 24 h."
    if acum72 >= lim["alerta"] and prev24 >= lim["maximo_previsto"]:
        return Avaliacao(
            Nivel.ALERTA_MAXIMO, acum72, prev24, f"{base} Solo encharcado e mais chuva forte a caminho."
        )
    if acum72 >= lim["alerta"]:
        return Avaliacao(Nivel.ALERTA, acum72, prev24, f"{base} Passou de {lim['alerta']:.0f} mm em 72 h.")
    if acum72 >= lim["atencao"]:
        return Avaliacao(Nivel.ATENCAO, acum72, prev24, f"{base} Passou de {lim['atencao']:.0f} mm em 72 h.")
    if acum72 + prev24 >= lim["alerta"]:
        return Avaliacao(
            Nivel.ATENCAO,
            acum72,
            prev24,
            f"{base} Somando a previsão, pode passar de {lim['alerta']:.0f} mm.",
        )
    if acum72 >= lim["observacao"] or prev24 >= lim["observacao"]:
        return Avaliacao(Nivel.OBSERVACAO, acum72, prev24, base)
    return Avaliacao(Nivel.NORMAL, acum72, prev24, base)


def margem(acum72: float, nivel: int, limiares: dict[str, float] | None = None) -> str:
    """Quanto falta de chuva acumulada para o próximo degrau (Atenção ou Alerta), em palavras.

    Dá para o morador se antecipar: com 70 mm caídos, mais uma pancada forte já leva à Atenção.
    """
    lim = {**PADRAO, **(limiares or {})}
    if nivel <= Nivel.OBSERVACAO:
        alvo, nome = lim["atencao"], "Atenção"
    elif nivel == Nivel.ATENCAO and acum72 < lim["alerta"]:
        alvo, nome = lim["alerta"], "Alerta"
    else:
        return ""
    falta = round(alvo - acum72)
    if falta <= 0:  # a previsão segurou o nível abaixo, mas o acumulado já passou: não diga "faltam 0"
        return ""
    texto = f"Faltam cerca de {falta} mm de chuva nas próximas horas para o nível {nome}."
    if falta <= 30:
        texto += " Uma pancada forte pode passar de 25 mm numa hora só."
    return texto


ORIENTACOES = {
    Nivel.NORMAL: "Sem risco elevado agora.",
    Nivel.OBSERVACAO: "Acompanhe a previsão. Confira se o kit de 72 horas está em dia.",
    Nivel.ATENCAO: (
        "Observe rachaduras novas em paredes e no chão, portas emperrando, postes ou árvores inclinando "
        "e água barrenta brotando do barranco. Se notar algo, ligue 199."
    ),
    Nivel.ALERTA: (
        "Esteja pronto para sair. Deixe documentos, remédios e o kit de 72 horas à mão. "
        "Se a Defesa Civil orientar, saia sem demora. Emergência: 199 ou 193."
    ),
    Nivel.ALERTA_MAXIMO: (
        "Se você mora em área de risco, vá para um lugar seguro agora (casa de parentes ou ponto de apoio). "
        "Não espere ver o barranco cedendo. Emergência: 199 ou 193."
    ),
}
