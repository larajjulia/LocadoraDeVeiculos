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