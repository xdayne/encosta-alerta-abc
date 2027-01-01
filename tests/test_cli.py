import json
from argparse import Namespace
from pathlib import Path

import pytest

from encosta import areas, boatos, cli
from encosta.risco import Nivel

from .conftest import AGORA, cliente_com

RAIZ = Path(__file__).parent.parent


def args(tmp_path, **kw):
    base = dict(
        areas=RAIZ / "dados/areas.geojson",
        boatos=RAIZ / "dados/boatos.yml",
        saida=tmp_path / "site",
        estado=tmp_path / "estado.json",
        sem_envio=False,
    )
    base.update(kw)
    return Namespace(**base)


def test_areas_de_exemplo_carregam():
    lista = areas.carregar(RAIZ / "dados/areas.geojson")
    assert len(lista) == 4
    assert lista[3].limiares == {"atencao": 70.0}


def test_centro_de_poligono(tmp_path):
    geo = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"id": "a"},
                "geometry": {"type": "Polygon", "coordinates": [[[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]]]},
            }
        ],
    }
    p = tmp_path / "a.geojson"
    p.write_text(json.dumps(geo))
    [a] = areas.carregar(p)
    assert (a.lat, a.lon) == (1.0, 1.0)


def test_boato_sem_fonte_e_recusado(tmp_path):
    p = tmp_path / "b.yml"
    p.write_text("- data: 2026-12-01\n  titulo: x\n  veredito: falso\n")
    with pytest.raises(ValueError, match="fonte"):
        boatos.carregar(p)


def test_fluxo_completo_avisa_so_quando_sobe(tmp_path, monkeypatch, chamadas):
    monkeypatch.setenv("TELEGRAM_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "c")
    # área 1 seca, 2 em observação, 3 em alerta, 4 (limiar 70) em atenção
    series = [[0.0] * 96, [0.5] * 72 + [0.0] * 24, [1.8] * 72 + [0.0] * 24, [1.0] * 72 + [0.0] * 24]
    assert cli.executar(args(tmp_path), cliente_com(series, chamadas), AGORA) == 0

    estado = json.loads((tmp_path / "estado.json").read_text())
    assert estado == {
        "sbc-vila-sao-jose": 0,
        "sbc-montanhao": 1,
        "sa-jardim-santo-andre": int(Nivel.ALERTA),
        "maua-jardim-zaira": int(Nivel.ATENCAO),
    }
    telegrams = [c for c in chamadas if "telegram" in c.url.host]
    assert len(telegrams) == 2
    assert "[ALERTA] Jardim Santo André" in json.loads(telegrams[0].content)["text"]

    painel = (tmp_path / "site/index.html").read_text()
    assert "Jardim Santo André" in painel and "Boatos checados" in painel
    assert '<svg class="mapa-simples"' in painel
    assert (tmp_path / "site/alertas.xml").read_text().startswith("<?xml")
    assert "alertas.xml" in painel
    assert (tmp_path / "site/alertas-oficiais.html").exists() and "alertas-oficiais.html" in painel
    assert (tmp_path / "site/kit.html").exists() and 'href="kit.html"' in painel
    assert (tmp_path / "site/plano.html").exists() and 'href="plano.html"' in painel
    assert (tmp_path / "site/pluviometro.html").exists() and 'href="pluviometro.html"' in painel
    assert (tmp_path / "site/volta.html").exists() and 'href="volta.html"' in painel
    assert (tmp_path / "site/vizinhos.html").exists() and 'href="vizinhos.html"' in painel
    assert (tmp_path / "site/simulado.html").exists() and 'href="simulado.html"' in painel
    assert (tmp_path / "site/relato.html").exists() and 'href="relato.html"' in painel
    assert "serviceWorker" in painel and (tmp_path / "site/sw.js").exists()
    todas = sorted(p.name for p in (tmp_path / "site/area").glob("*.html"))
    # o selo vai dentro do site de outra pessoa: sem service worker e sem link no painel
    paginas = [p for p in todas if not p.endswith("-selo.html")]
    assert sorted(p[:-5] + "-selo.html" for p in paginas) == [p for p in todas if p.endswith("-selo.html")]
    assert all("../sw.js" in (tmp_path / "site/area" / p).read_text() for p in paginas)
    assert paginas and all(f'href="area/{p}"' in painel for p in paginas)
    assert all((tmp_path / f"site/alertas-{p[:-5]}.xml").exists() for p in paginas)
    historico = json.loads((tmp_path / "historico.json").read_text())
    assert historico and all(len(v) == 1 for v in historico.values())
    dados = json.loads((tmp_path / "site/dados.json").read_text())
    assert dados["areas"][0]["nivel"] == "Alerta"  # mais grave primeiro

    # segunda rodada igual: nenhum aviso novo
    chamadas.clear()
    cli.executar(args(tmp_path), cliente_com(series, chamadas), AGORA)
    assert not [c for c in chamadas if "telegram" in c.url.host]


def test_aviso_de_volta_ao_normal(tmp_path):
    (tmp_path / "estado.json").write_text(json.dumps({"sa-jardim-santo-andre": 3}))
    msgs = cli.mudancas(
        areas.carregar(RAIZ / "dados/areas.geojson"),
        {
            a: cli.classificar(0, 0)
            for a in ["sbc-vila-sao-jose", "sbc-montanhao", "sa-jardim-santo-andre", "maua-jardim-zaira"]
        },
        {"sa-jardim-santo-andre": 3},
    )
    assert len(msgs) == 1
    assert "baixou de Alerta para Normal" in msgs[0]


def test_site_traz_contatos_e_telefones_que_ligam(tmp_path):
    cli.executar(args(tmp_path, sem_envio=True), cliente_com([[0.0] * 96] * 4), AGORA)
    site = tmp_path / "site"
    assert (site / "contatos.vcf").read_bytes().startswith(b"BEGIN:VCARD\r\n")
    index = (site / "index.html").read_text(encoding="utf-8")
    assert 'href="contatos.vcf" download' in index and 'href="tel:199"' in index
    assert '"contatos.vcf"' in (site / "sw.js").read_text(encoding="utf-8")
