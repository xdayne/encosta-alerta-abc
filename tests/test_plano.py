from encosta.plano import GRUPOS, campos, pagina_plano


def test_plano_tem_um_campo_rotulado_por_pergunta():
    html = pagina_plano()
    ids = campos()
    assert len(ids) == len(set(ids)) >= 10
    for cid in ids:
        assert f'<label for="{cid}">' in html
        assert f'id="{cid}" name="{cid}"' in html
    assert html.count("<fieldset>") == len(GRUPOS)


def test_plano_salva_so_no_aparelho_e_imprime():
    html = pagina_plano()
    assert 'localStorage.setItem("plano-familia"' in html
    assert "fetch(" not in html
    assert "window.print()" in html and "@media print" in html
    assert "Defesa Civil 199" in html and "40199" in html


def test_dicas_ligadas_ao_campo():
    html = pagina_plano()
    assert 'aria-describedby="d-contato_fora"' in html and 'id="d-contato_fora"' in html
    assert 'aria-describedby="d-ajuda"' not in html  # sem dica, sem referência quebrada
