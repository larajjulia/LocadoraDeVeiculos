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


    def get_categoria_taxadeutilizacao(self, id_categoria, dataI, dataF):

        carros = self.get_locacoesCategoria(dataI, dataF, id_categoria)

        for c in carros:
          c["dias_locado"] = c["dias_locado"] or 0
          c["taxa_utilizacao"] = self.calcula_taxa(c["dias_locado"], dataI, dataF)

        return carros

    def get_locacoesCategoria(self, dataF, dataI, id_categoria=None, nome= None):
    
        query = """
            SELECT car.placa,
               car.modelo,
               cat.nome AS categoria,
               l.id_locacao,
               l.data_inicio,
               l.data_fim
            FROM carro car
            JOIN categoria cat ON cat.id_categoria = car.categoria
            LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
            AND l.data_inicio < %s
            AND l.data_fim > %s
            WHERE car.categoria = %s
            ORDER BY car.placa_veiculo
        """

        params = [dataF, dataI]

        return self.db.execute(query, params)

    def get_locacoesCategoria(self, dataI, dataF, id_categoria):

        query = """
            SELECT t.placa,
               t.modelo,
               t.categoria,
               COUNT(t.id_locacao) AS qtd_locacoes,
               SUM(t.dias) AS dias_locado
            FROM (
            SELECT car.placa, car.modelo, cat.nome AS categoria,
                   l.id_locacao,
                   l.data_fim - l.data_inicio AS dias
            FROM carro car
            JOIN categoria cat ON cat.id_categoria = car.categoria
            LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
                               AND l.datahora_retirada >= %s
                               AND l.datahora_devolucao_efetiva <= %s
            WHERE car.categoria = %s

            UNION ALL

            SELECT car.placa_veiculo, car.modelo, cat.nome,
                   l.id_locacao,
                   l.datahora_devolucao_efetiva - %s
            FROM carro car
            JOIN categoria cat ON cat.id_categoria = car.categoria
            LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
                               AND l.datahora_retirada < %s
                               AND l.datahora_devolucao_efetiva > %s
                               AND l.datahora_devolucao_efetiva <= %s
            WHERE car.categoria = %s

            UNION ALL

            SELECT car.placa_veiculo, car.modelo, cat.nome,
                   l.id_locacao,
                   %s - l.datahora_retirada
            FROM carro car
            JOIN categoria cat ON cat.id_categoria = car.categoria
            LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
                               AND l.datahora_retirada >= %s
                               AND l.datahora_retirada < %s
                               AND l.datahora_devolucao_efetiva > %s
            WHERE car.categoria = %s

            UNION ALL

            SELECT car.placa_veiculo, car.modelo, cat.nome,
                   l.id_locacao,
                   %s - %s
            FROM carro car
            JOIN categoria cat ON cat.id_categoria = car.categoria
            LEFT JOIN locacao l ON l.placa_veiculo = car.placa_veiculo
                               AND l.datahora_retirada < %s
                               AND l.datahora_devolucao_efetiva > %s
            WHERE car.categoria = %s
        ) t
        GROUP BY t.placa, t.modelo, t.categoria
        ORDER BY dias_locado DESC NULLS LAST     
    """
        #coloca nulos no comeco

        params = [
        dataI, dataF, id_categoria,
        dataI, dataI, dataI, dataF, id_categoria,
        dataF, dataI, dataF, dataF, id_categoria,
        dataF, dataI, dataI, dataF, id_categoria,
      ]

        return self.db.execute(query, params)    

#calcula a taxa de utilizacao
    def calcula_taxa(self, dias_locado, dataI, dataF):

       dias_periodo = (dataF - dataI).days

       if dias_periodo <= 0:
        return 0

       return (dias_locado or 0) * 100 / dias_periodo