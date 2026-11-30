from flask import Blueprint, jsonify, request
from servicos.locacoes import LocacaoDatabase
from servicos.carro import CarrosDoDatabase

locacao_blueprint = Blueprint("locacao", __name__)


@locacao_blueprint.route("/minhas-reservas", methods=["GET"])
def get_locacao():
   #cpf =  request.args.get("cpf", "")

   cpf = request.args.get('cpf', '').strip()

   if not cpf:
      return jsonify({'erro': 'CPF do cliente não informado.'}), 400

   placa_veiculo = request.args.get("placa_veiculo", "")
   id_locacao = request.args.get("id_locacao", "")
   data_retirada = request.args.get("data_retirada", "")

   linhas = LocacaoDatabase().get_locacao(cpf, placa_veiculo, id_locacao, data_retirada)
   return jsonify(linhas),200

# solicitar uma locação
#@locacao_blueprint.route("/locacao_registrar", methods=["POST"])
#def post_locacao():
 #  json = request.get_json()
  # cnh = json.get("cnh")
   #data_retirada = json.get("data_retirada")
   #data_devolucao_prevista = json.get("data_devolucao_prevista")
   #data_devolucao_efetiva = json.get("data_devolucao_prevista") # temporariamente, a data efetiva é a prevista
   #id_locacao = json.get("id_locacao")
   #cpf = json.get("cpf")
   #placa_veiculo = json.get("placa_veiculo")

   # o valor da locação é calculada depois
   #valor_locacao = 0
   #valor_total = 0

   #LocacaoDatabase().registra_locacao(cnh, valor_locacao, valor_total, data_retirada, data_devolucao_prevista, data_devolucao_efetiva, id_locacao, cpf, placa_veiculo)

  # LocacaoDatabase().atualiza_estado(placa_veiculo)

   #return jsonify("Nova locação registrada!"), 200




@locacao_blueprint.route("/locacao_registrar", methods=["POST"])
def post_locacao():
   json = request.get_json()
   cnh = json.get("cnh")
   data_retirada = json.get("data_retirada")
   data_devolucao_prevista = json.get("data_devolucao_prevista")
   data_devolucao_efetiva = json.get("data_devolucao_prevista")
   cpf = json.get("cpf")
   placa_veiculo = json.get("placa_veiculo")

   valor_locacao = 0
   valor_total = 0
   
    # RF02: bloqueia veículo em manutenção (preventiva ou corretiva)
   if CarrosDoDatabase().placa_em_manutencao(placa_veiculo, data_retirada, data_devolucao_prevista):
      return jsonify({"erro": "Veículo indisponível: em manutenção no período solicitado."}), 409


   try:
      db = LocacaoDatabase()
      id_locacao = db.proximo_id_locacao()

      db.registra_locacao(cnh, valor_locacao, valor_total, data_retirada,
                          data_devolucao_prevista, data_devolucao_efetiva,
                          id_locacao, cpf, placa_veiculo)
      db.atualiza_estado(placa_veiculo)
   except Exception as e:
      return jsonify({"erro": f"Não foi possível registrar a locação: {e}"}), 400

   return jsonify({"mensagem": "Nova locação registrada!", "id_locacao": id_locacao}), 201

# calcula o valor da locação solicitada
@locacao_blueprint.route("/locacao_registrar/calcula_valor", methods=["POST"])
def calcula_locacao():
   id_locacao = request.args.get("id_locacao", "")
   LocacaoDatabase().calcula_locacao(id_locacao)
   return jsonify("Valor da locação calculado!"), 200

# retorna a soma dos valores das locações realizadas em um determinado período, agrupado por categoria de veículo, contabilizando também
# o número de locações realizadas por categoria
@locacao_blueprint.route("/locacao/valor-por-categoria", methods=["GET"])
def get_valorPorCategoria():
   data_inicio =  request.args.get("data_inicio", "")
   data_fim =  request.args.get("data_fim", "")

   # Se vier apenas a data, ajusta o horário do fim do dia
   if data_fim and len(data_fim) == 10:
      data_fim = f"{data_fim} 23:59:59"

   linhas = LocacaoDatabase().get_valorPorCategoria(data_inicio, data_fim)
   return jsonify(linhas),200


# retorna a soma dos valores das locações realizadas em um determinado período, agrupado por cliente, contabilizando também
# o número de locações realizadas por categoria
@locacao_blueprint.route("/locacao/valor-por-cliente", methods=["GET"])
def get_valorPorCliente():
   data_inicio =  request.args.get("data_inicio", "")
   data_fim =  request.args.get("data_fim", "")
   linhas = LocacaoDatabase().get_valorPorCliente(data_inicio, data_fim)

   return jsonify(linhas),200


# retorna os valores das locações realizadas em um determinado período, para um determinado cliente ou determinada categoria
@locacao_blueprint.route("/locacao/filtro-cli-cat", methods=["GET"])
def get_valorParaCliOuCat():
   cpf =  request.args.get("cpf", "")
   categoria =  request.args.get("categoria", "")
   data_inicio =  request.args.get("data_inicio", "")
   data_fim =  request.args.get("data_fim", "")
   linhas = LocacaoDatabase().get_valoresParaCliOuCat(cpf, categoria, data_inicio, data_fim)

   return jsonify(linhas),200


#RF08 Calcula o valor total pago por um cliente em um determinado período.

@locacao_blueprint.route("/locacao/total-pago", methods=["GET"])
def get_total_pago():
   cpf =  request.args.get("cpf", "")
   data_inicio = request.args.get("data_inicio", "")
   data_fim = request.args.get("data_fim", "")

   if not cpf or not data_inicio or not data_fim:
      return jsonify({"erro": "Informe cpf, data_inicio e data_fim"}), 400

   total = LocacaoDatabase().calcula_valor_total_pago(cpf, data_inicio, data_fim)
   return jsonify({"cpf": cpf, "data_inicio": data_inicio,"data_fim": data_fim, "total_pago": total}), 200

