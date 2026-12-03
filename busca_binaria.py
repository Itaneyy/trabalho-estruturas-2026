#parte itaney

class AlgoritmosBusca:
    def _pontuacao(self, item):
        if isinstance(item, dict):
            return item["pontuacao"]
        return item.pontuacao

    def _esta_crescente(self, vetor):
        if len(vetor) < 2:
            return True
        primeira = self._pontuacao(vetor[0])
        ultima = self._pontuacao(vetor[-1])
        return primeira <= ultima

    def busca_binaria_pontuacao(self, vetor_ordenado, pontuacao_alvo):
        if not vetor_ordenado:
            return None

        inicio = 0
        fim = len(vetor_ordenado) - 1
        crescente = self._esta_crescente(vetor_ordenado)

        while inicio <= fim:
            meio = (inicio + fim) // 2
            pontuacao_meio = self._pontuacao(vetor_ordenado[meio])

            if pontuacao_meio == pontuacao_alvo:
                return vetor_ordenado[meio]

            if crescente:
                if pontuacao_alvo < pontuacao_meio:
                    fim = meio - 1
                else:
                    inicio = meio + 1
            else:
                if pontuacao_alvo > pontuacao_meio:
                    fim = meio - 1
                else:
                    inicio = meio + 1

        return None


def busca_binaria_pontuacao(vetor_ordenado, pontuacao_alvo):
    buscador = AlgoritmosBusca()
    return buscador.busca_binaria_pontuacao(vetor_ordenado, pontuacao_alvo)