"""Chuva observada e prevista por ponto, via Open-Meteo (gratuito, sem chave)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timedelta

import httpx

URL = "https://api.open-meteo.com/v1/forecast"


class ErroChuva(RuntimeError):
    pass


@dataclass
class Serie:
    horas: list[datetime]
    mm: list[float]

    def soma(self, inicio: datetime, fim: datetime) -> float:
        return round(sum(v for h, v in zip(self.horas, self.mm, strict=True) if inicio <= h < fim), 1)

    def acumulado(self, agora: datetime, horas: int = 72) -> float:
        return self.soma(agora - timedelta(hours=horas), agora)

    def por_dia(self, agora: datetime) -> tuple[float, float, float, float]:
        """Anteontem, ontem e últimas 24 h (as 72 h do risco) e a previsão das próximas 24 h."""
        d = timedelta(hours=24)
        return (
            self.soma(agora - 3 * d, agora - 2 * d),
            self.soma(agora - 2 * d, agora - d),
            self.soma(agora - d, agora),
            self.soma(agora, agora + d),
        )

    def quando(self, agora: datetime, minimo: float = 1.0) -> str:
        """Diz se está chovendo ou a que horas a chuva deve começar nas próximas 24 h.

        No Open-Meteo, o valor de cada hora é a chuva da hora anterior: o valor das 16h caiu
        entre 15h e 16h, então a chuva "começa" uma hora antes do rótulo.
        """
        pares = list(zip(self.horas, self.mm, strict=True))
        ultima = [v for h, v in pares if agora - timedelta(hours=1) < h <= agora]
        if ultima and ultima[-1] >= minimo:
            return "Está chovendo agora."
        for h, v in pares:
            if agora < h <= agora + timedelta(hours=24) and v >= minimo:
                inicio = h - timedelta(hours=1)
                dia = "hoje" if inicio.date() == agora.date() else "amanhã"
                hora = {0: "da meia-noite", 1: "da 1h", 12: "do meio-dia"}.get(
                    inicio.hour, f"das {inicio.hour}h"
                )
                verbo = "voltar" if self.soma(agora - timedelta(hours=24), agora) >= minimo else "começar"
                return f"A chuva deve {verbo} por volta {hora} de {dia}."
        return ""

    def previsto(self, agora: datetime, horas: int = 24) -> float:
        return self.soma(agora, agora + timedelta(hours=horas))


def _serie(bloco: dict) -> Serie:
    h = bloco["hourly"]
    return Serie([datetime.fromisoformat(t) for t in h["time"]], [float(v or 0) for v in h["precipitation"]])


GRADE = 0.01  # graus, cerca de 1,1 km; a previsão do Open-Meteo não distingue menos que isso


def celula(p: tuple[float, float]) -> tuple[float, float]:
    return round(round(p[0] / GRADE) * GRADE, 4), round(round(p[1] / GRADE) * GRADE, 4)


def agrupar(pontos: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Células distintas, na ordem em que aparecem."""
    return list(dict.fromkeys(celula(p) for p in pontos))


def buscar(
    pontos: list[tuple[float, float]], cliente: httpx.Client | None = None, tentativas: int = 3
) -> list[Serie]:
    """Uma chamada para todos os pontos. Horários no fuso de São Paulo, sem informação de fuso.

    Pontos a menos de ~1 km um do outro (mesma célula de 0,01°) caem no mesmo quadrado do
    modelo de previsão, então são pedidos uma vez só e a série é repetida para cada um.
    """
    if not pontos:
        return []
    unicos = agrupar(pontos)
    if len(unicos) < len(pontos):
        series = buscar(list(unicos), cliente, tentativas)
        por_celula = dict(zip(unicos, series, strict=True))
        return [por_celula[celula(p)] for p in pontos]
    http = cliente or httpx.Client(timeout=30)
    params = {
        "latitude": ",".join(f"{p[0]:.4f}" for p in pontos),
        "longitude": ",".join(f"{p[1]:.4f}" for p in pontos),
        "hourly": "precipitation",
        "past_days": 3,
        "forecast_days": 2,
        "timezone": "America/Sao_Paulo",
    }
    erro = ""
    for t in range(tentativas):
        try:
            r = http.get(URL, params=params)
            if r.status_code == 200:
                corpo = r.json()
                blocos = corpo if isinstance(corpo, list) else [corpo]
                if len(blocos) != len(pontos):
                    raise ErroChuva(f"Esperava {len(pontos)} séries e recebi {len(blocos)}.")
                return [_serie(b) for b in blocos]
            erro = f"HTTP {r.status_code}"
        except httpx.HTTPError as e:
            erro = str(e)
        time.sleep(2 * (t + 1))
    raise ErroChuva(f"Não foi possível obter a chuva: {erro}")
