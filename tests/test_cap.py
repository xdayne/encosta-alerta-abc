import xml.etree.ElementTree as ET
from datetime import datetime

from encosta.areas import Area
from encosta.cap import NS, alerta_cap
from encosta.painel import montar
from encosta.risco import Avaliacao, Nivel

AGORA = datetime(2026, 12, 27, 15, 30)
N = {"c": NS}


def _dado(valor=3, **k):
    return {
        "id": "sbc-vila-sao-jose",
        "nome": "Vila São José & Cia",
        "cidade": "São Bernardo do Campo",
        "lat": -23.705,
        "lon": -46.565,
        "valor": valor,
        "motivo": "Chuva forte.",
        **k,
    }


def test_so_atencao_ou_mais():
    assert alerta_cap(_dado(1), AGORA) is None
    assert alerta_cap(_dado(2), AGORA) is not None


def test_documento_cap_valido_e_com_campos_obrigatorios():
    raiz = ET.fromstring(alerta_cap(_dado(4), AGORA).encode())
    assert raiz.tag == f"{{{NS}}}alert"
    for campo in ("identifier", "sender", "sent", "status", "msgType", "scope"):
        assert raiz.find(f"c:{campo}", N) is not None
    assert raiz.find("c:sent", N).text == "2026-12-27T15:30:00-03:00"
    info = raiz.find("c:info", N)
    assert info.find("c:severity", N).text == "Extreme"
    assert info.find("c:urgency", N).text == "Immediate"
    assert info.find("c:responseType", N).text == "Evacuate"
    assert info.find("c:headline", N).text == "Alerta máximo: Vila São José & Cia (São Bernardo do Campo)"
    assert info.find("c:area/c:circle", N).text == "-23.70500,-46.56500 0.5"
    assert "não substitui" in info.find("c:description", N).text


def test_poligono_fechado_em_lat_lon():
    geo = {"type": "Polygon", "coordinates": [[[-46.5, -23.7], [-46.6, -23.7], [-46.6, -23.8]]]}
    raiz = ET.fromstring(alerta_cap(_dado(3, geometria=geo), AGORA).encode())
    pontos = raiz.find("c:info/c:area/c:polygon", N).text.split()
    assert pontos[0] == pontos[-1] == "-23.70000,-46.50000" and len(pontos) == 4


def test_montar_grava_e_limpa_alertas_velhos(tmp_path):
    areas = [Area("a1", "Alto", "Mauá", -23.6, -46.4), Area("a2", "Baixo", "Mauá", -23.7, -46.5)]
    (tmp_path / "cap").mkdir()
    (tmp_path / "cap" / "velha.xml").write_text("x")
    av = {
        "a1": Avaliacao(Nivel.ALERTA, 90.0, 30.0, "Chuva forte."),
        "a2": Avaliacao(Nivel.NORMAL, 0.0, 0.0, "Sem chuva."),
    }
    montar(areas, av, [], AGORA, tmp_path)
    assert sorted(p.name for p in (tmp_path / "cap").iterdir()) == ["a1.xml"]
