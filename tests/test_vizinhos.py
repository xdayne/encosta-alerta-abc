from encosta.vizinhos import CABECALHO, ordenar, pagina_vizinhos, texto_rede


def test_quem_depende_mais_vem_primeiro():
    lista = [
        {"nome": "Seu Zé", "precisa": ["devagar"]},
        {"nome": "Dona Lurdes", "onde": "casa 12", "precisa": ["remedio", "acamado"], "ajuda": "Paulo"},
        {"nome": "Bia", "precisa": ["crianca"]},
        {"nome": "  ", "precisa": ["acamado"]},  # sem nome não entra
    ]
    assert [v["nome"] for v in ordenar(lista)] == ["Dona Lurdes", "Seu Zé", "Bia"]


def test_texto_para_o_grupo():
    t = texto_rede(
        [
            {"nome": "Seu Zé", "precisa": ["devagar"]},
            {"nome": "Dona Lurdes", "onde": "casa 12", "precisa": ["acamado"], "ajuda": "Paulo 11 9999-0000"},
        ]
    )
    linhas = t.splitlines()
    assert linhas[0] == CABECALHO
    assert (
        linhas[1]
        == "1. Dona Lurdes (casa 12): acamado(a), precisa ser carregado(a). Quem ajuda: Paulo 11 9999-0000."
    )
    assert linhas[2] == "2. Seu Zé: idoso(a) ou anda devagar. Falta alguém para ajudar."
    assert "Ninguém volta" in linhas[-1]


def test_necessidade_desconhecida_e_lista_vazia():
    assert "1. Ana: precisa de ajuda." in texto_rede([{"nome": "Ana", "precisa": ["xyz"]}])
    assert len(texto_rede([]).splitlines()) == 2


def test_pagina():
    html = pagina_vizinhos()
    assert 'lang="pt-BR"' in html and "wa.me" in html and "localStorage" in html
    assert 'value="acamado"' in html and "NUPDEC" in html
