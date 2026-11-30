from flask import Blueprint
from flask import jsonify, request

from servicos.carro import CarrosDoDatabase

carros_blueprint = Blueprint("carro", __name__)

@carros_blueprint.route("/carros", methods=["GET"])
def get_carros():
    categoria = request.args.get("categoria", "")
    cliente = request.args.get("cliente", "")
    locacao = request.args.get("locacao", "")
    return jsonify(CarrosDoDatabase().get_carros(categoria, cliente, locacao)), 200

@carros_blueprint.route("/carros_registrar", methods=["POST"])
def post_carros():
    json = request.get_json()
    categoria = json["categoria"]
    placa_veiculo = json["placa_veiculo"]
    modelo = json["modelo"]
    quilometragem = json["quilometragem"]
    estado = json["estado"]
    valor_seguro = json["valor_seguro"]
    valor_diaria = json["valor_diaria"]
    CarrosDoDatabase().registra_carro(categoria, placa_veiculo, modelo, quilometragem, estado, valor_seguro, valor_diaria)
    return jsonify("Cadastro de carro feito com sucesso!"), 200

@carros_blueprint.route("/carros/catalogo", methods=["GET"])
def get_catalogo():
    return jsonify(CarrosDoDatabase().get_catalogo()), 200

@carros_blueprint.route("/carros/modelos-disponiveis", methods=["GET"])
def get_modelos_disponiveis():
    modelo = request.args.get("modelo", "")
    retirada = request.args.get("retirada", "")
    devolucao = request.args.get("devolucao", "") 
    
    if not modelo or not retirada or not devolucao:
        return jsonify("Informe o modelo e a data/hora."), 400

    return jsonify(CarrosDoDatabase().get_modelos_disponiveis(modelo, retirada, devolucao)), 200

@carros_blueprint.route("/carros/carros-bloqueados", methods=["GET"])
def get_carros_bloqueados():
    retirada = request.args.get("retirada", "")
    devolucao = request.args.get("devolucao", "")
    
    if not retirada or not devolucao:
        return jsonify("Informe a retirada e a devolucao."), 400

    return jsonify(CarrosDoDatabase().get_carros_bloqueados(retirada, devolucao)), 200

@carros_blueprint.route("/carros/historico", methods=["GET"])
def get_historico():
    placa = request.args.get("placa", "").strip().upper()
    meses = request.args.get("meses", "")

    if not placa or not meses.isdigit() or int(meses) < 1:
        return jsonify("Informe a placa e o período em meses."), 400

    historico = CarrosDoDatabase().get_historico(placa, int(meses))
    for periodo in historico:
        periodo["inicio"] = periodo["inicio"].isoformat()
        periodo["fim"] = periodo["fim"].isoformat()
    return jsonify(historico), 200

#RF09
@carros_blueprint.route("/carros/taxa-de-utilizacao-da-frota", methods=["GET"])
def get_taxaDeUtilizacao():
    categoria = request.args.get("categoria", "")

    return jsonify()

# RF02
@carros_blueprint.route("/carros/manutencao", methods=["POST"])
def post_manutencao():
    json = request.get_json() or {}
    placa = str(json.get("placa", "")).strip().upper()
    inicio = json.get("inicio", "")
    fim = json.get("fim") or None

    if not placa or not inicio:
        return jsonify({"erro": "Informe a placa e o início da manutenção."}), 400
    if fim and fim < inicio:
        return jsonify({"erro": "O fim não pode ser antes do início."}), 400

    CarrosDoDatabase().registra_manutencao(placa, inicio, fim)
    return jsonify("Manutenção registrada. Veículo bloqueado no período."), 200
