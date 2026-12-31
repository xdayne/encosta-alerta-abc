from datetime import UTC, datetime, timedelta

from encosta.chuva import Serie
from encosta.grafico import barras_chuva, leitura


def test_por_dia_separa_as_72h_e_a_previsao():
    agora = datetime(2026, 12, 30, 12, tzinfo=UTC)
    horas = [agora - timedelta(hours=72) + timedelta(hours=i) for i in range(96)]
    mm = [1.0] * 24 + [0.0] * 24 + [2.0] * 24 + [0.5] * 24
    assert Serie(horas, mm).por_dia(agora) == (24.0, 0.0, 48.0, 12.0)


def test_leitura_do_desenho_da_chuva():
    assert leitura((0, 0, 0, 0)).startswith("Quase sem chuva")
    assert "aumentando" in leitura((5, 5, 40, 30))
    assert leitura((5, 10, 20, 2)) == "A chuva mais forte foi nas últimas 24 horas."
    assert leitura((2, 2, 2, 30)) == "Vem mais chuva do que caiu nos últimos dias."
    assert "solo continua molhado" in leitura((40, 10, 0, 0))
    assert leitura((40, 20, 3, 1)) == "A chuva está diminuindo."


def test_barras_com_numero_escrito_e_previsao_diferente():
    h = barras_chuva((10, 20, 40, 5))
    assert "Últimas 24 horas: <strong>40 mm</strong>" in h and 'style="width:100%"' in h
    assert 'class="barra prevista" style="width:12%"' in h and 'aria-hidden="true"' in h
    assert barras_chuva(None) == ""


def test_quando_a_chuva_comeca():
    agora = datetime(2026, 12, 31, 12)
    horas = [agora - timedelta(hours=72) + timedelta(hours=i) for i in range(97)]

    def serie(chuva: dict[int, float]) -> Serie:
        # chave = horas a partir de agora (0 = agora)
        return Serie(horas, [chuva.get(i - 72, 0.0) for i in range(97)])

    assert serie({4: 3.0}).quando(agora) == "A chuva deve começar por volta das 15h de hoje."
    assert serie({14: 2.0}).quando(agora) == "A chuva deve começar por volta da 1h de amanhã."
    assert serie({0: 5.0, 3: 1.0}).quando(agora) == "Está chovendo agora."
    assert serie({2: 0.4}).quando(agora) == ""
    assert serie({-5: 3.0, 4: 3.0}).quando(agora) == "A chuva deve voltar por volta das 15h de hoje."
    assert "<strong>Está chovendo agora.</strong>" in barras_chuva((1, 1, 1, 1), "Está chovendo agora.")
