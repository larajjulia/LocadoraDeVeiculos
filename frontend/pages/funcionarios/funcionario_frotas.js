const API = "http://localhost:8000";
const form = document.getElementById("form-pesquisa-carro");
const placaInput = document.getElementById("busca-placa");
const periodo = document.getElementById("filtro-periodo");
const corpo = document.getElementById("corpo-historico");

const fmt = (v) =>
  new Date(v).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });

const classe = (s) =>
  s === "Locado" ? "locado" : s === "Em Manutenção" ? "manutencao" : "disponivel";

function linhaMensagem(texto) {
  corpo.innerHTML = "";
  const td = corpo.insertRow().insertCell();
  td.colSpan = 2;
  td.textContent = texto;
}

async function carregarHistorico() {
  const placa = placaInput.value.trim();
  if (!placa) return linhaMensagem("Informe a placa do veículo e clique em pesquisar.");

  linhaMensagem("Carregando...");
  try {
    const params = new URLSearchParams({ placa, meses: periodo.value });
    const resp = await fetch(`${API}/carros/historico?${params}`);
    if (!resp.ok) throw new Error(`Erro ${resp.status}`);
    const dados = await resp.json();

    if (!dados.length) return linhaMensagem("Nenhum registro no período.");

    corpo.innerHTML = "";
    dados.forEach((p) => {
      const tr = corpo.insertRow();
      const status = tr.insertCell();
      const badge = document.createElement("span");
      badge.className = `badge-situacao ${classe(p.situacao)}`;
      badge.textContent = p.situacao;
      status.appendChild(badge);
      tr.insertCell().textContent = `${fmt(p.inicio)} → ${fmt(p.fim)}`;
    });
  } catch (erro) {
    console.error(erro);
    linhaMensagem("Não foi possível carregar o histórico.");
  }
}

form.addEventListener("submit", (e) => { e.preventDefault(); carregarHistorico(); });
periodo.addEventListener("change", () => { if (placaInput.value.trim()) carregarHistorico(); });