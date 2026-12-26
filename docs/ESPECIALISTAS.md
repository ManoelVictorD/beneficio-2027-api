# Especialistas por disciplina: beneficio-2027-api (A110)

Camada adicional aos 9 auditores AUD-01 a AUD-09 e à auditoria mecânica:
nenhum substitui o outro. Veredito ESP-01 a ESP-21 no nascimento
(19/12/2026), com referência, decisão e evidência; departamento sem
superfície é N/A justificado, nunca pulado. O SHA do HEAD conferido está no
relatório do lote.

| ID | Departamento | Veredito | Referência, decisão e evidência |
|---|---|---|---|
| ESP-01 | Produto e requisitos | PASSA | docs/PRODUTO.md com dor, persona, tarefa, aceite, métrica e limites; ideia aprovada em 18/12/2026 |
| ESP-02 | Arquitetura de software | PASSA | núcleo puro, API fina, CLI e demo no mesmo núcleo; docs/architecture.md e ADR 0001 |
| ESP-03 | UX, UI e design system | PASSA | calendário de parede com tokens versionados, docs/DESIGN.md, grade do mês com pagamento rotulado |
| ESP-04 | Front-end | PASSA | demo textContent, CSP, estados completos, console zero, sem recurso externo |
| ESP-05 | Back-end e API | PASSA | OpenAPI, validação estrita, ETag, rate limit, HMAC anti-replay, fail-closed, métricas e request-id |
| ESP-06 | Dados e BI | PASSA | data/valores-2027.json com fonte e data por valor, dicionário de dados, frescor que falha |
| ESP-07 | Mobile | PASSA | responsivo 390x844 olhado, alvo de 44px, safe-area; PWA N/A justificado em docs/MOBILE.md |
| ESP-08 | Desktop | N/A | sem app desktop: superfície inexistente |
| ESP-09 | IoT e embarcado | N/A | sem firmware nem hardware: superfície inexistente |
| ESP-10 | Cloud, DevOps e SRE | PASSA | CI bloqueante, Pages com gate, uptime, contêiner Alpine por digest sem privilégio e read-only, custo zero |
| ESP-11 | Segurança ofensiva | PASSA | testes adversariais HTTP, fuzz, corpo gigante, replay, rotação de IP no rate limit |
| ESP-12 | Segurança defensiva e AppSec | PASSA | CSP e headers, HMAC em tempo constante, actions por SHA com lock, Scorecard, SBOM, Trivy, zizmor, canário A49 |
| ESP-13 | Privacidade, LGPD e governança de IA Aplicada | PASSA | zero dado pessoal, só dígito final, auditoria sem query, corpo ou IP; PRIVACY.md |
| ESP-14 | QA e testes em todas as camadas | PASSA | unidade, integração, contrato, adversarial, fuzz, snapshot, mutação com break, cobertura com limiar, axe e visual |
| ESP-15 | Performance | PASSA | budget p95 executável do núcleo, da API e da demo; k6 com limiar; rate limit O(1) |
| ESP-16 | Acessibilidade | PASSA | axe 0 critical/serious, skip link, foco visível, teclado-check, contraste AA, reduced-motion |
| ESP-17 | Código limpo e higiene | PASSA | ruff, format-check e mypy reais no CI, editorconfig, núcleo sem I/O de rede |
| ESP-18 | Documentação e DX | PASSA | README com exemplo real, matriz, threat model, dicionário, .env.example, CONTRIBUTING e SUPPORT |
| ESP-19 | Release e supply chain | PASSA | dependências pinadas com lock, SBOM, actions por SHA, imagem por digest, Dependabot com cooldown |
| ESP-20 | Observabilidade e incidente | PASSA | log JSON sem dado pessoal, /health, /metrics, SLO, rollback e resposta a incidente |
| ESP-21 | Dados, ML e IA | N/A | sem modelo, ML ou IA própria: superfície inexistente |

## Segurança exaustiva por classe

| Classe | Estado | Prevenção, detecção, teste e evidência |
|---|---|---|
| Web (XSS, CSRF, CSP, clickjacking, storage) | aplicado e verificado | textContent, CSP, frame-buster, sem storage de dado; testes de demo e ZAP no CI |
| API (auth, injeção, SSRF, rate limit, webhook, replay) | aplicado e verificado | validação estrita, sem chamada a terceiro, token bucket, HMAC anti-replay; testes adversariais |
| Desktop, jogos, IoT, IA e MCP | N/A | superfície inexistente neste repo |
| Dados (frescor forjado, valor sem fonte) | aplicado e verificado | validação de fonte e fórmula em centavos, frescor que falha; testes de dados |
| Cadeia de suprimentos | aplicado e verificado | lock pinado, SBOM, actions por SHA, Gitleaks, TruffleHog, pip-audit, Trivy, Scorecard |
| Transversal (segredos, cripto, log com dado pessoal) | aplicado e verificado | segredo só de ambiente, HMAC SHA-256, auditoria sem query, corpo ou IP |

## Onda G1 2026-12-19: classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: wf-codeql-linguagens: matriz CodeQL com javascript-typescript, python (security-extended, build-mode none, category por linguagem).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

## Passada ESP-18 e ESP-19 de 2026-12-23

- ESP-18 Documentação e DX: PASSA nesta passada. Criado `llms.txt` na raiz com título, resumo coerente com o README e links só para arquivos existentes, conferidos um a um. Índice Diátaxis em `docs/DOCUMENTACAO.md` separando tutorial, guia de tarefa, referência e explicação sobre os documentos que existem, com modo ausente registrado quando for o caso, sem conteúdo inventado.
- ESP-19 Release e supply chain: PASSA nesta passada no recorte conferido. `SECURITY.md` ganhou tabela de versões suportadas verdadeira para a versão real do repo (1.0.0), preservado o canal de reporte já existente. CHANGELOG conferido contra essa versão. Sem docs/RELEASE.md próprio até esta data: lacuna registrada, nenhum guia inventado.

## ESP-15 a ESP-21 (2026-12-26)

- ESP-15 N/A: a demonstração em `demo/index.html` apresenta o calendário
  de valores em tabela e texto; não há imagem de conteúdo raster. A
  captura de baseline visual é prova de teste, não conteúdo da página,
  e não entra em `srcset`.
- ESP-16 PASSA: título descritivo próprio da demonstração, nomeando o
  calendário dos valores de 2027. A API em si não tem página; a única
  vista web é essa, sem roteamento interno.
- ESP-17 PASSA: varredura em Python e JavaScript sem captura vazia no
  código de produto. Configuração inválida e chave ausente em produção
  recusam a subida com erro nomeado, e erro de entrada responde com
  motivo, em vez de ser engolido.
- ESP-18 PASSA, completado nesta passada: o `.env.example` já trazia
  ambiente, chave, segredo de webhook, limites e documentação; entrou
  `BENEFICIO_DADOS`, o caminho alternativo do arquivo de valores, mais as
  variáveis opcionais de ferramenta. Nenhum valor real versionado.
- ESP-19 PASSA, verificado: workflow `dependency-review.yml` em pull
  request, action por SHA completo registrada no `actions.lock` e
  reprovação em severidade alta de dependência nova ou atualizada.
- ESP-20 PASSA: `docs/SLO.md` define chamado de pessoa para API ou
  demonstração fora do ar e para valor divergente da fonte oficial,
  separando assinatura de webhook recusada e orçamento de latência do CI.
- ESP-21 N/A: os valores de 2027 são dado oficial versionado servido por
  API determinística; não há modelo treinado nem serviço de modelo, logo
  não há esquema de treino para validar.
- Correção pós-cético (2026-12-26, mesma passada): a verificação
  independente achou duas capturas vazias ao limpar rotas no
  `scripts/qa-visual.mjs`, que a afirmação sobre o código de produto
  não cobria. Cada uma agora registra o aviso no stderr do script,
  sem mudar o que reprova, e a varredura refeita não deixou captura
  vazia sem registro nem justificativa neste repositório.
