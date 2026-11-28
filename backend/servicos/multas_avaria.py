from servicos.database.conector import DatabaseManager
from typing import Optional

class Multas_AvariaDataBase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_multas_avaria(self, id_locacao: Optional[int] = None):
        query = """   
                SELECT mav.*,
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
                FROM multa_avaria mav
                LEFT JOIN multa m ON m.id_locacao  = mav.id_locacao AND m.data_hora = mav.data_hora
                LEFT JOIN locacao l ON l.id_locacao = m.id_locacao
                """

        if id_locacao:
            query+= f" WHERE mav.id_locacao = {id_locacao}"
                
        return self.db.execute_select_all(query)    


    def registra_multa_avaria(self, id_locacao, grau, data_hora):
        
        statement = f"INSERT INTO multa_avaria(id_locacao, grau, data_hora) VALUES ('{id_locacao}', '{grau}', '{data_hora}')"
        self.db.execute_statement(statement)


