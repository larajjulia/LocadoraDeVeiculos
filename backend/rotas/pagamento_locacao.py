from flask import Blueprint, jsonify, request
from servicos.pagamento_locacao import Pagamento_LocacaoDataBase
from datetime import datetime


pagamento_locacao_blueprint = Blueprint("pagamento_locacao", __name__)

@pagamento_locacao_blueprint.route("/pagamento_locacao", methods=["GET"])
def get_pagamento_locacao():
    id_locacao = request.args.get("id_locacao")
    if id_locacao:
        id_locacao = int(id_locacao)
    return jsonify(Pagamento_LocacaoDataBase().get_pagamento_locacao(id_locacao)), 200

@pagamento_locacao_blueprint.route("/pagamento_locacao", methods=["POST"])
def post_pagamento_locacao():
        json = request.get_json()
        forma_pagamento = json.get("forma_pagamento")
        data_hora = json.get("data_hora") or datetime.now()
        id_locacao = json.get("id_locacao")
        Pagamento_LocacaoDataBase().registra_pagamento_locacao(forma_pagamento, id_locacao, data_hora)
        return jsonify("Inserir Pagamento_Locacao")

