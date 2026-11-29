const API_BASE = 'http://localhost:8000';

const ROTA_PAGAMENTO_MULTA = '/pagamento_multa';
const ROTA_MULTA_ATRASO = '/multas_atraso_devolucao';
const ROTA_MULTA_AVARIA = '/multas_avaria';

const COLUNAS = 6;

const elForm = document.querySelector('.form-pesquisa');
const elBoxResultado = document.querySelector('.box-visualizacao-pesquisa');
const elTbody = document.getElementById('resultado-pesquisa-pagamentos');

function escapeHtml(valor) {
  return String(valor ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function formatarMoeda(valor) {
  const numero = Number(valor);
  if (Number.isNaN(numero)) return '-';
  return numero.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

function soDigitos(valor) {
  return String(valor ?? '').replace(/\D/g, '');
}

function formatarDataBR(dataISO) {
  if (!dataISO) return '';
  const [a, m, d] = dataISO.split('-');
  return `${d}/${m}/${a}`;
}


function somarTotal(pagamentos) {
  const centavos = pagamentos.reduce(
    (acc, p) => acc + Math.round(Number(p.valor_multa || 0) * 100),
    0
  );
  return centavos / 100;
}

function removerTotal() {
  document.getElementById('total-pago')?.remove();
}

function exibirTotal(total, cpf, dataInicio, dataFim) {
  let el = document.getElementById('total-pago');

  if (!el) {
    el = document.createElement('div');
    el.id = 'total-pago';
    el.className = 'total-pago';
    elBoxResultado.insertBefore(el, elBoxResultado.querySelector('.rodape-box'));
  }

  const quem = cpf ? `cliente (CPF ${cpf})` : 'todos os clientes';

  let periodo = '';
  if (dataInicio && dataFim && dataInicio !== dataFim) {
    periodo = ` de ${formatarDataBR(dataInicio)} a ${formatarDataBR(dataFim)}`;
  } else if (dataInicio) {
    periodo = ` em ${formatarDataBR(dataInicio)}`;
  }

  el.innerHTML = `
    <span>Total pago por ${escapeHtml(quem)}${escapeHtml(periodo)}:</span>
    <strong>${formatarMoeda(total)}</strong>
  `;
}

function mostrarMensagem(texto) {
  removerTotal();
  elTbody.innerHTML = `<tr><td colspan="${COLUNAS}">${escapeHtml(texto)}</td></tr>`;
  elBoxResultado.style.display = 'flex';
}


function chaveMulta(idLocacao, dataHora) {
  const t = new Date(dataHora).getTime();
  return `${idLocacao}|${Number.isNaN(t) ? dataHora : t}`;
}


async function buscarLista(caminho) {
  try {
    const resp = await fetch(`${API_BASE}${caminho}`);
    if (!resp.ok) return [];
    const dados = await resp.json();
    return Array.isArray(dados) ? dados : [];
  } catch {
    return [];
  }
}


async function carregarTiposMulta() {
  const [atrasos, avarias] = await Promise.all([
    buscarLista(ROTA_MULTA_ATRASO),
    buscarLista(ROTA_MULTA_AVARIA),
  ]);

  const mapa = new Map();

  atrasos.forEach((a) => {
    mapa.set(chaveMulta(a.id_locacao, a.data_hora), { atraso: true, avaria: false });
  });

  avarias.forEach((a) => {
    const chave = chaveMulta(a.id_locacao, a.data_hora);
    const atual = mapa.get(chave) || { atraso: false, avaria: false };
    mapa.set(chave, { ...atual, avaria: true, grau: a.grau });
  });

  return mapa;
}

function descreverTipo(info) {
  if (!info) return 'Multa';
  if (info.atraso && info.avaria) return `Atraso + Avaria (${info.grau})`;
  if (info.avaria) return info.grau ? `Avaria (${info.grau})` : 'Avaria no Veículo';
  if (info.atraso) return 'Atraso na Devolução';
  return 'Multa';
}

// Filtro de período pela data do pagamento
function dentroDoPeriodo(dataPagamento, dataInicio, dataFim) {
  if (!dataInicio && !dataFim) return true;

  const t = new Date(dataPagamento).getTime();
  if (Number.isNaN(t)) return false;

  if (dataInicio) {
    const [a, m, d] = dataInicio.split('-').map(Number);
    if (t < new Date(a, m - 1, d).getTime()) return false;
  }

  if (dataFim) {
    const [a, m, d] = dataFim.split('-').map(Number);

    if (t >= new Date(a, m - 1, d + 1).getTime()) return false;
  }

  return true;
}

async function buscarPagamentos(event) {
  if (event) event.preventDefault();

  const id = document.getElementById('id-pagamento')?.value.trim() || '';
  const cpf = soDigitos(document.getElementById('cpf-cliente')?.value);
  const dataInicio = document.getElementById('data-locacao')?.value || '';
  
  const dataFim = document.getElementById('data-fim')?.value || dataInicio;

  mostrarMensagem('Buscando pagamentos...');

  try {
    const params = new URLSearchParams();
    if (id) params.append('id_locacao', id);

    const url = `${API_BASE}${ROTA_PAGAMENTO_MULTA}${params.toString() ? '?' + params : ''}`;

    const [resposta, tipos] = await Promise.all([fetch(url), carregarTiposMulta()]);
    const dados = await resposta.json().catch(() => null);

    if (!resposta.ok) {
      mostrarMensagem(dados?.erro || `Erro ${resposta.status} ao buscar pagamentos.`);
      return;
    }

    let pagamentos = Array.isArray(dados) ? dados : [];

    if (cpf) {
      pagamentos = pagamentos.filter((p) => soDigitos(p.cpf) === cpf);
    }

    pagamentos = pagamentos.filter((p) =>
      dentroDoPeriodo(p.data_hora_pagamento, dataInicio, dataFim)
    );

    if (pagamentos.length === 0) {
      mostrarMensagem('Nenhum pagamento encontrado para os filtros informados.');
      return;
    }

    renderizarTabela(pagamentos, tipos);
    exibirTotal(somarTotal(pagamentos), cpf, dataInicio, dataFim);
  } catch (erro) {
    console.error('Erro ao conectar com o servidor:', erro);
    mostrarMensagem('Falha ao conectar com o servidor back-end.');
  }
}

function renderizarTabela(pagamentos, tipos) {
  elTbody.innerHTML = pagamentos
    .map((p) => {
      const info = tipos.get(chaveMulta(p.id_locacao, p.data_hora_multa));
      return `
        <tr>
          <td>${escapeHtml(p.id_locacao)}</td>
          <td>${escapeHtml(p.cpf ?? '-')}</td>
          <td>${escapeHtml(descreverTipo(info))}</td>
          <td>${formatarMoeda(p.valor_multa)}</td>
          <td>${escapeHtml(p.forma_pagamento ?? '-')}</td>
          <td>${escapeHtml(p.status ?? '-')}</td>
        </tr>
      `;
    })
    .join('');

  elBoxResultado.style.display = 'flex';
}

 if (elForm) {
  elForm.addEventListener('submit', buscarPagamentos);
}