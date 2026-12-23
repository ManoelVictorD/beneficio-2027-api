# Runbook de operação: beneficio-2027-api

Procedimento de operação derivado do README, dos workflows em
`.github/workflows/` e de `docs/ROLLBACK.md` e `docs/SLO.md` deste
repositório. Sem endpoint, contato ou etapa inventados: o que não
existe aqui não está neste roteiro.

## Escopo

API e demo do valor do benefício em 2027 e do dia do pagamento, a partir do salário mínimo projetado citado no README. API sem estado e demo estática.

## Subida local

- CLI: `python -m beneficio_2027_api valores` e
  `python -m beneficio_2027_api calendario --final 1 --ano 2027 --mes 1`.
- Servidor local: `python -m beneficio_2027_api servidor --porta 8000`
  e confira com
  `curl "http://127.0.0.1:8000/v1/calendario?final=1&ano=2027&mes=1"`.
- Também há `Dockerfile` e `docker-compose.yml` na raiz para subir o
  serviço em contêiner.

## Publicação

- Push na `main` dispara `.github/workflows/pages.yml`, publicando a
  demo em https://manoelvictord.github.io/beneficio-2027-api/ .
- `atualiza-dados.yml` cuida da atualização programada dos dados;
  release sai por tag, pelo workflow `release.yml`. A API em si é
  auto-hospedada por quem a usa, sem instância pública deste projeto.

## Saúde e verificação

- `uptime.yml` monitora a demo de hora em hora, com issue automática
  em falha, conforme `docs/SLO.md`.
- Frescor é critério de saúde: dado fora da validade de 30 dias reprova
  o CI. Resposta 5xx é defeito; erro do cliente é 422 padronizado.

## Incidente

- Valor divergente da fonte oficial: abra issue citando fonte, data e valor correto; a correção entra no JSON com fonte nova, versão de dados nova e teste, nunca como ajuste silencioso.
- Registre o que foi observado, o commit em produção e o horário
  antes de corrigir; correção entra pelo fluxo normal, com CI verde,
  nunca por edição direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md` e o roteiro de
  `INCIDENT-RESPONSE.md` quando ele existir na raiz.

## Rollback

- Identifique a última release ou tag boa em GitHub Releases.
- Restaure o artefato dela (no Pages, redeploy do commit da tag; em
  serviço ou binário, a imagem ou o instalador da release), sem tocar
  dado do usuário, conforme `docs/ROLLBACK.md`.
- Verifique depois da restauração: página ou serviço abrindo, console
  limpo e suíte verde no commit restaurado.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.
- Dado errado não se corrige com rollback silencioso, conforme `docs/ROLLBACK.md` deste repositório.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona deste repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não há plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo de resposta que não esteja em
  `SUPPORT.md` ou `docs/SLO.md`.
