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
