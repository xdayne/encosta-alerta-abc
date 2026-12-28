from datetime import datetime

from encosta.painel import codigo_selo, pagina_area, pagina_selo

AGORA = datetime(2026, 12, 28, 15, 0)


def _dado(valor=2):
    return {
        "id": "sbc-vila-sao-jose",
        "nome": "Vila São José",
        "cidade": "São Bernardo do Campo",
        "nivel": ["Normal", "Observação", "Atenção", "Alerta", "Alerta máximo"][valor],
        "valor": valor,
        "cor": ["#2e7d32", "#1565c0", "#f9a825", "#ef6c00", "#b71c1c"][valor],
        "motivo": "Chuva forte.",
        "acumulado_72h": 90.0,
        "previsto_24h": 20.0,
        "lat": -23.7,
        "lon": -46.5,
    }


def test_codigo_do_selo_tem_titulo_e_endereco_completo():
    c = codigo_selo(_dado(), "https://exemplo.org/painel/")
    assert c.startswith('<iframe src="https://exemplo.org/painel/area/sbc-vila-sao-jose-selo.html"')
    assert 'title="Nível de risco de deslizamento: Vila São José (São Bernardo do Campo)"' in c


def test_selo_abre_a_pagina_do_bairro_fora_do_iframe_e_se_atualiza():
    s = pagina_selo(_dado(), AGORA, "https://exemplo.org")
    assert 'target="_top"' in s and 'href="https://exemplo.org/area/sbc-vila-sao-jose.html"' in s
    assert "<h1>Atenção</h1>" in s and "<main>" in s


def test_texto_branco_so_no_vermelho():
    assert "color:#111" in pagina_selo(_dado(2), AGORA) and "color:#111" in pagina_selo(_dado(3), AGORA)
    assert "color:#fff" in pagina_selo(_dado(4), AGORA)


def test_pagina_do_bairro_oferece_o_codigo_e_lembra_o_bairro():
    p = pagina_area(_dado(), AGORA)
    assert "Pôr este aviso no site" in p and "&lt;iframe" in p
    assert 'localStorage.setItem("meu-bairro"' in p


def test_margem_ate_o_proximo_nivel():
    from encosta.risco import margem

    assert margem(70, 1) == (
        "Faltam cerca de 10 mm de chuva nas próximas horas para o nível Atenção. "
        "Uma pancada forte pode passar de 25 mm numa hora só."
    )
    assert margem(20, 0) == "Faltam cerca de 60 mm de chuva nas próximas horas para o nível Atenção."
    assert "nível Alerta" in margem(90, 2)
    assert margem(130, 3) == "" and margem(95, 2, {"alerta": 90}) == ""


def test_pagina_do_bairro_explica_o_mm_e_mostra_a_margem():
    p = pagina_area({**_dado(1), "acumulado_72h": 70.0}, AGORA)
    assert "1 litro de água em cada metro quadrado" in p and "Faltam cerca de 10 mm" in p


def test_margem_nunca_diz_faltam_zero():
    from encosta.risco import margem

    assert margem(85, 1) == ""
