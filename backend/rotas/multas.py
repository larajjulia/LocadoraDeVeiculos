from flask import Blueprint, jsonify, request
from servicos.multas import MultasDataBase


multas_blueprint = Blueprint("multa", __name__)

# Exibir multas com filtro de ID da locacao
@multas_blueprint.route("/multas", methods=["GET"])
def get_multas():
    id_locacao = request.args.get("id_locacao")
    if id_locacao:
        id_locacao = int(id_locacao)
    return jsonify(MultasDataBase().get_multas(id_locacao)), 200

# Criar multa
@multas_blueprint.route("/multas", methods=["POST"])
def post_multas():
    json = request.get_json()
    valor_multa = json.get("valor")
    status = json.get("status")
    id_locacao = json.get("id_locacao")
    data_hora = json.get("data_hora")
    MultasDataBase().registra_multa(valor_multa, status, id_locacao, data_hora)
    return jsonify("Inserir Multa")

# Exibir informações das multas do cliente, por período 
@multas_blueprint.route("/multas_cliente", methods=["GET"])
def get_exibeMultasCliente():
    cpf = request.args.get('cpf', '').strip() or None
    categoria = request.args.get('categoria', '').strip() or None
    datahora_inicio = request.args.get('datahora_inicio', '').strip() or None
    datahora_fim = request.args.get('datahora_fim', '').strip() or None

    resultado = MultasDataBase().get_exibeMultasCliente(cpf, categoria, datahora_inicio, datahora_fim)
    return jsonify(resultado),200  

#RF07 Exibir valor das multas geradas em um periodo, pesquisa por cliente ou categoria 
@multas_blueprint.route("/multas_exibir", methods=["GET"])
def get_exibeMultas():
    nome_completo = request.args.get("nome_completo", "")
    id_locacao = request.args.get("id_locacao", "")
    categoria = request.args.get("categoria", "")
    dataI = request.args.get("dataI", "")
    dataF = request.args.get("dataF", "")

    resultado = MultasDataBase().get_exibeMultas( dataI, dataF, nome_completo, id_locacao, categoria)
    return jsonify(resultado),200  
    

#RF06 Calcula multas por atraso de devolução ou avarias geradas
@multas_blueprint.route("/multas/calcular", methods=["POST"])
def post_calcula_multa():
    json = request.get_json()
    id_locacao = json.get("id_locacao")
    grau = json.get("grau")

    try:
        total = MultasDataBase().calcula_multa(id_locacao, grau)

    except ValueError as e:
        return jsonify({"erro": str(e)}), 409

    if total is None:
        return jsonify({"erro": "Locação não encontrada ou ainda não devolvida"}), 400

    return jsonify({"id_locacao": id_locacao, "valor_multa": total}), 200

