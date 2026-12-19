# ADR 0001: decisões do nascimento

Data: 2026-12-19. Estado: aceito.

1. Dinheiro em centavos inteiros em todo campo, formatado só na apresentação:
   float para valor e defeito.
2. Natureza declarada por valor (oficial projetado, derivado, estimativa):
   projeção e estimativa nunca se disfarcam de oficial.
3. Calendário gerado por algoritmo de dias úteis com feriados declarados,
   não tabela copiada: regra auditável e testável em qualquer ano.
4. Webhook sem chamada a terceiro: a API devolve evento assinado e o
   integrador agenda; SSRF fora por desenho.
5. Frescor curto de 30 dias enquanto o salário mínimo e projeção sem
   decreto: vencido falha alto.
6. Demo estática espelhando o núcleo, travada por teste de contrato de
   centavos: vitrine testável sem servidor e sem dado pessoal.
