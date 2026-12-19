# Auditoria de nascimento: beneficio-2027-api (19/12/2026)

Checklist repassado item a item (regras do programa, baseline vigente e
template de nascimento completo) antes da declaração de publicado. Lote de
19/12/2026, ideia aprovada em 18/12/2026 às 18:50.

- Dor real e diferenciação: salário mínimo de 2027 projetado em R$ 1.743,00
  (MPO/IBGE, 11/12/2026) muda piso, BPC, limite de renda, MEI e
  seguro-desemprego; valores com fonte, data, vigência, validade e natureza,
  calendário por final gerado por algoritmo. Teto declarado como estimativa.
- Interface demo real testável (calendário de parede de agência), identidade
  própria com tokens e `docs/DESIGN.md`, estados completos
  (carregando, vazio, erro, sucesso, hover, focus, active, disabled) e
  dados extremos sem quebrar layout.
- README em português com exemplo real de chamada e resposta; MIT; aviso
  educativo; sem travessão nos materiais.
- Testes: unidade, integração HTTP, contrato OpenAPI, adversariais, fuzz,
  snapshot, CLI, demo, performance; cobertura com limiar medido; mutação
  dirigida com break 100.
- Axe e regressão visual 1440x900, 768x1024 e 390x844 com baselines
  versionadas e screenshots olhados; console silencioso provado; frescor de
  30 dias que falha ao vencer; sem HTML injetado com lint; UI até 800 linhas.
- CI do padrão do programa: actions por SHA + `actions.lock`, permissões
  mínimas, `persist-credentials: false`, timeouts, CodeQL, Semgrep, Trivy,
  Gitleaks com `[extend] useDefault = true`, TruffleHog `--verify`,
  Scorecard, dependency-review, zizmor, SBOM, ZAP e agendados (fuzz, uptime,
  atualiza-dados, secret-scan).
- Canário A49 plantado em 19/12/2026, URL https idêntica no README e no
  THREAT-MODEL, nunca acessada; `canary-trava` confere por leitura.
- Settings relidos após publicar: descrição, homepage do Pages, 10 topics,
  Pages por workflow, PVR, Dependabot com cooldown, secret scanning e push
  protection, branch protection estrita sem PR obrigatório, force-push
  bloqueado.
- Gate dos 9 auditores em `docs/AUDITORIA-ESPECIALIZADA.md` e especialistas
  ESP-01 a ESP-21 em `docs/ESPECIALISTAS.md`, arsenal em
  `docs/ARSENAL-2026-12-19.md`.
