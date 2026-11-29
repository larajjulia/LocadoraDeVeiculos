// ===================================================================
// locacao.js - Página de Locações
// Conecta os formulários do locacao.html ao backend Flask.
// ===================================================================

//const API_URL = "http://localhost:8000"; // ajuste para a porta do seu Flask
const API_URL = "http://127.0.0.1:8000";
// ------------------------- utilitários -------------------------

async function requisitar(caminho, opcoes = {}) {
  const resp = await fetch(`${API_URL}${caminho}`, opcoes);

  let corpo = null;
  try {
    corpo = await resp.json();
  } catch {
    // resposta sem JSON
  }

  if (!resp.ok) {
    const mensagem = (corpo && corpo.erro) || `Erro ${resp.status} no servidor.`;
    throw new Error(mensagem);
  }
  return corpo;
}

const valorCampo = (id) => document.getElementById(id).value.trim();
const somenteDigitos = (texto) => texto.replace(/\D/g, "");

// Converte "dd/mm/aaaa", "dd/mm/aaaa hh:mm" ou "hh:mm" para "aaaa-mm-dd hh:mm"
// (formato que o PostgreSQL aceita em TIMESTAMP). Se for só hora, usa a data de hoje.
function paraTimestamp(texto) {
  const t = texto.trim();
  if (!t) return "";

  if (/^\d{1,2}:\d{2}$/.test(t)) {
    const hoje = new Date().toISOString().slice(0, 10);
    return `${hoje} ${t}`;
  }

  const m = t.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})(?:\s+(\d{1,2}:\d{2}))?$/);
  if (m) {
    const [, dia, mes, ano, hora] = m;
    const data = `${ano}-${mes.padStart(2, "0")}-${dia.padStart(2, "0")}`;
    return hora ? `${data} ${hora}` : data;
  }

  return t; // já está em outro formato (ex.: aaaa-mm-dd), envia como está
}

const formatarData = (valor) =>
  valor ? new Date(valor).toLocaleString("pt-BR") : "-";

const formatarMoeda = (valor) =>
  valor === null || valor === undefined
    ? "-"
    : Number(valor).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

// ------------------------- tabela de resultados -------------------------

function garantirEstilosDaTabela() {
  if (document.getElementById("estilo-resultados")) return;
  const estilo = document.createElement("style");
  estilo.id = "estilo-resultados";
  estilo.textContent = `
    .resultados { margin-top: 16px; overflow-x: auto; }
    .resultados table { width: 100%; border-collapse: collapse; font-size: 0.72rem; color: #f0f4f8; }
    .resultados th, .resultados td { padding: 6px 8px; border: 1px solid rgba(226,234,244,0.35); text-align: left; white-space: nowrap; }
    .resultados th { background: rgba(255,255,255,0.08); font-weight: 600; }
    .resultados p { font-size: 0.75rem; color: #e6edf5; }
  `;
  document.head.appendChild(estilo);
}

function mostrarResultados(linhas) {
  garantirEstilosDaTabela();

  // garante lista de objetos com chaves em minúsculo (o PostgreSQL devolve assim)
  if (!Array.isArray(linhas)) linhas = [];
  linhas = linhas.map((l) =>
    Object.fromEntries(Object.entries(l).map(([k, v]) => [k.toLowerCase(), v]))
  );

  let area = document.getElementById("resultados-pesquisa");
  if (!area) {
    area = document.createElement("div");
    area.id = "resultados-pesquisa";
    area.className = "resultados";
    document.querySelector(".card-pesquisa").insertAdjacentElement("afterend", area);
  }
  area.innerHTML = "";

  if (!linhas || linhas.length === 0) {
    const p = document.createElement("p");
    p.textContent = "Nenhuma locação encontrada.";
    area.appendChild(p);
    return;
  }

  const colunas = [
    ["ID", (l) => l.id_locacao],
    ["Cliente", (l) => l.nome_completo],
    ["CPF", (l) => l.cpf],
    ["Carro", (l) => l.modelo],
    ["Placa", (l) => l.placa_veiculo],
    ["Categoria", (l) => l.nome],
    ["Retirada", (l) => formatarData(l.datahora_retirada)],
    ["Dev. prevista", (l) => formatarData(l.datahora_devolucao_prevista)],
    ["Dev. efetiva", (l) => formatarData(l.datahora_devolucao_efetiva)],
    ["Valor", (l) => formatarMoeda(l.valor_locacao)],
    ["Multa", (l) => formatarMoeda(l.valor_multa)],
  ];

  const tabela = document.createElement("table");

  const cabecalho = tabela.createTHead().insertRow();
  colunas.forEach(([titulo]) => {
    const th = document.createElement("th");
    th.textContent = titulo;
    cabecalho.appendChild(th);
  });

  const corpo = tabela.createTBody();
  linhas.forEach((linha) => {
    const tr = corpo.insertRow();
    colunas.forEach(([, getter]) => {
      tr.insertCell().textContent = getter(linha) ?? "-";
    });
  });

  area.appendChild(tabela);
}

// ------------------------- 1) Pesquisar locação -------------------------
// GET /minhas-reservas?cpf=&placa_veiculo=&id_locacao=&data_retirada=

async function pesquisarLocacao(e) {
  e.preventDefault();

  const cpf = somenteDigitos(valorCampo("pesq-cpf"));
  const id = valorCampo("pesq-id");
  const data = paraTimestamp(valorCampo("pesq-data-locacao"));
  const placa = valorCampo("pesq-carro").toUpperCase();

  if (!cpf && !id && !data && !placa) {
    alert("Preencha pelo menos um campo para pesquisar.");
    return;
  }

  const params = new URLSearchParams();

  if (cpf) params.set("cpf", cpf);
  if (id) params.set("id_locacao", id);
  if (data) params.set("data_retirada", data);
  if (placa) params.set("placa_veiculo", placa);

  try {
    const linhas = await requisitar(`/minhas-reservas?${params.toString()}`);
    console.log("Resposta da pesquisa:", linhas);
    mostrarResultados(linhas);
  } catch (err) {
    console.error("Erro na pesquisa:", err);
    alert(err.message);
  }
}

// ------------------------- 2) Adicionar locação -------------------------
// POST /locacao_registrar  e depois  POST /locacao_registrar/calcula_valor?id_locacao=

async function adicionarLocacao(e) {
  e.preventDefault();

  const cpf = somenteDigitos(valorCampo("loc-cpf"));
  const cnh = valorCampo("loc-cnh");
  const placa = valorCampo("loc-placa").toUpperCase();
  // sem validação obrigatória: datas vazias assumem valores padrão
  const agora = new Date().toLocaleString("sv-SE").slice(0, 16); // aaaa-mm-dd hh:mm
  const retirada = paraTimestamp(valorCampo("loc-hora")) || agora;
  const prevista =
    paraTimestamp(valorCampo("loc-data-est") || valorCampo("loc-data-dev")) ||
    retirada;

  // O ID é gerado pelo backend (sequence do PostgreSQL) e devolvido na resposta.
  const corpo = {
    cnh,
    cpf,
    placa_veiculo: placa,
    data_retirada: retirada,
    data_devolucao_prevista: prevista,
  };

  try {
    const criada = await requisitar("/locacao_registrar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const idLocacao = criada.id_locacao;

    // calcula o valor da locação recém-criada
    await requisitar(`/locacao_registrar/calcula_valor?id_locacao=${idLocacao}`, {
      method: "POST",
    });

    alert(`Locação registrada! ID: ${idLocacao}`);
    e.target.reset();
  } catch (err) {
    alert(err.message);
  }
}

// ------------------------- 3) Adicionar multa -------------------------
// POST /multas/calcular  (RF06: calcula multa por atraso e/ou avaria)

async function adicionarMulta(e) {
  e.preventDefault();

  const idLocacao = valorCampo("multa-id-loc");
  const grauTexto = valorCampo("multa-avaria");

  if (!idLocacao) {
    alert("Informe o ID da locação.");
    return;
  }

  const corpo = {
    id_locacao: Number(idLocacao),
    grau: /^\d+$/.test(grauTexto) ? Number(grauTexto) : grauTexto,
  };

  try {
    const resultado = await requisitar("/multas/calcular", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });

    alert(
      `Multa calculada para a locação ${resultado.id_locacao}: ` +
        formatarMoeda(resultado.valor_multa)
    );
    e.target.reset();
  } catch (err) {
    alert(err.message);
  }
}

// ------------------------- ligação com o HTML -------------------------

document.addEventListener("DOMContentLoaded", () => {
  document
    .querySelector(".card-pesquisa")
    .addEventListener("submit", pesquisarLocacao);

  document
    .querySelector(".card-adicionar-locacao")
    .addEventListener("submit", adicionarLocacao);

  document
    .querySelector(".card-adicionar-multa")
    .addEventListener("submit", adicionarMulta);

  console.log("locacao.js carregado");
});