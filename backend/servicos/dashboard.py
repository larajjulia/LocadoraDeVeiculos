from servicos.database.conector import DatabaseManager

# Confira estes nomes de colunas no seu banco e ajuste aqui se forem diferentes
DATA_MULTA = "data_hora"                # multa, multa_atraso_devolucao e multa_avaria
DATA_PAG_LOCACAO = "data_hora"          # pagamento_locacao
DATA_PAG_MULTA = "data_hora_pagamento"  # pagamento_multa
REF_MULTA = "data_hora_multa"           # pagamento_multa (aponta para a multa)

# Só estes agrupamentos são aceitos (nada digitado pelo usuário entra no SQL)
GRUPOS = {
    "categoria": ("ca.id_categoria", "ca.nome"),
    "cliente": ("cl.cpf", "cl.nome_completo"),
}

JOINS = """
    JOIN carro c ON c.placa_veiculo = l.placa_veiculo
    JOIN categoria ca ON ca.id_categoria = c.categoria
    JOIN cliente cl ON cl.cpf = l.cpf
"""


def no_periodo(coluna):
    """Filtro de datas que inclui o dia final inteiro."""
    return f"{coluna} >= %(inicio)s::date AND {coluna} < %(fim)s::date + 1"


class DashboardDoDatabase():
    def __init__(self, db_provider=DatabaseManager()) -> None:
        self.db = db_provider

    def get_dashboard(self, inicio: str, fim: str, agrupar: str):
        chave, nome = GRUPOS[agrupar]
        params = {"inicio": inicio, "fim": fim}

        # RF05 e RF07: locações e multas por categoria ou por cliente
        grupos = f"""
            SELECT nome, SUM(locacoes)::float AS locacoes, SUM(multas)::float AS multas
            FROM (
                SELECT {chave} AS chave, {nome} AS nome,
                       l.valor_locacao AS locacoes, 0 AS multas
                FROM locacao l {JOINS}
                WHERE {no_periodo("l.datahora_retirada")}
                UNION ALL
                SELECT {chave}, {nome}, 0, m.valor_multa
                FROM multa m
                JOIN locacao l ON l.id_locacao = m.id_locacao {JOINS}
                WHERE {no_periodo("m." + DATA_MULTA)}
            ) t
            GROUP BY chave, nome
            ORDER BY locacoes DESC, nome;
        """

        # Receita das locações mês a mês
        mensal = f"""
            SELECT to_char(date_trunc('month', datahora_retirada), 'MM/YYYY') AS mes,
                   SUM(valor_locacao)::float AS total
            FROM locacao
            WHERE {no_periodo("datahora_retirada")}
            GROUP BY date_trunc('month', datahora_retirada)
            ORDER BY date_trunc('month', datahora_retirada);
        """

        # Valor das multas por motivo (uma multa pode ser dos dois tipos)
        motivos = f"""
            SELECT motivo, SUM(valor_multa)::float AS total
            FROM (
                SELECT m.valor_multa,
                       CASE
                           WHEN a.id_locacao IS NOT NULL AND v.id_locacao IS NOT NULL
                               THEN 'Atraso e avaria'
                           WHEN a.id_locacao IS NOT NULL THEN 'Atraso'
                           WHEN v.id_locacao IS NOT NULL THEN 'Avaria'
                           ELSE 'Sem classificação'
                       END AS motivo
                FROM multa m
                LEFT JOIN multa_atraso_devolucao a
                       ON a.id_locacao = m.id_locacao AND a.{DATA_MULTA} = m.{DATA_MULTA}
                LEFT JOIN multa_avaria v
                       ON v.id_locacao = m.id_locacao AND v.{DATA_MULTA} = m.{DATA_MULTA}
                WHERE {no_periodo("m." + DATA_MULTA)}
            ) t
            GROUP BY motivo
            ORDER BY motivo;
        """

        # Duração média (em dias) das locações já devolvidas
        duracao = f"""
            SELECT ca.nome,
                   ROUND((AVG(EXTRACT(EPOCH FROM
                       l.datahora_devolucao_efetiva - l.datahora_retirada)) / 86400)::numeric, 1)::float AS dias
            FROM locacao l {JOINS}
            WHERE l.datahora_devolucao_efetiva IS NOT NULL
              AND {no_periodo("l.datahora_retirada")}
            GROUP BY ca.id_categoria, ca.nome
            ORDER BY ca.nome;
        """

        consultas = {"grupos": grupos, "mensal": mensal, "motivos": motivos, "duracao": duracao}
        return {chave: self.db.execute_select_all(sql, params) for chave, sql in consultas.items()}

    def get_total_pago(self, cpf: str, inicio: str, fim: str):
        # RF08: só entra o que tem pagamento registrado dentro do período
        query = f"""
            SELECT
                (SELECT COALESCE(SUM(l.valor_locacao), 0)
                   FROM locacao l
                  WHERE l.cpf = %(cpf)s
                    AND EXISTS (SELECT 1 FROM pagamento_locacao p
                                 WHERE p.id_locacao = l.id_locacao
                                   AND {no_periodo("p." + DATA_PAG_LOCACAO)})
                )::float AS locacoes,
                (SELECT COALESCE(SUM(m.valor_multa), 0)
                   FROM pagamento_multa p
                   JOIN multa m ON m.id_locacao = p.id_locacao AND m.{DATA_MULTA} = p.{REF_MULTA}
                   JOIN locacao l ON l.id_locacao = m.id_locacao
                  WHERE l.cpf = %(cpf)s
                    AND {no_periodo("p." + DATA_PAG_MULTA)}
                )::float AS multas;
        """
        params = {"cpf": cpf, "inicio": inicio, "fim": fim}
        return self.db.execute_select_all(query, params)[0]