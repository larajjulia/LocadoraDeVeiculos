# o serviço de "clientes" vai ficar fazendo consultas no nosso database
# para retornar ou cadastrar pra gente o que a gente precisa

from servicos.database.conector import DatabaseManager

# nossa rota vai chamar o método registra_cliente dessa classe

class ClienteDatabase():
        def __init__(self, db_provider = DatabaseManager()) -> None:
                self.db = db_provider

        def get_todosClientes(self):
                query = """
                        SELECT CPF, Nome_Completo 
                        FROM Cliente 
                        ORDER BY Nome_Completo ASC;
                """
                return self.db.execute_select_all(query)

        # Função para adicionar registros na tabela Cliente
        # telefones é um vetor de strings, uma vez que é atributo multivalorado
        # A função retorna true se a execução de ambos os comandos do SQL forem
        # bem sucedidas
        def registra_cliente(self, nome: str, cpf: str, telefones: str) -> bool:
                statement = f"INSERT INTO cliente (nome_completo, cpf) VALUES ('{nome}', '{cpf}')\n"
                ok = self.db.execute_statement(statement)

                # atributo multivalorado
                for tel in telefones:
                        statement2 = f"INSERT INTO telefone (numero, cpf) VALUES ('{tel}', '{cpf}')\n"
                        ok2 = self.db.execute_statement(statement2)

                return ok and ok2

        def exibe_cliente(self, cpf: str = "", nome: str = ""):     
                query= """ 
                SELECT CL.CPF, CL.Nome_completo
                FROM Cliente AS CL
                """

                if cpf:
                        query += f" WHERE CL.CPF = '{cpf}'"


                if nome:
                        if "WHERE" in query:
                                query+= f"AND CL.Nome_completo = '{nome}'\n"
                        else:
                                query+= f"WHERE CL.Nome_completo = '{nome}'\n"        

                return self.db.execute_select_all(query)