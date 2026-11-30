from servicos.database.conector import DatabaseManager
from typing import Optional

class LocacaoDatabase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_locacao(self, cpf: str = "", placa_veiculo: str = "", id_locacao: Optional[int] = None, data_retirada: str = ""):     
        query= """ 
                SELECT 
                CL.Nome_Completo, 
                CL.CPF, 
                C.Modelo, 
                CAT.Nome, 
                C.Placa_Veiculo, 
                L.ID_Locacao,
                L.DataHora_Retirada, 
                L.DataHora_Devolucao_Prevista, 
                L.DataHora_Devolucao_Efetiva,
                L.Valor_Locacao,
                M.Valor_Multa
                FROM Carro AS C, Cliente AS CL, Locacao AS L, Categoria AS CAT, Multa AS M
                WHERE C.Categoria = CAT.ID_Categoria AND C.Placa_Veiculo = L.Placa_Veiculo
                AND CL.CPF = L.CPF AND M.ID_Locacao = L.ID_Locacao
                """

        if cpf:
            query += f" AND cl.cpf = '{cpf}'"

        if placa_veiculo:
            query+= f"AND c.placa_veiculo = '{placa_veiculo}'\n"


        if id_locacao:
            query+= f"AND l.id_locacao = '{id_locacao}'\n"

        if data_retirada:
            query+= f"AND l.data_retirada = '{data_retirada}'\n"
    
        return self.db.execute_select_all(query)


    def registra_locacao(self, cnh, valor_locacao, valor_total, data_retirada,
                     data_devolucao_prevista, data_devolucao_efetiva, id_locacao, cpf, placa_veiculo):
        statement = """
                    INSERT INTO locacao (cnh, valor_locacao, valor_total, DataHora_Retirada,
                             DataHora_Devolucao_Prevista, DataHora_Devolucao_Efetiva,
                             id_locacao, cpf, placa_veiculo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
        params = (cnh, valor_locacao, valor_total, data_retirada,
              data_devolucao_prevista, data_devolucao_efetiva or None,
              id_locacao, cpf, placa_veiculo)

        return self.db.execute_statement(statement, params)

    def atualiza_estado(self, placa_veiculo):
        statement = f"""
                    UPDATE Carro
                        SET Estado = 'Alocado' 
                        WHERE Placa_veiculo = '{placa_veiculo}'
                    """
        return self.db.execute_statement(statement)

    def get_valorPorCategoria(self, data_inicio: str = "", data_fim: str = ""):
        inicio = data_inicio if data_inicio else None
        fim = data_fim if data_fim else None
        query = """
                SELECT CAT.Nome, COUNT(L.ID_Locacao) AS Qtd_Locacoes, COALESCE(SUM(L.Valor_Locacao), 0)::FLOAT AS Valor_Locacao_Total
                FROM Carro AS C, Locacao AS L, Categoria AS CAT
                WHERE C.Placa_Veiculo = L.Placa_Veiculo 
                AND C.Categoria = CAT.ID_Categoria
                    AND (%s::TIMESTAMP IS NULL OR L.DataHora_Retirada >= %s::TIMESTAMP)
                    AND (%s::TIMESTAMP IS NULL OR L.DataHora_Retirada <= %s::TIMESTAMP)
                GROUP BY CAT.Nome
                ORDER BY Valor_Locacao_Total DESC;

                """
        params = (inicio, inicio, fim, fim)
        return self.db.execute_select_all(query, params)


    def get_valorPorCliente(self, data_inicio: str = "", data_fim: str = ""):
        inicio = data_inicio if data_inicio else None
        fim = data_fim if data_fim else None
        query = """
                SELECT CL.CPF, CL.Nome_completo AS Nome, COUNT(L.ID_Locacao) AS Qtd_Locacoes, COALESCE(SUM(L.Valor_Locacao), 0)::FLOAT AS Valor_Locacao_Total
                FROM Cliente AS CL, Locacao AS L
                WHERE CL.CPF = L.CPF
                    AND (%s::TIMESTAMP IS NULL OR L.DataHora_Retirada >= %s::TIMESTAMP)
                    AND (%s::TIMESTAMP IS NULL OR L.DataHora_Retirada <= %s::TIMESTAMP)
                GROUP BY CL.CPF, CL.Nome_Completo
                ORDER BY Valor_Locacao_Total DESC;
                """
        params = (inicio, inicio, fim, fim)
        return self.db.execute_select_all(query, params)


    def get_valoresParaCliOuCat(self, cpf: str = "", categoria: str = "", data_inicio: str = "", data_fim: str = ""):
        cpf_param = cpf.strip() if cpf else None
        cat_param = categoria.strip() if categoria else None
        inicio_param = data_inicio.replace('T', ' ').strip() if data_inicio else None
        fim_param = data_fim.replace('T', ' ').strip() if data_fim else None

        query = """
            SELECT
                L.ID_Locacao AS id_locacao,
                CL.Nome_Completo AS cliente,
                CL.CPF AS cpf,
                CAT.Nome AS categoria,
                L.DataHora_Retirada AS data_retirada,
                COALESCE(L.Valor_Locacao, 0)::FLOAT AS valor_locacao
            FROM Locacao AS L
            JOIN Cliente AS CL
                ON L.CPF = CL.CPF
            JOIN Carro AS C
                ON L.Placa_Veiculo = C.Placa_Veiculo
            JOIN Categoria AS CAT
                ON C.Categoria = CAT.ID_Categoria
            WHERE (%s::VARCHAR IS NULL OR CL.CPF = %s::VARCHAR)
            AND (%s::VARCHAR IS NULL OR CAT.Nome = %s::VARCHAR)
            AND (%s::TIMESTAMP IS NULL OR L.DataHora_Retirada >= %s::TIMESTAMP)
            AND (%s::TIMESTAMP IS NULL OR L.DataHora_Retirada <= %s::TIMESTAMP)
            ORDER BY L.DataHora_Retirada DESC;
        """
        params = (
            cpf_param, cpf_param,
            cat_param, cat_param,
            inicio_param, inicio_param,
            fim_param, fim_param
        )
        return self.db.execute_select_all(query, params)


#REF08: Calcula o valor total pago por um cliente em um determinado período.

    def calcula_valor_total_pago(self, cpf, data_inicio, data_fim):
        
                query = """
                        SELECT SUM(valor) AS total_pago
                        FROM (
                            SELECT l.valor_locacao AS valor
                            FROM locacao AS l 
                            JOIN pagamento_locacao AS pl ON pl.id_locacao = l.id_locacao
                            WHERE l.cpf = %s
                                AND pl.data_hora::date BETWEEN %s AND %s

                            UNION ALL 

                            SELECT m.valor_multa AS valor
                            FROM multa AS m
                            JOIN locacao AS l2  ON m.id_locacao = l2.id_locacao
                            JOIN pagamento_multa AS pm ON pm.id_locacao = m.id_locacao AND pm.data_hora_multa = m.data_hora
                            WHERE l2.cpf = %s AND pm.data_hora_pagamento::date BETWEEN %s AND %s
                        ) AS pagos;
                        """

                resultado = self.db.execute_select_all(
                    query, (cpf, data_inicio, data_fim, cpf, data_inicio, data_fim)
    )

                total = resultado[0]["total_pago"]

                if total is None:
                    return 0

                return float(total)
    
    def calcula_locacao (self, id_locacao: str = ""):
        statement = f"""
                    UPDATE Locacao AS L
                        SET Valor_Locacao = (
                            (CAT.Valor_Diaria + C.Valor_Seguro) * 
                            GREATEST(CEIL(EXTRACT(EPOCH FROM (L.DataHora_Devolucao_Prevista - L.DataHora_Retirada)) / 86400), 1)
                        )
                        FROM Carro AS C
                        JOIN Categoria AS CAT ON C.Categoria = CAT.ID_categoria
                        WHERE L.Placa_Veiculo = C.Placa_Veiculo
                        AND L.ID_Locacao = {id_locacao}
                        RETURNING 
                            L.ID_Locacao,
                            C.Placa_Veiculo,
                            CAT.Valor_Diaria,
                            C.Valor_Seguro,
                            GREATEST(CEIL(EXTRACT(EPOCH FROM (L.DataHora_Devolucao_Prevista - L.DataHora_Retirada)) / 86400), 1) AS Num_Diarias,
                            L.Valor_Locacao;
                    """
        return self.db.execute_statement(statement, (id_locacao,))

    #adiciona id
    def proximo_id_locacao(self):
     resultado = self.db.execute_select_all(
        "SELECT COALESCE(MAX(ID_Locacao), 0) + 1 AS id FROM Locacao"
    )
     return resultado[0]["id"]