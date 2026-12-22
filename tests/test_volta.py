from encosta.volta import CUIDADO, MENSAGENS, NAO, pagina_volta, pode_voltar


def test_sinal_de_movimento_vence_tudo():
    assert pode_voltar(True, False, True) == (NAO, MENSAGENS["movimento"])


def test_sem_liberacao_ou_chovendo_nao_volta():
    assert pode_voltar(False, False, False)[1] == MENSAGENS["sem_liberacao"]
    assert pode_voltar(True, True, False)[1] == MENSAGENS["chovendo"]


def test_liberado_sem_chuva_e_sem_sinal_volta_com_cuidado():
    nivel, msg = pode_voltar(True, False, False)
    assert nivel == CUIDADO and "de dia" in msg


def test_pagina_tem_as_tres_perguntas_e_as_listas():
    html = pagina_volta()
    for nome in ("liberado", "chovendo", "movimento"):
        assert html.count(f'name="{nome}"') == 2
    assert "disjuntor" in html and "régua" in html and "FGTS" in html
    assert MENSAGENS["movimento"] in html  # o navegador usa as mesmas mensagens
