"""API HTTP do beneficio-2027-api (FastAPI, OpenAPI em /openapi.json).

Entrada de terceiros é tratada como hostil: corpo com teto em fluxo
(inclusive chunked), validação estrita de domínio no núcleo, rate
limit por IP, headers de segurança e erro padronizado sem eco da
entrada. GET público usa cache com ETag (dado público, sem dado
pessoal); POST de webhook exige chave quando configurada e nunca é
cacheado. Auditoria: uma linha JSON por pedido com método, rota,
status e duração, sem query string, sem corpo, sem IP e sem dado
pessoal.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
import uuid
from collections import OrderedDict
from datetime import date
from threading import Lock
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import __version__
from .config import Config
from .core.dados import metadados, valores_brutos
from .core.valores import (
    AVISO,
    EntradaInvalida,
    buscar_valor,
    calendario_ano,
    data_pagamento,
    listar_fontes,
    listar_valores,
    metodologia,
)
from .core.webhook import assinar, montar_eventos, serializar, validar_assinatura

AUDITORIA = logging.getLogger("beneficio_2027_api.auditoria")
_SCHEMA_WEBHOOK = {
    "requestBody": {
        "required": False,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "referencia": {"type": "string", "format": "date"},
                    },
                }
            }
        },
    }
}


class RateLimit:
    """Token bucket por chave: O(1) por pedido, memória limitada e sem
    despejo explorável (auditoria quíntupla 17/12/2026).

    Antes: janela deslizante com ``_podar`` varrendo todos os baldes a
    cada IP novo com a tabela cheia (amplificação de CPU O(n)) e despejo
    LRU que zerava o balde de IP legítimo sob rotação de IPs. Agora:
    cada balde é só (tokens, último instante); balde ativo nunca é
    despejado: com a tabela cheia, chave nova cai num balde coletivo de
    transbordo com o mesmo limite, então rotacionar IP não ganha cota
    nova nem apaga a de quem já estava. Baldes ociosos há mais de 60 s
    são recolhidos de forma amortizada (no máximo 16 por inserção).
    Por processo: deploy com vários workers multiplica o limite:
    rode 1 worker (Dockerfile) ou limite também no proxy reverso.
    """

    _TRANSBORDO = "\x00transbordo"

    def __init__(self, por_minuto: int, max_baldes: int = 10_000) -> None:
        self.limite = max(1, por_minuto)
        self.max_baldes = max(1, max_baldes)
        # chave -> [tokens, ultimo_instante]
        self._baldes: OrderedDict[str, list[float]] = OrderedDict()
        self._lock = Lock()

    def _recolher_ociosos(self, agora: float) -> None:
        """Remove até 16 baldes mais antigos ociosos há >60 s (amortizado)."""
        for _ in range(16):
            if not self._baldes:
                return
            chave, (_, ultimo) = next(iter(self._baldes.items()))
            if agora - ultimo <= 60:
                return
            del self._baldes[chave]

    def permitir(self, chave: str, agora: float | None = None) -> bool:
        instante = time.monotonic() if agora is None else agora
        with self._lock:
            balde = self._baldes.get(chave)
            if balde is None:
                if len(self._baldes) >= self.max_baldes:
                    self._recolher_ociosos(instante)
                if len(self._baldes) >= self.max_baldes:
                    chave = self._TRANSBORDO
                    balde = self._baldes.get(chave)
                if balde is None:
                    balde = [float(self.limite), instante]
                    self._baldes[chave] = balde
            else:
                self._baldes.move_to_end(chave)
            tokens, ultimo = balde
            tokens = min(float(self.limite), tokens + (instante - ultimo) * self.limite / 60)
            balde[1] = instante
            if tokens < 1:
                balde[0] = tokens
                return False
            balde[0] = tokens - 1
            return True


def _referencia(valor: str | None) -> date | None:
    if not valor:
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise HTTPException(
            status_code=422, detail="referencia inválida (use AAAA-MM-DD)"
        ) from None


_ROTAS_CONHECIDAS = frozenset(
    {
        "/",
        "/health",
        "/metrics",
        "/docs",
        "/openapi.json",
        "/valores",
        "/v1/valores",
        "/v1/calendario",
        "/v1/calendario/ano",
        "/v1/fontes",
        "/v1/metodologia",
        "/v1/webhook/mudanca",
        "/v1/webhook/validar",
    }
)


def _rota_logavel(path: str) -> str:
    """Rota para a auditoria sem dado pessoal: só rotas conhecidas e o
    padrão /v1/valores/<id> vão ao log; qualquer outro caminho vira
    'outra'."""
    if path in _ROTAS_CONHECIDAS:
        return path
    if path.startswith("/v1/valores/"):
        return "/v1/valores/{id}"
    return "outra"


def _erro(status: int, mensagem: str, extras: dict[str, Any] | None = None) -> JSONResponse:
    """Erro padronizado: codigo estável + mensagem, sem eco da entrada."""
    codigos = {
        401: "nao_autorizado",
        404: "nao_encontrado",
        405: "metodo_nao_permitido",
        413: "corpo_grande_demais",
        422: "parametros_invalidos",
        429: "muitas_consultas",
        500: "erro_interno",
        503: "servico_indisponivel",
    }
    corpo: dict[str, Any] = {
        "erro": {"codigo": codigos.get(status, "erro"), "mensagem": mensagem},
        "detail": mensagem,
    }
    if extras:
        corpo.update(extras)
    return JSONResponse(corpo, status_code=status)


def create_app(config: Config | None = None) -> FastAPI:
    cfg = config or Config.do_ambiente()
    app = FastAPI(
        title="beneficio-2027-api",
        version=__version__,
        description=(
            "Valores de 2027 derivados do salário mínimo projetado de "
            "R$ 1.743,00 (MPO/IBGE, 11/12/2026): piso e teto do INSS "
            "(teto declarado como estimativa), BPC, limite de renda de "
            "um quarto, MEI de 5 por cento e piso do seguro-desemprego, "
            "cada um com fonte, data, vigência e validade, em centavos. "
            "Calendário de pagamento por final do benefício gerado por "
            "algoritmo de dias úteis. Webhook de mudança assinado, cache "
            "com ETag e auditoria sem dado pessoal."
        ),
        docs_url="/docs" if cfg.docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if cfg.docs else None,
    )
    limite = RateLimit(cfg.rate_limit_por_minuto)
    app.add_middleware(GZipMiddleware, minimum_size=512)
    metricas = {"requisicoes": 0, "erros": 0, "duracao_ms_total": 0.0}

    @app.middleware("http")
    async def protecoes(request: Request, call_next):  # noqa: ANN001
        inicio = time.monotonic()
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > cfg.max_body_bytes:
            resposta: Response = _erro(413, "corpo grande demais")
        else:
            cliente = request.client.host if request.client else "desconhecido"
            if request.url.path != "/health" and not limite.permitir(cliente):
                resposta = _erro(429, "muitas consultas; aguarde um minuto")
            else:
                resposta = await call_next(request)
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        if "cache-control" not in resposta.headers:
            resposta.headers["Cache-Control"] = "no-store"
        if cfg.docs and request.url.path == "/docs":
            resposta.headers["Content-Security-Policy"] = (
                "default-src 'none'; script-src https://cdn.jsdelivr.net 'unsafe-inline'; "
                "style-src https://cdn.jsdelivr.net 'unsafe-inline'; "
                "img-src https://fastapi.tiangolo.com data:; connect-src 'self'; "
                "base-uri 'none'; frame-ancestors 'none'"
            )
        else:
            resposta.headers["Content-Security-Policy"] = (
                "default-src 'none'; frame-ancestors 'none'"
            )
        AUDITORIA.info(
            json.dumps(
                {
                    "metodo": request.method,
                    "rota": _rota_logavel(request.url.path),
                    "status": resposta.status_code,
                    "duracao_ms": round((time.monotonic() - inicio) * 1000, 2),
                },
                ensure_ascii=False,
            )
        )
        return resposta

    @app.middleware("http")
    async def observabilidade(request: Request, call_next):  # noqa: ANN001
        """Request-id + log JSON sem dado pessoal + métricas RED."""
        inicio = time.monotonic()
        recebido = request.headers.get("x-request-id", "")
        request_id = recebido if recebido.isalnum() and len(recebido) <= 64 else uuid.uuid4().hex
        resposta = await call_next(request)
        duracao = (time.monotonic() - inicio) * 1000
        metricas["requisicoes"] += 1
        metricas["duracao_ms_total"] += duracao
        if resposta.status_code >= 400:
            metricas["erros"] += 1
        resposta.headers["X-Request-ID"] = request_id
        logging.getLogger(__name__ + ".observabilidade").info(
            json.dumps(
                {
                    "request_id": request_id,
                    "metodo": request.method,
                    "rota": _rota_logavel(request.url.path),
                    "status": resposta.status_code,
                    "duracao_ms": round(duracao, 2),
                },
                ensure_ascii=False,
            )
        )
        return resposta

    def exigir_chave(x_api_key: str | None) -> None:
        if cfg.api_key and not hmac.compare_digest(x_api_key or "", cfg.api_key):
            raise HTTPException(status_code=401, detail="chave de API inválida ou ausente")

    @app.exception_handler(StarletteHTTPException)
    async def erro_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        mensagem = exc.detail if isinstance(exc.detail, str) else "erro na consulta"
        return _erro(exc.status_code, mensagem)

    @app.exception_handler(RequestValidationError)
    async def validacao_generica(request: Request, exc: RequestValidationError) -> JSONResponse:
        erros = [
            {"campo": ".".join(str(p) for p in e["loc"]), "tipo": e["type"]} for e in exc.errors()
        ]
        return _erro(422, "parâmetros inválidos", {"erros": erros})

    @app.exception_handler(Exception)
    async def erro_generico(request: Request, exc: Exception) -> JSONResponse:
        return _erro(500, "erro interno; tente de novo")

    async def ler_corpo(request: Request) -> bytes:
        partes: list[bytes] = []
        total = 0
        async for pedaco in request.stream():
            total += len(pedaco)
            if total > cfg.max_body_bytes:
                raise HTTPException(status_code=413, detail="corpo grande demais")
            partes.append(pedaco)
        return b"".join(partes)

    async def ler_json(request: Request) -> dict[str, Any]:
        bruto = await ler_corpo(request)
        if not bruto.strip():
            return {}
        try:
            pedido = json.loads(bruto.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise HTTPException(status_code=422, detail="JSON inválido") from None
        if not isinstance(pedido, dict):
            raise HTTPException(status_code=422, detail="envie um objeto JSON")
        return pedido

    def responder_cacheavel(request: Request, payload: dict[str, Any]) -> Response:
        """Cache público com ETag forte: If-None-Match igual devolve 304."""
        corpo = serializar(payload)
        etag = '"' + hashlib.sha256(corpo).hexdigest() + '"'
        cabecalhos = {"ETag": etag, "Cache-Control": "public, max-age=300"}
        if request.headers.get("if-none-match") == etag:
            return Response(status_code=304, headers=cabecalhos)
        return Response(content=corpo, media_type="application/json", headers=cabecalhos)

    def _inteiro(nome: str, valor: str | None, obrigatorio: bool = True) -> int | None:
        if valor is None:
            if obrigatorio:
                raise HTTPException(status_code=422, detail=f"{nome} é obrigatório")
            return None
        texto = valor.strip()
        if not texto.lstrip("-").isdigit() or len(texto) > 6:
            raise HTTPException(status_code=422, detail=f"{nome} deve ser um número inteiro")
        return int(texto)

    def _dominio(funcao):  # noqa: ANN001, ANN202
        try:
            return funcao()
        except EntradaInvalida as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> dict[str, float]:
        total = metricas["requisicoes"]
        return {
            "requisicoes": total,
            "erros": metricas["erros"],
            "duracao_ms_media": round(metricas["duracao_ms_total"] / total, 2) if total else 0.0,
        }

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "versao": __version__}

    @app.get("/")
    def raiz(request: Request) -> Response:
        meta = metadados()
        return responder_cacheavel(
            request,
            {
                "nome": "beneficio-2027-api",
                "descricao": "Valores de 2027 e calendário de pagamento do INSS, "
                "com fonte, data, vigência e validade, em centavos.",
                "endpoints": [
                    "GET /v1/valores?ano=2027",
                    "GET /v1/valores/bpc",
                    "GET /v1/calendario?final=1&ano=2027&mes=1",
                    "GET /v1/calendario/ano?final=1&ano=2027",
                    "GET /v1/fontes",
                    "GET /v1/metodologia",
                    "POST /v1/webhook/mudanca (eventos assinados de vigência e revisão)",
                    "POST /v1/webhook/validar (valida X-Beneficio-Assinatura)",
                    *(["GET /openapi.json"] if cfg.docs else []),
                    "GET /health",
                ],
                "versao_dados": meta["versao_dados"],
                "natureza": meta["natureza"],
                "aviso": AVISO,
            },
        )

    @app.get("/valores")
    @app.get("/v1/valores")
    def valores(request: Request, ano: str | None = Query(None, max_length=6)) -> Response:
        ano_int = _inteiro("ano", ano, obrigatorio=False)
        return responder_cacheavel(request, _dominio(lambda: listar_valores(ano_int or 2027)))

    @app.get("/v1/valores/{valor_id}")
    def um_valor(request: Request, valor_id: str) -> Response:
        if len(valor_id) > 64:
            raise HTTPException(status_code=422, detail="id de valor inválido")
        return responder_cacheavel(request, _dominio(lambda: buscar_valor(valor_id)))

    @app.get("/v1/calendario")
    def calendario(
        request: Request,
        final: str | None = Query(None, max_length=4),
        ano: str | None = Query(None, max_length=6),
        mes: str | None = Query(None, max_length=4),
    ) -> Response:
        final_int = _inteiro("final", final)
        ano_int = _inteiro("ano", ano, obrigatorio=False) or 2027
        mes_int = _inteiro("mes", mes)
        if final_int is None or mes_int is None:  # pragma: no cover
            raise HTTPException(status_code=422, detail="final e mes são obrigatórios")
        return responder_cacheavel(
            request, _dominio(lambda: data_pagamento(final_int, ano_int, mes_int))
        )

    @app.get("/v1/calendario/ano")
    def calendario_completo(
        request: Request,
        final: str | None = Query(None, max_length=4),
        ano: str | None = Query(None, max_length=6),
    ) -> Response:
        final_int = _inteiro("final", final)
        ano_int = _inteiro("ano", ano, obrigatorio=False) or 2027
        if final_int is None:  # pragma: no cover
            raise HTTPException(status_code=422, detail="final é obrigatório")
        return responder_cacheavel(request, _dominio(lambda: calendario_ano(final_int, ano_int)))

    @app.get("/v1/fontes")
    def fontes(request: Request) -> Response:
        return responder_cacheavel(request, listar_fontes())

    @app.get("/v1/metodologia")
    def ver_metodologia(request: Request) -> Response:
        return responder_cacheavel(request, metodologia())

    @app.post("/v1/webhook/mudanca", openapi_extra=_SCHEMA_WEBHOOK)
    async def webhook_mudanca(
        request: Request, x_api_key: str | None = Header(default=None)
    ) -> dict[str, Any]:
        """Eventos de vigência e revisão prontos para o integrador agendar.

        Sem persistência e sem chamada a URL de terceiro: devolve cada
        evento com o corpo canônico e a assinatura HMAC para o cabeçalho
        X-Beneficio-Assinatura. Sem segredo configurado a rota recusa
        (503): evento não assinado nunca sai como canal oficial.
        """
        exigir_chave(x_api_key)
        if not cfg.webhook_secret:
            raise HTTPException(
                status_code=503,
                detail="BENEFICIO_WEBHOOK_SECRET não configurado neste servidor",
            )
        pedido = await ler_json(request)
        referencia_bruta = pedido.get("referencia")
        if referencia_bruta is not None and not isinstance(referencia_bruta, str):
            raise HTTPException(status_code=422, detail="referencia deve ser texto AAAA-MM-DD")
        referencia = _referencia(referencia_bruta) or date.today()
        eventos = []
        agora = int(time.time())
        for evento in montar_eventos(valores_brutos(), referencia):
            item: dict[str, Any] = {
                "evento": evento,
                "corpo_canonico": serializar(evento).decode("utf-8"),
            }
            item["cabecalho_x_beneficio_assinatura"] = assinar(evento, cfg.webhook_secret, agora)
            eventos.append(item)
        return {
            "eventos": eventos,
            "assinado": True,
            "como_validar": "POST /v1/webhook/validar com {corpo, assinatura} ou HMAC-SHA256 "
            "de '<timestamp>.<corpo>' com o segredo compartilhado, tolerância de 5 minutos",
            "versao_dados": metadados()["versao_dados"],
            "aviso": AVISO,
        }

    @app.post("/v1/webhook/validar")
    async def webhook_validar(
        request: Request, x_api_key: str | None = Header(default=None)
    ) -> dict[str, Any]:
        exigir_chave(x_api_key)
        if not cfg.webhook_secret:
            raise HTTPException(
                status_code=503,
                detail="BENEFICIO_WEBHOOK_SECRET não configurado neste servidor",
            )
        pedido = await ler_json(request)
        corpo = pedido.get("corpo")
        assinatura = pedido.get("assinatura")
        if not isinstance(corpo, str) or not isinstance(assinatura, str):
            raise HTTPException(
                status_code=422, detail="envie {corpo: texto, assinatura: 't=...,v1=...'}"
            )
        valido = validar_assinatura(
            corpo.encode("utf-8"), assinatura, cfg.webhook_secret, int(time.time())
        )
        return {"valido": valido}

    return app
