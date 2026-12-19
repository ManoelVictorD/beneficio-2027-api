"""Fuzzing (A46): entrada arbitrária nunca quebra valores nem calendário."""

import sys

import atheris

sys.path.insert(0, "src")

from beneficio_2027_api.core.valores import (  # noqa: E402
    EntradaInvalida,
    data_pagamento,
    formatar_reais,
    listar_valores,
)


def testar(dados: bytes) -> None:
    if len(dados) < 8:
        return
    final = dados[0] % 14 - 2
    ano = 2018 + dados[1] % 22
    mes = dados[2] % 15
    try:
        resultado = data_pagamento(final, ano, mes)
    except EntradaInvalida:
        resultado = None
    if resultado is not None:
        assert resultado["fonte_url"].startswith("https") or "https://" in resultado["fonte_url"]
        assert resultado["data_pagamento"] >= f"{ano:04d}-{mes:02d}-01"
    centavos = int.from_bytes(dados[3:7], "big") % 10_000_000
    assert formatar_reais(centavos).startswith("R$ ")
    try:
        valores = listar_valores(2020 + dados[7] % 12)
    except EntradaInvalida:
        return
    for valor in valores["valores"]:
        assert valor["valor_centavos"] > 0 and valor["fonte"] and valor["data_fonte"]


if __name__ == "__main__":
    atheris.Setup(sys.argv, testar)
    atheris.Fuzz()
