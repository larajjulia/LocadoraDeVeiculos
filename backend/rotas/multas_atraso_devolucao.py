from flask import Blueprint, jsonify, request
from servicos.multas_atraso_devolucao import Multas_Atraso_DevolucaoDataBase


multas_atraso_devolucao_blueprint = Blueprint("multa_atraso_devolucao", __name__)

@multas_atraso_devolucao_blueprint.route("/multas_atraso_devolucao", methods=["GET"])
def get_multas_atraso_devolucao():
    id_locacao = request.args.get("id_locacao")
    if id_locacao:
        id_locacao = int(id_locacao)
    return jsonify(Multas_Atraso_DevolucaoDataBase().get_multas_atraso_devolucao(id_locacao)), 200


@multas_atraso_devolucao_blueprint.route("/multas_atraso_devolucao", methods=["POST"])
def post_multas_atraso_devolucao():
        json = request.get_json()
        id_locacao = json.get("id_locacao")
        data_hora = json.get("data_hora")
        Multas_Atraso_DevolucaoDataBase().registra_multa_atraso_devolucao(id_locacao, data_hora)
        return jsonify("Inserir Multa_Atraso_Devolucao")
