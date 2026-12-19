"""Núcleo de valores de 2027 e calendário de pagamento do INSS.

Dinheiro sempre em centavos inteiros, nunca ponto flutuante. Cada valor
devolve fórmula, natureza, fonte, data da fonte, vigência e validade:
estimativa nunca se disfarça de oficial. O calendário é gerado por
algoritmo de dias úteis com feriados nacionais declarados: finais 1 a 5
nos cinco últimos dias úteis da competência, finais 6 a 0 nos cinco
primeiros dias úteis do mês seguinte.
"""

from __future__ import annotations

import calendar as _calendar
from datetime import date, timedelta
from functools import lru_cache
from typing import Any

from .dados import buscar_fonte, carregar_dados, fontes, metadados, valores_brutos

AVISO = (
    "Conteúdo educativo com fonte e data. Não é aconselhamento jurídico e "
    "não substitui o decreto do salário mínimo, a portaria do teto nem o "
    "calendário oficial do INSS. Confira o valor no canal oficial antes de "
    "decidir. Nenhum dado pessoal é pedido nem gravado."
)
ANO_VALORES = 2027
ANO_MINIMO_CALENDARIO = 2020
ANO_MAXIMO_CALENDARIO = 2035
RAZAO_TETO_ESTIMATIVA_CENTESIMOS = 537


class EntradaInvalida(ValueError):
    """Entrada fora do domínio: a API traduz para 422 sem eco."""


def formatar_reais(centavos: int) -> str:
    """174300 vira 'R$ 1.743,00' sem ponto flutuante."""
    if not isinstance(centavos, int) or isinstance(centavos, bool) or centavos < 0:
        raise EntradaInvalida("centavos deve ser inteiro maior ou igual a zero")
    reais, resto = divmod(centavos, 100)
    inteiro = f"{reais:,}".replace(",", ".")
    return f"R$ {inteiro},{resto:02d}"


def _enriquecer(valor: dict[str, Any]) -> dict[str, Any]:
    fonte = buscar_fonte(valor["fonte_id"])
    return {
        **valor,
        "valor_formatado": formatar_reais(valor["valor_centavos"]),
        "fonte": fonte["nome"],
        "fonte_url": fonte["fonte"],
        "data_fonte": fonte["data_fonte"],
    }


def conferir_formulas() -> None:
    """Os derivados têm que fechar com a base, centavo a centavo."""
    base = carregar_dados()["salario_minimo_centavos"]
    esperado = {
        "salario-minimo": base,
        "piso-inss": base,
        "teto-inss": base * RAZAO_TETO_ESTIMATIVA_CENTESIMOS // 100,
        "bpc": base,
        "limite-renda-bpc": base // 4,
        "mei-inss": base * 5 // 100,
        "seguro-desemprego-piso": base,
    }
    for valor in valores_brutos():
        if esperado.get(valor["id"]) != valor["valor_centavos"]:
            raise ValueError(f"fórmula não fecha para {valor['id']}")


def listar_valores(ano: int = ANO_VALORES) -> dict[str, Any]:
    if ano != ANO_VALORES:
        raise EntradaInvalida(f"valores disponíveis só para {ANO_VALORES}")
    conferir_formulas()
    meta = metadados()
    return {
        "ano": ano,
        "salario_minimo_centavos": carregar_dados()["salario_minimo_centavos"],
        "salario_minimo_formatado": formatar_reais(carregar_dados()["salario_minimo_centavos"]),
        "valores": [_enriquecer(v) for v in valores_brutos()],
        "versao_dados": meta["versao_dados"],
        "atualizado_em": meta["atualizado_em"],
        "natureza": meta["natureza"],
        "aviso": AVISO,
    }


def buscar_valor(valor_id: str) -> dict[str, Any]:
    if not isinstance(valor_id, str) or not valor_id.strip():
        raise EntradaInvalida("informe o id do valor")
    for valor in valores_brutos():
        if valor["id"] == valor_id.strip().lower():
            meta = metadados()
            return {
                "valor": _enriquecer(valor),
                "versao_dados": meta["versao_dados"],
                "aviso": AVISO,
            }
    raise EntradaInvalida("valor não encontrado; veja GET /v1/valores")


def listar_fontes() -> dict[str, Any]:
    meta = metadados()
    return {"fontes": fontes(), "versao_dados": meta["versao_dados"], "aviso": AVISO}


def _pascoa(ano: int) -> date:
    """Computus gregoriano: domingo de Páscoa do ano."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    letra_l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * letra_l) // 451
    mes = (h + letra_l - 7 * m + 114) // 31
    dia = ((h + letra_l - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


@lru_cache(maxsize=32)
def _feriados_cache(ano: int) -> tuple[tuple[str, str, str], ...]:
    """Feriados nacionais declarados, incluindo pontos facultativos
    bancários que o calendário de pagamento respeita (Carnaval e
    Corpus Christi). Feriado estadual ou municipal não entra."""
    _validar_ano(ano)
    pascoa = _pascoa(ano)
    fixos = [
        (1, 1, "Confraternização Universal"),
        (4, 21, "Tiradentes"),
        (5, 1, "Dia do Trabalhador"),
        (9, 7, "Independência"),
        (10, 12, "Nossa Senhora Aparecida"),
        (11, 2, "Finados"),
        (11, 15, "Proclamação da República"),
        (11, 20, "Consciência Negra"),
        (12, 25, "Natal"),
    ]
    lista = [
        {"data": date(ano, mes, dia).isoformat(), "nome": nome, "tipo": "feriado nacional"}
        for mes, dia, nome in fixos
    ]
    moveis = [
        (pascoa - timedelta(days=48), "Carnaval (segunda-feira)", "ponto facultativo bancário"),
        (pascoa - timedelta(days=47), "Carnaval (terça-feira)", "ponto facultativo bancário"),
        (pascoa - timedelta(days=2), "Sexta-feira Santa", "feriado nacional"),
        (pascoa + timedelta(days=60), "Corpus Christi", "ponto facultativo bancário"),
    ]
    lista += [
        {"data": d.isoformat(), "nome": nome, "tipo": tipo}
        for d, nome, tipo in moveis
        if d.year == ano
    ]
    lista.sort(key=lambda item: item["data"])
    return tuple((item["data"], item["nome"], item["tipo"]) for item in lista)


def feriados(ano: int) -> list[dict[str, str]]:
    """Feriados nacionais declarados do ano (cópia, cache interno)."""
    return [{"data": data, "nome": nome, "tipo": tipo} for data, nome, tipo in _feriados_cache(ano)]


def _validar_ano(ano: int) -> None:
    if not isinstance(ano, int) or isinstance(ano, bool):
        raise EntradaInvalida("ano deve ser um número inteiro")
    if not ANO_MINIMO_CALENDARIO <= ano <= ANO_MAXIMO_CALENDARIO:
        raise EntradaInvalida(
            f"ano fora do intervalo suportado ({ANO_MINIMO_CALENDARIO} a {ANO_MAXIMO_CALENDARIO})"
        )


def _validar_final(final: int) -> None:
    if not isinstance(final, int) or isinstance(final, bool) or not 0 <= final <= 9:
        raise EntradaInvalida("final deve ser um dígito de 0 a 9")


def _validar_mes(mes: int) -> None:
    if not isinstance(mes, int) or isinstance(mes, bool) or not 1 <= mes <= 12:
        raise EntradaInvalida("mes deve ser de 1 a 12")


def eh_dia_util(dia: date, feriados_set: set[date]) -> bool:
    return dia.weekday() < 5 and dia not in feriados_set


def _feriados_set(ano: int) -> set[date]:
    return {date.fromisoformat(f["data"]) for f in feriados(ano)}


def dias_uteis_do_mes(ano: int, mes: int) -> list[date]:
    _validar_ano(ano)
    _validar_mes(mes)
    feriados_set = _feriados_set(ano)
    total = _calendar.monthrange(ano, mes)[1]
    return [
        dia
        for dia in (date(ano, mes, n) for n in range(1, total + 1))
        if eh_dia_util(dia, feriados_set)
    ]


def ultimos_dias_uteis(ano: int, mes: int, quantidade: int = 5) -> list[date]:
    uteis = dias_uteis_do_mes(ano, mes)
    if len(uteis) < quantidade:
        raise EntradaInvalida("mês sem dias úteis suficientes")
    return uteis[-quantidade:]


def primeiros_dias_uteis(ano: int, mes: int, quantidade: int = 5) -> list[date]:
    uteis = dias_uteis_do_mes(ano, mes)
    if len(uteis) < quantidade:
        raise EntradaInvalida("mês sem dias úteis suficientes")
    return uteis[:quantidade]


def data_pagamento(final: int, ano: int, mes: int) -> dict[str, Any]:
    """Data de pagamento da competência (ano/mês) para o final dado.

    Finais 1 a 5: cinco últimos dias úteis da competência, na ordem.
    Finais 6 a 9 e 0: cinco primeiros dias úteis do mês seguinte.
    Vale para benefício de até um salário mínimo.
    """
    _validar_final(final)
    _validar_ano(ano)
    _validar_mes(mes)
    if 1 <= final <= 5:
        pagamento = ultimos_dias_uteis(ano, mes)[final - 1]
        regra = "cinco últimos dias úteis da competência"
        posicao = final
    else:
        ano_seguinte, mes_seguinte = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
        posicao = final - 5 if final >= 6 else 5
        pagamento = primeiros_dias_uteis(ano_seguinte, mes_seguinte)[posicao - 1]
        regra = "cinco primeiros dias úteis do mês seguinte"
    fonte = buscar_fonte("calendario-inss")
    return {
        "final_beneficio": final,
        "competencia": f"{ano:04d}-{mes:02d}",
        "data_pagamento": pagamento.isoformat(),
        "data_pagamento_formatada": pagamento.strftime("%d/%m/%Y"),
        "dia_semana": [
            "segunda-feira",
            "terça-feira",
            "quarta-feira",
            "quinta-feira",
            "sexta-feira",
            "sábado",
            "domingo",
        ][pagamento.weekday()],
        "regra": regra,
        "posicao_na_regra": posicao,
        "faixa": "benefício de até um salário mínimo",
        "feriados_considerados": feriados(ano)
        + (feriados(ano + 1) if mes == 12 and ano < ANO_MAXIMO_CALENDARIO else []),
        "fonte": fonte["nome"],
        "fonte_url": fonte["fonte"],
        "data_fonte": fonte["data_fonte"],
        "versao_dados": metadados()["versao_dados"],
        "aviso": AVISO,
    }


def calendario_ano(final: int, ano: int) -> dict[str, Any]:
    _validar_final(final)
    _validar_ano(ano)
    meses = [data_pagamento(final, ano, mes) for mes in range(1, 13)]
    for item in meses:
        item.pop("feriados_considerados", None)
    return {
        "final_beneficio": final,
        "ano": ano,
        "meses": meses,
        "feriados_considerados": feriados(ano),
        "versao_dados": metadados()["versao_dados"],
        "aviso": AVISO,
    }


def metodologia() -> dict[str, Any]:
    meta = metadados()
    return {
        "metodologia": meta["metodologia_resumo"],
        "natureza": meta["natureza"],
        "fonte_dor": meta["fonte_dor"],
        "dinheiro": "centavos inteiros em todo campo *_centavos; *_formatado é só apresentação",
        "naturezas": {
            "oficial_projetado": "valor divulgado por órgão oficial, decreto ainda pendente",
            "derivado": "fórmula legal aplicada sobre o salário mínimo, fecha em centavos",
            "estimativa": "projeção declarada para planejamento, nunca valor oficial",
        },
        "calendario": (
            "algoritmo de dias úteis (segunda a sexta, fora feriados nacionais "
            "declarados e pontos facultativos bancários de Carnaval e Corpus "
            "Christi); finais 1 a 5 nos cinco últimos dias úteis da competência, "
            "finais 6 a 0 nos cinco primeiros dias úteis do mês seguinte"
        ),
        "limites": (
            "não calcula benefício individual, não usa número de benefício "
            "completo, não substitui decreto, portaria nem calendário oficial"
        ),
        "versao_dados": meta["versao_dados"],
        "atualizado_em": meta["atualizado_em"],
        "aviso": AVISO,
    }
