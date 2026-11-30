const API_URL = 'http://127.0.0.1:8000';

// Carrega os clientes no <select> assim que a página abre
async function carregarClientesNoSelect() {
  const selectCpf = document.getElementById('input-cpf');
  if (!selectCpf) return;

  try {
    const resposta = await fetch(`${API_URL}/clientes`);
    const clientes = await resposta.json();

    selectCpf.innerHTML = '<option value="">Selecione um cliente...</option>';

    clientes.forEach((cli) => {
      const cpf = cli.cpf ?? cli[0];
      const nome = cli.nome_completo ?? cli[1];

      const option = document.createElement('option');
      option.value = cpf;
      option.textContent = `${nome} (${cpf})`;
      selectCpf.appendChild(option);
    });
  } catch (erro) {
    console.error('Erro ao carregar clientes:', erro);
    selectCpf.innerHTML = '<option value="">Erro ao carregar clientes</option>';
  }
}

window.addEventListener('DOMContentLoaded', carregarClientesNoSelect);

// Busca as reservas do cliente selecionado e preenche a tabela
document.getElementById('form-busca-cpf').addEventListener('submit', async (event) => {
  event.preventDefault();

  const cpf = document.getElementById('input-cpf').value;
  if (!cpf) return;

  // Encontra o <tbody> da tabela mesmo se o ID não tiver sido colocado nele
  const tbody = document.getElementById('corpo-tabela-reservas') || document.querySelector('table tbody');
  const spanNomeUsuario = document.querySelector('.nome-usuario');

  if (!tbody) {
    console.error('Elemento <tbody> não encontrado no HTML.');
    return;
  }

  tbody.innerHTML = '<tr><td colspan="7">Buscando reservas...</td></tr>';

  try {
    const resposta = await fetch(`${API_URL}/minhas-reservas?cpf=${encodeURIComponent(cpf)}`);
    const reservas = await resposta.json();

    tbody.innerHTML = '';

    if (!resposta.ok) {
      tbody.innerHTML = `<tr><td colspan="7">${reservas.erro || 'Erro na busca.'}</td></tr>`;
      return;
    }

    if (!Array.isArray(reservas) || reservas.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7">Nenhuma reserva encontrada para este cliente.</td></tr>';
      return;
    }

    // Normaliza chaves do JSON para minúsculo
    const normalizar = (obj) => {
      if (Array.isArray(obj)) return obj;
      const novo = {};
      for (const chave in obj) {
        novo[chave.toLowerCase()] = obj[chave];
      }
      return novo;
    };

    // Atualiza o nome que aparece na página do usuário
    const primeiro = normalizar(reservas[0]);
    const nomeCliente = primeiro.nome_completo ?? primeiro[1] ?? 'Cliente';
    if (spanNomeUsuario) {
      spanNomeUsuario.textContent = nomeCliente;
    }

    // Preenche cada linha da tabela
    reservas.forEach((itemOriginal) => {
      const r = normalizar(itemOriginal);

      const id = r.id_locacao ?? r[0] ?? '-';
      const modelo = r.modelo ?? r[1] ?? '-';
      const categoria = r.categoria ?? r.nome ?? r[2] ?? '-';
      const placa = r.placa_veiculo ?? r[3] ?? '-';
      const retirada = formatarDataHora(r.datahora_retirada ?? r[4]);
      const prevDevolucao = formatarDataHora(r.datahora_devolucao_prevista ?? r[5]);
      const efetDevolucao = (r.datahora_devolucao_efetiva || r[6])
        ? formatarDataHora(r.datahora_devolucao_efetiva ?? r[7])
        : 'Em andamento';
      const valor_locacao = Number(r.valor_locacao ?? r[8] ?? 0);
      const valor_multa = Number(r.valor_multa ?? r[9] ?? 0);

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${id}</td>
        <td>${modelo}</td>
        <td>${categoria}</td>
        <td>${placa}</td>
        <td>${retirada}</td>
        <td>${prevDevolucao}</td>
        <td>${efetDevolucao}</td>
        <td>R$ ${valor_locacao.toFixed(2).replace('.', ',')}</td>
        <td>R$ ${valor_multa.toFixed(2).replace('.', ',')}</td>
      `;
      tbody.appendChild(tr);
    });
  } catch (erro) {
    console.error('Erro ao buscar reservas:', erro);
    tbody.innerHTML = '<tr><td colspan="7">Falha ao conectar com o servidor.</td></tr>';
  }
});

function formatarDataHora(dataStr) {
  if (!dataStr) return '-';
  const data = new Date(dataStr);
  return isNaN(data.getTime())
    ? dataStr
    : data.toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
}