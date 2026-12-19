"""Integração HTTP: rotas, ETag, erros padronizados, rate limit, webhook."""

import pytest
from fastapi.testclient import TestClient

from beneficio_2027_api.app import create_app
from beneficio_2027_api.config import Config


def cliente(**kwargs):
    return TestClient(create_app(Config(**kwargs)))


def test_raiz_e_health():
    c = cliente()
    raiz = c.get("/")
    assert raiz.status_code == 200
    assert raiz.json()["nome"] == "beneficio-2027-api"
    assert c.get("/health").json()["status"] == "ok"


def test_valores_rota_e_alias():
    c = cliente()
    for rota in ("/v1/valores?ano=2027", "/valores", "/v1/valores"):
        resposta = c.get(rota)
        assert resposta.status_code == 200
        corpo = resposta.json()
        assert corpo["salario_minimo_centavos"] == 174300
        assert len(corpo["valores"]) == 7


def test_um_valor():
    c = cliente()
    resposta = c.get("/v1/valores/limite-renda-bpc")
    assert resposta.status_code == 200
    assert resposta.json()["valor"]["valor_centavos"] == 43575


def test_calendario_rotas():
    c = cliente()
    resposta = c.get("/v1/calendario", params={"final": 1, "ano": 2027, "mes": 1})
    assert resposta.status_code == 200
    assert resposta.json()["data_pagamento"] == "2027-01-25"
    ano = c.get("/v1/calendario/ano", params={"final": 0, "ano": 2027})
    assert ano.status_code == 200
    assert len(ano.json()["meses"]) == 12


def test_fontes_e_metodologia():
    c = cliente()
    assert c.get("/v1/fontes").status_code == 200
    metodo = c.get("/v1/metodologia").json()
    assert "centavos" in metodo["dinheiro"]


def test_etag_304_e_cache():
    c = cliente()
    primeira = c.get("/v1/valores")
    etag = primeira.headers["ETag"]
    assert "public" in primeira.headers["Cache-Control"]
    segunda = c.get("/v1/valores", headers={"If-None-Match": etag})
    assert segunda.status_code == 304
    assert segunda.content == b""


def test_headers_de_seguranca():
    resposta = cliente().get("/v1/valores")
    assert resposta.headers["X-Content-Type-Options"] == "nosniff"
    assert resposta.headers["X-Frame-Options"] == "DENY"
    assert "frame-ancestors 'none'" in resposta.headers["Content-Security-Policy"]


@pytest.mark.parametrize(
    "rota",
    [
        "/v1/valores?ano=2026",
        "/v1/valores?ano=abc",
        "/v1/valores?ano=2027.5",
        "/v1/valores/inexistente",
        "/v1/calendario?final=10&mes=1",
        "/v1/calendario?final=-1&mes=1",
        "/v1/calendario?final=1&mes=13",
        "/v1/calendario?mes=1",
        "/v1/calendario?final=1",
        "/v1/calendario?final=um&mes=1",
        "/v1/calendario/ano?final=99",
    ],
)
def test_erros_padronizados_422_sem_eco(rota):
    resposta = cliente().get(rota)
    assert resposta.status_code == 422
    corpo = resposta.json()
    assert corpo["erro"]["codigo"] == "parametros_invalidos"
    assert corpo["erro"]["mensagem"] == corpo["detail"]


def test_404_padronizado():
    resposta = cliente().get("/rota-que-nao-existe")
    assert resposta.status_code == 404
    assert resposta.json()["erro"]["codigo"] == "nao_encontrado"


def test_entrada_hostil_sem_eco():
    resposta = cliente().get("/v1/valores/<script>alert(1)</script>")
    assert resposta.status_code in (404, 422)
    assert "<script>" not in resposta.text


def test_rate_limit_429():
    c = cliente(rate_limit_por_minuto=3)
    codigos = [c.get("/v1/valores").status_code for _ in range(6)]
    assert 429 in codigos
    assert c.get("/health").status_code == 200


def test_webhook_sem_segredo_recusa_503():
    c = cliente()
    resposta = c.post("/v1/webhook/mudanca", json={})
    assert resposta.status_code == 503
    assert resposta.json()["erro"]["codigo"] == "servico_indisponivel"
    assert c.post("/v1/webhook/validar", json={}).status_code == 503


def test_webhook_assinado_e_validado():
    c = cliente(webhook_secret="segredo-teste")
    resposta = c.post("/v1/webhook/mudanca", json={"referencia": "2026-12-19"})
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["assinado"] is True
    assert corpo["eventos"]
    item = corpo["eventos"][0]
    validacao = c.post(
        "/v1/webhook/validar",
        json={
            "corpo": item["corpo_canonico"],
            "assinatura": item["cabecalho_x_beneficio_assinatura"],
        },
    )
    assert validacao.json()["valido"] is True
    adulterado = c.post(
        "/v1/webhook/validar",
        json={
            "corpo": item["corpo_canonico"] + "x",
            "assinatura": item["cabecalho_x_beneficio_assinatura"],
        },
    )
    assert adulterado.json()["valido"] is False


def test_webhook_chave_de_api():
    c = cliente(api_key="chave-teste", webhook_secret="segredo-teste")
    assert c.post("/v1/webhook/mudanca", json={}).status_code == 401
    assert (
        c.post("/v1/webhook/mudanca", json={}, headers={"X-Api-Key": "errada"}).status_code == 401
    )
    assert (
        c.post("/v1/webhook/mudanca", json={}, headers={"X-Api-Key": "chave-teste"}).status_code
        == 200
    )


def test_webhook_json_invalido_e_tipos():
    c = cliente(webhook_secret="segredo-teste")
    resposta = c.post(
        "/v1/webhook/mudanca", content=b"{quebrado", headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 422
    assert c.post("/v1/webhook/mudanca", json={"referencia": 123}).status_code == 422
    assert c.post("/v1/webhook/mudanca", json={"referencia": "19/12/2026"}).status_code == 422
    assert c.post("/v1/webhook/validar", json={"corpo": 1}).status_code == 422


def test_corpo_grande_demais_413():
    c = cliente(webhook_secret="segredo-teste", max_body_bytes=1024)
    resposta = c.post(
        "/v1/webhook/mudanca", content=b"x" * 5000, headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 413
    assert resposta.json()["erro"]["codigo"] == "corpo_grande_demais"


def test_openapi_contrato():
    c = cliente()
    spec = c.get("/openapi.json").json()
    rotas = set(spec["paths"])
    for rota in (
        "/v1/valores",
        "/v1/valores/{valor_id}",
        "/v1/calendario",
        "/v1/calendario/ano",
        "/v1/fontes",
        "/v1/metodologia",
        "/v1/webhook/mudanca",
        "/v1/webhook/validar",
        "/health",
    ):
        assert rota in rotas
    parametros = {p["name"] for p in spec["paths"]["/v1/calendario"]["get"]["parameters"]}
    assert {"final", "ano", "mes"} <= parametros


def test_docs_desligado_em_producao():
    c = cliente(ambiente="prod", api_key="chave", webhook_secret="segredo")
    assert c.get("/openapi.json").status_code == 404
    assert c.get("/docs").status_code == 404
    assert c.get("/v1/valores").status_code == 200
