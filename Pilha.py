# Histórico de movimentos

class Pilha:

    def __init__(self, tamanho):
        self.vetor = [None] * tamanho
        self.topo = -1

    def push(self, item):
        if self.isFull():
            print("Pilha cheia!")
            return

        self.topo += 1
        self.vetor[self.topo] = item

    def pop(self):
        if self.isEmpty():
            print("Pilha vazia!")
            return None

        item = self.vetor[self.topo]
        self.vetor[self.topo] = None
        self.topo -= 1

        return item

    def peek(self):
        if self.isEmpty():
            return None

        return self.vetor[self.topo]

    def isEmpty(self):
        return self.topo == -1

    def isFull(self):
        return self.topo == len(self.vetor) - 1

if __name__ == "__main__":

    pilha = Pilha(3)

    pilha.push((2, 2))
    pilha.push((2, 3))
    pilha.push((2, 4))

    print("Pilha cheia?", pilha.isFull())

    print("Última posição:", pilha.peek())

    movimento = pilha.pop()

    print("Movimento desfeito:", movimento)

    print("Novo topo:", pilha.peek())
    
    