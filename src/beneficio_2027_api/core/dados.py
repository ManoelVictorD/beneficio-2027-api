"""Dados embarcados dos valores de 2027 (``data/valores-2027.json``).

Cada valor carrega fórmula, natureza, fonte, vigência e validade; cada
fonte carrega URL https e data. Editar o JSON atualiza a base sem tocar
no código; a versão dos dados vai em toda resposta. A leitura usa
descritor aberto + fstat (sem TOCTOU entre conferir e ler o arquivo).
"""

from __future__ import annotations

import json
import os
import stat
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

_CACHE: dict[str, Any] | None = None
_TAMANHO_MAXIMO = 1_048_576
NATUREZAS = frozenset({"oficial_projetado", "derivado", "estimativa"})


def _caminho_dados() -> Path:
    explicito = os.environ.get("BENEFICIO_DADOS", "").strip()
    if explicito:
        return Path(explicito)
    return Path(__file__).resolve().parents[3] / "data" / "valores-2027.json"


def _ler_sem_toctou(caminho: Path) -> bytes:
    fd = os.open(caminho, os.O_RDONLY)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > _TAMANHO_MAXIMO:
            raise ValueError("arquivo de dados inválido ou grande demais")
        partes: list[bytes] = []
        restante = info.st_size
        while restante > 0:
            pedaco = os.read(fd, min(65_536, restante))
            if not pedaco:
                break
            partes.append(pedaco)
            restante -= len(pedaco)
        return b"".join(partes)
    finally:
        os.close(fd)


def _validar_fonte(fonte: Any) -> None:
    if not isinstance(fonte, dict):
        raise ValueError("fonte não é um objeto")
    for campo in ("id", "nome", "assunto", "vigencia_desde", "fonte", "data_fonte"):
        if not isinstance(fonte.get(campo), str) or not fonte[campo].strip():
            raise ValueError(f"fonte {fonte.get('id')} sem {campo}")
    urls = [t.strip("()[]<>\"',;") for t in fonte["fonte"].split() if "://" in t]
    if not any(
        (u := urlparse(t)).scheme == "https" and bool(u.hostname) and "." in u.hostname
        for t in urls
    ):
        raise ValueError(f"fonte {fonte['id']} sem URL https")
    date.fromisoformat(fonte["vigencia_desde"])
    date.fromisoformat(fonte["data_fonte"])


def _validar_valor(valor: Any, fontes: set[str]) -> None:
    if not isinstance(valor, dict):
        raise ValueError("valor não é um objeto")
    for campo in ("id", "nome", "formula", "natureza", "fonte_id", "observacao"):
        if not isinstance(valor.get(campo), str) or not valor[campo].strip():
            raise ValueError(f"valor {valor.get('id')} sem {campo}")
    centavos = valor.get("valor_centavos")
    if not isinstance(centavos, int) or isinstance(centavos, bool) or centavos <= 0:
        raise ValueError(f"valor {valor['id']} sem valor_centavos inteiro positivo")
    if valor["natureza"] not in NATUREZAS:
        raise ValueError(f"valor {valor['id']} com natureza desconhecida")
    if valor["fonte_id"] not in fontes:
        raise ValueError(f"valor {valor['id']} sem fonte conhecida")
    inicio = date.fromisoformat(valor["vigencia_desde"])
    fim = date.fromisoformat(valor["validade_ate"])
    if fim < inicio:
        raise ValueError(f"valor {valor['id']} com validade anterior à vigência")


def carregar_dados() -> dict[str, Any]:
    """Lê e valida o arquivo de dados (cache em memória)."""
    global _CACHE
    if _CACHE is None:
        bruto = json.loads(_ler_sem_toctou(_caminho_dados()).decode("utf-8"))
        if not isinstance(bruto, dict):
            raise ValueError("data/valores-2027.json inválido: não é um objeto")
        if not isinstance(bruto.get("fontes"), list) or not bruto["fontes"]:
            raise ValueError("data/valores-2027.json inválido: faltam fontes")
        if not isinstance(bruto.get("valores"), list) or not bruto["valores"]:
            raise ValueError("data/valores-2027.json inválido: faltam valores")
        base = bruto.get("salario_minimo_centavos")
        if not isinstance(base, int) or isinstance(base, bool) or base <= 0:
            raise ValueError("data/valores-2027.json inválido: salario_minimo_centavos")
        vistos: set[str] = set()
        for fonte in bruto["fontes"]:
            _validar_fonte(fonte)
            if fonte["id"] in vistos:
                raise ValueError(f"fonte duplicada: {fonte['id']!r}")
            vistos.add(fonte["id"])
        ids: set[str] = set()
        for valor in bruto["valores"]:
            _validar_valor(valor, vistos)
            if valor["id"] in ids:
                raise ValueError(f"valor duplicado: {valor['id']!r}")
            ids.add(valor["id"])
        _CACHE = bruto
    return _CACHE


def fontes() -> list[dict[str, Any]]:
    return list(carregar_dados()["fontes"])


def buscar_fonte(fonte_id: str) -> dict[str, Any]:
    for fonte in fontes():
        if fonte["id"] == fonte_id:
            return fonte
    raise KeyError(fonte_id)


def valores_brutos() -> list[dict[str, Any]]:
    return list(carregar_dados()["valores"])


def metadados() -> dict[str, Any]:
    dados = carregar_dados()
    return {
        "versao_dados": dados.get("versao_dados"),
        "atualizado_em": dados.get("atualizado_em"),
        "ano": dados.get("ano"),
        "natureza": dados.get("natureza"),
        "fonte_dor": dados.get("fonte_dor"),
        "metodologia_resumo": dados.get("metodologia_resumo"),
        "total_valores": len(valores_brutos()),
        "valores": [v["id"] for v in valores_brutos()],
        "total_fontes": len(fontes()),
        "fontes": [f["id"] for f in fontes()],
    }
