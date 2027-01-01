from datetime import timedelta
from pathlib import Path

import httpx
import pytest

from encosta import chuva
from encosta.chuva import ErroChuva, buscar

from .conftest import AGORA, cliente_com


def test_acumulado_e_previsto_separam_passado_e_futuro():
    # 72 h passadas com 1 mm/h e 24 h futuras com 2 mm/h
    [s] = buscar([(-23.7, -46.56)], cliente_com([[1.0] * 72 + [2.0] * 24]))
    assert s.acumulado(AGORA) == 72.0
    assert s.previsto(AGORA) == 48.0
    assert s.acumulado(AGORA, horas=24) == 24.0


def test_uma_chamada_para_varios_pontos(chamadas):
    series = buscar([(-23.7, -46.5), (-23.6, -46.4)], cliente_com([[0.0] * 96, [1.0] * 96], chamadas))
    assert len(series) == 2
    assert len(chamadas) == 1
    assert chamadas[0].url.params["latitude"] == "-23.7000,-23.6000"
    assert chamadas[0].url.params["timezone"] == "America/Sao_Paulo"


def test_valores_nulos_viram_zero():
    [s] = buscar([(-23.7, -46.5)], cliente_com([[None, 3.0] + [0.0] * 94]))
    assert s.soma(AGORA - timedelta(hours=72), AGORA) == 3.0


def test_falha_levanta_erro(monkeypatch):
    monkeypatch.setattr(chuva.time, "sleep", lambda s: None)
    http = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(503)))
    with pytest.raises(ErroChuva, match="HTTP 503"):
        buscar([(-23.7, -46.5)], http)


def test_pontos_vizinhos_pedem_uma_vez_so(chamadas):
    # os dois primeiros ficam a ~300 m: mesma célula de 0,01°; o terceiro fica longe
    pontos = [(-23.7001, -46.5602), (-23.7012, -46.5598), (-23.65, -46.45)]
    series = buscar(pontos, cliente_com([[1.0] * 96, [0.0] * 96], chamadas))
    assert len(series) == 3
    assert series[0] is series[1]
    assert series[2].acumulado(AGORA) == 0.0
    assert len(chamadas) == 1
    assert chamadas[0].url.params["latitude"] == "-23.7000,-23.6500"


def test_areas_oficiais_cabem_em_poucas_celulas():
    from encosta import areas

    lista = areas.carregar(Path(__file__).parents[1] / "dados/areas.geojson")
    assert len(chuva.agrupar([(a.lat, a.lon) for a in lista])) < len(lista) / 2
