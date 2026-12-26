# SLO

- Disponibilidade dá demo no Pages: monitoramento horario (uptime.yml) com
  issue automática em falha.
- Latência local: budget p95 do núcleo e dá API em `scripts/perf_budget.py`,
  reprova o CI ao estourar; k6 em `tests/carga.k6.js` com p95 menor que
  500ms e erro menor que 1 por cento.
- Frescor: dado dentro da validade de 30 dias ou CI vermelho, sem exceção.
- Erro: respostas 5xx sao defeito; erro do cliente e 422 padronizado.

## Quando chamar uma pessoa (ESP-20, 2026-12-26)

Chama pessoa a API ou a demonstração fora do ar na sonda horária e,
principalmente, valor de 2027 divergente da fonte oficial: quem consulta
calendário de benefício planeja o mês com esse número, e a ação é corrigir
o dado versionado e republicar. Webhook recusado por assinatura inválida
não chama ninguém, pois é a proteção funcionando; repetição em massa do
mesmo erro vira investigação de abuso, não plantão. Latência acima do
orçamento no CI bloqueia release sem acordar pessoa, porque ainda não
atingiu quem usa.
