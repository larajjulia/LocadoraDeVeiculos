from servicos.database.conector import DatabaseManager

class CarrosDoDatabase():
    def __init__(self, db_provider = DatabaseManager()) -> None:
        self.db = db_provider

    def get_carros(self, categoria: str = "", cliente: str = "", locacao: str = ""):
        query = """
                SELECT c.*,
                l.cnh,
                l.valor_locacao,
                l.datahora_retirada::text AS data_retirada,
                l.datahora_devolucao_prevista::text AS data_devolucao_prevista,
                l.datahora_devolucao_efetiva::text AS data_devolucao_efetiva,
                l.id_locacao,
                l.cpf,
                l.placa_veiculo AS placa_veiculo_locacao
                FROM carro c                 
                LEFT JOIN locacao l ON c.placa_veiculo = l.placa_veiculo
                LEFT JOIN cliente cl ON cl.cpf = l.cpf
                """
        if categoria: 
            query+= f"WHERE c.categoria = '{categoria}'\n"

        if locacao:
            if "WHERE" in query:
                query+= f"AND l.placa_veiculo = '{locacao}'\n"
            else:
                query+= f"WHERE l.placa_veiculo = '{locacao}'\n"

        if cliente:
                    if "WHERE" in query:
                        query+= f"AND cl.cpf = '{cliente}'\n"
                    else:
                        query+= f"WHERE cl.cpf = '{cliente}'\n"
        return self.db.execute_select_all(query)

    def registra_carro(self,categoria, placa_veiculo, modelo, quilometragem, estado, valor_seguro, valor_diaria):
        statement = f"INSERT INTO carro (categoria, placa_veiculo, modelo, quilometragem, estado, valor_seguro, valor_diaria) VALUES ('{categoria}', '{placa_veiculo}', '{modelo}', {quilometragem}, '{estado}', {valor_seguro}, {valor_diaria})"
        self.db.execute_statement(statement)

    def get_carros_bloqueados(self, retirada: str, devolucao: str):
            query = """
                    SELECT c.placa_veiculo, c.modelo
                    FROM carro c
                    INNER JOIN manutencao m ON c.placa_veiculo = m.placa_veiculo
                    WHERE m.inicio <= %(devolucao)s
                    AND COALESCE(m.fim, 'infinity'::timestamp) >= %(retirada)s
                    """
            params = {"retirada": retirada, "devolucao": devolucao}

            return self.db.execute_select_all(query, params)

    def get_modelos_disponiveis(self, modelo: str, retirada: str, devolucao: str):
        bloqueados = self.get_carros_bloqueados(retirada, devolucao)
        placas_bloqueadas = {carro["placa_veiculo"] for carro in bloqueados}

        filtro_locacao = """
                NOT EXISTS (
                    SELECT 1
                    FROM locacao l
                    WHERE l.placa_veiculo = c.placa_veiculo
                    AND l.datahora_retirada <= %(devolucao)s::timestamp
                    AND CASE
                            WHEN l.datahora_devolucao_efetiva IS NULL
                            AND LOCALTIMESTAMP > l.datahora_devolucao_prevista
                            THEN 'infinity'::timestamp
                            ELSE COALESCE(l.datahora_devolucao_efetiva, l.datahora_devolucao_prevista)
                        END >= %(retirada)s::timestamp
                )
                """

        query = f"""
                SELECT c.placa_veiculo, c.modelo, c.categoria, c.estado, c.quilometragem, ca.valor_diaria, ca.nome AS nome_categoria
                FROM carro c INNER JOIN categoria ca ON c.categoria = ca.id_categoria
                WHERE c.modelo = %(modelo)s
                AND {filtro_locacao};
                """
        params = {"modelo": modelo, "retirada": retirada, "devolucao": devolucao}
        carros = self.db.execute_select_all(query, params)
        carros = [carro for carro in carros if carro["placa_veiculo"] not in placas_bloqueadas]

        if not carros:
            query2 = f"""
                    SELECT c.placa_veiculo, c.modelo, c.categoria, c.estado, c.quilometragem, ca.valor_diaria, ca.nome AS nome_categoria
                    FROM carro c INNER JOIN categoria ca ON c.categoria = ca.id_categoria
                    WHERE c.categoria = (
                        SELECT categoria FROM carro WHERE modelo = %(modelo)s LIMIT 1
                    )
                    AND c.modelo <> %(modelo)s
                    AND ca.valor_diaria / (
                        SELECT ca2.valor_diaria
                        FROM carro c2 INNER JOIN categoria ca2 ON c2.categoria = ca2.id_categoria
                        WHERE c2.modelo = %(modelo)s
                        LIMIT 1
                    ) BETWEEN 0.85 AND 1.15
                    AND {filtro_locacao};
                    """
            carros = self.db.execute_select_all(query2, params)
            carros = [carro for carro in carros if carro["placa_veiculo"] not in placas_bloqueadas]

        return carros
    
    def get_historico(self, placa: str, meses: int):
        # 1. Define o intervalo uma única vez
        limites = self.db.execute_select_all(
            """
            SELECT LOCALTIMESTAMP AS agora,
                LOCALTIMESTAMP - make_interval(months => %(meses)s::int) AS comeco;
            """,
            {"meses": meses},
        )[0]
        comeco, agora = limites["comeco"], limites["agora"]

        # 2. Busca locações e manutenções
        query = """
                SELECT 'Locado' AS situacao,
                    GREATEST(l.datahora_retirada, %(comeco)s) AS inicio,
                    LEAST(l.datahora_devolucao_efetiva, %(agora)s) AS fim
                FROM locacao l
                WHERE l.placa_veiculo = %(placa)s
                AND l.datahora_retirada <= %(agora)s
                AND COALESCE(l.datahora_devolucao_efetiva, %(agora)s) >= %(comeco)s

                UNION ALL

                SELECT 'Em Manutenção' AS situacao,
                    GREATEST(m.inicio, %(comeco)s) AS inicio,
                    LEAST(m.fim, %(agora)s) AS fim
                FROM manutencao m
                WHERE m.placa_veiculo = %(placa)s
                AND m.inicio <= %(agora)s
                AND COALESCE(m.fim, %(agora)s) >= %(comeco)s

                ORDER BY inicio;
                """
        params = {"placa": placa, "comeco": comeco, "agora": agora}
        periodos = self.db.execute_select_all(query, params)

        # 3. Preenche os espaços vazios com "Disponível"
        historico = []
        marcador = comeco  # até onde o histórico já foi preenchido

        for periodo in periodos:
            if periodo["inicio"] > marcador:
                historico.append({"situacao": "Disponível", "inicio": marcador, "fim": periodo["inicio"]})
            historico.append(periodo)
            marcador = max(marcador, periodo["fim"])

        if marcador < agora:
            historico.append({"situacao": "Disponível", "inicio": marcador, "fim": agora})

        return historico
    
    def get_catalogo(self):
        query = """
                SELECT c.placa_veiculo, c.modelo, c.categoria, c.quilometragem,
                        ca.valor_diaria, ca.nome AS nome_categoria
                FROM carro c
                INNER JOIN categoria ca ON c.categoria = ca.id_categoria
                ORDER BY c.modelo;
                """
        return self.db.execute_select_all(query)

    def placa_em_manutencao(self, placa: str, retirada: str, devolucao: str) -> bool:
        query = """
                SELECT 1 FROM manutencao m
                WHERE m.placa_veiculo = %(placa)s
                AND m.inicio <= %(devolucao)s::timestamp
                AND COALESCE(m.fim, 'infinity'::timestamp) >= %(retirada)s::timestamp
                LIMIT 1
                """
        params = {"placa": placa, "retirada": retirada, "devolucao": devolucao}
        return len(self.db.execute_select_all(query, params)) > 0

    def registra_manutencao(self, placa: str, inicio: str, fim: str | None):
        statement = """
                INSERT INTO manutencao (placa_veiculo, inicio, fim)
                VALUES (%(placa)s, %(inicio)s, %(fim)s)
                """
        self.db.execute_statement(statement, {"placa": placa, "inicio": inicio, "fim": fim})

         