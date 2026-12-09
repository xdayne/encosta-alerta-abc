import pytest

from encosta.risco import Nivel, classificar


@pytest.mark.parametrize(
    ("acum", "prev", "esperado"),
    [
        (0, 0, Nivel.NORMAL),
        (35, 0, Nivel.OBSERVACAO),
        (5, 35, Nivel.OBSERVACAO),
        (80, 0, Nivel.ATENCAO),
        (60, 70, Nivel.ATENCAO),  # previsão leva a passar de 120
        (120, 10, Nivel.ALERTA),
        (125, 45, Nivel.ALERTA_MAXIMO),
    ],
)
def test_niveis(acum, prev, esperado):
    assert classificar(acum, prev).nivel == esperado


def test_limiar_proprio_da_area():
    assert classificar(72, 0).nivel == Nivel.OBSERVACAO
    assert classificar(72, 0, {"atencao": 70}).nivel == Nivel.ATENCAO


def test_motivo_explica_os_numeros():
    av = classificar(110.4, 20)
    assert "110 mm nas últimas 72 h" in av.motivo
    assert "20 mm nas próximas 24 h" in av.motivo
