# Arquitetura

Núcleo puro sem I/O de rede, API fina, CLI e demo consumindo o mesmo núcleo.

- `src/beneficio_2027_api/core/dados.py`: leitura validada de
  `data/valores-2027.json` (descritor + fstat, sem TOCTOU), fontes e valores.
- `core/valores.py`: fórmulas em centavos, naturezas, feriados com computus,
  dias úteis, calendário por final, metodologia.
- `core/webhook.py`: eventos de vigência e revisao, HMAC-SHA256, validação
  anti-replay.
- `app.py`: FastAPI, rate limit token bucket O(1) com transbordo, teto de
  corpo em fluxo, ETag e cache, erros padronizados, headers, auditoria e
  métricas sem dado pessoal, gzip, request-id.
- `cli.py`: valores, calendário, fontes, metodologia, servidor.
- `demo/`: calendário de parede estático que espelha o núcleo no navegador
  (mesmos centavos e mesmo algoritmo, travado por teste de contrato).
- `data/frescor.json`: validade de 30 dias que falha no CI ao vencer.

Contrato versionado em `/v1` + OpenAPI. Sem banco, sem fila, sem chamada a
terceiro: escalar e rodar mais processos atras de proxy com rate limit
próprio (o limite local e por processo, documentado no código).
