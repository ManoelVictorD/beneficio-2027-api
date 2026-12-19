# SLO

- Disponibilidade dá demo no Pages: monitoramento horario (uptime.yml) com
  issue automática em falha.
- Latência local: budget p95 do núcleo e dá API em `scripts/perf_budget.py`,
  reprova o CI ao estourar; k6 em `tests/carga.k6.js` com p95 menor que
  500ms e erro menor que 1 por cento.
- Frescor: dado dentro da validade de 30 dias ou CI vermelho, sem exceção.
- Erro: respostas 5xx sao defeito; erro do cliente e 422 padronizado.
