from encosta.contatos import CONTATOS, vcard


def test_vcard_valido_com_crlf_e_numeros_nacionais():
    v = vcard()
    assert v.count("BEGIN:VCARD") == len(CONTATOS) == v.count("END:VCARD")
    assert "\r\n" in v and "\n" not in v.replace("\r\n", "")
    for numero in ("199", "193", "192", "190", "40199"):
        assert f"TEL;TYPE=VOICE:{numero}\r\n" in v
    assert "FN:Emergência Defesa Civil" in v
    assert "NOTE:Risco de deslizamento\\, rachadura" in v  # vírgula escapada (RFC 2426)
