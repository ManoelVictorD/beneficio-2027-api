"""Webhook de mudança de valor: evento pronto, assinado e validável.

A API não persiste nada nem chama URL de terceiro (sem SSRF por
desenho): ela monta os eventos de vigência e de revisão de cada valor
(30, 7, 1 e 0 dias antes), assina o payload com HMAC-SHA256 quando há
segredo configurado e oferece a validação da assinatura com tolerância
anti-replay. Quem integra agenda o disparo no próprio sistema.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from datetime import date, timedelta
from typing import Any

MARCOS_DIAS = (30, 7, 1, 0)
TOLERANCIA_REPLAY_SEGUNDOS = 300


def _chave_idempotencia(valor_id: str, tipo: str, data_evento: str, marco: int) -> str:
    bruto = f"{valor_id}|{tipo}|{data_evento}|{marco}"
    return hashlib.sha256(bruto.encode("utf-8")).hexdigest()


def montar_eventos(valores: list[dict[str, Any]], referencia: date) -> list[dict[str, Any]]:
    """Eventos futuros de vigência e revisão de valor, em ordem."""
    eventos: list[dict[str, Any]] = []
    for valor in valores:
        for tipo, bruto in (
            ("vigencia", valor["vigencia_desde"]),
            ("revisao", valor["validade_ate"]),
        ):
            data_evento = date.fromisoformat(bruto)
            for marco in MARCOS_DIAS:
                disparar_em = data_evento - timedelta(days=marco)
                if disparar_em < referencia:
                    continue
                if tipo == "vigencia":
                    nome_evento = (
                        "beneficio.valor.vigente" if marco == 0 else "beneficio.valor.vigencia"
                    )
                    acao = (
                        f"{valor['nome']} passa a valer hoje; atualize os valores exibidos."
                        if marco == 0
                        else f"Faltam {marco} dia(s) para {valor['nome']} vigorar; "
                        "prepare a atualização."
                    )
                else:
                    nome_evento = "beneficio.valor.revisao"
                    acao = (
                        f"Validade de {valor['nome']} termina hoje; confira decreto e portaria."
                        if marco == 0
                        else f"Faltam {marco} dia(s) para vencer a validade de "
                        f"{valor['nome']}; confira a fonte oficial."
                    )
                eventos.append(
                    {
                        "evento": nome_evento,
                        "versao": "1",
                        "idempotencia": _chave_idempotencia(valor["id"], tipo, bruto, marco),
                        "disparar_em": disparar_em.isoformat(),
                        "dias_para_o_evento": marco,
                        "valor_id": valor["id"],
                        "valor": valor["nome"],
                        "valor_centavos": valor["valor_centavos"],
                        "natureza": valor["natureza"],
                        "data_evento": bruto,
                        "acao": acao,
                    }
                )
    eventos.sort(key=lambda e: (e["disparar_em"], e["valor_id"], e["evento"]))
    return eventos


def serializar(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def assinar(payload: dict[str, Any], segredo: str, timestamp: int) -> str:
    """Cabeçalho ``t=<unix>,v1=<hmac-sha256 hex>`` sobre ``t.payload``."""
    corpo = serializar(payload)
    mac = hmac.new(
        segredo.encode("utf-8"), f"{timestamp}.".encode() + corpo, hashlib.sha256
    ).hexdigest()
    return f"t={timestamp},v1={mac}"


def validar_assinatura(
    corpo: bytes,
    cabecalho: str,
    segredo: str,
    agora: int,
    tolerancia: int = TOLERANCIA_REPLAY_SEGUNDOS,
) -> bool:
    """Valida HMAC + tolerância de tempo (anti-replay), em tempo constante."""
    if not segredo or not cabecalho or len(cabecalho) > 200:
        return False
    partes: dict[str, str] = {}
    for pedaco in cabecalho.split(","):
        if "=" not in pedaco:
            return False
        chave, valor = pedaco.split("=", 1)
        partes[chave.strip()] = valor.strip()
    try:
        timestamp = int(partes.get("t", ""))
    except ValueError:
        return False
    recebido = partes.get("v1", "")
    if not recebido or abs(agora - timestamp) > tolerancia:
        return False
    esperado = hmac.new(
        segredo.encode("utf-8"), f"{timestamp}.".encode() + corpo, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(recebido, esperado)
