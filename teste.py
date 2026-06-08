class Livro:
    def __init__(self, titulo, autor, isbn):
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn
        self.__disponivel = True
 
    @property
    def disponivel(self):
        return self.__disponivel
 
    @disponivel.setter
    def disponivel(self, valor):
        if type(valor) != bool:
            raise ValueError("A disponibilidade deve ser True ou False.")
        self.__disponivel = valor
 
    def emprestar(self):
        if not self.__disponivel:
            print(f"O livro '{self.titulo}' não está disponível.")
        else:
            self.__disponivel = False
            print(f"O livro '{self.titulo}' foi emprestado com sucesso.")
 
    def devolver(self):
        if self.__disponivel:
            print(f"O livro '{self.titulo}' já está disponível na biblioteca.")
        else:
            self.__disponivel = True
            print(f"O livro '{self.titulo}' foi devolvido com sucesso.")
 
    def mostrar_info(self):
        estado = "Disponível" if self.__disponivel else "Indisponível"
        print(f"{self.titulo} - {self.autor} | ISBN: {self.isbn} | {estado}")
 
 
class Socio:
    def __init__(self, nome, numero_socio):
        self.nome = nome
        self.numero_socio = numero_socio
        self.__livros_emprestados = []
 
    @property
    def livros_emprestados(self):
        return self.__livros_emprestados
 
    def requisitar(self, livro):
        if livro.disponivel:
            livro.emprestar()
            self.__livros_emprestados.append(livro)
            print(f"{self.nome} requisitou o livro '{livro.titulo}'.")
        else:
            print(f"{self.nome} não pode requisitar '{livro.titulo}', pois o livro está indisponível.")
 
    def entregar(self, livro):
        if livro in self.__livros_emprestados:
            livro.devolver()
            self.__livros_emprestados.remove(livro)
            print(f"{self.nome} entregou o livro '{livro.titulo}'.")
        else:
            print(f"{self.nome} não tem o livro '{livro.titulo}' para entregar.")
 
    def listar_livros(self):
        print(f"\nLivros emprestados por {self.nome}:")
        if len(self.__livros_emprestados) == 0:
            print("Nenhum livro emprestado.")
        else:
            for livro in self.__livros_emprestados:
                print(f"- {livro.titulo}")
 
 
class Biblioteca:
    def __init__(self, nome):
        self.nome = nome
        self.lista_livros = []
        self.lista_socios = []
 
    def registar_livro(self, livro):
        self.lista_livros.append(livro)
        print(f"Livro '{livro.titulo}' registado na biblioteca.")
 
    def registar_socio(self, socio):
        self.lista_socios.append(socio)
        print(f"Sócio '{socio.nome}' registado com sucesso.")
 
    def listar_disponiveis(self):
        print(f"\nLivros disponíveis na biblioteca {self.nome}:")
        encontrou = False
 
        for livro in self.lista_livros:
            if livro.disponivel:
                livro.mostrar_info()
                encontrou = True
 
        if not encontrou:
            print("Não existem livros disponíveis neste momento.")
 
 
# Programa principal
 
biblioteca = Biblioteca("Biblioteca Saber Mais")
 
livro1 = Livro("O Principezinho", "Antoine de Saint-Exupéry", "978-972-0-72652-1")
livro2 = Livro("A Lua de Joana", "Maria Teresa Maia Gonzalez", "978-972-23-2315-5")
livro3 = Livro("Os Maias", "Eça de Queirós", "978-972-0-00456-8")
 
socio1 = Socio("Ana Silva", 101)
socio2 = Socio("Pedro Santos", 102)
 
biblioteca.registar_livro(livro1)
biblioteca.registar_livro(livro2)
biblioteca.registar_livro(livro3)
 
biblioteca.registar_socio(socio1)
biblioteca.registar_socio(socio2)
 
biblioteca.listar_disponiveis()
 
print("\n--- Requisição de livros ---")
socio1.requisitar(livro1)
socio2.requisitar(livro1)
socio2.requisitar(livro2)
 
biblioteca.listar_disponiveis()
 
socio1.listar_livros()
socio2.listar_livros()
 
print("\n--- Devolução de livro ---")
socio1.entregar(livro1)
 
biblioteca.listar_disponiveis()
 
socio1.listar_livros()