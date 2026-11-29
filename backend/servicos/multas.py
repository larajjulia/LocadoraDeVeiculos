from servicos.database.conector import DatabaseManager
from typing import Optional
from servicos.calculo_multa import calcular_multa_atraso
from servicos.calculo_multa import calcular_multa_avaria
from datetime import datetime

class MultasDataBase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_multas(self, id_locacao: Optional[int] = None):
        query = """   
                SELECT m.*,
                        l.cnh,
                        l.valor_locacao,
                        l.valor_total,
                        l.datahora_retirada::text AS data_retirada,
                        l.datahora_devolucao_prevista::text AS data_devolucao_prevista,
                        l.datahora_devolucao_efetiva::text AS data_devolucao_efetiva,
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

    #RF07 exibir multas por periodo
    def get_exibeMultas(self, dataI, dataF, nome=None , id_locacao=None, categoria=None):

        nome = nome.strip() if nome else None
        categoria = categoria.strip() if categoria else None

        if not nome and not categoria:
            raise ValueError("Informe pelo menos o nome do cliente ou a categoria do veiculo.")

        query = """
                SELECT m.*,
                c.nome_completo AS cliente,
                c.cpf,
                car.modelo,
                cat.nome AS categoria
                FROM multa m
                JOIN locacao l ON l.id_locacao = m.id_locacao
                JOIN cliente c ON c.cpf = l.cpf
                JOIN carro car ON car.placa_veiculo = l.placa_veiculo
                JOIN categoria cat ON cat.id_categoria = car.categoria
                WHERE m.data_hora >= %s
                AND m.data_hora < %s
                """
        
        params = [dataI, dataF]

        if id_locacao:
             query += "AND m.id_locacao = %s"
             params.append(id_locacao)

        if nome:
            query += "AND c.nome_completo ILIKE %s" #ILIKE procura por caracteres maisculos ou nao
            params.append(f"%{nome}%")

        if categoria:
            query +="AND cat.nome ILIKE %s"
            params.append(f"%{categoria}%")

        query += "ORDER BY m.data_hora DESC"
          
        return self.db.execute_select_all(query,params)

    def get_exibeMultasCliente(self, cpf: str = "", categoria: str = "", datahora_inicio: str = "", datahora_fim: str = ""):

        query = """
                SELECT 
                    CL.Nome_Completo,
                    CL.CPF,
                    CAT.Nome,
                    L.ID_Locacao,
                    M.Data_Hora,
                    M.Valor_Multa,
                    M.Status,
                    CASE 
                        WHEN MD.Data_Hora IS NOT NULL THEN 'Atraso na Devolução'
                        WHEN MA.Data_Hora IS NOT NULL THEN 'Avaria no Veículo'
                    END AS tipo_multa,
                    COALESCE(
                        'Grau: ' || MA.Grau
                    ) AS detalhe_subclasse
                FROM Multa AS M
                JOIN Locacao AS L ON M.ID_Locacao = L.ID_Locacao
                JOIN Cliente AS CL ON L.CPF = CL.CPF
                JOIN Carro AS C ON C.Placa_Veiculo = L.Placa_Veiculo
                JOIN Categoria AS CAT ON C.Categoria = CAT.ID_Categoria
                LEFT JOIN Multa_Atraso_Devolucao AS MD 
                    ON M.ID_Locacao = MD.ID_Locacao AND M.Data_Hora = MD.Data_Hora
                LEFT JOIN Multa_Avaria AS MA 
                    ON M.ID_Locacao = MA.ID_Locacao AND M.Data_Hora = MA.Data_Hora
                WHERE M.Data_Hora BETWEEN %s::TIMESTAMP AND %s::TIMESTAMP
                """

        params = [datahora_inicio, datahora_fim]

        if cpf:
            query += " AND CL.CPF = %s"
            params.append(cpf)

        if categoria:
            query += "AND (%s::VARCHAR IS NULL OR TRIM(CAT.nome) ILIKE TRIM(%s::VARCHAR))"
            params.append(categoria)
            params.append(categoria)
        
        return self.db.execute_select_all(query, params)
    
    def atualiza_multa(self, id_locacao, valor_multa):

        statement = f"UPDATE multa SET valor_multa = {valor_multa} WHERE id_locacao = {id_locacao}"
        self.db.execute_statement(statement)

    def calcula_multa(self, id_locacao, grau = None):

        query = """
                SELECT
                        l.id_locacao,
                        l.datahora_devolucao_prevista,
                        l.datahora_devolucao_efetiva,
                        cat.nome AS categoria,
                        cat.valor_diaria,
                        c.valor_seguro
                FROM locacao l
                JOIN carro c ON l.placa_veiculo = c.placa_veiculo
                JOIN categoria cat ON cat.id_categoria = c.categoria
                WHERE l.id_locacao = %s
                """
        resultado = self.db.execute_select_all(query, (id_locacao,))

        if not resultado:
            return None

        linha = resultado[0]

        if linha["datahora_devolucao_efetiva"] is  None:
            return None

        valor_atraso = calcular_multa_atraso(linha["datahora_devolucao_prevista"], linha["datahora_devolucao_efetiva"], float(linha["valor_diaria"]), linha["categoria"])

        valor_avaria = 0

        if grau:

            valor_avaria = calcular_multa_avaria(grau, float(linha["valor_seguro"]))

        total = valor_atraso + valor_avaria

        if total > 0:
            existente = self.db.execute_select_all(
                "SELECT status, data_hora FROM multa WHERE id_locacao = %s",
                (id_locacao,)
            )

            if existente:
                if existente[0]["status"] == "Paga":
                    raise ValueError("Multa já foi paga e não pode ser alterada")
                data_hora = existente[0]["data_hora"]
                self.atualiza_multa(id_locacao, total)

            else:
                data_hora = datetime.now()
                self.registra_multa(total, "pendente", id_locacao, data_hora)

            if valor_atraso > 0:
                    self.db.execute_statement(
                        f"INSERT INTO multa_atraso_devolucao(id_locacao, data_hora) "
                        f"VALUES ('{id_locacao}', '{data_hora}') ON CONFLICT DO NOTHING"
                    )

            if grau:
                    self.db.execute_statement(
                        f"INSERT INTO multa_avaria(id_locacao, data_hora, grau) "
                        f"VALUES ('{id_locacao}', '{data_hora}', '{grau.lower()}') ON CONFLICT DO NOTHING"
                    )

        return total

