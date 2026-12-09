"""Boatos checados pela Defesa Civil ou por fonte oficial, mantidos num arquivo YAML simples."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

VEREDITOS = {"falso": "FALSO", "verdadeiro": "VERDADEIRO", "enganoso": "ENGANOSO", "antigo": "ANTIGO"}


@dataclass(frozen=True)
class Boato:
    data: date
    titulo: str
    veredito: str
    explicacao: str
    fonte: str = ""


def carregar(caminho: str | Path) -> list[Boato]:
    p = Path(caminho)
    if not p.exists():
        return []
    itens = yaml.safe_load(p.read_text(encoding="utf-8")) or []
    boatos = []
    for i, b in enumerate(itens, start=1):
        v = str(b.get("veredito", "")).lower()
        if v not in VEREDITOS:
            raise ValueError(f"Boato {i}: veredito deve ser um de {sorted(VEREDITOS)}.")
        if not b.get("fonte"):
            raise ValueError(f"Boato {i}: informe a fonte oficial da checagem.")
        d = b["data"] if isinstance(b["data"], date) else date.fromisoformat(str(b["data"]))
        boatos.append(Boato(d, b["titulo"], v, b.get("explicacao", ""), b["fonte"]))
    return sorted(boatos, key=lambda x: x.data, reverse=True)
