from datetime import datetime

import pytest

from encosta.apoio import Ponto, carregar, distancia_km, mais_proximos, secao_apoio
from encosta.painel import pagina_area

ESCOLA = Ponto("Escola A", "Rua 1, 10", "Mauá", -23.6680, -46.4610, "11 4512-0000")
IGREJA = Ponto("Igreja B", "Rua 2, 20", "Mauá", -23.6700, -46.4650)
LONGE = Ponto("Ginásio C", "Av. 3", "Santo André", -23.6500, -46.5300)


def test_distancia_haversine():
    # 1 grau de latitude tem cerca de 111 km
    assert distancia_km(0, 0, 1, 0) == pytest.approx(111.2, abs=0.1)
    assert distancia_km(-23.67, -46.46, -23.67, -46.46) == 0


def test_mais_proximos_ordena_e_corta_por_distancia():
    perto = mais_proximos(-23.6690, -46.4620, [LONGE, IGREJA, ESCOLA])
    assert [p.nome for p, _ in perto] == ["Escola A", "Igreja B"]
    assert mais_proximos(-23.6690, -46.4620, [LONGE], max_km=5) == []


def test_secao_com_telefone_e_mapa():
    html = secao_apoio(-23.6690, -46.4620, [ESCOLA])
    assert "Escola A" in html and 'href="tel:11 4512-0000"' in html and "openstreetmap.org" in html
    assert " m em linha reta" in html
    assert secao_apoio(0, 0, [ESCOLA]) == ""


def test_carregar(tmp_path):
    assert carregar(tmp_path / "nao-existe.yml") == []
    arq = tmp_path / "apoio.yml"
    arq.write_text(
        '- {nome: Escola A, endereco: "Rua 1, 10", cidade: Mauá, lat: -23.668, lon: -46.461}\n',
        encoding="utf-8",
    )
    assert carregar(arq)[0].nome == "Escola A"
    arq.write_text("- {nome: Sem coordenada, endereco: x, cidade: y}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        carregar(arq)


def test_pagina_do_bairro_mostra_o_apoio():
    d = {
        "id": "maua-1",
        "nome": "Jardim X",
        "cidade": "Mauá",
        "lat": -23.669,
        "lon": -46.462,
        "nivel": "Atenção",
        "cor": "#b7791f",
        "valor": 1,
        "acumulado_72h": 40.0,
        "previsto_24h": 10.0,
        "motivo": "Chuva.",
    }
    agora = datetime(2026, 12, 26, 15)
    assert "Pontos de apoio mais perto" in pagina_area(d, agora, apoio=[ESCOLA])
    assert "Pontos de apoio" not in pagina_area(d, agora)
