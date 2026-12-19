# Contribuindo

Obrigado pelo interesse. Este projeto segue um padrão alto de qualidade e
segurança; contribuição boa é a que mantém esse padrão.

## Antes de abrir PR

1. Rode a suíte completa: `python -m pytest -q --cov=src`.
2. Rode `ruff check .`, `ruff format --check .` e `mypy src`.
3. Rode `python scripts/mutation_check.py` e `python scripts/frescor_check.py`.
4. Mudou a demo? Rode `python scripts/console_check.py` e
   `node scripts/qa-visual.mjs` (baseline visual só muda com revisão visual
   registrada, nunca atualização cega).
5. Valor novo ou corrigido entra em `data/valores-2027.json` com fórmula,
   natureza, fonte com URL https, data da fonte, vigência e validade, e com
   teste que fecha a fórmula em centavos. Estimativa nunca se disfarça de
   oficial.
6. Dinheiro sempre em centavos inteiros. Nada de ponto flutuante para valor.
7. Português do Brasil impecável, sem travessão nos materiais.

## Segurança

Nunca commite segredo, `.env` ou dado pessoal. Vulnerabilidade vai pelo canal
de `SECURITY.md`, não por issue pública.
