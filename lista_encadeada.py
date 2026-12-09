
from entidades import No


class ListaEncadeada:
    def __init__(self):
        self.cabeca = None

    def isEmpty(self) -> bool:
        return self.cabeca is None

    def adicionar_item(self, item) -> None:
        novo_no = item if isinstance(item, No) else No(item)
        novo_no.proximo = None

        if self.isEmpty():
            self.cabeca = novo_no
            return

        '''
        Se o item já existir na lista, incrementa quantidade_item,
        Se o jogador pega 3 Poções de Cura durante a exploração,
        faz mais sentido ter um registro com
          quantidade_item = 3 do que 3 nós separados com o mesmo nome.

        '''
        atual = self.cabeca
        while atual is not None:
            if atual.dado.nome == novo_no.dado.nome:
                atual.dado.quantidade_item += novo_no.dado.quantidade_item
                return
            if atual.proximo is None:
                break
            atual = atual.proximo

        atual.proximo = novo_no

    def remover_item(self, nome_item: str) -> bool:
        if self.isEmpty():
            return False


        if self.cabeca.dado.nome == nome_item:
            self.cabeca = self.cabeca.proximo
            return True

        anterior = self.cabeca
        atual = self.cabeca.proximo

        while atual is not None:
            if atual.dado.nome == nome_item:
                anterior.proximo = atual.proximo
                return True
            anterior = atual
            atual = atual.proximo

        return False

    def consultar_item(self, nome_item: str):
        atual = self.cabeca
        while atual is not None:
            if atual.dado.nome.lower() == nome_item.lower():
                return atual.dado
            atual = atual.proximo
        return None


    def listar_itens(self) -> list[str]:
        itens = []
        atual = self.cabeca
        while atual is not None:
            item = atual.dado
            itens.append(
                f"{item.nome} ({item.tipo}) x{item.quantidade_item} - {item.valor_pontos} pts"
            )
            atual = atual.proximo
        return itens

    def calcular_valor_total(self) -> int | float:
        total = 0
        atual = self.cabeca
        while atual is not None:
            total += atual.dado.valor_pontos * atual.dado.quantidade_item
            atual = atual.proximo
        return total