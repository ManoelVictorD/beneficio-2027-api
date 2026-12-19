# Design: calendário de parede de agência

Identidade própria, nunca genérica, nunca paleta Armadaine, nunca repetição
de outro projeto do programa. A metáfora é o calendário de parede pendurado
na agência: folha creme, espiral no topo, fileira dos meses, carimbo laranja
e o dia do pagamento circulado de verde.

## Tokens (versionados em demo/styles.css)

| Token | Valor | Uso |
|---|---|---|
| --papel | #fdf6ec | fundo da página |
| --folha | #fffdf7 | folha e cartões |
| --tinta | #14456e | azul tinta, títulos e grade |
| --tinta-forte | #0d3252 | texto principal |
| --tinta-suave | #3d5a73 | texto secundário |
| --laranja | #d96c1e | carimbo, bordas e botão principal |
| --laranja-texto | #9a4a0e | laranja em texto (contraste AA) |
| --verde | #27795b | dia do pagamento e selo derivado |
| --verde-forte | #1c5c45 | texto verde |
| --linha | #e3d3b8 | grade do calendário |
| --raio | 14px | raio dos cartões |
| --fonte-titulo | Georgia, serif | títulos e valores |
| --fonte-texto | Segoe UI, system-ui | corpo |

## Componentes

- Topo folha de calendário: espiral, meses JAN a DEZ, título, contadores.
- Grade do mês 7 colunas (SEG a DOM) com feriado tracejado, fim de semana
  suave e pagamento verde com rótulo PAGAMENTO (cor nunca é o único sinal).
- Cartão de valor com selo de natureza: verde para derivado e oficial
  projetado, laranja para estimativa.
- Estados: carregando (skeleton + aria-busy), vazio (sem final escolhido),
  erro (role alert), sucesso (resumo + dia marcado), hover, focus visível,
  active e disabled. Alvo de toque mínimo de 44px, zoom 200% sem perda,
  prefers-reduced-motion respeitado.
- Responsivo conferido em 1440x900, 768x1024 e 390x844 com screenshot
  olhado, zero sobreposição, corte ou overflow (scripts/qa-visual.mjs e
  scripts/visual_regression.py, baselines versionadas).
