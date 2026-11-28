from servicos.database.conector import DatabaseManager
from typing import Optional

class MultasDataBase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_multas(self, id_locacao: Optional[int] = None):
        query = """   
                SELECT m.*,
                        l.cnh,
                        l.valor_locacao,
                        l.valor_total,
                        l.hora_locacao::text AS hora_locacao,
                        l.data_retirada::text AS data_retirada,
                        l.data_devolucao_prevista::text AS data_devolucao_prevista,
                        l.data_devolucao_efetiva::text AS data_devolucao_efetiva,
                        l.id_locacao,
                        l.cpf,
                        l.placa_veiculo
                FROM multa m                 
                LEFT JOIN locacao l ON l.id_Locacao = m.id_locacao
                """

        if id_locacao:
            query+= f" WHERE l.id_locacao = {id_locacao}"
                
        return self.db.execute_select_all(query)

    def registra_multa(self, valor_multa, status, id_locacao, data_hora):

        statement = f"INSERT INTO multa(valor_multa, status, id_locacao, data_hora) VALUES ('{valor_multa}', '{status}', '{id_locacao}', '{data_hora}')"
        
        self.db.execute_statement(statement)

    #RF06
    def get_exibeMultas(self, nome, id_locacao, categoria, dataI, dataF):

        query = """
                SELECT m.* c.nome AS cliente,
                c.cpf,
                car.modelo,
                car.categoria
                FROM multa m
                JOIN locacao l ON l.id_locacao = m.id_locacao
                JOIN cliente c ON c.cpf = l.cpf
                JOIN carro car ON car.placa = l.placa_veiculo
                """

        params = []

        if id_locacao:
             sql += "AND m.id_locacao = %s"
             params.append(id_locacao)

        if nome:
            sql += "AND c.nome ILIKE %s"
            params.append(f"%{nome}%")

        if categoria:
            sql += "AND car.categoria ILIKE %s"
            params.append(f"%{categoria}%")

        if dataI:
            sql += "AND m.data_hora >= %s"
            params.append(dataI)

        if dataF:
            sql += "AND m.data_hora < %s"
            params.append(dataF)
          
        return self.db.execute(query,params)

