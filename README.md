# Locadora de Veículos

 Um sistema web intuitivo e acessível para gerenciamento da locadora de veiculos "Alocar", em que se divide em um portal para o cliente funcionando como vitrine e para reservas e na administração interna da locadora, construido com HTML, CSS, JavaScript, Python e SQL.

## Funcionalidades

- Cadastro de clientes e consulta do total pago por período.

- Verificação de disponibilidade de veículos por data/hora, sugestão de alternativas e bloqueio para manutenções.

- Cálculo de valores de locação (diárias, categoria e seguro) e de multas por atraso ou avaria.

- Relatórios financeiros e operacionais com valores de locações e multas por período, taxa de utilização/ociosidade da frota e   histórico de cada veículo


## Tecnologias utilizadas

- **Frontend:** HTML5, CSS3, JavaScript 
- **Backend:** Python (Flask)
- **Banco de dados:** PostgreSQL

## Pré-requisitos

É nescessário ter instalado na sua máquina:

- [Python 3.10+](https://www.python.org/)
- [PostgreSQL 14+](https://www.postgresql.org/)
- [Git](https://git-scm.com/)

## Como rodar localmente (via Prompt de Comando / CMD)

### 1. Clone o repositório

Abra o **Prompt de Comando (`cmd`)** e execute:

```cmd
git clone https://github.com/larajjulia/LocadoraDeVeiculos
cd backend
```

### 2. Crie e ative o ambiente virtual Python

```cmd
python -m venv .venv
.venv\Scripts\activate
```

Com o ambiente virtual ativo (aparecerá `(.venv)` no início da linha do `cmd`), instale as dependências:

```cmd
pip install -r requirements.txt
```

### 3. Configure o banco de dados PostgreSQL (via pgAdmin)

1. Abra o **pgAdmin** e conecte-se ao seu servidor PostgreSQL local.
2. Clique com o botão direito em **Databases** > **Create** > **Database...**, dê o nome `[BD_Locadora_De_Veiculos]` e clique em **Save**.
3. Clique com o botão direito sobre o banco criado e selecione **Query Tool**.
4. Abra o arquivo `database\schema.sql` , copie todo o código SQL e cole na **Query Tool** do pgAdmin.
5. Clique no ícone de **Execute / Refresh** (ou pressione `F5`) para criar todas as tabelas.
   ```


### 4. Configure as variáveis de ambiente

Crie uma cópia do arquivo `.env.example` chamada `.env` pelo `cmd`:

```cmd
copy .env.example .env
```

Em seguida, preencha o `.env` com as suas credenciais locais do PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=[BD_Locadora_De_Veiculos]
DB_USER=[postgre]
DB_PASSWORD=[postgre]
```

### 5. Execute a aplicação

Inicie o servidor Python pelo `cmd`:

```cmd
python main.py
```

Acesse a aplicação no navegador pelo endereço local exibido no terminal  `http://127.0.0.1:8000`.

## Estrutura de pastas

```
LocadoraDeVeiculos/
├── backend/
│   ├── rotas/
│   │   ├── __init__.py
│   │   ├── carro.py
│   │   ├── categoria.py
│   │   ├── clientes.py
│   │   ├── locacoes.py
│   │   ├── multas.py
│   │   ├── multas_atraso_devolucao.py
│   │   ├── multas_avaria.py
│   │   ├── pagamento_locacao.py
│   │   └── pagamento_multa.py
│   ├── servicos/
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   └── conector.py
│   │   ├── __init__.py
│   │   ├── calculo_multa.py
│   │   ├── carro.py
│   │   ├── categoria.py
│   │   ├── clientes.py
│   │   ├── locacoes.py
│   │   ├── multas.py
│   │   ├── multas_atraso_devolucao.py
│   │   ├── multas_avaria.py
│   │   ├── pagamento_locacao.py
│   │   └── pagamento_multa.py
│   ├── __init__.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── components/
│   │   ├── footer.css
│   │   ├── footer.html
│   │   ├── header.css
│   │   ├── header.html
│   │   ├── header_perfil.css
│   │   ├── header_perfil.html
│   │   └── reveal.js
│   ├── images/
│   │   ├── carros/
│   │   │   ├── categoria-1.jpeg
│   │   │   ├── categoria-2.jpeg
│   │   │   └── categoria-3.jpeg
│   │   ├── icones/
│   │   │   ├── car.png
│   │   │   ├── location.png
│   │   │   ├── money.png
│   │   │   ├── pesquisar.png
│   │   │   └── price.png
│   │   ├── blue_bill.png
│   │   ├── favicon.png
│   │   ├── Gmail.png
│   │   ├── hero.jpeg
│   │   ├── icone-download.png
│   │   ├── icone-usuario.png
│   │   ├── imgfundocarro.jpeg
│   │   ├── Instagram.png
│   │   └── WhatsApp.png
│   ├── pages/
│   │   ├── cadastro/
│   │   │   ├── cadastro.html
│   │   │   ├── cadastro.js
│   │   │   └── style.css
│   │   ├── clientes/
│   │   │   ├── clientes.html
│   │   │   ├── multas.js
│   │   │   ├── pagamento.html
│   │   │   ├── reservas.js
│   │   │   └── style.css
│   │   ├── dashboard/
│   │   │   ├── dashboard.html
│   │   │   └── style.css
│   │   ├── funcionarios/
│   │   │   ├── funcionario.html
│   │   │   ├── funcionario.js
│   │   │   ├── funcionario_frotas.css
│   │   │   ├── funcionario_frotas.html
│   │   │   └── style.css
│   │   ├── home/
│   │   │   ├── home.html
│   │   │   ├── home.js
│   │   │   └── style.css
│   │   ├── locacao_funcionario/
│   │   │   ├── locacao_funcionario.html
│   │   │   ├── locacao_funcionario.js
│   │   │   └── style.css
│   │   ├── login/
│   │   │   ├── login.html
│   │   │   └── style.css
│   │   ├── pagamentos/
│   │   │   ├── multas.js
│   │   │   ├── pagamentos.html
│   │   │   ├── pagamentos.js
│   │   │   └── style.css
│   │   └── sobre/
│   │       ├── sobre.css
│   │       └── sobre.html
│   ├── index.css
│   └── index.html
└── .gitignore
```

## Páginas Explicadas

### Página Home
Esta é a página de entrada do website, que conta com uma herosection, um campo de pesquisa para os cliente buscarem os veiculos desejados para as datas requeridas, cards com sugestões de principais veiculos, e uma seção de onde estão localizados.
No cabeçalho é renderizado a logo da locadora, assim como seções do website e botão de login.
No rodapé, há novamente a logo e as seções além de icones para redes de contato.

### Página Login
Nesta página é onde o cliente ou funcionário faz login, ou é redirecionado para a página de fazzer cadastro pelo link "não tenho cadastro".

### Página Cadastro
Nesta página o usuário fornece alguns dados nas caixas de input para fazer o cadastro.

### Página Clientes
Está é a pagina de perfil de clientes, aqui eles podem ver suas locações, seus pagamentos a partir do consumo da rota GET com uma requisição HTTP e (eventualmente) avisos e configurações.

### Página Funcionário-Dashboard
Nessa página são apresentados gráficos sobre o contexto atual da locadora.

### Página Funcionário-Locações
Nesta página é apresentada uma barra de pesquisa também utilizando método GET com requisição HTTP para renderizar o resultado da busca por uma locação na tela, além disso é possivel adicionar novas locações e multas com o método POST.

### Página Funcionário-Pagamentos
Nesta página é possivel buscar por pagamentos no caso contas geradas para os clientes, sendo especificadas pelo tipo, e o status delas. São renderizadas após a requisição HTTP.

### Página Sobre
Página simples com um breve texto comentando sobre a locadora.
