"""Contrato full-stack: API, CLI e demo dizem o mesmo número."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from beneficio_2027_api.app import create_app
from beneficio_2027_api.cli import main
from beneficio_2027_api.config import Config
from beneficio_2027_api.core.valores import data_pagamento, listar_valores

RAIZ = Path(__file__).resolve().parent.parent


def test_api_e_nucleo_iguais():
    cliente = TestClient(create_app(Config()))
    assert cliente.get("/v1/valores").json() == listar_valores(2027)
    resposta = cliente.get("/v1/calendario", params={"final": 7, "ano": 2027, "mes": 2})
    assert resposta.json() == data_pagamento(7, 2027, 2)


def test_cli_e_api_iguais(capsys):
    assert main(["valores", "--json"]) == 0
    cli = json.loads(capsys.readouterr().out)
    cliente = TestClient(create_app(Config()))
    assert cli == cliente.get("/v1/valores").json()


def test_demo_e_api_mesmos_centavos():
    js = (RAIZ / "demo" / "app.js").read_text(encoding="utf-8")
    cliente = TestClient(create_app(Config()))
    for valor in cliente.get("/v1/valores").json()["valores"]:
        assert str(valor["valor_centavos"]) in js
