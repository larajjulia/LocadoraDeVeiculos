from servicos.database.conector import DatabaseManager
from typing import Optional
from datetime import datetime

class Pagamento_MultaDataBase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_pagamento_multa(self, id_locacao: Optional[int] = None):
        query = """   
                SELECT pm.*,
                        m.valor_multa,
                        m.status,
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
                FROM pagamento_multa pm
                LEFT JOIN multa m ON m.id_locacao = pm.id_locacao  AND pm.data_hora_multa = m.data_hora           
                LEFT JOIN locacao l ON l.id_Locacao = pm.id_locacao
                """
        params= None

        if id_locacao:
            query+= f" WHERE pm.id_locacao = %s"
            params = (id_locacao,)
                
        return self.db.execute_select_all(query, params)

    def registra_pagamento_multa(self, forma_pagamento, id_locacao, data_hora_multa, data_hora_pagamento=None):
        multa = self.db.execute_select_all(
        "SELECT data_hora, status FROM multa WHERE id_locacao = %s AND data_hora = %s",
        (id_locacao, data_hora_multa)
    )

        if not multa:
            return None

        if multa[0]["status"] == "Paga":
            raise ValueError("Multa já foi paga")

        data_hora_pagamento = data_hora_pagamento or datetime.now()

        self.db.execute_statement(
            "INSERT INTO pagamento_multa (forma_pagamento, data_hora_pagamento, id_locacao, data_hora_multa) "
            "VALUES (%s, %s, %s, %s)",
            (forma_pagamento, data_hora_pagamento, id_locacao, data_hora_multa)
        )

        self.db.execute_statement(
            "UPDATE multa SET status = 'Paga' WHERE id_locacao = %s AND data_hora = %s",
            (id_locacao, data_hora_multa)
)

        return True




