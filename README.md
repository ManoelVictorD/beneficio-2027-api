# beneficio-2027-api

![Tela inicial em desktop, baseline visual versionada](tests/visual-baselines/desktop.png)

**Quanto vale o benefício em 2027, e em que dia o pagamento cai?**

O salário mínimo de 2027 foi projetado em **R$ 1.743,00** pelo Ministério do
Planejamento e Orçamento e pelo IBGE em **11/12/2026**. Esse único número muda
o piso do INSS, o BPC, o limite de renda, a contribuição do MEI e o piso do
seguro-desemprego ao mesmo tempo, e o dia do pagamento depende do final do
benefício. Nenhuma resposta pública reunia valor, fonte, data e calendário num
lugar só. Esta API livre faz isso, local e documentada.

Demonstração no navegador (calendário de parede, roda só no seu aparelho):
https://manoelvictord.github.io/beneficio-2027-api/

## Valores de 2027

| Valor | Centavos | Formatado | Natureza |
|---|---:|---|---|
| Salário mínimo de 2027 | 174300 | R$ 1.743,00 | oficial projetado (MPO/IBGE, 11/12/2026) |
| Piso dos benefícios do INSS | 174300 | R$ 1.743,00 | derivado (Constituição, art. 201) |
| Teto dos benefícios do INSS | 935991 | R$ 9.359,91 | **estimativa declarada**, não é oficial |
| BPC/LOAS | 174300 | R$ 1.743,00 | derivado (Lei nº 8.742/1993) |
| Limite de renda per capita do BPC | 43575 | R$ 435,75 | derivado (salário mínimo / 4) |
| Contribuição previdenciária do MEI | 8715 | R$ 87,15 | derivado (salário mínimo x 5%) |
| Piso do seguro-desemprego | 174300 | R$ 1.743,00 | derivado (Lei nº 7.998/1990) |

Dinheiro é sempre **centavo inteiro** nos campos `*_centavos`; o campo
`*_formatado` é só apresentação. Cada valor carrega fórmula, natureza, fonte
com URL, data da fonte, vigência e validade. O teto é estimativa de
planejamento (salário mínimo x 5,37, razão histórica declarada): o valor
oficial sai por portaria anual a partir do INPC, não do salário mínimo.

## Calendário de pagamento

Benefício de até um salário mínimo, pelo último dígito do número do benefício
(sem o dígito verificador):

- finais **1 a 5**: cinco últimos dias úteis da competência, nessa ordem;
- finais **6 a 9 e 0**: cinco primeiros dias úteis do mês seguinte.

A data é **gerada por algoritmo** de dias úteis com feriados nacionais
declarados (incluindo Carnaval e Corpus Christi como pontos facultativos
bancários), nunca copiada de tabela sem regra. Exemplo: final 1, competência
janeiro de 2027, pagamento em **25/01/2027** (segunda-feira).

## Como rodar

```bash
pip install -r requirements.txt
python -m beneficio_2027_api valores
python -m beneficio_2027_api calendario --final 1 --ano 2027 --mes 1
python -m beneficio_2027_api servidor --porta 8000
```

## Endpoints

| Rota | O que devolve |
|---|---|
| `GET /v1/valores?ano=2027` | todos os valores com fonte, data, vigência e validade |
| `GET /v1/valores/bpc` | um valor pelo id |
| `GET /v1/calendario?final=1&ano=2027&mes=1` | dia do pagamento da competência |
| `GET /v1/calendario/ano?final=1&ano=2027` | os 12 meses do ano |
| `GET /v1/fontes` | fontes embarcadas com URL e data |
| `GET /v1/metodologia` | método, naturezas, calendário e limites |
| `POST /v1/webhook/mudanca` | eventos de vigência e revisão assinados (HMAC) |
| `POST /v1/webhook/validar` | valida `X-Beneficio-Assinatura` |
| `GET /openapi.json` | contrato OpenAPI (só em desenvolvimento) |
| `GET /health` | saúde do processo |

Exemplo:

```bash
curl "http://127.0.0.1:8000/v1/calendario?final=1&ano=2027&mes=1"
```

```json
{
  "final_beneficio": 1,
  "competencia": "2027-01",
  "data_pagamento": "2027-01-25",
  "data_pagamento_formatada": "25/01/2027",
  "dia_semana": "segunda-feira",
  "regra": "cinco últimos dias úteis da competência"
}
```

Erros são padronizados: `{"erro": {"codigo": "parametros_invalidos",
"mensagem": "..."}, "detail": "..."}`, sem eco da entrada. GET público usa
cache com ETag forte (304 em `If-None-Match`). Rate limit local por IP,
headers de segurança e auditoria JSON sem dado pessoal.

## Webhook de mudança

`POST /v1/webhook/mudanca` monta os eventos de vigência e de revisão de cada
valor (30, 7, 1 e 0 dias antes), cada um com corpo canônico e assinatura
HMAC-SHA256 para o cabeçalho `X-Beneficio-Assinatura`
(`t=<unix>,v1=<hmac>` sobre `t.corpo`, tolerância de 5 minutos contra
replay). A API não chama URL de terceiro: quem integra agenda o disparo.
Sem `BENEFICIO_WEBHOOK_SECRET` configurado a rota recusa (503); em produção,
sem chave e sem segredo a API nem sobe.

## Configuração

Variáveis em `.env.example`: `BENEFICIO_ENV`, `BENEFICIO_API_KEY`,
`BENEFICIO_WEBHOOK_SECRET`, `BENEFICIO_RATE_LIMIT_PER_MINUTE`,
`BENEFICIO_MAX_BODY_BYTES`, `BENEFICIO_DOCS`. Segredo nunca no código.

## Frescor dos dados

Os dados têm validade curta (30 dias a partir de 19/12/2026) porque o salário
mínimo ainda é projeção sem decreto na coleta: `scripts/frescor_check.py`
falha no CI quando a validade vence, forçando a conferência do decreto e da
portaria do teto. Valor vencido nunca é exibido como atual em silêncio.

## Aviso

Conteúdo educativo com fonte e data. Não é aconselhamento jurídico e não
substitui o decreto do salário mínimo, a portaria do teto nem o calendário
oficial do INSS. Nenhum dado pessoal é pedido nem gravado: o calendário usa
só o dígito final, nunca o número completo do benefício.

## Segurança e qualidade

Threat model em `THREAT-MODEL.md`, matriz de testes em
`docs/MATRIZ-TESTES.md`, design em `docs/DESIGN.md`, auditoria de nascimento
em `docs/AUDITORIA-NASCIMENTO.md`. CI bloqueante com testes, cobertura com
limiar, mutação dirigida, axe, regressão visual em 3 viewports, console
silencioso, CodeQL, Semgrep, Trivy, Gitleaks, TruffleHog, pip-audit,
Scorecard, zizmor, SBOM e ZAP.

Token de detecção (canário A49), plantado em 19/12/2026. Nunca acesse: o
acesso dispara o alarme.
https://canarytokens.com/static/about/gnp7v1l8364h96h2d5hjl102u/post.jsp

## Licença

MIT. Veja `LICENSE`.
