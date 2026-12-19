# Changelog

## 1.0.0 (2026-12-19)

- Nascimento do beneficio-2027-api no lote de 19/12/2026 (ideia aprovada em
  18/12/2026): valores de 2027 derivados do salário mínimo projetado de
  R$ 1.743,00 (MPO/IBGE, 11/12/2026) em centavos, com fonte, data, vigência
  e validade; teto do INSS declarado como estimativa.
- Calendário de pagamento por final do benefício gerado por algoritmo de
  dias úteis com feriados nacionais declarados.
- API FastAPI com OpenAPI, ETag e cache, rate limit local, erros
  padronizados sem eco, webhook de mudança assinado com HMAC e validação
  anti-replay, auditoria sem dado pessoal.
- Demo calendário de parede no GitHub Pages, identidade própria, estados
  completos, axe e regressão visual em 3 viewports.
- Nascimento completo: cobertura com limiar medido, mutação dirigida com
  break, fuzz, frescor que falha ao vencer, canário A49 plantado.
