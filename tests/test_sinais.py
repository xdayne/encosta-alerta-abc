from encosta.sinais import MENSAGENS, SAIR, SINAIS, VISTORIA, avaliar, pagina_sinais


def test_movimento_do_terreno_manda_sair():
    nivel, msg = avaliar(["lixo", "trinca-parede"])
    assert nivel == SAIR and "Saia de casa agora" in msg and "199" in msg


def test_terreno_fragil_pede_vistoria():
    assert avaliar(["corte", "vazamento"]) == (VISTORIA, MENSAGENS[VISTORIA])


def test_nada_marcado():
    assert avaliar([])[0] == "nada"
    assert avaliar(["id-inexistente"])[0] == "nada"


def test_pagina_tem_um_checkbox_por_sinal_e_ligacao_199():
    html = pagina_sinais()
    assert html.count('type="checkbox"') == len(SINAIS)
    assert 'href="tel:199"' in html and 'aria-live="polite"' in html
