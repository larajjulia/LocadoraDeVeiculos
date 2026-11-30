window.API_URL = window.API_URL || 'http://127.0.0.1:8000';

async function carregarValorPorCliente(event) {
  if (event) event.preventDefault();

  const dataInicio = document.getElementById('cli-data-inicio')?.value || '';
  const dataFim = document.getElementById('cli-data-fim')?.value || '';
  const tbody = document.getElementById('corpo-tabela-valor-cliente');

  if (!tbody) return;

  tbody.innerHTML = '<tr><td colspan="4">Buscando faturamento por cliente...</td></tr>';

  const params = new URLSearchParams();
  if (dataInicio) params.append('data_inicio', dataInicio);
  if (dataFim) params.append('data_fim', dataFim);

  try {
    const resposta = await fetch(`${window.API_URL}/locacao/valor-por-cliente?${params.toString()}`);
    const texto = await resposta.text();

    let dados;
    try {
      dados = JSON.parse(texto);
    } catch {
      console.error(`Servidor respondeu com status ${resposta.status}:`, texto);
      tbody.innerHTML = `<tr><td colspan="4">Erro ${resposta.status} no servidor. Verifique o terminal do Python.</td></tr>`;
      return;
    }

    tbody.innerHTML = '';

    if (!resposta.ok) {
      tbody.innerHTML = `<tr><td colspan="4">${dados.erro || 'Erro ao buscar dados.'}</td></tr>`;
      return;
    }

    if (!Array.isArray(dados) || dados.length === 0) {
      tbody.innerHTML = '<tr><td colspan="4">Nenhuma locação encontrada neste período.</td></tr>';
      return;
    }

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

      const cpf = item.cpf ?? item[0] ?? '-';
      const nome = item.nome ?? item.nome_completo ?? item[1] ?? '-';
      const qtdLocacoes = Number(item.qtd_locacoes ?? item[2] ?? 0);
      const valorTotal = Number(item.valor_locacao_total ?? item[3] ?? 0);

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${nome}</strong></td>
        <td>${cpf}</td>
        <td>${qtdLocacoes}</td>
        <td class="valor-destaque">R$ ${valorTotal.toFixed(2).replace('.', ',')}</td>
      `;

      tbody.appendChild(tr);
    });
  } catch (erro) {
    console.error('Erro ao conectar com o servidor:', erro);
    tbody.innerHTML = '<tr><td colspan="4">Falha ao conectar com o servidor back-end.</td></tr>';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const tabelaCliente = document.getElementById('corpo-tabela-valor-cliente');
  if (tabelaCliente) {
    tabelaCliente.innerHTML =
      '<tr><td colspan="4" class="texto-centralizado">Informe o período desejado e clique em Filtrar.</td></tr>';
  }

  const formCliente = document.getElementById('form-filtro-valor-cliente');
  if (formCliente) {
    formCliente.addEventListener('submit', filtrarFaturamentoPorCliente);
  }
});

const formValorCliente = document.getElementById('form-filtro-valor-cliente');
if (formValorCliente) {
  formValorCliente.addEventListener('submit', carregarValorPorCliente);
}