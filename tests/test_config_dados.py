"""Configuração por ambiente, validação dos dados e ramos da API."""

import json

import pytest
from fastapi.testclient import TestClient

from beneficio_2027_api.app import RateLimit, create_app
from beneficio_2027_api.config import Config
from beneficio_2027_api.core import dados


def test_config_do_ambiente(monkeypatch):
    monkeypatch.setenv("BENEFICIO_ENV", "production")
    monkeypatch.setenv("BENEFICIO_API_KEY", "chave")
    monkeypatch.setenv("BENEFICIO_WEBHOOK_SECRET", "segredo")
    monkeypatch.setenv("BENEFICIO_RATE_LIMIT_PER_MINUTE", "999999")
    monkeypatch.setenv("BENEFICIO_MAX_BODY_BYTES", "lixo")
    cfg = Config.do_ambiente()
    assert cfg.producao is True
    assert cfg.docs is False
    assert cfg.rate_limit_por_minuto == 10_000
    assert cfg.max_body_bytes == 65_536


def test_config_docs_explicito(monkeypatch):
    monkeypatch.setenv("BENEFICIO_ENV", "dev")
    monkeypatch.setenv("BENEFICIO_DOCS", "false")
    assert Config.do_ambiente().docs is False
    monkeypatch.setenv("BENEFICIO_DOCS", "true")
    assert Config.do_ambiente().docs is True


def test_config_fail_closed():
    with pytest.raises(RuntimeError):
        Config(ambiente="producao")
    with pytest.raises(RuntimeError):
        Config(ambiente="prod", api_key="chave")
    with pytest.raises(RuntimeError):
        Config(ambiente="ambiente-inventado")
    cfg = Config(ambiente="staging")
    assert cfg.docs is False
    assert Config(ambiente="dev").docs is True


def test_dados_validacao(tmp_path, monkeypatch):
    base = json.loads(dados._caminho_dados().read_text(encoding="utf-8"))

    def carregar(mutacao):
        copia = json.loads(json.dumps(base))
        mutacao(copia)
        caminho = tmp_path / "valores.json"
        caminho.write_text(json.dumps(copia), encoding="utf-8")
        monkeypatch.setenv("BENEFICIO_DADOS", str(caminho))
        dados._CACHE = None
        try:
            return dados.carregar_dados()
        finally:
            dados._CACHE = None
            monkeypatch.delenv("BENEFICIO_DADOS", raising=False)

    assert carregar(lambda c: None)["versao_dados"] == base["versao_dados"]
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(fontes=[]))
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(valores=[]))
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(salario_minimo_centavos=0))
    with pytest.raises(ValueError):
        carregar(lambda c: c["fontes"][0].update(fonte="sem url"))
    with pytest.raises(ValueError):
        carregar(lambda c: c["fontes"][0].update(nome=""))
    with pytest.raises(ValueError):
        carregar(lambda c: c["fontes"].append(dict(c["fontes"][0])))
    with pytest.raises(ValueError):
        carregar(lambda c: c["valores"][0].update(fonte_id="inexistente"))
    with pytest.raises(ValueError):
        carregar(lambda c: c["valores"][0].update(valor_centavos=1743.0))
    with pytest.raises(ValueError):
        carregar(lambda c: c["valores"][0].update(natureza="chute"))
    with pytest.raises(ValueError):
        carregar(lambda c: c["valores"][0].update(validade_ate="2026-01-01"))
    with pytest.raises(ValueError):
        carregar(lambda c: c["valores"].append(dict(c["valores"][0])))


def test_rate_limit_transbordo_anti_rotacao():
    limite = RateLimit(por_minuto=2, max_baldes=2)
    assert limite.permitir("a", agora=0.0)
    assert limite.permitir("b", agora=0.0)
    # Tabela cheia: chave nova cai no balde coletivo, sem cota nova
    # infinita por rotação de IP.
    assert limite.permitir("c", agora=0.0)
    assert limite.permitir("d", agora=0.0)
    assert not limite.permitir("e", agora=0.0)
    # Balde ocioso é recolhido de forma amortizada.
    assert limite.permitir("f", agora=3600.0)


def test_auditoria_sem_query_nem_ip(caplog):
    import logging

    cliente = TestClient(create_app(Config()))
    with caplog.at_level(logging.INFO, logger="beneficio_2027_api.auditoria"):
        cliente.get("/v1/calendario?final=1&ano=2027&mes=1")
        cliente.get("/caminho-do-usuario-secreto")
    texto = " ".join(r.getMessage() for r in caplog.records)
    assert "/v1/calendario" in texto
    assert "final=1" not in texto
    assert "caminho-do-usuario-secreto" not in texto


def test_dados_tipos_invalidos(tmp_path, monkeypatch):
    base = json.loads(dados._caminho_dados().read_text(encoding="utf-8"))

    def carregar(mutacao):
        copia = json.loads(json.dumps(base))
        mutacao(copia)
        caminho = tmp_path / "valores2.json"
        caminho.write_text(json.dumps(copia), encoding="utf-8")
        monkeypatch.setenv("BENEFICIO_DADOS", str(caminho))
        dados._CACHE = None
        try:
            return dados.carregar_dados()
        finally:
            dados._CACHE = None
            monkeypatch.delenv("BENEFICIO_DADOS", raising=False)

    with pytest.raises(ValueError):
        carregar(lambda c: c.update(fontes=["texto"]))
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(valores=["texto"]))
    with pytest.raises(ValueError):
        carregar(lambda c: c["valores"][0].update(nome=""))
    with pytest.raises(ValueError):
        carregar(lambda c: c.update(salario_minimo_centavos=True))


def test_buscar_fonte_inexistente():
    with pytest.raises(KeyError):
        dados.buscar_fonte("inexistente")
    assert dados.buscar_fonte("lei-8742")["id"] == "lei-8742"


def test_erro_interno_padronizado(monkeypatch):
    from beneficio_2027_api import app as modulo_app

    def explodir():
        raise RuntimeError("falha simulada")

    monkeypatch.setattr(modulo_app, "listar_fontes", explodir)
    cliente = TestClient(create_app(Config()), raise_server_exceptions=False)
    resposta = cliente.get("/v1/fontes")
    assert resposta.status_code == 500
    assert resposta.json()["erro"]["codigo"] == "erro_interno"


def test_validacao_fastapi_padronizada():
    cliente = TestClient(create_app(Config()))
    resposta = cliente.get("/v1/valores/" + "x" * 100)
    assert resposta.status_code == 422
    assert resposta.json()["erro"]["codigo"] == "parametros_invalidos"
    resposta = cliente.post("/v1/webhook/mudanca", json=[1, 2])
    assert resposta.status_code in (422, 503)
