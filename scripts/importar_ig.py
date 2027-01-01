"""Converte os setores de risco do Instituto Geológico (GeoPackage) para dados/areas.geojson.

Fonte: Instituto Geológico / SEMIL-SP, mapeamento de áreas de risco a escorregamento da RMSP,
revisão 2023, pasta pública no Google Drive (um .gpkg por cidade, em "Anexo D - Arquivos SIG",
subpasta "escorregamento").

Uso (precisa de shapely e pyproj, que o painel não usa):
    pip install shapely pyproj
    python scripts/importar_ig.py sa.gpkg sbc.gpkg maua.gpkg > dados/areas.geojson

Guarda só setores R3 (alto) e R4 (muito alto) das cidades de CIDADES. Um arquivo de uma
cidade traz setores vizinhos de outras; o código do setor evita duplicar.
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
import unicodedata

import numpy as np
import shapely
from pyproj import Transformer

CIDADES = {"Santo André", "São Bernardo do Campo", "Mauá"}
GRAUS = ("R3", "R4")
TOLERANCIA = 0.00002  # graus, cerca de 2 m
PARA_WGS84 = Transformer.from_crs(31983, 4326, always_xy=True)  # SIRGAS 2000 / UTM 23S
FONTE = (
    "Instituto Geológico / SEMIL-SP, mapeamento de áreas de risco a escorregamento da RMSP "
    "(setorização, revisão 2023). Só setores R3 (alto) e R4 (muito alto) de Santo André, "
    "São Bernardo do Campo e Mauá. Convertido de SIRGAS 2000 / UTM 23S para WGS84 e "
    "simplificado (~2 m) por scripts/importar_ig.py."
)


def geometria(blob: bytes) -> shapely.Geometry:
    """Geometria de um GeoPackage: cabeçalho GP + envelope opcional + WKB."""
    envelope = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(blob[3] >> 1) & 7]
    return shapely.from_wkb(bytes(blob[8 + envelope :]))


def para_wgs84(g: shapely.Geometry) -> shapely.Geometry:
    def conv(xy: np.ndarray) -> np.ndarray:
        return np.column_stack(PARA_WGS84.transform(xy[:, 0], xy[:, 1]))

    return shapely.transform(g, conv).simplify(TOLERANCIA, preserve_topology=True)


def limpo(s: str | None) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def arredondar(o):
    if isinstance(o, (list, tuple)):
        if o and isinstance(o[0], float):
            return [round(o[0], 5), round(o[1], 5)]
        return [arredondar(x) for x in o]
    return o


def nome(bairro: str, endereco: str, setor: str) -> str:
    b = bairro.title() if bairro.isupper() else bairro
    if b and len(endereco.split()) > 1:  # "Rua" sozinho não ajuda
        return f"{b} ({endereco})"
    return b or endereco or setor


def converter(arquivos: list[str]) -> dict:
    vistos: dict[str, dict] = {}
    for arq in arquivos:
        con = sqlite3.connect(arq)
        tabela = con.execute("select table_name from gpkg_contents").fetchone()[0]
        linhas = con.execute(
            f'select geom, municipio, setor_ris, bairro, endereco, risc_class, n_moradia from "{tabela}"'
        )
        for blob, cidade, setor, bairro, endereco, risco, moradias in linhas:
            grau = (risco or "")[:2]
            if cidade not in CIDADES or grau not in GRAUS or not setor or setor in vistos:
                continue
            g = shapely.geometry.mapping(para_wgs84(geometria(blob)))
            props = {
                "id": slug(setor),
                "nome": nome(limpo(bairro), limpo(endereco), setor),
                "cidade": cidade,
                "grau": grau,
                "setor": setor,
            }
            if moradias:
                props["moradias"] = int(moradias)
            vistos[setor] = {
                "type": "Feature",
                "properties": props,
                "geometry": {"type": g["type"], "coordinates": arredondar(g["coordinates"])},
            }
    feicoes = sorted(
        vistos.values(),
        key=lambda f: (f["properties"]["cidade"], f["properties"]["grau"] != "R4", f["properties"]["nome"]),
    )
    return {"type": "FeatureCollection", "_fonte": FONTE, "features": feicoes}


if __name__ == "__main__":
    json.dump(converter(sys.argv[1:]), sys.stdout, ensure_ascii=False, separators=(",", ":"))
