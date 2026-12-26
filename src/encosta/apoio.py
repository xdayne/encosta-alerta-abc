"""Pontos de apoio: para onde ir quando a Defesa Civil manda sair.

Cada prefeitura define seus pontos de apoio (escola, igreja, centro comunitário) para cada área de
risco, e eles mudam de um ano para outro. Por isso o painel não inventa nenhum: quem publica o painel
(Defesa Civil, associação de moradores) lista os pontos em `dados/apoio.yml`, e a página de cada bairro
mostra os mais perto, com distância em linha reta e link para o mapa. Sem o arquivo, nada aparece.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from html import escape
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Ponto:
    nome: str
    endereco: str
    cidade: str
    lat: float
    lon: float
    telefone: str = ""


def carregar(caminho: str | Path) -> list[Ponto]:
    p = Path(caminho)
    if not p.exists():
        return []
    pontos = []
    for i, item in enumerate(yaml.safe_load(p.read_text(encoding="utf-8")) or [], start=1):
        try:
            lat, lon = float(item["lat"]), float(item["lon"])
            nome, endereco, cidade = str(item["nome"]), str(item["endereco"]), str(item["cidade"])
        except (KeyError, TypeError, ValueError) as e:
            raise ValueError(f"{p}: ponto {i} precisa de nome, endereco, cidade, lat e lon.") from e
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError(f"{p}: ponto {i} tem coordenada inválida.")
        pontos.append(Ponto(nome, endereco, cidade, lat, lon, str(item.get("telefone", ""))))
    return pontos


def distancia_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distância em linha reta (fórmula de haversine, raio médio da Terra 6371 km)."""
    f1, f2 = math.radians(lat1), math.radians(lat2)
    df, dl = f2 - f1, math.radians(lon2 - lon1)
    a = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


def mais_proximos(
    lat: float, lon: float, pontos: list[Ponto], n: int = 2, max_km: float = 5
) -> list[tuple[Ponto, float]]:
    com_dist = [(p, distancia_km(lat, lon, p.lat, p.lon)) for p in pontos]
    return sorted((x for x in com_dist if x[1] <= max_km), key=lambda x: x[1])[:n]


def _km(d: float) -> str:
    return f"{round(d * 1000, -1):.0f} m" if d < 1 else f"{d:.1f} km".replace(".", ",")


def secao_apoio(lat: float, lon: float, pontos: list[Ponto]) -> str:
    perto = mais_proximos(lat, lon, pontos)
    if not perto:
        return ""
    itens = "".join(
        f"<li><strong>{escape(p.nome)}</strong>, {escape(p.endereco)} ({escape(p.cidade)}). "
        f"A {_km(d)} em linha reta."
        + (f' Telefone: <a href="tel:{escape(p.telefone)}">{escape(p.telefone)}</a>.' if p.telefone else "")
        + f' <a href="https://www.openstreetmap.org/?mlat={p.lat}&amp;mlon={p.lon}#map=17/{p.lat}/{p.lon}">'
        f"Ver no mapa</a></li>"
        for p, d in perto
    )
    return (
        '<section class="apoio"><h2>Pontos de apoio mais perto</h2>'
        f"<ul>{itens}</ul><p>Vá pelo caminho mais longe da encosta e do córrego, mesmo que seja mais longo."
        " Confirme o ponto com a Defesa Civil (199).</p></section>"
    )
