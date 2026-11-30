const API_URL = 'http://127.0.0.1:8000';

async function carregarValorPorCategoria(event) {
  if (event) event.preventDefault();

  const dataInicio = document.getElementById('cat-data-inicio')?.value || '';
  const dataFim = document.getElementById('cat-data-fim')?.value || '';
  const tbody = document.getElementById('corpo-tabela-valor-categoria');

  if (!tbody) return;

  tbody.innerHTML = '<tr><td colspan="3">Buscando faturamento...</td></tr>';

  const params = new URLSearchParams();
  if (dataInicio) params.append('data_inicio', dataInicio);
  if (dataFim) params.append('data_fim', dataFim);

  try {
    const resposta = await fetch(`${API_URL}/locacao/valor-por-categoria?${params.toString()}`);
    const dados = await resposta.json();

    tbody.innerHTML = '';

    if (!resposta.ok) {
      tbody.innerHTML = `<tr><td colspan="3">${dados.erro || 'Erro ao buscar dados.'}</td></tr>`;
      return;
    }

    if (!Array.isArray(dados) || dados.length === 0) {
      tbody.innerHTML = '<tr><td colspan="3">Nenhuma locação encontrada neste período.</td></tr>';
      return;
    }

    // Normaliza chaves do JSON para minúsculo (PostgreSQL retorna em minúsculo por padrão)
    const normalizar = (obj) => {
      if (Array.isArray(obj)) return obj;
      const novo = {};
      for (const chave in obj) {
        novo[chave.toLowerCase()] = obj[chave];
      }
      return novo;
    };

    dados.forEach((itemOriginal) => {
      const item = normalizar(itemOriginal);

      const nomeCategoria = item.nome ?? item[0] ?? '-';
      const qtdLocacoes = Number(item.qtd_locacoes ?? item[1] ?? 0);
      const valorTotal = Number(item.valor_locacao_total ?? item[2] ?? 0);

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${nomeCategoria}</strong></td>
        <td>${qtdLocacoes}</td>
        <td class="valor-destaque">R$ ${valorTotal.toFixed(2).replace('.', ',')}</td>
      `;

      tbody.appendChild(tr);
    });
  } catch (erro) {
    console.error('Erro ao conectar com o servidor:', erro);
    tbody.innerHTML = '<tr><td colspan="3">Falha ao conectar com o servidor back-end.</td></tr>';
  }
}

window.addEventListener('DOMContentLoaded', () => {
  carregarValorPorCategoria();
});

const formCategoria = document.getElementById('form-filtro-categoria');
if (formCategoria) {
  formCategoria.addEventListener('submit', carregarValorPorCategoria);
}