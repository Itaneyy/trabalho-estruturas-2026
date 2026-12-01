# Turnos dos monstros

class Fila:

    def __init__(self, tamanho):
        self.vetor = [None] * tamanho
        self.inicio = 0
        self.fim = 0
        self.quantidade = 0

    def isEmpty(self):
        return self.quantidade == 0

    def isFull(self):
        return self.quantidade == len(self.vetor)

    def enqueue(self, monstro):
        if self.isFull():
            print("Fila cheia!")
            return

        self.vetor[self.fim] = monstro
        self.fim = (self.fim + 1) % len(self.vetor)
        self.quantidade += 1

    def dequeue(self):
        if self.isEmpty():
            print("Fila vazia!")
            return None

        monstro = self.vetor[self.inicio]
        self.vetor[self.inicio] = None

        self.inicio = (self.inicio + 1) % len(self.vetor)
        self.quantidade -= 1

        return monstro

    def peek(self):
        if self.isEmpty():
            return None

        return self.vetor[self.inicio]


if __name__ == "__main__":

    fila = Fila(5)

    fila.enqueue("Goblin")
    fila.enqueue("Esqueleto")
    fila.enqueue("Dragão")

    print("Próximo monstro:", fila.peek())

    monstro = fila.dequeue()
    print("Monstro que vai agir:", monstro)

    print("Próximo monstro:", fila.peek())

    fila.enqueue(monstro)

    print("Próximo monstro após recolocar:", fila.peek())
