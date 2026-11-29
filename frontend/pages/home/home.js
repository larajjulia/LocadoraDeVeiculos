const API = "http://localhost:8000/carros/modelos-disponiveis"; // confira sua rota

const form = document.getElementById("form-busca");
const lista = document.getElementById("lista-carros");
const mensagem = document.getElementById("mensagem");
const template = document.getElementById("card-carro");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const params = new URLSearchParams(new FormData(form)); 
  

  lista.replaceChildren();
  mensagem.textContent = "Buscando...";

  try {
    const response = await fetch(`${API}?${params}`);
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    mostrarCarros(await response.json(), params.get("modelo"));
  } catch (erro) {
    console.error(erro);
    mensagem.textContent = "Não foi possível buscar os carros.";
  }
});

function mostrarCarros(carros, modeloPedido) {
  if (carros.length === 0) {
    mensagem.textContent = "Nenhum carro encontrado para essa busca.";
    return;
  }

    mensagem.textContent = modeloPedido && carros[0].modelo !== modeloPedido
    ? `${modeloPedido} indisponível. Veja outras opções:`
    : "";

  carros.forEach((carro) => {
    const card = template.content.cloneNode(true);
    const preencher = (classe, valor) => (card.querySelector(classe).textContent = valor);
    const [marca, ...nome] = carro.modelo.split(" ");

    preencher(".card-modelo", nome.join(" "));
    preencher(".card-marca", marca);
    preencher(".card-categoria", carro.nome_categoria);
    preencher(".card-km", carro.quilometragem);
    preencher(".card-preco", `R$ ${Number(carro.valor_diaria).toFixed(2)}/dia`);

    const img = card.querySelector("img");
    img.alt = carro.modelo;img.onerror = () => {
    img.onerror = null;
    img.src = `/frontend/images/carros/categoria-${carro.categoria}.jpeg`;
    };
    img.src = `/frontend/images/carros/${nomeArquivo(carro.modelo)}.jpeg`;

    lista.appendChild(card);
  });
}

function nomeArquivo(modelo) {
  return modelo.normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().replace(/\s+/g, "-");
}

async function carregarCatalogo() {
  mensagem.textContent = "Carregando carros...";
  try {
    const response = await fetch("http://localhost:8000/carros/catalogo");
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    mostrarCarros(await response.json());
  } catch (erro) {
    console.error(erro);
    mensagem.textContent = "Não foi possível carregar os carros.";
  }
}

carregarCatalogo();

const anterior = document.getElementById("seta-anterior");
const proxima = document.getElementById("seta-proxima");

const rolar = (direcao) =>
  lista.scrollBy({ left: direcao * lista.clientWidth, behavior: "smooth" });

function atualizarSetas() {
  const fim = lista.scrollWidth - lista.clientWidth;
  anterior.style.visibility = lista.scrollLeft > 1 ? "visible" : "hidden";
  proxima.style.visibility = lista.scrollLeft < fim - 1 ? "visible" : "hidden";
}

anterior.addEventListener("click", () => rolar(-1));
proxima.addEventListener("click", () => rolar(1));
lista.addEventListener("scroll", atualizarSetas);
window.addEventListener("resize", atualizarSetas);
new MutationObserver(atualizarSetas).observe(lista, { childList: true }); // quando os cards mudam
atualizarSetas();