"""Telefones de emergência num arquivo de contatos (.vcf) para salvar no celular com um toque.

Na hora do deslizamento ninguém lembra se a Defesa Civil é 199 ou 193, e procurar na internet com
o celular no fim da bateria custa minutos. O arquivo vCard 3.0 (RFC 2426) abre na agenda do Android
e do iPhone e cria os contatos de uma vez, todos começando por "Emergência" para achar fácil.
Só números nacionais, que valem em todo o ABC; nada de telefone municipal que pode mudar.
"""

from __future__ import annotations

CONTATOS: list[tuple[str, str, str]] = [
    ("Defesa Civil", "199", "Risco de deslizamento, rachadura nova, árvore ou muro ameaçando cair."),
    ("Bombeiros", "193", "Pessoa soterrada ou presa, incêndio, resgate."),
    ("SAMU", "192", "Pessoa ferida ou passando mal."),
    ("Polícia Militar", "190", "Crime ou situação de violência."),
    (
        "Alerta por SMS",
        "40199",
        "Mande uma mensagem com o seu CEP para receber os alertas oficiais da Defesa Civil.",
    ),
]


def _esc(t: str) -> str:
    return t.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")


def vcard() -> str:
    cartoes = []
    for nome, numero, nota in CONTATOS:
        n = f"Emergência {nome}"
        cartoes.append(
            "\r\n".join(
                [
                    "BEGIN:VCARD",
                    "VERSION:3.0",
                    f"FN:{_esc(n)}",
                    f"N:;{_esc(n)};;;",
                    f"TEL;TYPE=VOICE:{numero}",
                    f"NOTE:{_esc(nota)}",
                    "CATEGORIES:Emergência",
                    "END:VCARD",
                ]
            )
        )
    return "\r\n".join(cartoes) + "\r\n"
