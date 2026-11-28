from servicos.database.conector import DatabaseManager

class CarrosDoDatabase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_carros(self, categoria: str = "", cliente: str = "", locacao: str = ""):
        query = """
                SELECT c.*,
                l.cnh,
                l.valor_locacao,
                l.hora_locacao::text AS hora_locacao,
                l.data_retirada::text AS data_retirada,
                l.data_devolucao_prevista::text AS data_devolucao_prevista,
                l.data_devolucao_efetiva::text AS data_devolucao_efetiva,
                l.id_locacao,
                l.cpf,
                l.placa_veiculo AS placa_veiculo_locacao
                FROM carro c                 
                LEFT JOIN locacao l ON c.placa_veiculo = l.placa_veiculo
                LEFT JOIN cliente cl ON cl.cpf = l.cpf
                """
        if categoria: 
            query+= f"WHERE c.categoria = '{categoria}'\n"

        if locacao:
            if "WHERE" in query:
                query+= f"AND l.placa_veiculo = '{locacao}'\n"
            else:
                query+= f"WHERE l.placa_veiculo = '{locacao}'\n"

        if cliente:
                    if "WHERE" in query:
                        query+= f"AND cl.cpf = '{cliente}'\n"
                    else:
                        query+= f"WHERE cl.cpf = '{cliente}'\n"
        return self.db.execute_select_all(query)

    def registra_carro(self,categoria, placa_veiculo, modelo, quilometragem, estado, valor_seguro, valor_diaria):
        statement = f"INSERT INTO carro (categoria, placa_veiculo, modelo, quilometragem, estado, valor_seguro, valor_diaria) VALUES ('{categoria}', '{placa_veiculo}', '{modelo}', {quilometragem}, '{estado}', {valor_seguro}, {valor_diaria})"
        self.db.execute_statement(statement)

    def get_modelos_disponiveis(self, modelo: str, data_hora: str):
        query = """
                SELECT c.placa_veiculo, c.modelo, c.categoria, c.estado, c.valor_diaria
                FROM carro c
                WHERE c.estado != 'Manutenção'
                AND c.modelo = %(modelo)s
                AND NOT EXISTS (
                    SELECT l.placa_veiculo
                    FROM locacao l
                    WHERE l.placa_veiculo = c.placa_veiculo
                    AND (l.data_retirada + l.hora_locacao) <= %(data_hora)s::timestamp
                    AND CASE
                            WHEN l.data_devolucao_efetiva IS NULL
                            AND CURRENT_DATE > l.data_devolucao_prevista
                            THEN 'infinity'::date
                            ELSE COALESCE(l.data_devolucao_efetiva, l.data_devolucao_prevista)
                        END >= %(data_hora)s::timestamp::date
                );
                """
        params = {"modelo": modelo, "data_hora": data_hora}

        return self.db.execute_select_all(query, params)
    
    def get_carros_bloqueados(self, retirada: str, devolucao: str):
        query = """
                SELECT c.placa_veiculo, c.modelo
                FROM carro c
                INNER JOIN manutencao m ON c.placa_veiculo = m.placa_veiculo
                WHERE m.inicio <= %(devolucao)s
                AND COALESCE(m.fim, 'infinity'::timestamp) >= %(retirada)s
                """
        params = {"retirada": retirada, "devolucao": devolucao}

        return self.db.execute_select_all(query, params)