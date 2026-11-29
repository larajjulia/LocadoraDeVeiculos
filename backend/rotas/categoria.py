from flask import Blueprint
from flask import jsonify, request
from datetime import datetime, timedelta


from servicos.categoria import CategoriaDatabase

categoria_blueprint = Blueprint("categoria", __name__)

@categoria_blueprint.route("/categoria", methods=["GET"])
def get_categoria():
    id_categoria = request.args.get("id_categoria", "")
    nome = request.args.get("nome", "")
    valor_diaria = request.args.get("valor_diaria", "")
    return jsonify(CategoriaDatabase().get_categoria(id_categoria, nome, valor_diaria)), 200

@categoria_blueprint.route("/categoria_registrar", methods=["POST"])
def post_categoria():
    json = request.get_json()
    id_categoria = json["id_categoria"]
    nome = json["nome"]
    valor_diaria = json["valor_diaria"]
    CategoriaDatabase().post_categoria(id_categoria, nome, valor_diaria)
    return jsonify("Cadastro feito com sucesso!"), 200


@categoria_blueprint.route("/categoria/taxa_de_utilizacao", methods=["GET"])
def get_categoria_taxadeutilizacao():
    data_inicio = request.args.get("data_inicio")
    data_fim = request.args.get("data_fim")
    id_categoria = request.args.get("id_categoria", type=int)

    if not data_inicio or not data_fim:
        return jsonify({"erro": "Informe data_inicio e data_fim (AAAA-MM-DD)"}), 400

    try:
        dataI = datetime.strptime(data_inicio, "%Y-%m-%d")
        # +1 dia para incluir o último dia selecionado
        dataF = datetime.strptime(data_fim, "%Y-%m-%d") + timedelta(days=1)
    except ValueError:
        return jsonify({"erro": "Formato de data inválido, use AAAA-MM-DD"}), 400

    placa = request.args.get("placa")

    if dataF <= dataI:
        return jsonify({"erro": "data_fim deve ser maior ou igual a data_inicio"}), 400

    if id_categoria or placa:
        # veículos de uma categoria, do mais locado ao mais ocioso
        dados = CategoriaDatabase().get_categoria_taxadeutilizacao(id_categoria, dataI, dataF, placa)
    else:
        # taxa de utilização de todas as categorias
        dados = CategoriaDatabase().get_taxa_por_categoria(dataI, dataF)

    return jsonify(dados), 200