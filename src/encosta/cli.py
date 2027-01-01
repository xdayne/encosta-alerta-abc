from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

from . import areas as mod_areas
from . import boatos as mod_boatos
from .apoio import carregar as carregar_apoio
from .chuva import ErroChuva, buscar
from .painel import _areas, montar
from .risco import ORIENTACOES, Avaliacao, Nivel, classificar

FUSO = ZoneInfo("America/Sao_Paulo")


def mensagem(area: mod_areas.Area, antes: Nivel, av: Avaliacao) -> str:
    seta = "subiu" if av.nivel > antes else "baixou"
    return (
        f"[{av.nivel.rotulo.upper()}] {area.nome} ({area.cidade})\n"
        f"O nível {seta} de {antes.rotulo} para {av.nivel.rotulo}.\n{av.motivo}\n\n{ORIENTACOES[av.nivel]}"
    )


def mudancas(
    lista: list[mod_areas.Area], avaliacoes: dict[str, Avaliacao], anterior: dict[str, int]
) -> list[str]:
    """Avisa quando o nível sobe, e quando volta ao normal depois de Atenção ou mais.

    Com muitas áreas mudando na mesma hora (chuva forte na região toda), junta os avisos
    num resumo por cidade e nível, para o canal não receber dezenas de mensagens seguidas.
    """
    mudou = []
    for a in lista:
        antes = Nivel(anterior.get(a.id, 0))
        agora = avaliacoes[a.id].nivel
        if agora > antes and agora >= Nivel.ATENCAO or (agora == Nivel.NORMAL and antes >= Nivel.ATENCAO):
            mudou.append((a, antes, avaliacoes[a.id]))
    if len(mudou) <= MAX_AVISOS_SEPARADOS:
        return [mensagem(a, antes, av) for a, antes, av in mudou]
    return resumo(mudou)


MAX_AVISOS_SEPARADOS = 5
MAX_NOMES = 12


def resumo(mudou: list[tuple[mod_areas.Area, Nivel, Avaliacao]]) -> list[str]:
    grupos: dict[tuple[str, Nivel], list[str]] = {}
    for a, _antes, av in mudou:
        grupos.setdefault((a.cidade, av.nivel), []).append(a.nome)
    msgs = []
    for (cidade, nivel), nomes in sorted(grupos.items(), key=lambda g: (-g[0][1], g[0][0])):
        n = len(nomes)
        quais = "; ".join(nomes[:MAX_NOMES]) + (f"; e mais {n - MAX_NOMES}" if n > MAX_NOMES else "")
        if nivel == Nivel.NORMAL:
            titulo = (
                f"[NORMAL] {_areas(n)} de {cidade} voltaram ao normal"
                if n > 1
                else f"[NORMAL] 1 área de {cidade} voltou ao normal"
            )
        else:
            verbo = "subiram" if n > 1 else "subiu"
            titulo = f"[{nivel.rotulo.upper()}] {_areas(n)} de {cidade} {verbo} para {nivel.rotulo}"
        msgs.append(f"{titulo}\n{quais}.\n\n{ORIENTACOES[nivel]}")
    return msgs


MAX_HISTORICO = 20


def atualizar_historico(
    historico: dict[str, list[dict]],
    avaliacoes: dict[str, Avaliacao],
    anterior: dict[str, int],
    agora: datetime,
) -> dict[str, list[dict]]:
    """Guarda só as mudanças de nível de cada área (as últimas 20), não a leitura de toda hora."""
    novo = {k: list(v) for k, v in historico.items()}
    for area_id, av in avaliacoes.items():
        nivel = int(av.nivel)
        if area_id in anterior and anterior[area_id] == nivel:
            continue
        lista = novo.setdefault(area_id, [])
        if lista and lista[-1]["nivel"] == nivel:
            continue
        lista.append({"quando": agora.isoformat(timespec="minutes"), "nivel": nivel, "motivo": av.motivo})
        novo[area_id] = lista[-MAX_HISTORICO:]
    return novo


def executar(
    args: argparse.Namespace, cliente: httpx.Client | None = None, agora: datetime | None = None
) -> int:
    agora = (agora or datetime.now(FUSO)).replace(tzinfo=None, minute=0, second=0, microsecond=0)
    lista = mod_areas.carregar(args.areas)
    boatos = mod_boatos.carregar(args.boatos)
    apoio = carregar_apoio(getattr(args, "apoio", "dados/apoio.yml"))
    try:
        series = buscar([(a.lat, a.lon) for a in lista], cliente)
    except ErroChuva as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    avaliacoes = {
        a.id: replace(
            classificar(s.acumulado(agora), s.previsto(agora), a.limiares),
            por_dia=s.por_dia(agora),
            quando=s.quando(agora),
        )
        for a, s in zip(lista, series, strict=True)
    }
    caminho_estado = Path(args.estado)
    anterior = json.loads(caminho_estado.read_text()) if caminho_estado.exists() else {}
    msgs = mudancas(lista, avaliacoes, anterior)

    caminho_hist = caminho_estado.parent / "historico.json"
    historico = json.loads(caminho_hist.read_text()) if caminho_hist.exists() else {}
    historico = {k: v for k, v in historico.items() if k in avaliacoes}  # áreas que saíram do mapa
    historico = atualizar_historico(historico, avaliacoes, anterior, agora)

    montar(lista, avaliacoes, boatos, agora, Path(args.saida), historico, apoio)
    caminho_estado.parent.mkdir(parents=True, exist_ok=True)
    caminho_estado.write_text(
        json.dumps({k: int(v.nivel) for k, v in avaliacoes.items()}, indent=0, sort_keys=True)
    )
    caminho_hist.write_text(json.dumps(historico, ensure_ascii=False, indent=0, sort_keys=True))

    for m in msgs:
        print(m, end="\n\n")
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if msgs and token and chat and not args.sem_envio:
        http = cliente or httpx.Client(timeout=30)
        for m in msgs:
            http.post(
                f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat, "text": m}
            ).raise_for_status()
    resumo = ", ".join(f"{n.rotulo}: {sum(1 for v in avaliacoes.values() if v.nivel == n)}" for n in Nivel)
    print(f"{len(lista)} áreas avaliadas ({resumo}). {len(msgs)} aviso(s).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="encosta", description="Avalia o risco de deslizamento por área e gera o painel."
    )
    ap.add_argument("--areas", default="dados/areas.geojson")
    ap.add_argument("--boatos", default="dados/boatos.yml")
    ap.add_argument("--apoio", default="dados/apoio.yml", help="pontos de apoio (opcional)")
    ap.add_argument("--saida", default="site")
    ap.add_argument("--estado", default="estado/niveis.json")
    ap.add_argument("--sem-envio", action="store_true", help="não envia Telegram")
    return executar(ap.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
