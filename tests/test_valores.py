"""Unidade: valores, fórmulas, calendário, feriados e webhook."""

from datetime import date

import pytest

from beneficio_2027_api.core.dados import valores_brutos
from beneficio_2027_api.core.valores import (
    EntradaInvalida,
    buscar_valor,
    calendario_ano,
    data_pagamento,
    dias_uteis_do_mes,
    feriados,
    formatar_reais,
    listar_fontes,
    listar_valores,
    metodologia,
    primeiros_dias_uteis,
    ultimos_dias_uteis,
)
from beneficio_2027_api.core.webhook import assinar, montar_eventos, serializar, validar_assinatura


def _por_id(resultado):
    return {v["id"]: v for v in resultado["valores"]}


def test_salario_minimo_projetado_com_fonte_e_data():
    valores = _por_id(listar_valores(2027))
    salario = valores["salario-minimo"]
    assert salario["valor_centavos"] == 174300
    assert salario["valor_formatado"] == "R$ 1.743,00"
    assert salario["natureza"] == "oficial_projetado"
    assert salario["data_fonte"] == "2026-12-11"
    assert "https://" in salario["fonte_url"]
    assert salario["vigencia_desde"] == "2027-01-01"
    assert salario["validade_ate"] == "2027-12-31"


def test_piso_bpc_e_seguro_iguais_ao_minimo():
    valores = _por_id(listar_valores())
    for id_ in ("piso-inss", "bpc", "seguro-desemprego-piso"):
        assert valores[id_]["valor_centavos"] == 174300
        assert valores[id_]["natureza"] == "derivado"


def test_limite_renda_bpc_um_quarto():
    valores = _por_id(listar_valores())
    assert valores["limite-renda-bpc"]["valor_centavos"] == 174300 // 4 == 43575
    assert valores["limite-renda-bpc"]["valor_formatado"] == "R$ 435,75"


def test_mei_cinco_por_cento():
    valores = _por_id(listar_valores())
    assert valores["mei-inss"]["valor_centavos"] == 8715
    assert valores["mei-inss"]["valor_formatado"] == "R$ 87,15"


def test_teto_declarado_como_estimativa():
    teto = _por_id(listar_valores())["teto-inss"]
    assert teto["natureza"] == "estimativa"
    assert teto["valor_centavos"] == 935991
    assert "não é valor oficial" in teto["observacao"]


def test_todos_valores_com_fonte_data_vigencia_validade():
    for valor in listar_valores()["valores"]:
        assert valor["fonte"] and valor["data_fonte"]
        assert valor["vigencia_desde"] and valor["validade_ate"]
        assert isinstance(valor["valor_centavos"], int)


def test_ano_sem_valores_recusado():
    for ano in (2026, 2028, 0, -1):
        with pytest.raises(EntradaInvalida):
            listar_valores(ano)


def test_buscar_valor_e_inexistente():
    assert buscar_valor("bpc")["valor"]["valor_centavos"] == 174300
    assert buscar_valor(" BPC ")["valor"]["id"] == "bpc"
    with pytest.raises(EntradaInvalida):
        buscar_valor("inexistente")
    with pytest.raises(EntradaInvalida):
        buscar_valor("")


def test_formatar_reais_sem_float():
    assert formatar_reais(0) == "R$ 0,00"
    assert formatar_reais(5) == "R$ 0,05"
    assert formatar_reais(100000) == "R$ 1.000,00"
    assert formatar_reais(123456789) == "R$ 1.234.567,89"
    for invalido in (-1, 1.5, True, "174300"):
        with pytest.raises(EntradaInvalida):
            formatar_reais(invalido)  # type: ignore[arg-type]


def test_feriados_2027_declarados():
    lista = {f["data"]: f for f in feriados(2027)}
    assert lista["2027-01-01"]["nome"] == "Confraternização Universal"
    assert lista["2027-12-25"]["nome"] == "Natal"
    assert lista["2027-11-20"]["nome"] == "Consciência Negra"
    # Páscoa 2027: 28/03; Sexta-feira Santa 26/03, Carnaval 08 e 09/02,
    # Corpus Christi 27/05.
    assert "2027-03-26" in lista
    assert "2027-02-08" in lista and "2027-02-09" in lista
    assert "2027-05-27" in lista
    assert all(f["tipo"] for f in lista.values())


def test_dias_uteis_excluem_fim_de_semana_e_feriado():
    uteis = dias_uteis_do_mes(2027, 1)
    assert date(2027, 1, 1) not in uteis  # feriado
    assert date(2027, 1, 2) not in uteis  # sábado
    assert date(2027, 1, 4) in uteis  # segunda
    assert all(d.weekday() < 5 for d in uteis)


def test_calendario_finais_um_a_cinco():
    # Janeiro/2027: últimos dias úteis 25, 26, 27, 28, 29 (30 e 31 são
    # sábado e domingo).
    esperado = {1: "2027-01-25", 2: "2027-01-26", 3: "2027-01-27", 4: "2027-01-28", 5: "2027-01-29"}
    for final, data_esperada in esperado.items():
        resultado = data_pagamento(final, 2027, 1)
        assert resultado["data_pagamento"] == data_esperada
        assert resultado["regra"] == "cinco últimos dias úteis da competência"
        assert resultado["posicao_na_regra"] == final


def test_calendario_finais_seis_a_zero_mes_seguinte():
    # Fevereiro/2027: Carnaval 08 e 09/02 fora; primeiros úteis
    # 01, 02, 03, 04, 05.
    esperado = {6: "2027-02-01", 7: "2027-02-02", 8: "2027-02-03", 9: "2027-02-04", 0: "2027-02-05"}
    for final, data_esperada in esperado.items():
        resultado = data_pagamento(final, 2027, 1)
        assert resultado["data_pagamento"] == data_esperada
        assert "mês seguinte" in resultado["regra"]


def test_calendario_dezembro_final_zero_vira_janeiro():
    resultado = data_pagamento(0, 2027, 12)
    assert resultado["data_pagamento"].startswith("2028-01-")
    assert resultado["competencia"] == "2027-12"


def test_calendario_feriado_empurra_dia_util():
    # Competência fevereiro/2027, finais 6 a 0 pagam em março; a
    # Sexta-feira Santa (26/03) não pode ser dia de pagamento de
    # competência alguma: nenhum final cai nela.
    for final in range(10):
        for mes in range(1, 13):
            assert data_pagamento(final, 2027, mes)["data_pagamento"] != "2027-03-26"


def test_calendario_ano_doze_meses_em_ordem():
    resultado = calendario_ano(1, 2027)
    assert len(resultado["meses"]) == 12
    competencias = [m["competencia"] for m in resultado["meses"]]
    assert competencias == sorted(competencias)
    assert resultado["feriados_considerados"]


def test_ultimos_e_primeiros_dias_uteis():
    assert ultimos_dias_uteis(2027, 1)[0] == date(2027, 1, 25)
    assert primeiros_dias_uteis(2027, 2)[-1] == date(2027, 2, 5)


@pytest.mark.parametrize(
    "final,ano,mes",
    [
        (10, 2027, 1),
        (-1, 2027, 1),
        (True, 2027, 1),
        (1, 2019, 1),
        (1, 2036, 1),
        (1, 2027, 0),
        (1, 2027, 13),
        ("1", 2027, 1),
    ],
)
def test_calendario_entrada_invalida(final, ano, mes):
    with pytest.raises(EntradaInvalida):
        data_pagamento(final, ano, mes)


def test_metodologia_e_fontes():
    metodo = metodologia()
    assert "centavos" in metodo["dinheiro"]
    assert set(metodo["naturezas"]) == {"oficial_projetado", "derivado", "estimativa"}
    fontes = listar_fontes()["fontes"]
    assert len(fontes) >= 7
    assert all("https://" in f["fonte"] for f in fontes)


def test_webhook_eventos_e_assinatura():
    eventos = montar_eventos(valores_brutos(), date(2026, 12, 19))
    assert eventos
    marcos = {e["dias_para_o_evento"] for e in eventos}
    assert marcos <= {30, 7, 1, 0}
    assert any(e["dias_para_o_evento"] == 0 for e in eventos)
    assert all(e["idempotencia"] for e in eventos)
    evento = eventos[0]
    cabecalho = assinar(evento, "segredo-teste", 1_800_000_000)
    corpo = serializar(evento)
    assert validar_assinatura(corpo, cabecalho, "segredo-teste", 1_800_000_100)
    assert not validar_assinatura(corpo, cabecalho, "segredo-teste", 1_800_001_000)
    assert not validar_assinatura(corpo + b"x", cabecalho, "segredo-teste", 1_800_000_100)
    assert not validar_assinatura(corpo, cabecalho, "outro", 1_800_000_100)
    assert not validar_assinatura(corpo, "lixo", "segredo-teste", 1_800_000_100)
    assert not validar_assinatura(corpo, "", "segredo-teste", 1_800_000_100)


def test_webhook_sem_eventos_passados():
    eventos = montar_eventos(valores_brutos(), date(2028, 6, 1))
    assert eventos == []


def test_performance_nucleo():
    import time

    tempos = []
    for _ in range(200):
        inicio = time.perf_counter()
        listar_valores(2027)
        data_pagamento(7, 2027, 2)
        tempos.append((time.perf_counter() - inicio) * 1000)
    tempos.sort()
    assert tempos[int(len(tempos) * 0.95)] < 50


def test_conferir_formulas_divergente(monkeypatch):
    from beneficio_2027_api.core import valores as modulo

    original = modulo.valores_brutos
    monkeypatch.setattr(
        modulo,
        "valores_brutos",
        lambda: [{**v, "valor_centavos": 1} if v["id"] == "bpc" else v for v in original()],
    )
    with pytest.raises(ValueError):
        modulo.conferir_formulas()


def test_dias_uteis_insuficientes(monkeypatch):
    from beneficio_2027_api.core import valores as modulo

    monkeypatch.setattr(modulo, "dias_uteis_do_mes", lambda ano, mes: [])
    with pytest.raises(EntradaInvalida):
        modulo.ultimos_dias_uteis(2027, 1)
    with pytest.raises(EntradaInvalida):
        modulo.primeiros_dias_uteis(2027, 1)


def test_validar_ano_tipo():
    with pytest.raises(EntradaInvalida):
        feriados("2027")  # type: ignore[arg-type]
