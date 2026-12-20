import json
import re

import pytest

from encosta.pluviometro import mm_de_chuva, pagina_pluviometro
from encosta.risco import PADRAO


def test_um_centimetro_e_dez_milimetros():
    assert mm_de_chuva(0) == 0
    assert mm_de_chuva(2.5) == 25


def test_corrige_quando_a_boca_e_mais_larga():
    # boca de 10 cm num corpo de 8 cm: a água sobe (10/8)² = 1,5625 vezes mais
    assert mm_de_chuva(5, boca_cm=10, corpo_cm=8) == 32.0


def test_altura_negativa():
    with pytest.raises(ValueError):
        mm_de_chuva(-1)


def test_pagina_usa_os_mesmos_limites_do_painel_e_guarda_no_aparelho():
    html = pagina_pluviometro()
    limites = json.loads(re.search(r"const LIMITES=(\{.*?\});", html).group(1))
    assert limites == {k: PADRAO[k] for k in ("observacao", "atencao", "alerta")}
    assert "localStorage.setItem(chave" in html and "fetch(" not in html
    assert '<label for="cm">' in html and "40199" in html
