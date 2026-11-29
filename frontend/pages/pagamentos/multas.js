const API_URL = 'http://127.0.0.1:8000';

// 1. Preenche o <select> de clientes
async function carregarClientesNoSelect() {
  const selectCpf = document.getElementById('input-cpf');
  if (!selectCpf) return;

  try {
    const resposta = await fetch(`${API_URL}/clientes`);
    const clientes = await resposta.json();

    selectCpf.innerHTML = '<option value="">Todos os clientes...</option>';

    clientes.forEach((cli) => {
      const cpf = cli.cpf ?? cli.CPF ?? cli[0];
      const nome = cli.nome_completo ?? cli.Nome_Completo ?? cli[1];

      const option = document.createElement('option');
      option.value = cpf;
      option.textContent = `${nome} (${cpf})`;
      selectCpf.appendChild(option);
    });
  } catch (erro) {
    console.error('Erro ao carregar clientes:', erro);
  }
}

// 2. Preenche o <select> de categorias
async function carregarCategoriasNoSelect() {
  const selectCat = document.getElementById('input-categoria');
  if (!selectCat) return;

  try {
    const resposta = await fetch(`${API_URL}/categoria`);
    const categorias = await resposta.json();

    selectCat.innerHTML = '<option value="">Todas as categorias...</option>';

    categorias.forEach((cat) => {
      const nome = cat.nome ?? cat.Nome ?? cat[1] ?? id;

      const option = document.createElement('option');
      option.value = nome;
      option.textContent = nome;
      selectCat.appendChild(option);
    });
  } catch (erro) {
    console.error('Erro ao carregar categorias:', erro);
  }
}

// 3. Busca as multas filtradas e renderiza as linhas da tabela
async function buscarEMostrarMultas(event) {
  if (event) event.preventDefault();

  const selectCpf = document.getElementById('input-cpf');
  const cpf = selectCpf ? selectCpf.value : '';
  const categoria = document.getElementById('input-categoria')?.value || '';
  const dataInicio = document.getElementById('datahora-inicio')?.value || '';
  const dataFim = document.getElementById('datahora-fim')?.value || '';

  const tbody = document.getElementById('corpo-tabela-multas');
  const spanNomeUsuario = document.querySelector('.nome-usuario');

  if (!tbody) return;

  if (spanNomeUsuario && selectCpf) {
    if (cpf) {
      const textoOpcao = selectCpf.options[selectCpf.selectedIndex].text;
      spanNomeUsuario.textContent = textoOpcao.split(' (')[0];
    } else {
      spanNomeUsuario.textContent = 'Todos os Clientes';
    }
  }

  tbody.innerHTML = '<tr><td colspan="7">Buscando multas...</td></tr>';

  const params = new URLSearchParams();
  if (cpf) params.append('cpf', cpf);
  if (categoria) params.append('categoria', categoria);
  if (dataInicio) params.append('datahora_inicio', dataInicio);
  if (dataFim) params.append('datahora_fim', dataFim);

  try {
    const resposta = await fetch(`${API_URL}/multas_cliente?${params.toString()}`);
    const multas = await resposta.json();

    tbody.innerHTML = '';

    if (!resposta.ok) {
      tbody.innerHTML = `<tr><td colspan="7">${multas.erro || 'Erro ao buscar multas.'}</td></tr>`;
      return;
    }

    if (!Array.isArray(multas) || multas.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7">Nenhuma multa encontrada para os filtros selecionados.</td></tr>';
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

    multas.forEach((itemOriginal) => {
      const m = normalizar(itemOriginal);

      const nomeCliente = m.nome_completo ?? m.nome_completo ?? m[0] ?? '-';
      const cpfCliente = m.cpf ?? m[1] ?? '-';
      const idLocacao = m.id_locacao ?? m[2] ?? '-';
      const nomeCategoria = m.nome ?? m.nome_categoria ?? m[3] ?? '-';
      const modeloCarro = m.modelo ?? m.modelo ?? m[4] ?? '';
      const dataHora = formatarDataHora(m.data_hora ?? m[5]);
      const valor = Number(m.valor_multa ?? m[6] ?? 0);
      const tipoMulta = m.tipo_multa ?? m[7] ?? 'Multa';
      const detalhe = m.detalhe_subclasse ?? m[8] ?? '';
      const status = m.status ?? m[9] ?? '';

      const tipoCompleto = detalhe && detalhe !== '-' ? `${tipoMulta} (${detalhe})` : tipoMulta;
      const veiculoTexto = modeloCarro ? `${nomeCategoria} — ${modeloCarro}` : nomeCategoria;

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>#${idLocacao}</td>
        <td><strong>${nomeCliente}</strong><br><small>${cpfCliente}</small></td>
        <td>${veiculoTexto}</td>
        <td><span class="badge-multa">${tipoCompleto}</span></td>
        <td>${dataHora}</td>
        <td class="valor-destaque">R$ ${valor.toFixed(2).replace('.', ',')}</td>
        <td>${status}</td>
      `;

      tbody.appendChild(tr);
    });
  } catch (erro) {
    console.error('Erro ao conectar com o servidor:', erro);
    tbody.innerHTML = '<tr><td colspan="7">Falha ao conectar com o servidor back-end.</td></tr>';
  }
}

function formatarDataHora(dataStr) {
  if (!dataStr) return '-';
  const data = new Date(dataStr);
  return isNaN(data.getTime())
    ? dataStr
    : data.toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
}

window.addEventListener('DOMContentLoaded', () => {
  carregarClientesNoSelect();
  carregarCategoriasNoSelect();
  buscarEMostrarMultas();
});

const formMultas = document.getElementById('form-filtro-multas');
if (formMultas) {
  formMultas.addEventListener('submit', buscarEMostrarMultas);
}