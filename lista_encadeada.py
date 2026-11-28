#parte itaney

class No:
    def __init__(self, dado, nome):
        self.dado = dado
        self.proximo = None
        self.nome = nome

    def __str__(self):
        return f"{self.nome}: {self.dado}"


class ListaEncadeada:
    def __init__(self):
        self.cabeca = None

    def adicionar_item(self, item: No):
        item.proximo = None 
        if self.isEmpty():
            self.cabeca = item
            return
        aux = self.cabeca
        while aux.proximo is not None:
            aux = aux.proximo
        aux.proximo = item

    def isEmpty(self) -> bool:
        return self.cabeca is None

    def remover_item(self, nome_item) -> bool:
        if self.isEmpty():
            return False

        if self.cabeca.nome == nome_item:
            self.cabeca = self.cabeca.proximo
            return True

        atual = self.cabeca
        while atual.proximo is not None:
            if atual.proximo.nome == nome_item:
                atual.proximo = atual.proximo.proximo
                return True
            atual = atual.proximo

        return False

    def consultar_item(self, nome_item):
        if self.isEmpty(): 
            return None
        aux = self.cabeca
        while aux is not None:
            if aux.nome == nome_item:
                return aux
            aux = aux.proximo
        return None

    def listar_item(self):
        itens = []
        aux = self.cabeca
        while aux is not None:
            itens.append(str(aux))
            aux = aux.proximo
        return itens  

    def tamanho_lista(self) -> int:
        tamanho = 0
        aux = self.cabeca
        while aux is not None:
            tamanho += 1
            aux = aux.proximo
        return tamanho

    def calcular_valor_total(self):
        total = 0
        atual = self.cabeca

        while atual is not None:
            total+= atual.dado.valor_pontos * atual.dado.quantidade
            atual = atual.proximo

        return total

