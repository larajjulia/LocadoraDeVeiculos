from flask import Blueprint, jsonify, request
from servicos.multas_avaria import Multas_AvariaDataBase


multas_avaria_blueprint = Blueprint("multa_avaria", __name__)

@multas_avaria_blueprint.route("/multas_avaria", methods=["GET"])
def get_multas_avaria():
    id_locacao = request.args.get("id_locacao")
    if id_locacao:
        id_locacao = int(id_locacao)
    return jsonify(Multas_AvariaDataBase().get_multas_avaria(id_locacao)), 200

@multas_avaria_blueprint.route("/multas_avaria", methods=["POST"])
def post_multas_avaria():
        json = request.get_json()
        id_locacao = json.get("id_locacao")
        grau = json.get("grau")
        data_hora = json.get("data_hora")
        Multas_AvariaDataBase().registra_multa_avaria(id_locacao, grau, data_hora)
        return jsonify("Inserir Multa_Avaria")

