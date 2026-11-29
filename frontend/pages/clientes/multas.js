const API_URL = 'http://127.0.0.1:8000';

// 1. Carrega a lista de clientes no <select> assim que a página abre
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
    console.error('Erro ao carregar lista de clientes:', erro);
    selectCpf.innerHTML = '<option value="">Erro ao carregar clientes</option>';
  }
}

// 2. Busca as multas filtradas (CPF e/ou período) e preenche <section class="cards-multas">
async function buscarEMostrarMultas(event) {
  if (event) event.preventDefault();

  const selectCpf = document.getElementById('input-cpf');
  const cpf = selectCpf ? selectCpf.value : '';
  const dataInicio = document.getElementById('datahora-inicio')?.value || '';
  const dataFim = document.getElementById('datahora-fim')?.value || '';

  const container = document.querySelector('.cards-multas');
  const spanNomeUsuario = document.querySelector('.nome-usuario');

  if (!container) {
    console.error('Elemento <section class="cards-multas"> não encontrado no HTML.');
    return;
  }

  // Atualiza o nome do usuário no topo imediatamente com base na seleção do <select>
  if (spanNomeUsuario && selectCpf) {
    if (cpf) {
      const textoOpcao = selectCpf.options[selectCpf.selectedIndex].text;
      spanNomeUsuario.textContent = textoOpcao.split(' (')[0];
    } else {
      spanNomeUsuario.textContent = 'Todos os Clientes';
    }
  }

  container.innerHTML = '<p>Buscando multas...</p>';

  const params = new URLSearchParams();
  if (cpf) params.append('cpf', cpf);
  if (dataInicio) params.append('datahora_inicio', dataInicio);
  if (dataFim) params.append('datahora_fim', dataFim);

  try {
    const resposta = await fetch(`${API_URL}/multas_cliente?${params.toString()}`);
    const texto = await resposta.text();

    let multas;
    try {
      multas = JSON.parse(texto);
    } catch {
      console.error(`Resposta inválida do servidor (Status ${resposta.status}):`, texto);
      container.innerHTML = `<p>Erro ${resposta.status} no servidor. Verifique o terminal do Python.</p>`;
      return;
    }

    container.innerHTML = '';

    if (!resposta.ok) {
      container.innerHTML = `<p>${multas.erro || 'Erro ao buscar multas.'}</p>`;
      return;
    }

    if (!Array.isArray(multas) || multas.length === 0) {
      container.innerHTML = '<p>Nenhuma multa encontrada para os filtros selecionados.</p>';
      return;
    }

    // Normaliza chaves do objeto JSON para minúsculo (evita falha entre ID_Locacao e id_locacao)
    const normalizar = (obj) => {
      if (Array.isArray(obj)) return obj;
      const novo = {};
      for (const chave in obj) {
        novo[chave.toLowerCase()] = obj[chave];
      }
      return novo;
    };

    // Gera cada <article class="card"> mantendo exatamente a estrutura e classes do seu HTML/CSS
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

// Formata timestamp para padrão brasileiro (DD/MM/AAAA HH:MM)
function formatarDataHora(dataStr) {
  if (!dataStr) return '-';
  const data = new Date(dataStr);
  return isNaN(data.getTime())
    ? dataStr
    : data.toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' });
}

// Inicialização ao carregar a página
window.addEventListener('DOMContentLoaded', () => {
  carregarClientesNoSelect();
  buscarEMostrarMultas();
});

// Evento de envio do formulário de filtro
const formMultas = document.getElementById('form-filtro-multas');
if (formMultas) {
  formMultas.addEventListener('submit', buscarEMostrarMultas);
}