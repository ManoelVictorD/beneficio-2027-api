# Produto: beneficio-2027-api

## Dor real

O salário mínimo de 2027 projetado em R$ 1.743,00 (MPO/IBGE, 11/12/2026)
muda piso do INSS, BPC, limite de renda, MEI e seguro-desemprego ao mesmo
tempo, e o dia do pagamento depende do final do benefício. Quem depende do
benefício, quem atende no balcão e quem desenvolve sistema de folha ou de
atendimento não encontra valor, fonte, data e calendário num lugar só, e
estimativa circula como se fosse oficial.

## Persona e tarefa principal

Pessoa beneficiária ou familiar conferindo quanto vale e quando cai;
profissional de atendimento respondendo com fonte; desenvolvedor integrando
valor versionado. Tarefa principal: escolher o final e o mês e ver o dia
marcado, com o valor e a fonte ao lado, em menos de um minuto.

## Critério de aceite

- Todo valor em centavos com fórmula, natureza, fonte, data, vigência e
  validade; estimativa rotulada.
- Calendário gerado por regra de dias úteis com feriados declarados.
- Erro padronizado sem eco; OpenAPI; ETag; rate limit; webhook assinado.
- Demo testável no Pages com o mesmo núcleo; nenhum dado pessoal pedido.

## Métrica

Uso da demo e da API local, issues de valor divergente com fonte, e frescor
cumprido (decreto e portaria conferidos dentro da validade de 30 dias).

## Limites

Não calcula benefício individual, não usa número completo, não substitui
decreto, portaria nem calendário oficial, não é aconselhamento jurídico.
