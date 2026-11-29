const API = "http://localhost:8000/carros/modelos-disponiveis"; // confira sua rota

const form = document.getElementById("form-busca");
const lista = document.getElementById("lista-carros");
const mensagem = document.getElementById("mensagem");
const template = document.getElementById("card-carro");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const params = new URLSearchParams(new FormData(form)); // usa os "name" dos inputs
  // TODO: validar se a devolução é depois da retirada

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

  mensagem.textContent = carros[0].modelo !== modeloPedido
    ? `${modeloPedido} indisponível. Veja outras opções:`
    : "";

  carros.forEach((carro) => {
    const card = template.content.cloneNode(true);
    card.querySelector(".card-modelo").textContent = carro.modelo;
    card.querySelector(".card-preco").textContent =
      `R$ ${Number(carro.valor_diaria).toFixed(2)}/dia`;
    // TODO: demais informações e ação do botão "Alugar"
    lista.appendChild(card);
  });
}