"""CLI do beneficio-2027-api: valores, calendario, fontes e servidor."""

from __future__ import annotations

import argparse
import json
import sys

from .core.dados import fontes, metadados
from .core.valores import (
    EntradaInvalida,
    calendario_ano,
    data_pagamento,
    listar_valores,
    metodologia,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="beneficio-2027-api",
        description="Valores de 2027 e calendário de pagamento do INSS com fonte e data.",
    )
    sub = parser.add_subparsers(dest="comando")
    p_valores = sub.add_parser("valores", help="lista os valores de 2027 em centavos e formatados")
    p_valores.add_argument("--ano", type=int, default=2027)
    p_valores.add_argument("--json", action="store_true", help="saída em JSON")
    sub.add_parser("fontes", help="lista as fontes embarcadas e a data de cada uma")
    sub.add_parser("metodologia", help="metodologia, naturezas, calendário e versão dos dados")
    p_cal = sub.add_parser("calendario", help="data de pagamento por final do benefício")
    p_cal.add_argument("--final", type=int, required=True, help="último dígito, de 0 a 9")
    p_cal.add_argument("--ano", type=int, default=2027)
    p_cal.add_argument(
        "--mes", type=int, default=None, help="competência de 1 a 12; sem mês, o ano todo"
    )
    p_cal.add_argument("--json", action="store_true", help="saída em JSON")
    p_srv = sub.add_parser("servidor", help="sobe a API HTTP")
    p_srv.add_argument("--porta", type=int, default=8000)
    args = parser.parse_args(argv)

    try:
        if args.comando == "valores":
            resultado = listar_valores(args.ano)
            if args.json:
                print(json.dumps(resultado, ensure_ascii=False, indent=2))
            else:
                print(f"Valores de {resultado['ano']} (dados {resultado['versao_dados']})")
                for valor in resultado["valores"]:
                    print(
                        f"  {valor['nome']}: {valor['valor_formatado']} "
                        f"({valor['valor_centavos']} centavos, {valor['natureza']})"
                    )
                print(resultado["aviso"])
            return 0
        if args.comando == "fontes":
            meta = metadados()
            print(f"Base embarcada {meta['versao_dados']} ({meta['atualizado_em']})")
            for fonte in fontes():
                print(f"{fonte['nome']}  fonte de {fonte['data_fonte']}  {fonte['assunto']}")
            return 0
        if args.comando == "metodologia":
            print(json.dumps(metodologia(), ensure_ascii=False, indent=2))
            return 0
        if args.comando == "calendario":
            if args.mes is None:
                resultado_ano = calendario_ano(args.final, args.ano)
                if args.json:
                    print(json.dumps(resultado_ano, ensure_ascii=False, indent=2))
                else:
                    for item in resultado_ano["meses"]:
                        print(
                            f"competência {item['competencia']}: "
                            f"{item['data_pagamento_formatada']} ({item['dia_semana']})"
                        )
                return 0
            resultado = data_pagamento(args.final, args.ano, args.mes)
            if args.json:
                print(json.dumps(resultado, ensure_ascii=False, indent=2))
            else:
                print(
                    f"Final {resultado['final_beneficio']}, competência "
                    f"{resultado['competencia']}: pagamento em "
                    f"{resultado['data_pagamento_formatada']} ({resultado['dia_semana']}), "
                    f"{resultado['regra']}."
                )
                print(resultado["aviso"])
            return 0
    except EntradaInvalida as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
    if args.comando == "servidor":
        import uvicorn

        uvicorn.run(
            "beneficio_2027_api.app:create_app", factory=True, host="127.0.0.1", port=args.porta
        )
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
