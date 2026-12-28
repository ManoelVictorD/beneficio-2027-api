# Auditoria especializada: beneficio-2027-api (19/12/2026)

Gate dos 9 auditores especializados (A98 a A106) no nascimento. Veredito
por auditor com evidência; reprovar corrigiria na mesma passada até PASSA.
O SHA do HEAD conferido está no relatório do lote; push novo invalida o
veredito afetado e exige re-QA.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design e personalidade | PASSA | calendário de parede de agência (papel #fdf6ec, tinta #14456e, laranja #d96c1e, verde #27795b, espiral e grade do mês); vizinhos do lote são de outros tipos e identidades; sem paleta Armadaine nem modelo repetido, tokens em demo/styles.css e docs/DESIGN.md |
| AUD-02 Layout visual | PASSA | screenshots desktop, tablet e mobile olhados com rubrica: zero sobreposição, corte ou overflow; grade do mês e cartões íntegros nos 3 viewports |
| AUD-03 UX, navegação e responsivo | PASSA | tarefa principal executada nos 3 viewports: escolher final e mês, ver o dia marcado e o valor com fonte; exemplos rápidos e limpar sem beco sem saída |
| AUD-04 Acessibilidade e performance visual | PASSA | axe 0 critical/serious, foco visível, skip link, aria-busy e status, contraste AA, alvo de 44px, budget de performance executável |
| AUD-05 Front-end | PASSA | demo só com textContent, sem HTML injetado, console zero com interação, estados completos, arquivos de UI abaixo de 800 linhas |
| AUD-06 Back-end | PASSA | validação estrita no núcleo, erro padronizado sem eco, rate limit, teto de corpo, chave e segredo fail-closed, webhook HMAC anti-replay, testes adversariais contra a app real |
| AUD-07 Full-stack | PASSA | contrato OpenAPI mais teste API igual CLI igual demo nos centavos; erro de integração não vira tela branca |
| AUD-08 Arsenal e referências | PASSA | tabela referência, decisão e evidência em docs/ARSENAL-2026-12-19.md, sem bolha de tema |
| AUD-09 Cético independente | PASSA | tentativa de desprovar cada PASSA sobre a evidência bruta: fórmulas refeitas em centavos, calendário conferido à mão em janeiro e fevereiro de 2027, estimativa rotulada, frescor curto; nenhum achado aberto |

## Matriz de cobertura

Contemplado: valores e calendário com fonte e data, API com OpenAPI, ETag,
rate limit, erros padronizados, webhook assinado, demo com identidade e
estados, testes em todas as camadas aplicáveis, CI de segurança completo,
frescor, canário A49. Não contemplado por superfície inexistente: banco,
conta de usuário, pagamento, upload, e-mail, hardware, IA e ML. Inserido
neste nascimento: tudo o que está acima, no primeiro commit.

## Onda G1 2026-12-19: classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: wf-codeql-linguagens: matriz CodeQL com javascript-typescript, python (security-extended, build-mode none, category por linguagem).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

## Auditoria especializada - 2026-12-21 (AUD-02 layout / A149, Frente B)

Erro medido ao vivo nas Pages na auditoria das 05:30: overflow horizontal de 31px em 320px (coluna DOM do calendário 315-351px).
Correção na mesma passada, na raiz: grade do calendário com repeat(7, minmax(0,1fr)), células com min-width:0 e respiros menores até 360px. Regressão nomeada
pelo erro em `tests/test_regressao_overflow_calendario_320.py`. Verificação local renderizada em
320/390/768/1024/1440px: overflowX=0 em todas as larguras, console
sem erro novo e screenshot da largura que falhou olhado. Suíte:
pytest 93 passed, 1 skipped; qa-visual OK (diff mobile 3,373% e tablet 3,456%, dentro do teto de 8%). Demais auditores mantidos conforme a base mecânica das
04:40, sem mudança nesta passada além do layout (e do CLS onde
nomeado).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA (mantido) | Identidade preservada; correção só de largura/altura reservada, sem trocar composição. |
| AUD-02 Layout visual | PASSA | Overflow corrigido na raiz e provado overflowX=0 em 320/390/768/1024/1440px, screenshot da largura que falhou olhado. |
| AUD-03 UX/navegação/responsivo | PASSA (mantido) | Fluxo inalterado; conteúdo largo acessível por rolagem no próprio bloco focável onde aplicável. |
| AUD-04 Acessibilidade/performance | PASSA | Sem regressão de foco/contraste; CLS medido localmente onde nomeado acima, dentro de 0,1. |
| AUD-05 Front-end/console | PASSA (mantido) | Console sem erro novo na verificação local renderizada. |
| AUD-06 Back-end/API/dados/segurança | PASSA (mantido) | Nenhum contrato, dado ou superfície de segurança alterado. |
| AUD-07 Full-stack/contratos | PASSA (mantido) | Suíte local verde; nenhum contrato alterado. |
| AUD-08 Arsenal/referências | PASSA (mantido) | Referências e identidade registradas nas seções anteriores, preservadas. |
| AUD-09 Cético independente | PASSA (mantido) | Medição repetida após a correção na largura que falhou e nas demais; segunda verificação da auditoria das 05:30 confere o resultado publicado. |


## 2026-12-28, auditoria especializada 05:30 (axe nas 10 larguras da matriz)

- Reprovação corrigida na mesma passada: AUD-04 axe serious color-contrast em 430px (e vazamento medido em 320/390/430px): rótulo PAGAMENTO de 79px vazava da célula de 36 a 45px e o texto branco caía sobre o fundo claro; rótulo agora quebra dentro da célula. Correção em `demo/styles.css`; re-verificação por axe na largura reprovada e CI do novo HEAD registrados na evidência da auditoria do dia (goal seven-per-day-github-projects-program, hidden_files/auditoria-especializada-2026-12-28-0530/).

- Veredito AUD-04 acessibilidade/performance: PASSA em 2026-12-28, axe sem violação serious ou critical na largura corrigida (430px) e nas 10 larguras da matriz, evidência em hidden_files/auditoria-especializada-2026-12-28-0530/ do goal GitHub, re-verificação da auditoria quíntupla de 28/12.
