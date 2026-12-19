# Resposta a incidente

## Cenários exercitados

1. Projeção vencida exibida como oficial: frescor falha no CI; corrigir
   `data/valores-2027.json` com decreto e portaria, nova data e versão,
   testes de fórmula e snapshot atualizados na mesma passada.
2. Valor errado publicado: corrigir dado e teste, changelog, e avisar na
   issue ou release o valor antigo, o correto e a fonte.
3. Segredo vazado: revogar a chave e o segredo de webhook no ambiente,
   rotacionar, varrer histórico com Gitleaks e TruffleHog, registrar o
   ocorrido sem expor o valor.
4. Pages fora do ar: workflow de uptime abre issue; conferir Deploy Pages e
   republicar a partir da main verde.
5. Dependencia vulneravel: Dependabot e pip-audit reprovam; atualizar com
   lock regenerado e CI verde antes do merge.

## Regras

Nunca apagar histórico para esconder incidente. Correção com evidencia,
segunda verificacao e registro no changelog. Contato de segurança em
`SECURITY.md` e `demo/.well-known/security.txt`.
