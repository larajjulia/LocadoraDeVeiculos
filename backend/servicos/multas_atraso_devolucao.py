from servicos.database.conector import DatabaseManager
from typing import Optional

class Multas_Atraso_DevolucaoDataBase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_multas_atraso_devolucao(self, id_locacao: Optional[int] = None):
        query = """   
                SELECT ma.*,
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
                FROM multa_atraso_devolucao ma
                LEFT JOIN multa m ON m.id_locacao  = ma.id_locacao  AND ma.data_hora = m.data_hora
                LEFT JOIN locacao l ON l.id_locacao = m.id_locacao
                """

        if id_locacao:
            query+= f" WHERE ma.id_locacao = {id_locacao}"
                
        return self.db.execute_select_all(query)

    def registra_multa_atraso_devolucao(self, id_locacao, data_hora):
    
            statement = f"INSERT INTO multa_atraso_devolucao(id_locacao, data_hora) VALUES ('{id_locacao}', '{data_hora}')"
            self.db.execute_statement(statement)

