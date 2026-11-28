from flask import Blueprint, jsonify, request
from servicos.pagamento_multa import Pagamento_MultaDataBase
from datetime import datetime

pagamento_multa_blueprint = Blueprint("pagamento_multa", __name__)

@pagamento_multa_blueprint.route("/pagamento_multa", methods=["GET"])
def get_pagamento_multa():
    id_locacao = request.args.get("id_locacao")
    if id_locacao:
        id_locacao = int(id_locacao)
    return jsonify(Pagamento_MultaDataBase().get_pagamento_multa(id_locacao)), 200


@pagamento_multa_blueprint.route("/pagamento_multa", methods=["POST"])
def post_pagamento_multa():
        json = request.get_json()
        forma_pagamento = json.get("forma_pagamento")
        data_hora_pagamento = json.get("data_hora_pagamento") or datetime.now()
        id_locacao = json.get("id_locacao")
        data_hora_multa = json.get("data_hora_multa")

        try:
            resultado = Pagamento_MultaDataBase().registra_pagamento_multa(forma_pagamento, id_locacao, data_hora_multa, data_hora_pagamento)
        except ValueError as e:
            return jsonify({"erro": str(e)}), 409

        if resultado is None:
            return jsonify({"erro": "Locação não possui multa"}), 404
        
        return jsonify("Pagamento da multa registrado"), 201

