from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Area:
    id: str
    nome: str
    cidade: str
    lat: float
    lon: float
    grau: str = ""
    limiares: dict[str, float] = field(default_factory=dict, hash=False)
    geometria: dict = field(default_factory=dict, hash=False, compare=False)
    setor: str = ""
    moradias: int | None = None


def _centro(geom: dict) -> tuple[float, float]:
    tipo = geom.get("type")
    if tipo == "Point":
        lon, lat = geom["coordinates"][:2]
        return lat, lon
    if tipo == "Polygon":
        anel = geom["coordinates"][0]
    elif tipo == "MultiPolygon":
        anel = max((p[0] for p in geom["coordinates"]), key=len)
    else:
        raise ValueError(f"Geometria não suportada: {tipo}")
    pontos = anel[:-1] if anel[0] == anel[-1] else anel
    return sum(p[1] for p in pontos) / len(pontos), sum(p[0] for p in pontos) / len(pontos)


def carregar(caminho: str | Path) -> list[Area]:
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if dados.get("type") != "FeatureCollection":
        raise ValueError("O arquivo de áreas deve ser um GeoJSON FeatureCollection.")
    areas = []
    for i, f in enumerate(dados["features"], start=1):
        p = f.get("properties") or {}
        lat, lon = _centro(f["geometry"])
        areas.append(
            Area(
                id=str(p.get("id", i)),
                nome=p.get("nome") or f"Área {i}",
                cidade=p.get("cidade", ""),
                lat=round(lat, 5),
                lon=round(lon, 5),
                grau=p.get("grau", ""),
                limiares={k: float(v) for k, v in (p.get("limiares") or {}).items()},
                geometria=f["geometry"],
                setor=str(p.get("setor", "")),
                moradias=int(p["moradias"]) if p.get("moradias") else None,
            )
        )
    ids = [a.id for a in areas]
    if len(ids) != len(set(ids)):
        raise ValueError("Há áreas com o mesmo id.")
    return areas
