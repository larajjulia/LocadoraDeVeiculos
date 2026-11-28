from servicos.database.conector import DatabaseManager
from typing import Optional
from datetime import datetime

class Pagamento_LocacaoDataBase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_pagamento_locacao(self, id_locacao: Optional[int] = None):
        query = """   
                SELECT p.*,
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
                FROM pagamento_locacao p                 
                LEFT JOIN locacao l ON l.id_Locacao = p.id_locacao
                """

        if id_locacao:
            query+= f" WHERE l.id_locacao = {id_locacao}"
                
        return self.db.execute_select_all(query)

    def registra_pagamento_locacao(self, forma_pagamento, id_locacao, data_hora=None):

        data_hora = data_hora or datetime.now()

        statement = f"INSERT INTO pagamento_locacao(forma_pagamento, data_hora, id_locacao) VALUES ('{forma_pagamento}', '{data_hora}', '{id_locacao}')"
        
        self.db.execute_statement(statement)

