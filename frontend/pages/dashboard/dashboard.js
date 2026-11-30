Chart.defaults.color = "#fff";
Chart.defaults.borderColor = "rgba(255,255,255,.2)";

const API = "http://localhost:8000";
const CORES = ["#2f4156", "#e8590c", "#678ebc", "#9aa5b1"];

const filtros = document.getElementById("filtros");
const cliente = document.getElementById("cliente");
const aviso = document.getElementById("aviso");
const graficos = {};

const moeda = (valor) => valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

// Período inicial: de 1º de janeiro até hoje
const hoje = new Date().toLocaleDateString("en-CA"); // formato AAAA-MM-DD
filtros.inicio.value = `${hoje.slice(0, 4)}-01-01`;
filtros.fim.value = hoje;

async function buscar(rota, params = {}) {
  const response = await fetch(`${API}${rota}?${new URLSearchParams(params)}`);
  if (!response.ok) throw new Error(`Erro ${response.status} em ${rota}`);
  return response.json();
}

// Cria (ou recria) um gráfico
function desenhar(id, type, labels, datasets, options = {}) {
  graficos[id]?.destroy(); // o Chart.js não aceita dois gráficos no mesmo canvas
  graficos[id] = new Chart(document.getElementById(id), {
    type,
    data: { labels, datasets },
    options: { maintainAspectRatio: false, ...options },
  });
}

function mostrarErro(erro) {
  console.error(erro);
  aviso.textContent = `Não foi possível carregar os dados. ${erro.message}`;
}

async function atualizarGraficos() {
  const dados = await buscar("/dashboard", Object.fromEntries(new FormData(filtros)));
  const coluna = (lista, campo) => lista.map((item) => item[campo]);

  // A caixa cresce conforme o número de barras (útil no agrupamento por cliente)
  const caixa = document.getElementById("grafico-grupos").parentElement;
  caixa.style.height = `${Math.max(300, dados.grupos.length * 48)}px`;

  // RF05 e RF07
  desenhar("grafico-grupos", "bar", coluna(dados.grupos, "nome"), [
    { label: "Locações (R$)", data: coluna(dados.grupos, "locacoes"), backgroundColor: CORES[0] },
    { label: "Multas (R$)", data: coluna(dados.grupos, "multas"), backgroundColor: CORES[1] },
  ], { indexAxis: "y" });

  desenhar("grafico-mensal", "line", coluna(dados.mensal, "mes"), [
    { label: "Receita (R$)", data: coluna(dados.mensal, "total"), borderColor: CORES[2], backgroundColor: "#678ebc33", fill: true },
  ], { scales: { y: { beginAtZero: true } } });

  desenhar("grafico-motivos", "pie", coluna(dados.motivos, "motivo"), [
    { data: coluna(dados.motivos, "total"), backgroundColor: CORES },
  ]);

  desenhar("grafico-duracao", "bar", coluna(dados.duracao, "nome"), [
    { label: "Dias (média)", data: coluna(dados.duracao, "dias"), backgroundColor: CORES[2] },
  ]);

  return dados.grupos.length;
}

// RF08
async function atualizarTotalPago() {
  const mostrar = (valores) =>
    ["total", "locacoes", "multas"].forEach((campo) => {
      document.getElementById(`pago-${campo}`).textContent = valores ? moeda(valores[campo]) : "—";
    });

  if (!cliente.value) return mostrar();

  const { inicio, fim } = Object.fromEntries(new FormData(filtros));
  const pago = await buscar("/dashboard/total-pago", { cpf: cliente.value, inicio, fim });
  mostrar({ ...pago, total: pago.locacoes + pago.multas });
}

async function atualizar() {
  if (!filtros.reportValidity()) return;
  if (filtros.fim.value < filtros.inicio.value) {
    aviso.textContent = "A data final não pode ser anterior à inicial.";
    return;
  }

  aviso.textContent = "Carregando...";
  try {
    const [quantidade] = await Promise.all([atualizarGraficos(), atualizarTotalPago()]);
    aviso.textContent = quantidade ? "" : "Nenhuma locação ou multa no período.";
  } catch (erro) {
    mostrarErro(erro);
  }
}

async function carregarClientes() {
  const clientes = await buscar("/clientes");
  clientes.forEach((c) => cliente.add(new Option(`${c.nome_completo} (${c.cpf})`, c.cpf)));
}

filtros.addEventListener("submit", (event) => {
  event.preventDefault();
  atualizar();
});
cliente.addEventListener("change", () => atualizarTotalPago().catch(mostrarErro));

carregarClientes().catch(mostrarErro);
atualizar();