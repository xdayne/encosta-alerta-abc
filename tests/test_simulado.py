from encosta.simulado import TRAVAS, pagina_simulado, resultado, tempo


def test_tempo():
    assert tempo(45) == "45 s" and tempo(125) == "2 min 05 s" and tempo(-3) == "0 s"


def test_primeiro_simulado_sem_trava_sugere_treinar_a_noite():
    r = resultado(200, None, [])
    assert r["texto"].startswith("Vocês saíram em 3 min 20 s.") and "à noite" in r["texto"]
    assert r["dicas"] == []


def test_compara_com_o_anterior():
    assert "1 min 00 s mais rápido" in resultado(140, 200, [])["texto"]
    assert "20 s mais devagar" in resultado(220, 200, [])["texto"]
    assert "mesmo tempo" in resultado(200, 200, [])["texto"]


def test_uma_dica_por_trava():
    r = resultado(300, None, ["documentos", "ajuda", "inventada"])
    assert len(r["dicas"]) == 2 and "sacola perto da porta" in r["dicas"][0]
    assert "à noite" not in r["texto"]


def test_pagina():
    html = pagina_simulado()
    assert 'role="timer"' in html and "localStorage" in html
    assert all(f'value="{t}"' in html for t, _, _ in TRAVAS)
