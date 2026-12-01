# Eventos recentes

class NoDeque:

    def __init__(self, evento):
        self.evento = evento
        self.anterior = None
        self.proximo = None


class Deque:

    def __init__(self):
        self.inicio = None
        self.fim = None
        self.quantidade = 0

    def isEmpty(self):
        return self.quantidade == 0

    def inserir_fim(self, evento):
        novo = NoDeque(evento)

        if self.isEmpty():
            self.inicio = novo
            self.fim = novo
        else:
            novo.anterior = self.fim
            self.fim.proximo = novo
            self.fim = novo

        self.quantidade += 1

    def inserir_inicio(self, evento):
        novo = NoDeque(evento)

        if self.isEmpty():
            self.inicio = novo
            self.fim = novo
        else:
            novo.proximo = self.inicio
            self.inicio.anterior = novo
            self.inicio = novo

        self.quantidade += 1

    def remover_inicio(self):
        if self.isEmpty():
            return None

        evento = self.inicio.evento
        self.inicio = self.inicio.proximo

        if self.inicio is None:
            self.fim = None
        else:
            self.inicio.anterior = None

        self.quantidade -= 1
        return evento

    def remover_fim(self):
        if self.isEmpty():
            return None

        evento = self.fim.evento
        self.fim = self.fim.anterior

        if self.fim is None:
            self.inicio = None
        else:
            self.fim.proximo = None

        self.quantidade -= 1
        return evento

    def consultar_inicio(self):
        if self.isEmpty():
            return None

        return self.inicio.evento

    def consultar_fim(self):
        if self.isEmpty():
            return None

        return self.fim.evento

    def listar_cronologico(self):
        atual = self.inicio

        while atual is not None:
            print(atual.evento)
            atual = atual.proximo

    def listar_inverso(self):
        atual = self.fim

        while atual is not None:
            print(atual.evento)
            atual = atual.anterior


if __name__ == "__main__":

    deque = Deque()

    deque.inserir_fim("Jogador encontrou um tesouro")
    deque.inserir_fim("Jogador recebeu dano")
    deque.inserir_inicio("Início da exploração")
    
    print("--- ORDEM CRONOLÓGICA ---")
    deque.listar_cronologico()

    print("\n--- ORDEM INVERSA ---")
    deque.listar_inverso()

    print("\nPrimeiro evento:", deque.consultar_inicio())
    print("Último evento:", deque.consultar_fim())

    print("\nEvento removido do início:", deque.remover_inicio())
    print("Evento removido do final:", deque.remover_fim())
    
    print("\n--- EVENTOS RESTANTES ---")
    deque.listar_cronologico()
