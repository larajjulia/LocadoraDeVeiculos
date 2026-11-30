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

// RF02 - bloquear veículo para manutenção
document.getElementById("form-manutencao").addEventListener("submit", async (e) => {
  e.preventDefault();
  const corpo = {
    placa: document.getElementById("man-placa").value.trim().toUpperCase(),
    inicio: document.getElementById("man-inicio").value.replace("T", " "),
    fim: document.getElementById("man-fim").value.replace("T", " ") || null,
  };
  try {
    const resp = await fetch(`${API}/carros/manutencao`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const msg = await resp.json();
    alert(resp.ok ? msg : msg.erro || "Erro ao registrar a manutenção.");
    if (resp.ok) {
      e.target.reset();
      if (placaInput.value.trim()) carregarHistorico(); // atualiza o histórico (RF10)
    }
  } catch {
    alert("Não foi possível registrar a manutenção.");
  }
});

// RF02 - listar bloqueados no período
document.getElementById("form-bloqueados").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = document.getElementById("msg-bloqueados");
  const ul = document.getElementById("lista-bloqueados");
  ul.replaceChildren();
  const params = new URLSearchParams({
    retirada: document.getElementById("blq-de").value.replace("T", " "),
    devolucao: document.getElementById("blq-ate").value.replace("T", " "),
  });
  try {
    const resp = await fetch(`${API}/carros/carros-bloqueados?${params}`);
    if (!resp.ok) throw new Error();
    const carros = await resp.json();
    msg.textContent = carros.length ? "" : "Nenhum veículo bloqueado nesse período.";
    carros.forEach((c) => {
      const li = document.createElement("li");
      li.textContent = `${c.placa_veiculo} — ${c.modelo}`;
      ul.appendChild(li);
    });
  } catch {
    msg.textContent = "Não foi possível consultar os bloqueios.";
  }
});