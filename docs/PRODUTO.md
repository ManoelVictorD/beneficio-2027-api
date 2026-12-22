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

## Árvore de oportunidade e solução (OST)

Método de Teresa Torres (Product Talk), baseline A131, registrado em
2026-12-22 na passada ESP-01. Resultado ligado à métrica já declarada
neste documento (uso da demo e da API local, issues de valor
divergente com fonte e frescor cumprido dentro da validade de 30
dias), registrada aqui como North Star sem telemetria de terceiros:
consultas em que a pessoa escolhe o final e o mês e lê dia de
pagamento, valor, natureza e fonte na mesma resposta. Resultado
buscado: beneficiário, atendente e desenvolvedor respondem quanto
vale e quando cai em 2027 sem tratar estimativa como oficial.

Oportunidades do cliente, derivadas da dor documentada:

1. Um único número, o salário mínimo projetado de R$ 1.743,00, muda
   piso do INSS, BPC, limite de renda, MEI e seguro-desemprego ao
   mesmo tempo, e cada valor circula solto sem fonte.
2. O teto de R$ 9.359,91 é estimativa declarada, mas circula como se
   fosse o valor oficial da portaria.
3. O dia do pagamento depende do final do benefício e da regra de
   dias úteis com feriados, e tabela copiada sem regra envelhece.

Soluções comparadas para a oportunidade principal (a primeira):

| Solução | Como atacaria | Decisão e motivo |
|---|---|---|
| API livre e local com valores em centavos, fórmula, natureza, fonte, vigência e validade, mais calendário gerado por regra (adotada) | Cada valor carrega procedência, o teto é rotulado estimativa e o calendário nasce do algoritmo de dias úteis | Adotada: junta valor, fonte e calendário num lugar só, sem pedir dado pessoal |
| Página de texto com os valores de 2027 e a tabela de pagamentos | Publicar os números e as datas prontos para leitura | Descartada como solução única: quem desenvolve sistema de folha precisa de valor versionado e integrável, não de texto para copiar |
| Calculadora do benefício individual com número completo | Pedir o benefício e devolver o valor exato da pessoa | Descartada: fora dos limites declarados, exigiria dado pessoal e prometeria o que só o INSS confirma |

Teste de suposição antes da próxima evolução: a suposição mais
arriscada é que o rótulo de estimativa no teto impede a pessoa de
citá-lo como oficial. Antes de adicionar valor novo, testar com a
demo do calendário de parede em sessões acompanhadas. Limiar
declarado como hipótese, antes do teste: pelo menos 8 de 10
participantes dizem que o teto ainda depende de portaria e apontam
onde isso está escrito. Abaixo disso, corrige-se o rótulo antes de
ampliar a base de valores.

## Classificação de Kano das funcionalidades

Método de Kano e outros (1984), baseline A158. Origem desta
classificação: hipótese registrada com evidência do README e do
código, sem amostra de usuários; nenhum coeficiente de satisfação ou
de insatisfação é afirmado, e coeficientes só entram quando houver
amostra com o par de perguntas funcional e disfuncional. Regra de
decisão: funcionalidade obrigatória incompleta reprova o lançamento;
indiferente e reversa não entram sem justificativa registrada neste
documento.

| Funcionalidade | Classe | Justificativa |
|---|---|---|
| Valor em centavos com fórmula, natureza, fonte com URL, data, vigência e validade | Obrigatória | Sem procedência a API repete o boato que ela existe para corrigir |
| Estimativa do teto rotulada como estimativa, nunca oficial | Obrigatória | Estimativa lida como oficial é o erro central da dor |
| Calendário gerado por regra de dias úteis com feriados declarados, só pelo final do benefício | Obrigatória | Dia errado custa viagem perdida ao banco; número completo nunca é pedido |
| Demo de calendário de parede no navegador com o mesmo núcleo da API | Desempenho | Quanto mais rápido achar o dia pelo final, menos fila de dúvida no balcão |
| OpenAPI, ETag, rate limit e erro padronizado sem eco | Desempenho | Quem integra precisa de contrato estável e resposta previsível |
| Webhook assinado para mudança de valor | Atrativa | Sistema de folha descobre a portaria nova sem ficar consultando |
| Frescor com validade de 30 dias dito na resposta | Atrativa | A API admite quando precisa ser conferida de novo |
| Consulta do benefício individual com número completo e CPF | Reversa | Coleta dado pessoal e promete confirmação que é do INSS; fora, sem justificativa que supere esse custo |
| Alerta promocional de empréstimo consignado | Indiferente | Não muda quanto vale nem quando cai; fora até haver evidência de demanda |
