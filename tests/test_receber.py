from encosta.receber import PASSOS, pagina_receber


def test_pagina_tem_os_dois_caminhos_oficiais():
    h = pagina_receber()
    assert 'lang="pt-BR"' in h and "40199" in h and "Alertas de Emergência" in h
    assert h.count('data-passo="') == len(PASSOS) == 4
    assert 'href="sms:40199"' in h and 'href="tel:199"' in h
