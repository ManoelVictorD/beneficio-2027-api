/* beneficio-2027-api: demo local com o mesmo núcleo da API no navegador.
   Sem HTML injetado: tudo via textContent e createElement. */
"use strict";

var VALORES = [
  { nome: "Salário mínimo de 2027", centavos: 174300, natureza: "oficial projetado",
    formula: "valor projetado divulgado",
    fonte: "Ministério do Planejamento e Orçamento e IBGE, 11/12/2026",
    nota: "Decreto de fixação ainda pendente na coleta de 19/12/2026." },
  { nome: "Piso dos benefícios do INSS", centavos: 174300, natureza: "derivado",
    formula: "salário mínimo",
    fonte: "Constituição Federal, art. 201, parágrafo 2º",
    nota: "Benefício substitutivo nunca abaixo do salário mínimo." },
  { nome: "Teto dos benefícios do INSS", centavos: 935991, natureza: "estimativa",
    formula: "salário mínimo x 5,37 (razão histórica declarada)",
    fonte: "Lei nº 8.213/1991; teto fixado por portaria anual",
    nota: "Estimativa de planejamento, não é valor oficial. Confirme a portaria de 2027." },
  { nome: "Benefício de Prestação Continuada (BPC/LOAS)", centavos: 174300,
    natureza: "derivado", formula: "salário mínimo",
    fonte: "Lei nº 8.742/1993 (LOAS), art. 20",
    nota: "Um salário mínimo para quem cumpre os critérios da LOAS." },
  { nome: "Limite de renda familiar per capita do BPC", centavos: 43575,
    natureza: "derivado", formula: "salário mínimo / 4",
    fonte: "Lei nº 8.742/1993 (LOAS), art. 20, parágrafo 3º",
    nota: "Um quarto do salário mínimo por pessoa da família." },
  { nome: "Contribuição previdenciária do MEI", centavos: 8715, natureza: "derivado",
    formula: "salário mínimo x 5 por cento",
    fonte: "Lei Complementar nº 123/2006, art. 18-A",
    nota: "Parcela previdenciária do DAS; ICMS e ISS somam à parte." },
  { nome: "Piso da parcela do seguro-desemprego", centavos: 174300, natureza: "derivado",
    formula: "salário mínimo",
    fonte: "Lei nº 7.998/1990, art. 5º",
    nota: "Nenhuma parcela abaixo do salário mínimo vigente." }
];

var MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
  "agosto", "setembro", "outubro", "novembro", "dezembro"];
var SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
  "sexta-feira", "sábado", "domingo"];

function formatarReais(centavos) {
  var reais = Math.floor(centavos / 100);
  var resto = centavos % 100;
  var inteiro = String(reais).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return "R$ " + inteiro + "," + (resto < 10 ? "0" : "") + resto;
}

function pascoa(ano) {
  var a = ano % 19, b = Math.floor(ano / 100), c = ano % 100;
  var d = Math.floor(b / 4), e = b % 4;
  var f = Math.floor((b + 8) / 25);
  var g = Math.floor((b - f + 1) / 3);
  var h = (19 * a + b - d - g + 15) % 30;
  var i = Math.floor(c / 4), k = c % 4;
  var l = (32 + 2 * e + 2 * i - h - k) % 7;
  var m = Math.floor((a + 11 * h + 22 * l) / 451);
  var mes = Math.floor((h + l - 7 * m + 114) / 31);
  var dia = ((h + l - 7 * m + 114) % 31) + 1;
  return new Date(Date.UTC(ano, mes - 1, dia));
}

function chave(d) {
  return d.getUTCFullYear() + "-" + (d.getUTCMonth() + 1) + "-" + d.getUTCDate();
}

function feriados(ano) {
  var mapa = {};
  [[1, 1], [4, 21], [5, 1], [9, 7], [10, 12], [11, 2], [11, 15], [11, 20], [12, 25]]
    .forEach(function (par) { mapa[ano + "-" + par[0] + "-" + par[1]] = true; });
  var p = pascoa(ano).getTime();
  [-48, -47, -2, 60].forEach(function (desloc) {
    var d = new Date(p + desloc * 86400000);
    if (d.getUTCFullYear() === ano) { mapa[chave(d)] = true; }
  });
  return mapa;
}

function diasUteis(ano, mes) {
  var fer = feriados(ano);
  var total = new Date(Date.UTC(ano, mes, 0)).getUTCDate();
  var lista = [];
  for (var dia = 1; dia <= total; dia++) {
    var d = new Date(Date.UTC(ano, mes - 1, dia));
    var semana = (d.getUTCDay() + 6) % 7;
    if (semana < 5 && !fer[chave(d)]) { lista.push(d); }
  }
  return lista;
}

function pagamento(final, ano, mes) {
  if (final >= 1 && final <= 5) {
    var uteis = diasUteis(ano, mes);
    return { data: uteis[uteis.length - 5 + final - 1],
      regra: "cinco últimos dias úteis da competência" };
  }
  var anoSeg = mes === 12 ? ano + 1 : ano;
  var mesSeg = mes === 12 ? 1 : mes + 1;
  var posicao = final >= 6 ? final - 5 : 5;
  return { data: diasUteis(anoSeg, mesSeg)[posicao - 1],
    regra: "cinco primeiros dias úteis do mês seguinte" };
}

function el(tag, classe, texto) {
  var node = document.createElement(tag);
  if (classe) { node.className = classe; }
  if (texto) { node.textContent = texto; }
  return node;
}

function renderizarValores() {
  var quadro = document.getElementById("quadro");
  quadro.textContent = "";
  quadro.setAttribute("aria-busy", "false");
  VALORES.forEach(function (v) {
    var cartao = el("article", "cartao" + (v.natureza === "estimativa" ? " estimativa" : ""));
    cartao.appendChild(el("span", "selo", v.natureza));
    cartao.appendChild(el("h3", null, v.nome));
    cartao.appendChild(el("p", "valor", formatarReais(v.centavos)));
    cartao.appendChild(el("p", "formula", "Fórmula: " + v.formula +
      " (" + v.centavos + " centavos)"));
    cartao.appendChild(el("p", null, v.nota));
    cartao.appendChild(el("p", "fonte",
      "Fonte: " + v.fonte + " · vigência 01/01/2027 a 31/12/2027"));
    quadro.appendChild(cartao);
  });
}

function renderizarFolha(final, ano, mes) {
  var folha = document.getElementById("folha");
  folha.textContent = "";
  folha.setAttribute("aria-busy", "false");
  var resultado = pagamento(final, ano, mes);
  var data = resultado.data;
  var anoFolha = data.getUTCFullYear();
  var mesFolha = data.getUTCMonth() + 1;
  folha.appendChild(el("h3", null,
    MESES[mesFolha - 1].charAt(0).toUpperCase() + MESES[mesFolha - 1].slice(1) +
    " de " + anoFolha));
  folha.appendChild(el("p", "regra",
    "Final " + final + ", competência " + MESES[mes - 1] + " de " + ano +
    ": " + resultado.regra + "."));
  var grade = el("div", "grade");
  grade.setAttribute("role", "group");
  grade.setAttribute("aria-label", "Calendário de " + MESES[mesFolha - 1] + " de " + anoFolha);
  ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"].forEach(function (nome) {
    grade.appendChild(el("div", "cabeca", nome));
  });
  var primeiro = new Date(Date.UTC(anoFolha, mesFolha - 1, 1));
  var desloc = (primeiro.getUTCDay() + 6) % 7;
  for (var vazio = 0; vazio < desloc; vazio++) {
    grade.appendChild(el("div", "dia fora", ""));
  }
  var fer = feriados(anoFolha);
  var total = new Date(Date.UTC(anoFolha, mesFolha, 0)).getUTCDate();
  for (var dia = 1; dia <= total; dia++) {
    var d = new Date(Date.UTC(anoFolha, mesFolha - 1, dia));
    var semana = (d.getUTCDay() + 6) % 7;
    var classe = "dia";
    if (semana >= 5) { classe += " fim-de-semana"; }
    if (fer[chave(d)]) { classe += " feriado"; }
    var celula = el("div", classe);
    if (dia === data.getUTCDate()) {
      celula.className = "dia pagamento";
      celula.appendChild(document.createTextNode(String(dia)));
      celula.appendChild(el("small", null, "PAGAMENTO"));
      celula.setAttribute("aria-label", "Dia " + dia + ", pagamento do final " + final);
    } else {
      celula.textContent = String(dia);
    }
    grade.appendChild(celula);
  }
  folha.appendChild(grade);
  folha.appendChild(el("p", "legenda",
    "Verde: dia do pagamento. Tracejado: feriado nacional ou ponto facultativo " +
    "bancário declarado. Confira sempre o calendário oficial do INSS."));
  return resultado;
}

function renderizar(mostrarErro) {
  var finalBruto = document.getElementById("final").value;
  var mes = parseInt(document.getElementById("mes").value, 10);
  var ano = parseInt(document.getElementById("ano").value, 10);
  var erro = document.getElementById("erro");
  var vazio = document.getElementById("vazio");
  var folha = document.getElementById("folha");
  if (finalBruto === "") {
    erro.textContent = mostrarErro
      ? "Escolha o final do benefício para marcar o dia do pagamento." : "";
    folha.textContent = "";
    folha.setAttribute("aria-busy", "false");
    folha.hidden = true;
    vazio.hidden = false;
    document.getElementById("resumo").textContent = "";
    document.getElementById("consulta").textContent =
      "GET /v1/calendario?final=1&ano=" + ano + "&mes=" + mes;
    return;
  }
  erro.textContent = "";
  folha.hidden = false;
  vazio.hidden = true;
  var final = parseInt(finalBruto, 10);
  var resultado = renderizarFolha(final, ano, mes);
  var data = resultado.data;
  var formatada = ("0" + data.getUTCDate()).slice(-2) + "/" +
    ("0" + (data.getUTCMonth() + 1)).slice(-2) + "/" + data.getUTCFullYear();
  var semana = SEMANA[(data.getUTCDay() + 6) % 7];
  document.getElementById("resumo").textContent =
    "Final " + final + ", competência " + MESES[mes - 1] + " de " + ano +
    ": pagamento em " + formatada + " (" + semana + "), " + resultado.regra + ".";
  document.getElementById("consulta").textContent =
    "GET /v1/calendario?final=" + final + "&ano=" + ano + "&mes=" + mes;
  document.getElementById("avisos").textContent =
    "Pagamento marcado: " + formatada + ", " + semana + ".";
}

var EXEMPLOS = {
  final1: { final: "1", mes: "1", ano: "2027" },
  final7: { final: "7", mes: "2", ano: "2027" },
  final0: { final: "0", mes: "12", ano: "2027" },
  limpar: { final: "", mes: "1", ano: "2027" }
};

document.addEventListener("DOMContentLoaded", function () {
  renderizarValores();
  document.getElementById("formulario").addEventListener("submit", function (ev) {
    ev.preventDefault();
    renderizar(true);
  });
  ["final", "mes", "ano"].forEach(function (id) {
    document.getElementById(id).addEventListener("change", function () {
      renderizar(false);
    });
  });
  document.querySelectorAll("[data-exemplo]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      var ex = EXEMPLOS[botao.getAttribute("data-exemplo")];
      document.getElementById("final").value = ex.final;
      document.getElementById("mes").value = ex.mes;
      document.getElementById("ano").value = ex.ano;
      renderizar(false);
    });
  });
  renderizar(false);
});
