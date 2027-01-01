from encosta.painel import mapa_svg


def _area(nome, lat, lon, cor="#d32f2f", nivel="Alerta"):
    return {"nome": nome, "lat": lat, "lon": lon, "cor": cor, "nivel": nivel}


def test_mapa_svg_tem_um_ponto_por_area_e_norte_no_topo():
    svg = mapa_svg([_area("Norte", -23.60, -46.55), _area("Sul", -23.80, -46.55, "#2e7d32", "Normal")])
    assert svg.count("<circle") == 2
    y_norte = float(svg.split('cy="')[1].split('"')[0])
    y_sul = float(svg.split('cy="')[2].split('"')[0])
    assert y_norte < y_sul
    assert 'role="img"' in svg


def test_mapa_svg_escapa_nomes():
    svg = mapa_svg([_area("<script>x</script>", -23.7, -46.5)])
    assert "<script>" not in svg and "&lt;script&gt;" in svg


def test_mapa_svg_vazio():
    assert mapa_svg([]) == ""


def test_feed_atom_so_traz_atencao_ou_mais_e_e_xml_valido():
    from datetime import datetime
    from xml.etree import ElementTree as ET

    from encosta.painel import feed_atom

    dados = [
        {
            "id": "a",
            "nome": "Vila & Cia",
            "cidade": "SBC",
            "nivel": "Alerta",
            "valor": 3,
            "motivo": "Chuva forte.",
        },
        {"id": "b", "nome": "Calma", "cidade": "SA", "nivel": "Observação", "valor": 1, "motivo": "Garoa."},
    ]
    xml = feed_atom(dados, datetime(2026, 12, 10, 15, 0))
    raiz = ET.fromstring(xml)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    titulos = [e.findtext("a:title", namespaces=ns) for e in raiz.findall("a:entry", ns)]
    assert titulos == ["[ALERTA] Vila & Cia (SBC)"]
    assert raiz.findtext("a:updated", namespaces=ns) == "2026-12-10T15:00:00-03:00"
    assert ET.fromstring(feed_atom(dados[1:], datetime(2026, 12, 10))).findall("a:entry", ns) == []


def _dado(id_="sbc-vila-sao-jose", valor=3):
    return {
        "id": id_,
        "nome": "Vila São José",
        "cidade": "São Bernardo do Campo",
        "nivel": "Alerta",
        "valor": valor,
        "cor": "#d32f2f",
        "motivo": "Chuva forte.",
        "acumulado_72h": 98.4,
        "previsto_24h": 40.0,
    }


def test_pagina_do_bairro_com_orientacao_feed_e_qr():
    from datetime import datetime

    from encosta.painel import pagina_area

    html = pagina_area(_dado(), datetime(2026, 12, 10, 15), "https://exemplo.org/encosta/")
    assert "Esteja pronto para sair" in html
    assert "98 mm" in html and "40 mm" in html
    assert "alertas-sbc-vila-sao-jose.xml" in html
    assert "<svg" in html and "https://exemplo.org/encosta/area/sbc-vila-sao-jose.html" in html
    assert "<svg" not in pagina_area(_dado(), datetime(2026, 12, 10, 15))  # sem URL pública, sem QR


def test_slug_seguro_para_nome_de_arquivo():
    from encosta.painel import _slug

    assert _slug("../SBC Vila/x") == "sbc-vila-x"


def test_historico_guarda_so_mudancas_e_aparece_na_pagina():
    from datetime import datetime

    from encosta.cli import MAX_HISTORICO, atualizar_historico
    from encosta.painel import pagina_area
    from encosta.risco import Avaliacao, Nivel

    def av(n):
        return {"a": Avaliacao(nivel=Nivel(n), acumulado_72h=0, previsto_24h=0, motivo=f"motivo {n}")}

    h = atualizar_historico({}, av(0), {}, datetime(2026, 12, 1, 8))
    assert h["a"][0]["nivel"] == 0  # primeira leitura entra
    h = atualizar_historico(h, av(0), {"a": 0}, datetime(2026, 12, 1, 9))
    assert len(h["a"]) == 1  # sem mudança, nada novo
    h = atualizar_historico(h, av(3), {"a": 0}, datetime(2026, 12, 1, 10))
    assert [e["nivel"] for e in h["a"]] == [0, 3]
    for i in range(30):
        h = atualizar_historico(h, av(i % 2 + 1), {"a": (i + 1) % 2 + 1}, datetime(2026, 12, 2, i % 24))
    assert len(h["a"]) == MAX_HISTORICO

    html = pagina_area(_dado(), datetime(2026, 12, 10, 15), "", h["a"])
    assert "Últimas mudanças de nível" in html and html.count("<li>") == 10


def test_mensagem_e_link_do_whatsapp():
    from datetime import datetime
    from urllib.parse import unquote

    from encosta.painel import link_whatsapp, mensagem_whatsapp, pagina_area

    agora = datetime(2026, 12, 16, 15, 30)
    msg = mensagem_whatsapp(_dado(), agora, "https://exemplo.org/area/x.html")
    assert "Vila São José (São Bernardo do Campo) está em *Alerta*" in msg
    assert "98 mm" in msg and "16/12 às 15:30" in msg and "199" in msg
    assert msg.endswith("Acompanhe: https://exemplo.org/area/x.html")
    link = link_whatsapp(msg)
    assert link.startswith("https://wa.me/?text=") and " " not in link
    assert unquote(link.removeprefix("https://wa.me/?text=")) == msg
    assert "Mandar no WhatsApp" in pagina_area(_dado(), agora)
    assert "Mandar no WhatsApp" not in pagina_area(_dado(valor=0), agora)  # nível normal: sem botão


def test_boletim_para_radio():
    from datetime import datetime

    from encosta.painel import boletim_radio

    agora = datetime(2026, 12, 17, 15, 30)  # quinta
    dados = [
        _dado("a", 3),
        {**_dado("b", 3), "nome": "Jardim Silvina", "acumulado_72h": 120.0},
        {**_dado("c", 1), "nome": "Parque São Bernardo", "nivel": "Observação"},
        {**_dado("d", 0), "nome": "Centro", "nivel": "Normal"},
    ]
    b = boletim_radio(dados, agora)
    assert b.startswith("Boletim das encostas do ABC. Quinta-feira, 17 de dezembro, 15 horas e 30.")
    assert "Em alerta: Vila São José, em São Bernardo do Campo; e Jardim Silvina" in b
    assert b.index("Em alerta") < b.index("Em observação")
    assert "120 milímetros" in b and "Centro" not in b
    assert b.rstrip().endswith("199, 193 e 40199.")
    calmo = boletim_radio([_dado("d", 0)], agora)
    assert "Nenhuma área monitorada em risco" in calmo


def test_resumo_por_cidade():
    from encosta.painel import resumo_cidades

    dados = [
        {**_dado("a", 0), "cidade": "Santo André"},
        {**_dado("b", 3), "cidade": "Mauá"},
        {**_dado("c", 1), "cidade": "São Bernardo do Campo"},
        {**_dado("d", 1), "cidade": "São Bernardo do Campo"},
        {**_dado("e", 0), "cidade": "São Bernardo do Campo"},
    ]
    r = resumo_cidades(dados)
    assert [c["cidade"] for c in r] == ["Mauá", "São Bernardo do Campo", "Santo André"]
    assert r[1]["niveis"] == [1, 2, 0, 0, 0]


def test_ouvir_le_o_nivel_e_a_orientacao():
    from datetime import datetime

    from encosta.painel import botao_ouvir, pagina_area, texto_falado

    d = {
        "id": "sbc-1", "nome": "Montanhão", "cidade": "São Bernardo do Campo", "nivel": "Alerta",
        "cor": "#ef6c00", "valor": 3, "acumulado_72h": 130.4, "previsto_24h": 20.0,
        "motivo": "Passou de 120 mm.",
    }  # fmt: skip
    agora = datetime(2026, 12, 21, 15, 30)
    t = texto_falado(d, agora)
    assert t.startswith("Montanhão, em São Bernardo do Campo. Nível alerta. Esteja pronto para sair.")
    assert "130 milímetros" in t and "às 15 horas e 30" in t
    assert 'data-fala="Montanhão' in pagina_area(d, agora)
    b = botao_ouvir('Fala "com" <aspas>')
    assert 'data-fala="Fala &quot;com&quot; &lt;aspas&gt;"' in b and "lang='pt-BR'" in b


def test_lista_com_muitas_areas_recolhe_as_calmas_por_cidade():
    from encosta.painel import MAX_LISTA_COMPLETA, lista_areas

    def d(i, valor, cidade):
        return {
            "id": f"a{i}",
            "nome": f"Área {i}",
            "cidade": cidade,
            "cor": "#000",
            "nivel": "X",
            "valor": valor,
            "motivo": f"motivo {i}",
        }

    dados = [d(0, 4, "Mauá")] + [
        d(i, 1, "Santo André" if i % 2 else "Mauá") for i in range(1, MAX_LISTA_COMPLETA + 5)
    ]
    html = lista_areas(dados)
    antes, _, depois = html.partition("<details")
    assert "Área 0" in antes and "motivo 0" in antes  # urgente fica aberta e com o motivo
    assert html.count("<details") == 2 and "Mauá: 17 áreas em Normal ou Observação" in html
    assert "motivo 1" not in depois  # as calmas só mostram nome e nível


def test_lista_com_poucas_areas_mostra_todas():
    from encosta.painel import lista_areas

    html = lista_areas(
        [
            {
                "id": "a",
                "nome": "A",
                "cidade": "Mauá",
                "cor": "#000",
                "nivel": "Normal",
                "valor": 0,
                "motivo": "m",
            }
        ]
    )
    assert "<details" not in html and "m</li>" in html


def test_sobre_area_explica_grau_setor_e_moradias():
    from encosta.painel import sobre_area

    html = sobre_area({"grau": "R4", "setor": "SBC/002/002/ESC/R4", "moradias": 120})
    assert "risco muito alto (R4)" in html and "setor SBC/002/002/ESC/R4" in html
    assert "120 moradias" in html and "não muda com o tempo" in html
    assert "1 moradia no" in sobre_area({"grau": "R3", "moradias": 1})
    assert sobre_area({"grau": ""}) == ""


def test_setor_e_moradias_vem_do_geojson():
    from pathlib import Path

    from encosta import areas

    lista = areas.carregar(Path(__file__).parents[1] / "dados/areas.geojson")
    a = next(x for x in lista if x.setor == "MAU/020/002/ESC/R4")
    assert a.moradias == 525 and a.grau == "R4"
