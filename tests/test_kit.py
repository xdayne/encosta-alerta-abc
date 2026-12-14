from encosta.kit import pagina_kit, total_itens


def test_pagina_do_kit_tem_um_checkbox_por_item_e_salva_no_aparelho():
    html = pagina_kit()
    assert html.count('type="checkbox"') == total_itens() >= 15
    assert "localStorage" in html and "Defesa Civil 199" in html
    assert f"0 de {total_itens()} itens prontos" in html
