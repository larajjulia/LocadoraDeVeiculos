from flask import Blueprint, jsonify, request

from servicos.dashboard import GRUPOS, DashboardDoDatabase

dashboard_blueprint = Blueprint("dashboard", __name__)


@dashboard_blueprint.route("/dashboard", methods=["GET"])
def get_dashboard():
    inicio = request.args.get("inicio", "")
    fim = request.args.get("fim", "")
    agrupar = request.args.get("agrupar", "categoria")

    if not inicio or not fim or agrupar not in GRUPOS:
        return jsonify("Informe o período e um agrupamento válido."), 400

    return jsonify(DashboardDoDatabase().get_dashboard(inicio, fim, agrupar)), 200


@dashboard_blueprint.route("/dashboard/total-pago", methods=["GET"])
def get_total_pago():
    cpf = request.args.get("cpf", "")
    inicio = request.args.get("inicio", "")
    fim = request.args.get("fim", "")

    if not cpf or not inicio or not fim:
        return jsonify("Informe o cliente e o período."), 400

    return jsonify(DashboardDoDatabase().get_total_pago(cpf, inicio, fim)), 200