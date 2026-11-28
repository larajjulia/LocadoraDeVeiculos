from flask import Blueprint
from flask import jsonify, request
from datetime import date

from servicos.categoria import CategoriaDatabase

categoria_blueprint = Blueprint("categoria", __name__)

@categoria_blueprint.route("/categoria", methods=["GET"])
def get_categoria():
    id_categoria = request.args.get("id_categoria", "")
    nome = request.args.get("nome", "")
    valor_diaria = request.args.get("valor_diaria", "")
    return jsonify(CategoriaDatabase().get_carros(id_categoria, nome, valor_diaria)), 200

@categoria_blueprint.route("/categoria_registrar", methods=["POST"])
def post_categoria():
    json = request.get_json()
    id_categoria = json["id_categoria"]
    nome = json["nome"]
    valor_diaria = json["valor_diaria"]
    CategoriaDatabase().registra_categoria(id_categoria, nome, valor_diaria)
    return jsonify("Cadastro feito com sucesso!"), 200


@categoria_blueprint.route("/categoria/taxa_de_utilizacao", methods=["GET"])
def get_categoria_taxadeutilizacao():
    id_categoria = request.args.get("id_categoria", "")
    dataI = request.args.get("dataI", "")
    dataF = request.args.get("dataF", "")

    if not id_categoria or not dataI or not dataF:
        return jsonify({"erro": "Informe id_categoria, dataI e dataF."}), 400

    try:
        dataI = date.fromisoformat(dataI)
        dataF = date.fromisoformat(dataF)
    except ValueError:
        return jsonify({"erro": "Datas devem estar no formato AAAA-MM-DD."}), 400

    if dataF <= dataI:
        return jsonify({"erro": " A data final deve ser maior que a data de início."}), 400

    resultado = CategoriaDatabase().get_categoria_taxadeutilizacao(id_categoria, dataI, dataF)
    return jsonify(resultado), 200