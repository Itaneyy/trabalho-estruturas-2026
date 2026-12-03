# parte itaney
class AlgoritmosOrdenacao:
    def _obter_pontuacao(self, registro):
        if isinstance(registro, dict):
            return registro.get("pontuacao", 0)
        return getattr(registro, "pontuacao", 0)

    def _fora_de_ordem(self, atual, proximo, crescente):
        p_atual = self._obter_pontuacao(atual)
        p_prox = self._obter_pontuacao(proximo)
        if crescente:
            return p_atual > p_prox
        return p_atual < p_prox

    def _clonar_vetor(self, vetor):
        if not vetor:
            return []
        n = len(vetor)
        copia = [None] * n
        for i in range(n):
            copia[i] = vetor[i]
        return copia

    def bubble_sort(self, vetor, crescente=True):
        dados = self._clonar_vetor(vetor)
        n = len(dados)
        for i in range(n):
            trocou = False
            for j in range(0, n - i - 1):
                if self._fora_de_ordem(dados[j], dados[j + 1], crescente):
                    dados[j], dados[j + 1] = dados[j + 1], dados[j]
                    trocou = True
            if not trocou:
                break
        return dados

    def selection_sort(self, vetor, crescente=True):
        dados = self._clonar_vetor(vetor)
        n = len(dados)
        for i in range(n - 1):
            indice_alvo = i
            for j in range(i + 1, n):
                if self._fora_de_ordem(dados[indice_alvo], dados[j], crescente):
                    indice_alvo = j
            if indice_alvo != i:
                dados[i], dados[indice_alvo] = dados[indice_alvo], dados[i]
        return dados

    def insertion_sort(self, vetor, crescente=True):
        dados = self._clonar_vetor(vetor)
        for i in range(1, len(dados)):
            chave = dados[i]
            j = i - 1
            while j >= 0 and self._fora_de_ordem(dados[j], chave, crescente):
                dados[j + 1] = dados[j]
                j -= 1
            dados[j + 1] = chave
        return dados

    def merge_sort(self, vetor, crescente=True):
        if not vetor:
            return []
        n = len(vetor)
        if n <= 1:
            return self._clonar_vetor(vetor)

        meio = n // 2
        esquerda = self.merge_sort(vetor[:meio], crescente)
        direita = self.merge_sort(vetor[meio:], crescente)
        return self._intercalar(esquerda, direita, crescente)

    def _intercalar(self, esquerda, direita, crescente):
        tam_esq = len(esquerda)
        tam_dir = len(direita)
        resultado = [None] * (tam_esq + tam_dir)
        i = 0
        j = 0
        k = 0

        while i < tam_esq and j < tam_dir:
            if not self._fora_de_ordem(esquerda[i], direita[j], crescente):
                resultado[k] = esquerda[i]
                i += 1
            else:
                resultado[k] = direita[j]
                j += 1
            k += 1

        while i < tam_esq:
            resultado[k] = esquerda[i]
            i += 1
            k += 1

        while j < tam_dir:
            resultado[k] = direita[j]
            j += 1
            k += 1

        return resultado

    def quick_sort(self, vetor, crescente=True):
        dados = self._clonar_vetor(vetor)
        self._quick_sort_recursivo(dados, 0, len(dados) - 1, crescente)
        return dados

    def _quick_sort_recursivo(self, dados, inicio, fim, crescente):
        if inicio >= fim:
            return
        pivo = dados[(inicio + fim) // 2]
        esq = inicio
        dir = fim

        while esq <= dir:
            while self._fora_de_ordem(pivo, dados[esq], crescente):
                esq += 1
            while self._fora_de_ordem(dados[dir], pivo, crescente):
                dir -= 1
            if esq <= dir:
                dados[esq], dados[dir] = dados[dir], dados[esq]
                esq += 1
                dir -= 1

        self._quick_sort_recursivo(dados, inicio, dir, crescente)
        self._quick_sort_recursivo(dados, esq, fim, crescente)

#apelido -> caso alguem use 'algoritmosOrdena' em alguma lugar
AlgoritmosOrdena = AlgoritmosOrdenacao