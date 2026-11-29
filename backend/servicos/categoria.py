from servicos.database.conector import DatabaseManager

class CategoriaDatabase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_categoria(self, id_categoria: str = "", nome: str = "", valor_diaria: str = ""):
   
        query= """ 
            SELECT cat.id_categoria, cat.nome, cat.valor_diaria
            FROM categoria AS cat
            """
        
        if id_categoria:
            query += f" WHERE cat.id_categoria = '{id_categoria}'"

        if nome:
                    query += f" WHERE cat.nome = '{nome}'"
        
        if valor_diaria:
                    query += f" WHERE cat.valor_diaria = '{valor_diaria}'"
        
               
        return self.db.execute_select_all(query)

    def post_categoria(self,id_categoria, nome, valor_diaria):
            statement = f"INSERT INTO categoria (id_categoria, nome, valor_diaria) VALUES ('{id_categoria}', '{nome}', '{valor_diaria}')"
            self.db.execute_statement(statement)


    def get_veiculos_por_categoria(self, id_categoria, dataI, dataF,  placa=None):
        query = """
            SELECT cat.nome AS categoria,
                   car.placa_veiculo,
                   car.modelo,
                   COUNT(l.id_locacao) AS qtd_locacoes,
                   ROUND(COALESCE(SUM(
                        CASE WHEN l.id_locacao IS NOT NULL THEN
                            EXTRACT(EPOCH FROM (
                                LEAST(COALESCE(l.datahora_devolucao_efetiva, %(dataF)s::timestamp), %(dataF)s::timestamp)
                                - GREATEST(l.datahora_retirada, %(dataI)s::timestamp)
                            )) / 86400.0
                        END
                        ), 0)::numeric, 2) AS dias_locado
            FROM carro car
            JOIN categoria cat ON cat.id_categoria = car.categoria
            LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
                               AND l.datahora_retirada < %(dataF)s::timestamp
                               AND COALESCE(l.datahora_devolucao_efetiva, %(dataF)s::timestamp) > %(dataI)s::timestamp
            WHERE (car.categoria = %(id_categoria)s::int OR %(id_categoria)s::int IS NULL) AND (car.placa_veiculo = %(placa)s::text OR %(placa)s::text IS NULL)
            GROUP BY cat.nome, car.placa_veiculo, car.modelo
            ORDER BY dias_locado DESC
        """
        params = {"dataI": dataI, "dataF": dataF, "id_categoria": id_categoria, "placa": placa}
        return self.db.execute_select_all(query, params)

    def get_taxa_por_categoria(self, dataI, dataF):
        query = """
            WITH por_veiculo AS (
                SELECT car.placa_veiculo,
                       car.categoria,
                       COALESCE(SUM(
                            CASE WHEN l.id_locacao IS NOT NULL THEN
                            
                                EXTRACT(EPOCH FROM (
                                    LEAST(COALESCE(l.datahora_devolucao_efetiva, %(dataF)s::timestamp), %(dataF)s::timestamp)
                                    - GREATEST(l.datahora_retirada, %(dataI)s::timestamp)
                                )) / 86400.0
                            END
                            ), 0) AS dias_locado
                FROM carro car
                LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
                                   AND l.datahora_retirada < %(dataF)s::timestamp
                                   AND COALESCE(l.datahora_devolucao_efetiva, %(dataF)s::timestamp) > %(dataI)s::timestamp
                GROUP BY car.placa_veiculo, car.categoria
            )
            SELECT cat.nome AS categoria,
                   COUNT(*) AS qtd_veiculos,
                   ROUND(SUM(pv.dias_locado)::numeric, 2) AS dias_locado,
                   ROUND((100.0 * SUM(pv.dias_locado)
                         / (COUNT(*) * EXTRACT(EPOCH FROM (%(dataF)s::timestamp - %(dataI)s::timestamp)) / 86400.0))::numeric, 2) AS taxa_utilizacao
            FROM por_veiculo pv
            JOIN categoria cat ON cat.id_categoria = pv.categoria
            GROUP BY cat.nome
            ORDER BY taxa_utilizacao DESC
        """
        params = {"dataI": dataI, "dataF": dataF}
        return self.db.execute_select_all(query, params)

    
    def calcula_taxa(self, dias_locado, dataI, dataF):
        dias_periodo = (dataF - dataI).total_seconds() / 86400
        if dias_periodo <= 0:
            return 0
        return float(dias_locado or 0) * 100 / dias_periodo

    
    
    def get_categoria_taxadeutilizacao(self, id_categoria, dataI, dataF, placa=None):
        carros = self.get_veiculos_por_categoria(id_categoria, dataI, dataF, placa)
        dias_periodo = (dataF - dataI).total_seconds() / 86400

        for c in carros:
            dias_locado = float(c["dias_locado"] or 0)
            c["dias_locado"] = dias_locado
            c["dias_ociosos"] = round(dias_periodo - dias_locado, 2)
            c["taxa_utilizacao"] = round(self.calcula_taxa(dias_locado, dataI, dataF), 2)

        return carros