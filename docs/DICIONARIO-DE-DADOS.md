# Dicionário de dados

Fonte unica: `data/valores-2027.json` (versão em `versao_dados`).

| Campo | Tipo | Significado |
|---|---|---|
| salario_minimo_centavos | inteiro | base de 2027 em centavos (174300) |
| valores[].id | texto kebab | identificador estável do valor |
| valores[].valor_centavos | inteiro positivo | valor em centavos, nunca float |
| valores[].fórmula | texto | como o valor deriva da base |
| valores[].natureza | oficial_projetado, derivado ou estimativa | grau de oficialidade declarado |
| valores[].fonte_id | texto | aponta para fontes[] |
| valores[].vigencia_desde / validade_ate | data ISO | janela de validade do registro |
| fontes[].nome / assunto | texto | norma ou órgão e o que ele sustenta |
| fontes[].fonte | texto com URL https | fonte conferivel |
| fontes[].data_fonte | data ISO | data da fonte ou da coleta |
| final_beneficio | inteiro 0 a 9 | último digito sem o verificador |
| competencia | AAAA-MM | mês de referência do pagamento |
| data_pagamento | data ISO | dia gerado pelo algoritmo de dias úteis |

Frescor: `data/frescor.json` com atualizado_em, validade_dias, fonte e
natureza; vencido falha no CI.
