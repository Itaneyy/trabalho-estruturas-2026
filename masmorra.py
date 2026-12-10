"""
masmorra.py - Matriz da masmorra, movimentação e exploração recursiva.
"""

# ---------------------------------------------------------------------------
# LEGENDA DO MAPA
# ---------------------------------------------------------------------------
INICIO = "P"      
SAIDA = "E"       
PAREDE = "#"      
LIVRE = "."       
MONSTRO = "M"     
TESOURO = "T"     
ARMADILHA = "C"   
CHEFE = "B"       

SIMBOLOS_VALIDOS = INICIO + SAIDA + PAREDE + LIVRE + MONSTRO + TESOURO + ARMADILHA + CHEFE
EVENTOS = {
    LIVRE: "caminho",
    MONSTRO: "monstro",
    TESOURO: "tesouro",
    ARMADILHA: "armadilha",
    CHEFE: "chefe",
    SAIDA: "saida",
}

DIRECOES = {
    "W": (0, -1),   
    "A": (-1, 0),   
    "S": (0, 1),    
    "D": (1, 0),    
}


class ResultadoMovimento:
   

    def __init__(self, sucesso, direcao, anterior_x, anterior_y,
                 novo_x, novo_y, elemento, evento, mensagem):
        self.sucesso = sucesso          
        self.direcao = direcao          
        self.anterior_x = anterior_x    
        self.anterior_y = anterior_y
        self.novo_x = novo_x            
        self.novo_y = novo_y
        self.elemento = elemento       
        self.evento = evento           
        self.mensagem = mensagem       


class Masmorra:
    

    # =======================================================================
    # CARREGAMENTO DO MAPA
    # =======================================================================
    def __init__(self, mapa):
        
        self.carregar_mapa(mapa)

    def carregar_mapa(self, mapa):
        
        if not mapa:
            raise ValueError("O mapa está vazio.")

        matriz = [list(linha) for linha in mapa]

        quantidade_inicios = 0
        quantidade_saidas = 0

        for y in range(len(matriz)):
            for x in range(len(matriz[y])):
                simbolo = matriz[y][x]

                if len(simbolo) != 1 or simbolo not in SIMBOLOS_VALIDOS:
                    raise ValueError(
                        f"Símbolo inválido '{simbolo}' na linha {y}, coluna {x}."
                    )

                if simbolo == INICIO:
                    quantidade_inicios += 1
                    inicio_x, inicio_y = x, y
                elif simbolo == SAIDA:
                    quantidade_saidas += 1

        if quantidade_inicios != 1:
            raise ValueError("O mapa precisa ter exatamente um 'P'.")
        if quantidade_saidas < 1:
            raise ValueError("O mapa precisa ter pelo menos uma saída 'E'.")

        matriz[inicio_y][inicio_x] = LIVRE

        self.inicio_x = inicio_x
        self.inicio_y = inicio_y
        self.posicao_x = inicio_x
        self.posicao_y = inicio_y
        self.matriz = matriz

        self._matriz_original = [list(linha) for linha in matriz]

    def reiniciar(self):
        """Volta o mapa e o jogador ao estado inicial (nova partida)."""
        self.matriz = [list(linha) for linha in self._matriz_original]
        self.posicao_x = self.inicio_x
        self.posicao_y = self.inicio_y

    # =======================================================================
    # CONSULTAS
    # =======================================================================
    def dentro_dos_limites(self, x, y, matriz=None):
        
        if matriz is None:
            matriz = self.matriz
        return 0 <= y < len(matriz) and 0 <= x < len(matriz[y])

    def pode_andar(self, x, y):
        return self.dentro_dos_limites(x, y) and self.matriz[y][x] != PAREDE

    def obter_elemento(self, x, y):
        if not self.dentro_dos_limites(x, y):
            return None
        return self.matriz[y][x]

    def localizar_elementos(self, simbolo):
        
        return tuple(
            (x, y)
            for y in range(len(self.matriz))
            for x in range(len(self.matriz[y]))
            if self.matriz[y][x] == simbolo
        )

    # =======================================================================
    # MOVIMENTAÇÃO
    # =======================================================================
    def mover(self, comando):
        
        direcao = comando.strip().upper()
        anterior_x = self.posicao_x
        anterior_y = self.posicao_y

        if direcao not in DIRECOES:
            return ResultadoMovimento(
                False, direcao, anterior_x, anterior_y, anterior_x, anterior_y,
                None, "comando_invalido", "Comando inválido. Use W, A, S ou D."
            )

        variacao_x, variacao_y = DIRECOES[direcao]
        destino_x = anterior_x + variacao_x
        destino_y = anterior_y + variacao_y

        if not self.dentro_dos_limites(destino_x, destino_y):
            return ResultadoMovimento(
                False, direcao, anterior_x, anterior_y, anterior_x, anterior_y,
                None, "fora_do_mapa", "Você não pode sair dos limites do mapa."
            )

        elemento = self.matriz[destino_y][destino_x]

        if elemento == PAREDE:
            return ResultadoMovimento(
                False, direcao, anterior_x, anterior_y, anterior_x, anterior_y,
                elemento, "parede", "Há uma parede no caminho."
            )

        self.posicao_x = destino_x
        self.posicao_y = destino_y

        mensagens = {
            "caminho": "Você avançou pelo corredor.",
            "monstro": "Um monstro apareceu!",
            "tesouro": "Você encontrou um tesouro!",
            "armadilha": "Você acionou uma armadilha!",
            "chefe": "O chefe da masmorra está diante de você!",
            "saida": "Você alcançou a saída!",
        }
        evento = EVENTOS[elemento]

        
        return ResultadoMovimento(
            True, direcao, anterior_x, anterior_y, destino_x, destino_y,
            elemento, evento, mensagens[evento]
        )

    def restaurar_posicao(self, x, y):
        
        if not self.pode_andar(x, y):
            return False
        self.posicao_x = x
        self.posicao_y = y
        return True

    def remover_elemento(self, x, y):
       
        elemento = self.obter_elemento(x, y)
        if elemento is None or elemento in (PAREDE, SAIDA):
            return False
        self.matriz[y][x] = LIVRE
        return True

    # =======================================================================
    # RECURSÃO: EXPLORAÇÃO DOS CAMINHOS
    # =======================================================================
    def analisar_caminhos(self, x=None, y=None):
        
        if x is None:
            x = self.posicao_x
        if y is None:
            y = self.posicao_y

        visitadas = [[False] * len(linha) for linha in self.matriz]

        return self._explorar(self.matriz, x, y, visitadas)

    def _explorar(self, matriz, x, y, visitadas):
        
        if not self.dentro_dos_limites(x, y, matriz):
            return 0, False

        if matriz[y][x] == PAREDE:
            return 0, False

        if visitadas[y][x]:
            return 0, False

       
        visitadas[y][x] = True

        qtd_cima, saida_cima = self._explorar(matriz, x, y - 1, visitadas)
        qtd_baixo, saida_baixo = self._explorar(matriz, x, y + 1, visitadas)
        qtd_esquerda, saida_esquerda = self._explorar(matriz, x - 1, y, visitadas)
        qtd_direita, saida_direita = self._explorar(matriz, x + 1, y, visitadas)

        quantidade = 1 + qtd_cima + qtd_baixo + qtd_esquerda + qtd_direita

        existe_saida = (
            matriz[y][x] == SAIDA
            or saida_cima
            or saida_baixo
            or saida_esquerda
            or saida_direita
        )

        return quantidade, existe_saida

    # =======================================================================
    # EXIBIÇÃO
    # =======================================================================
    def obter_matriz_exibicao(self):
        
        copia = [list(linha) for linha in self.matriz]
        copia[self.posicao_y][self.posicao_x] = INICIO
        return copia

    def exibir(self):
        for linha in self.obter_matriz_exibicao():
            print("".join(linha))