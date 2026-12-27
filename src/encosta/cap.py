"""Alerta no formato CAP 1.2 (Common Alerting Protocol, OASIS), o padrão internacional de alertas públicos.

É o formato que a Defesa Civil usa para mandar alerta por SMS e pela Interface de Divulgação de Alertas
Públicos, e que Google, rádios digitais e apps de alerta já sabem ler. Com o arquivo CAP, qualquer um
desses sistemas pode repassar o aviso do painel sem adaptação. Só sai arquivo para área em Atenção ou
mais. O painel é comunitário: o texto diz que não substitui o alerta oficial.
"""

from __future__ import annotations

from datetime import datetime
from xml.sax.saxutils import escape

from .risco import ORIENTACOES, Nivel

NS = "urn:oasis:names:tc:emergency:cap:1.2"

# nível do painel -> (urgency, severity, certainty, responseType) do CAP
MAPA = {
    Nivel.ATENCAO: ("Expected", "Moderate", "Possible", "Monitor"),
    Nivel.ALERTA: ("Expected", "Severe", "Likely", "Prepare"),
    Nivel.ALERTA_MAXIMO: ("Immediate", "Extreme", "Likely", "Evacuate"),
}
RAIO_KM = 0.5


def _area(d: dict) -> str:
    geo = d.get("geometria") or {}
    if geo.get("type") == "Polygon" and geo.get("coordinates"):
        anel = geo["coordinates"][0]
        if anel[0] != anel[-1]:
            anel = [*anel, anel[0]]
        pontos = " ".join(f"{lat:.5f},{lon:.5f}" for lon, lat in anel)
        return f"<polygon>{pontos}</polygon>"
    return f"<circle>{d['lat']:.5f},{d['lon']:.5f} {RAIO_KM}</circle>"


def alerta_cap(d: dict, agora: datetime) -> str | None:
    """Documento CAP de uma área, ou None se ela está abaixo de Atenção."""
    nivel = Nivel(d["valor"])
    if nivel not in MAPA:
        return None
    urgencia, gravidade, certeza, resposta = MAPA[nivel]
    enviado = agora.strftime("%Y-%m-%dT%H:%M:%S-03:00")
    ident = f"encosta-alerta-abc-{d['id']}-{agora:%Y%m%d%H%M}"
    descricao = (
        f"{d['motivo']} Aviso comunitário do Encosta Alerta ABC, a partir da chuva prevista e acumulada: "
        "não substitui o alerta oficial da Defesa Civil (SMS 40199)."
    )
    e = escape
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<alert xmlns="{NS}">'
        f"<identifier>{e(ident)}</identifier>"
        "<sender>encosta-alerta-abc</sender>"
        f"<sent>{enviado}</sent>"
        "<status>Actual</status><msgType>Alert</msgType><scope>Public</scope>"
        "<info>"
        "<language>pt-BR</language><category>Geo</category>"
        "<event>Risco de deslizamento</event>"
        f"<responseType>{resposta}</responseType>"
        f"<urgency>{urgencia}</urgency><severity>{gravidade}</severity><certainty>{certeza}</certainty>"
        "<senderName>Encosta Alerta ABC (aviso comunitário)</senderName>"
        f"<headline>{e(nivel.rotulo)}: {e(d['nome'])} ({e(d['cidade'])})</headline>"
        f"<description>{e(descricao)}</description>"
        f"<instruction>{e(ORIENTACOES[nivel])} Emergência: 199 (Defesa Civil) ou 193 (Bombeiros)."
        "</instruction>"
        f"<area><areaDesc>{e(d['nome'])}, {e(d['cidade'])} (SP)</areaDesc>{_area(d)}</area>"
        "</info></alert>\n"
    )
