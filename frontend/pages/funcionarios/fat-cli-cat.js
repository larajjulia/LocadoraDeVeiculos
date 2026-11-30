(() => {
  const URL_SERVIDOR = window.API_URL || 'http://127.0.0.1:8000';

  function formatarMoedaBR(valor) {
    const numero = Number(valor) || 0;
    return `R$ ${numero.toFixed(2).replace('.', ',')}`;
  }

  function normalizarObjeto(obj) {
    if (Array.isArray(obj)) return obj;
    const normalizado = {};
    for (const chave in obj) {
      normalizado[chave.toLowerCase()] = obj[chave];
    }
    return normalizado;
  }

  // Preenche os selects de Cliente e Categoria (ajuste as rotas caso tenham outro nome no seu app.py)
  async function carregarOpcoesFiltros() {
    const selectCpf = document.getElementById('filtro-cpf');
    const selectCat = document.getElementById('filtro-categoria');

    try {
      if (selectCpf) {
        const resCli = await fetch(`${URL_SERVIDOR}/clientes`);
        if (resCli.ok) {
          const clientes = await resCli.json();
          clientes.forEach((raw) => {
            const c = normalizarObjeto(raw);
            const cpf = c.cpf ?? c[0];
            const nome = c.nome_completo ?? c.nome ?? c[1] ?? cpf;
            if (cpf) {
              const opt = document.createElement('option');
              opt.value = cpf;
              opt.textContent = `${nome} (${cpf})`;
              selectCpf.appendChild(opt);
            }
          });
        }
      }

      if (selectCat) {
        const resCat = await fetch(`${URL_SERVIDOR}/categoria`);
        if (resCat.ok) {
          const categorias = await resCat.json();
          categorias.forEach((raw) => {
            const cat = normalizarObjeto(raw);
            const nomeCat = cat.nome ?? cat[1] ?? cat[0];
            if (nomeCat) {
              const opt = document.createElement('option');
              opt.value = nomeCat;
              opt.textContent = nomeCat;
              selectCat.appendChild(opt);
            }
          });
        }
      }
    } catch (erro) {
      console.warn('Não foi possível preencher um dos selects de filtro:', erro);
    }
  }

  async function filtrarValoresCliOuCat(event) {

    if (event) event.preventDefault();

    const tbody = document.getElementById('corpo-tabela-cli-cat');
    const campoTotal = document.getElementById('total-filtrado-cli-cat');
    if (!tbody) return;

    const cpf = document.getElementById('filtro-cpf')?.value || '';
    const categoria = document.getElementById('filtro-categoria')?.value || '';
    const dataInicio = document.getElementById('filtro-data-inicio')?.value || '';
    const dataFim = document.getElementById('filtro-data-fim')?.value || '';

    // Bloqueia a busca se nem cliente nem categoria tiverem sido escolhidos
    if (!cpf && !categoria) {
      tbody.innerHTML = '<tr><td colspan="6" class="texto-centralizado">Selecione um cliente ou uma categoria para consultar.</td></tr>';
      if (campoTotal) campoTotal.innerHTML = '<strong>R$ 0,00</strong>';
      return;
    }

    tbody.innerHTML = '<tr><td colspan="6">Buscando locações...</td></tr>';

    const params = new URLSearchParams();
    if (cpf) params.append('cpf', cpf);
    if (categoria) params.append('categoria', categoria);
    if (dataInicio) params.append('data_inicio', dataInicio);
    if (dataFim) params.append('data_fim', dataFim);

    try {
      const resposta = await fetch(`${URL_SERVIDOR}/locacao/filtro-cli-cat?${params.toString()}`);
      const texto = await resposta.text();

      let dados;
      try {
        dados = JSON.parse(texto);
      } catch {
        console.error(`Erro HTTP ${resposta.status}:`, texto);
        tbody.innerHTML = `<tr><td colspan="6">Erro ${resposta.status} no servidor.</td></tr>`;
        return;
      }

      if (!resposta.ok) {
        tbody.innerHTML = `<tr><td colspan="6">${dados.erro || 'Erro ao buscar locações.'}</td></tr>`;
        return;
      }

      if (!Array.isArray(dados) || dados.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6">Nenhuma locação encontrada para os filtros selecionados.</td></tr>';
        if (campoTotal) campoTotal.innerHTML = '<strong>R$ 0,00</strong>';
        return;
      }

      tbody.innerHTML = '';
      let somaTotal = 0;

      dados.forEach((raw) => {
        const item = normalizarObjeto(raw);

        const idLocacao = item.id_locacao ?? item[0] ?? '-';
        const cliente = item.cliente ?? item[1] ?? '-';
        const cpfItem = item.cpf ?? item[2] ?? '-';
        const catItem = item.categoria ?? item[3] ?? '-';
        const dataRet = item.data_retirada ?? item[4] ?? '-';
        const valor = Number(item.valor_locacao ?? item[5] ?? 0);

        somaTotal += valor;

        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td>#${idLocacao}</td>
          <td><strong>${cliente}</strong></td>
          <td>${cpfItem}</td>
          <td>${catItem}</td>
          <td>${dataRet}</td>
          <td class="valor-destaque">${formatarMoedaBR(valor)}</td>
        `;
        tbody.appendChild(tr);
      });

      if (campoTotal) {
        campoTotal.innerHTML = `<strong>${formatarMoedaBR(somaTotal)}</strong>`;
      }
    } catch (erro) {
      console.error('Erro ao conectar com o servidor:', erro);
      tbody.innerHTML = '<tr><td colspan="6">Falha ao conectar com o servidor back-end.</td></tr>';
    }
  }

  document.addEventListener('DOMContentLoaded', async () => {
    await carregarOpcoesFiltros();
    await filtrarValoresCliOuCat();

    document.getElementById('form-filtro-cli-cat')
      ?.addEventListener('submit', filtrarValoresCliOuCat);
  });
})();