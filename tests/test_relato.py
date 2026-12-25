from encosta.relato import CAMPOS, pagina_relato, texto_relato


def test_vistoria_sem_sinal_de_movimento():
    t = texto_relato(
        {"endereco": "Rua A, 10", "referencia": " portão verde ", "sinais": ["lixo"], "fotos": True}
    )
    assert t.splitlines() == [
        "Pedido de vistoria da Defesa Civil.",
        "Endereço com número: Rua A, 10",
        "Ponto de referência: portão verde",
        "O que eu vi:",
        "- Lixo ou entulho jogado na encosta",
        "Tenho fotos e posso mandar.",
    ]


def test_movimento_do_terreno_e_urgente_e_diz_se_saiu():
    t = texto_relato({"sinais": ["trinca-parede", "inventado"], "saiu": False})
    assert t.startswith("URGENTE") and t.endswith("A família ainda está em casa.")
    assert "inventado" not in t
    assert texto_relato({"sinais": ["degrau"], "saiu": True}).endswith("já saiu de casa.")


def test_vazio():
    assert texto_relato({}) == "Pedido de vistoria da Defesa Civil."


def test_pagina():
    html = pagina_relato()
    assert 'href="tel:199"' in html and "wa.me" in html
    assert all(f'id="r-{c}"' in html for c, _, _ in CAMPOS)
    assert 'value="trinca-parede"' in html
