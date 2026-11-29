const API_URL = 'http://127.0.0.1:8000';

// 1. Preenche o <select> mantendo "Selecione um cliente..." como primeira opção
async function carregarClientesNoSelect() {
  const selectCpf = document.getElementById('input-cpf');
  if (!selectCpf) return;

  try {
    const resposta = await fetch(`${API_URL}/clientes`);
    const clientes = await resposta.json();

    selectCpf.innerHTML = '<option value="">Selecione um cliente...</option>';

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
    selectCpf.innerHTML = '<option value="">Erro ao carregar clientes</option>';
  }
}

// 2. Valida a seleção do cliente e busca as multas por CPF e período
async function buscarEMostrarMultas(event) {
  if (event) event.preventDefault();

  const selectCpf = document.getElementById('input-cpf');
  const cpf = selectCpf ? selectCpf.value.trim() : '';
  const dataInicio = document.getElementById('datahora-inicio')?.value || '';
  const dataFim = document.getElementById('datahora-fim')?.value || '';

  const container = document.querySelector('.cards-multas');
  const spanNomeUsuario = document.querySelector('.nome-usuario');

  if (!container) return;

  // Bloqueia o filtro caso nenhum cliente tenha sido selecionado
  if (!cpf) {
    if (spanNomeUsuario) {
      spanNomeUsuario.textContent = 'Seu Nome';
    }
    container.innerHTML = '<p>Por favor, selecione um cliente para visualizar as multas.</p>';
    selectCpf?.focus();
    return;
  }

  // Substitui "Seu Nome" pelo nome do cliente selecionado
  if (spanNomeUsuario && selectCpf) {
    const textoOpcao = selectCpf.options[selectCpf.selectedIndex].text;
    spanNomeUsuario.textContent = textoOpcao.split(' (')[0];
  }

  container.innerHTML = '<p>Buscando multas...</p>';

  const params = new URLSearchParams();
  params.append('cpf', cpf);
  if (dataInicio) params.append('datahora_inicio', dataInicio);
  if (dataFim) params.append('datahora_fim', dataFim);

  try {
    const resposta = await fetch(`${API_URL}/multas_cliente?${params.toString()}`);
    const multas = await resposta.json();

    container.innerHTML = '';

    if (!resposta.ok) {
      container.innerHTML = `<p>${multas.erro || 'Erro ao buscar multas.'}</p>`;
      return;
    }

    if (!Array.isArray(multas) || multas.length === 0) {
      container.innerHTML = '<p>Nenhuma multa encontrada para os filtros selecionados.</p>';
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

      const idLocacao = m.id_locacao ?? m[2] ?? '-';
      const dataHora = formatarDataHora(m.data_hora ?? m[3]);
      const valor = Number(m.valor_multa ?? m[4] ?? 0);
      const tipoMulta = m.tipo_multa ?? m[5] ?? 'Multa';
      const detalhe = m.detalhe_subclasse ?? m[6] ?? '';

      const tipoCompleto = detalhe ? `${tipoMulta} (${detalhe})` : tipoMulta;

      const article = document.createElement('article');
      article.classList.add('card');

      article.innerHTML = `
        <img src="../../images/blue_bill.png" alt="Imagem 3D de uma folha de conta branca, em um fundo azul claro">
        <div class="card-conteudo">
          <div class="card-dados">

            <!-- Item 1 (Esquerda da 1ª linha) -->
            <div class="dado-item">
              <span class="rotulo">ID:</span>
              <span class="valor">${idLocacao}</span>
            </div>

            <!-- Item 2 (Direita da 1ª linha) -->
            <div class="dado-item">
              <span class="rotulo">Tipo:</span>
              <span class="valor">${tipoCompleto}</span>
            </div>

            <!-- Item 3 (Linha inteira abaixo) -->
            <div class="dado-item linha-inteira">
              <span class="rotulo">Gerada em:</span>
              <span class="valor">${dataHora}</span>
            </div>

            <!-- Item 4 (Linha inteira abaixo) -->
            <div class="dado-item linha-inteira">
              <span class="rotulo">Valor:</span>
              <span class="valor">R$ ${valor.toFixed(2).replace('.', ',')}</span>
            </div>

          </div>
          <a href="#" class="botao" data-id-locacao="${idLocacao}">
            <img src="../../images/icone-download.png" alt="" class="icone-botao">
            <span>Efetuar pagamento</span>
          </a>
        </div>
      `;

      container.appendChild(article);
    });
  } catch (erro) {
    console.error('Erro ao conectar com o servidor:', erro);
    container.innerHTML = '<p>Falha ao conectar com o servidor back-end.</p>';
  }
}

function formatarDataHora(dataStr) {
  if (!dataStr) return '-';
  const data = new Date(dataStr);
  return isNaN(data.getTime())
    ? dataStr
    : data.toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
}

// Ao abrir a página, carrega apenas o select de clientes e mantém "Seu Nome" aguardando seleção
window.addEventListener('DOMContentLoaded', () => {
  carregarClientesNoSelect();

  const container = document.querySelector('.cards-multas');
  if (container) {
    container.innerHTML = '<p>Selecione o período em que a multa foi gerada.</p>';
  }
});

const formMultas = document.getElementById('form-filtro-multas');
if (formMultas) {
  formMultas.addEventListener('submit', buscarEMostrarMultas);
}