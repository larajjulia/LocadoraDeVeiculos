from flask import Blueprint, jsonify, request
from servicos.multas import MultasDataBase


multas_blueprint = Blueprint("multa", __name__)

@multas_blueprint.route("/multas", methods=["GET"])
def get_multas():
    id_locacao = request.args.get("id_locacao")
    if id_locacao:
        id_locacao = int(id_locacao)
    return jsonify(MultasDataBase().get_multas(id_locacao)), 200

@multas_blueprint.route("/multas", methods=["POST"])
def post_multas():
    json = request.get_json()
    valor_multa = json.get("valor")
    status = json.get("status")
    id_locacao = json.get("id_locacao")
    data_hora = json.get("data_hora")
    MultasDataBase().registra_multa(valor_multa, status, id_locacao, data_hora)
    return jsonify("Inserir Multa")

#RF06 Exibir valor das multas geradas em um periodo, pesquisa por cliente ou categoria 
@multas_blueprint.route("/multas_exibir", methods=["GET"])
def get_exibeMultas():
    nome_completo = request.args.get("nome_completo", "")
    id_locacao = request.args.get("id_locacao", "")
    categoria = request.args.get("categoria", "")
    dataI = request.args.get("dataI", "")
    dataF = request.args.get("dataF", "")

    linhas = MultasDataBase().get_exibeMultas(nome_completo, id_locacao, categoria, dataI, dataF)
    return jsonify(linhas),200  
    
