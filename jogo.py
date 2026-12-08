"""
jogo.py - Controlador geral do jogo.
"""

import random
import time

# --- Módulos do próprio grupo ---
from masmorra import Masmorra, DIRECOES, MONSTRO, CHEFE, SAIDA
from entidades import (
    Jogador, Monstro, criar_itens,
    morcego, bebe_dragao, mae_dragao,                      
    esqueleto, esqueleto_guerreiro, rei_esqueleto,         
)
from Pilha import Pilha
from Fila import Fila
from Deque import Deque
from lista_encadeada import ListaEncadeada
from Busca_sequencial import busca_sequencial_inventario, busca_sequencial_jogador
from busca_binaria import busca_binaria_pontuacao
from historico_partidas import carregar_historico, salvar_partida
from mapas import mapa_1, mapa_2

from ordernacao import AlgoritmosOrdenacao


# ===========================================================================
# CONSTANTES DE REGRAS
# ===========================================================================

# Estados possíveis da partida
JOGANDO = "jogando"
VITORIA = "vitoria"
DERROTA = "derrota"

# Pilha de movimentos: capacidade inicial
CAPACIDADE_INICIAL_PILHA = 50

# Deque de eventos: quantos eventos recentes ficam guardados
LIMITE_EVENTOS = 50

# Armadilha
DANO_ARMADILHA = 15          # pontos de vida perdidos
PENALIDADE_ARMADILHA = 10    # pontos de pontuação perdidos

# Desfazer movimento custa pontos, para não ser grátis
PENALIDADE_DESFAZER = 5

# Pontuação final
BONUS_VITORIA = 200         
PONTOS_POR_VIDA = 2        
TEMPO_BONUS_MAXIMO = 300 

# Sorteios
CHANCE_DROP_POCAO = 0.5          # chance de um monstro derrotado soltar uma poção
CHANCE_ITEM_EXTRA_TESOURO = 0.4  # chance de um tesouro vir com um item extra

# A que distância (em passos, contando só horizontal + vertical) cada tipo
# de monstro percebe o jogador e começa a persegui-lo.
RAIO_DETECCAO = {"Fraco": 4, "Intermediário": 3, "Boss": 2}
RAIO_PADRAO = 3

# Posição de cada item dentro da tupla devolvida por criar_itens()
INDICE_POCAO = 0
INDICE_BAU = 1
INDICE_CORACAO = 2
INDICE_GARRA = 3
INDICE_CRISTAL = 4
# Itens que podem aparecer como "extra" em um tesouro
ITENS_EXTRAS = (INDICE_POCAO, INDICE_CORACAO, INDICE_GARRA, INDICE_CRISTAL)

# Tipos de item
TIPO_CURA = "Cura"
TIPO_RELIQUIA = "Relíquia"

# Cada mapa
MAPAS = (
    ("Caverna do Dragão", mapa_1, (morcego, bebe_dragao, mae_dragao)),
    ("Cemitério", mapa_2, (esqueleto, esqueleto_guerreiro, rei_esqueleto)),
)

# Algoritmos de ordenação
ALGORITMOS_ORDENACAO = {
    "Bubble Sort": "bubble_sort",
    "Selection Sort": "selection_sort",
    "Insertion Sort": "insertion_sort",
    "Merge Sort": "merge_sort",
    "Quick Sort": "quick_sort",
}


def nomes_dos_mapas():
    """Devolve um vetor com o nome de cada mapa"""
    nomes = [None] * len(MAPAS)
    for i in range(len(MAPAS)):
        nomes[i] = MAPAS[i][0]
    return nomes


class ResultadoAcao:
    

    def __init__(self, sucesso, mensagem, estado):
        self.sucesso = sucesso
        self.mensagem = mensagem
        self.estado = estado


class Jogo:
    """Controla uma partida completa e o ranking."""
    def __init__(self, nome_jogador="Aventureiro", indice_mapa=0, semente=None,
                 relogio=None, registrar_ranking=True):
        
        self.sorteio = random.Random(semente)
        self.relogio = relogio if relogio is not None else time.time
        self.registrar_ranking = registrar_ranking
        self.nome_jogador = nome_jogador

        
        self.ranking = carregar_historico()
        self.ranking_ordenado = None  
        self.algoritmos_ordenacao = AlgoritmosOrdenacao()

        self.nova_partida(indice_mapa)

    def nova_partida(self, indice_mapa=None, nome_jogador=None):
        """
        Começa uma partida do zero. Sem argumentos, repete o mesmo mapa e o mesmo nome.
        """
        if indice_mapa is None:
            indice_mapa = self.indice_mapa
        if indice_mapa < 0 or indice_mapa >= len(MAPAS):
            raise ValueError(f"Mapa inválido: {indice_mapa}")
        if nome_jogador is not None and nome_jogador.strip() != "":
            self.nome_jogador = nome_jogador.strip()

        self.indice_mapa = indice_mapa
        self.nome_mapa = MAPAS[indice_mapa][0]

        
        self.masmorra = Masmorra(MAPAS[indice_mapa][1])

        # USO 1 DA RECURSÃO: recusar mapas em que a saída é inalcançável.
        quantidade, existe_saida = self.masmorra.analisar_caminhos()
        if not existe_saida:
            raise ValueError(f"O mapa '{self.nome_mapa}' não tem caminho até a saída.")

        # --- Entidades e estruturas de dados ---
        self.jogador = Jogador(self.nome_jogador)
        self._sincronizar_jogador()

        self.pilha_movimentos = Pilha(CAPACIDADE_INICIAL_PILHA)   
        self.eventos = Deque()                                    
        self.inventario = ListaEncadeada()                        
        self._criar_monstros()                                    

        # --- Controle da partida ---
        self.estado = JOGANDO
        self.turno = 0
        self.pontos_monstros = 0     
        self.penalidades = 0         
        self.bonus_pontuacao = 0.0   
        self.pontuacao_final = None  
        self.inicio_tempo = self.relogio()
        self.tempo_final = None
        self._mensagens = ""

        
        self.eventos.inserir_inicio(f"[Turno 0] Início da exploração: {self.nome_mapa}")
        self._atualizar_pontuacao()

    # =======================================================================
    # CRIAÇÃO DOS MONSTROS E DA FILA DE TURNOS
    # =======================================================================
    def _criar_monstros(self):
        modelos = MAPAS[self.indice_mapa][2]
        comuns = self.masmorra.localizar_elementos(MONSTRO)
        chefes = self.masmorra.localizar_elementos(CHEFE)
        total = len(comuns) + len(chefes)

        self.monstros = [None] * total
        self.fila_monstros = Fila(total if total > 0 else 1)

        indice = 0
        for i in range(len(comuns)):
            x, y = comuns[i]
            modelo = modelos[0] if i % 2 == 0 else modelos[1]
            self.monstros[indice] = self._copiar_monstro(modelo, x, y)
            self.masmorra.remover_elemento(x, y)
            indice += 1
        for i in range(len(chefes)):
            x, y = chefes[i]
            self.monstros[indice] = self._copiar_monstro(modelos[2], x, y)
            self.masmorra.remover_elemento(x, y)
            indice += 1

        for i in range(total):
            self.fila_monstros.enqueue(self.monstros[i])

    @staticmethod
    def _copiar_monstro(modelo, x, y):
        novo = Monstro(modelo.nome, modelo.tipo, modelo.vida, modelo.ataque,
                       modelo.pontos_recompensa, x, y)
        novo.vida_maxima = modelo.vida   
        return novo

    # =======================================================================
    # AÇÃO PRINCIPAL: MOVER / ATACAR
    # =======================================================================
    def mover(self, comando):
        
        if self.estado != JOGANDO:
            return self._recusar("A partida terminou. Inicie uma nova partida.")
        self._mensagens = ""

        direcao = comando.strip().upper()
        if direcao not in DIRECOES:
            return self._recusar("Comando inválido. Use W, A, S ou D.")

        # Calcula a casa de destino para ver se há um monstro nela
        variacao_x, variacao_y = DIRECOES[direcao]
        destino_x = self.masmorra.posicao_x + variacao_x
        destino_y = self.masmorra.posicao_y + variacao_y

        monstro = self._monstro_em(destino_x, destino_y)
        if monstro is not None:
            self._iniciar_turno()
            self._atacar_monstro(monstro)
            self._encerrar_turno()
            return self._resultado_ok()

        resultado = self.masmorra.mover(direcao)
        if not resultado.sucesso:
            return self._recusar(resultado.mensagem)

        self._iniciar_turno()

        self._empilhar_movimento((resultado.anterior_x, resultado.anterior_y,
                                  resultado.novo_x, resultado.novo_y, direcao))
        self._sincronizar_jogador()

        if resultado.evento == "tesouro":
            self._coletar_tesouro(resultado.novo_x, resultado.novo_y)
        elif resultado.evento == "armadilha":
            self._acionar_armadilha(resultado.novo_x, resultado.novo_y)
        elif resultado.evento == "saida":
            self._registrar_evento("Jogador alcançou a saída da masmorra!")
            self._finalizar(True)
            return self._resultado_ok()   # venceu: os monstros não agem mais

        self._encerrar_turno()
        return self._resultado_ok("Você avançou pelo corredor.")

    # =======================================================================
    # EVENTOS DAS CASAS
    # =======================================================================
    def _coletar_tesouro(self, x, y):
        self.jogador.tesouros_coletados += 1
        self._registrar_evento("Jogador encontrou um tesouro!")
        self._receber_item(self._novo_item(INDICE_BAU))

        if self.sorteio.random() < CHANCE_ITEM_EXTRA_TESOURO:
            sorteado = ITENS_EXTRAS[self.sorteio.randrange(len(ITENS_EXTRAS))]
            self._receber_item(self._novo_item(sorteado))

        self.masmorra.remover_elemento(x, y)

    def _acionar_armadilha(self, x, y):
        self.jogador.receber_dano(DANO_ARMADILHA)
        self.penalidades += PENALIDADE_ARMADILHA
        self._registrar_evento(
            f"Jogador acionou uma armadilha e recebeu {DANO_ARMADILHA} de dano "
            f"(-{PENALIDADE_ARMADILHA} pts)")
        self.masmorra.remover_elemento(x, y)
        if not self.jogador.esta_vivo():
            self._registrar_evento("Jogador sucumbiu à armadilha.")
            self._finalizar(False)

    def _atacar_monstro(self, monstro):
        dano = self.jogador.ataque
        monstro.vida -= dano

        if monstro.vida > 0:
            self._registrar_evento(
                f"Jogador atacou {monstro.nome} e causou {dano} de dano "
                f"(vida do monstro: {monstro.vida}/{monstro.vida_maxima})")
            return

        # Monstro derrotado
        monstro.vida = 0
        self.jogador.monstros_derrotados += 1
        self.pontos_monstros += monstro.pontos_recompensa
        self._registrar_evento(
            f"Jogador derrotou {monstro.nome} (+{monstro.pontos_recompensa} pts)")
        if self.sorteio.random() < CHANCE_DROP_POCAO:
            self._receber_item(self._novo_item(INDICE_POCAO))

    # =======================================================================
    # TURNO DOS MONSTROS (FILA) 
    # =======================================================================
    def _turno_dos_monstros(self):
        rodada = self.fila_monstros.quantidade
        for _ in range(rodada):
            monstro = self.fila_monstros.dequeue()
            if monstro is None:
                break
            if monstro.vida <= 0:
                continue                 
            self._agir_monstro(monstro)
            self.fila_monstros.enqueue(monstro)
            if self.estado != JOGANDO:
                break                       

    def _agir_monstro(self, monstro):
        diferenca_x = self.jogador.posicao_x - monstro.posicao_x
        diferenca_y = self.jogador.posicao_y - monstro.posicao_y
        distancia = abs(diferenca_x) + abs(diferenca_y)

        if distancia == 1:
            self.jogador.receber_dano(monstro.ataque)
            self._registrar_evento(
                f"Jogador recebeu {monstro.ataque} de dano de {monstro.nome}")
            if not self.jogador.esta_vivo():
                self._registrar_evento(f"{monstro.nome} derrotou o jogador.")
                self._finalizar(False)
        elif distancia <= RAIO_DETECCAO.get(monstro.tipo, RAIO_PADRAO):
            self._aproximar_monstro(monstro, diferenca_x, diferenca_y)

    def _aproximar_monstro(self, monstro, diferenca_x, diferenca_y):
        passo_x = (_sinal(diferenca_x), 0)
        passo_y = (0, _sinal(diferenca_y))
        if abs(diferenca_x) >= abs(diferenca_y):
            tentativas = (passo_x, passo_y)
        else:
            tentativas = (passo_y, passo_x)

        for variacao_x, variacao_y in tentativas:
            if variacao_x == 0 and variacao_y == 0:
                continue                      
            novo_x = monstro.posicao_x + variacao_x
            novo_y = monstro.posicao_y + variacao_y
            if (self.masmorra.pode_andar(novo_x, novo_y)
                    and self.masmorra.obter_elemento(novo_x, novo_y) != SAIDA
                    and self._monstro_em(novo_x, novo_y) is None):
                monstro.posicao_x = novo_x
                monstro.posicao_y = novo_y
                return

    def _monstro_em(self, x, y):
        for i in range(len(self.monstros)):
            monstro = self.monstros[i]
            if monstro.vida > 0 and monstro.posicao_x == x and monstro.posicao_y == y:
                return monstro
        return None

    def monstros_ativos(self):
        quantidade = 0
        for i in range(len(self.monstros)):
            if self.monstros[i].vida > 0:
                quantidade += 1
        vivos = [None] * quantidade
        posicao = 0
        for i in range(len(self.monstros)):
            if self.monstros[i].vida > 0:
                vivos[posicao] = self.monstros[i]
                posicao += 1
        return vivos

    # =======================================================================
    # PILHA: HISTÓRICO E DESFAZER 
    # =======================================================================
    def _empilhar_movimento(self, movimento):
        
        if self.pilha_movimentos.isFull():
            capacidade = len(self.pilha_movimentos.vetor)
            nova = Pilha(capacidade * 2)
            auxiliar = Pilha(capacidade)
            while not self.pilha_movimentos.isEmpty():
                auxiliar.push(self.pilha_movimentos.pop())
            while not auxiliar.isEmpty():
                nova.push(auxiliar.pop())
            self.pilha_movimentos = nova
        self.pilha_movimentos.push(movimento)

    def consultar_ultimo_movimento(self):
        if self.pilha_movimentos.isEmpty():
            return None
        return _descrever_movimento(self.pilha_movimentos.peek())

    def listar_historico_movimentos(self):
        quantidade = self.pilha_movimentos.topo + 1
        textos = [None] * quantidade
        auxiliar = Pilha(len(self.pilha_movimentos.vetor))

        for i in range(quantidade):
            movimento = self.pilha_movimentos.pop()
            textos[i] = _descrever_movimento(movimento)
            auxiliar.push(movimento)
        while not auxiliar.isEmpty():
            self.pilha_movimentos.push(auxiliar.pop())
        return textos

    def desfazer_movimento(self):
        
        if self.estado != JOGANDO:
            return self._recusar("A partida terminou. Inicie uma nova partida.")
        self._mensagens = ""

        # Impede operação inválida em pilha vazia
        if self.pilha_movimentos.isEmpty():
            return self._recusar("Não há movimentos para desfazer.")

        movimento = self.pilha_movimentos.peek()
        anterior_x, anterior_y = movimento[0], movimento[1]
        if self._monstro_em(anterior_x, anterior_y) is not None:
            return self._recusar("Um monstro bloqueia o caminho de volta!")

        self.pilha_movimentos.pop()
        self.masmorra.restaurar_posicao(anterior_x, anterior_y)
        self._sincronizar_jogador()

        self._iniciar_turno()
        self.penalidades += PENALIDADE_DESFAZER
        self._registrar_evento(
            f"Jogador desfez o movimento e voltou para ({anterior_x}, {anterior_y}) "
            f"(-{PENALIDADE_DESFAZER} pts)")
        self._encerrar_turno()
        return self._resultado_ok()

    # =======================================================================
    # INVENTÁRIO (LISTA ENCADEADA)  -  requisito 4.6
    # =======================================================================
    @staticmethod
    def _novo_item(indice):
        return criar_itens()[indice]

    def _receber_item(self, item):
        self.inventario.adicionar_item(item)
        self._registrar_evento(f"Jogador obteve o item: {item.nome} ({item.tipo})")

        if item.tipo == TIPO_RELIQUIA:
            if item.atributo_buff == "vida_maxima":
                self.jogador.vida_maxima += item.valor_buff
                self.jogador.vida_atual += item.valor_buff
            elif item.atributo_buff == "ataque":
                self.jogador.ataque += item.valor_buff
            elif item.atributo_buff == "pontuacao":
                self.bonus_pontuacao += item.valor_buff

    def usar_item(self, nome_item):
        if self.estado != JOGANDO:
            return self._recusar("A partida terminou. Inicie uma nova partida.")
        self._mensagens = ""

        item = busca_sequencial_inventario(self.inventario, nome_item)   
        if item is None:
            return self._recusar(f"Você não tem '{nome_item}' no inventário.")
        if item.tipo != TIPO_CURA:
            return self._recusar(f"{item.nome} não pode ser usado (efeito passivo).")
        if self.jogador.vida_atual >= self.jogador.vida_maxima:
            return self._recusar("Sua vida já está cheia.")

        self._iniciar_turno()
        vida_antes = self.jogador.vida_atual
        self.jogador.curar(item.efeito_vida)
        recuperado = self.jogador.vida_atual - vida_antes
        self._registrar_evento(
            f"Jogador recuperou {recuperado} pontos de vida usando {item.nome}")

        item.quantidade_item -= 1
        if item.quantidade_item <= 0:
            self.inventario.remover_item(item.nome)

        self._encerrar_turno()
        return self._resultado_ok()

    def descartar_item(self, nome_item):
        if self.estado != JOGANDO:
            return self._recusar("A partida terminou. Inicie uma nova partida.")
        self._mensagens = ""

        item = busca_sequencial_inventario(self.inventario, nome_item)
        if item is None:
            return self._recusar(f"Você não tem '{nome_item}' no inventário.")
        if item.tipo == TIPO_RELIQUIA:
           return self._recusar("Relíquias são ligadas ao explorador e não podem ser descartadas.")

        self.inventario.remover_item(item.nome)
        self._registrar_evento(f"Jogador descartou {item.nome} (x{item.quantidade_item})")
        self._atualizar_pontuacao()
        return self._resultado_ok()

    def listar_inventario(self):
        """Vetor de textos prontos para a tela (ListaEncadeada.listar_itens)."""
        return self.inventario.listar_itens()

    def valor_total_inventario(self):
        """Soma de valor_pontos x quantidade de todos os itens."""
        return self.inventario.calcular_valor_total()

    def buscar_item(self, nome_item):
        """Busca sequencial por um item no inventário. Devolve o Item ou None."""
        return busca_sequencial_inventario(self.inventario, nome_item)

    # =======================================================================
    # DEQUE: LOG DE EVENTOS 
    # =======================================================================
    def _registrar_evento(self, texto):
        """
        Insere o evento no FIM do deque (ordem cronológica). Se passar do
        limite, remove o mais antigo no INÍCIO. Assim o deque guarda só os
        eventos recentes e usa as duas pontas.
        """
        self.eventos.inserir_fim(f"[Turno {self.turno}] {texto}")
        if self.eventos.quantidade > LIMITE_EVENTOS:
            self.eventos.remover_inicio()
        self._mensagens = texto if self._mensagens == "" else self._mensagens + " | " + texto

    def listar_eventos(self, cronologico=True):
       
        quantidade = self.eventos.quantidade
        textos = [None] * quantidade
        if cronologico:
            no = self.eventos.inicio
            for i in range(quantidade):
                textos[i] = no.evento
                no = no.proximo
        else:
            no = self.eventos.fim
            for i in range(quantidade):
                textos[i] = no.evento
                no = no.anterior
        return textos

    def consultar_evento_mais_antigo(self):
        return self.eventos.consultar_inicio()

    def consultar_evento_mais_recente(self):
        return self.eventos.consultar_fim()

    def remover_evento_mais_antigo(self):
        return self.eventos.remover_inicio()

    def remover_evento_mais_recente(self):
        return self.eventos.remover_fim()

    # =======================================================================
    # RECURSÃO: ANÁLISE DA MASMORRA
    # =======================================================================
    def analisar_masmorra(self):
        
        quantidade, existe_saida = self.masmorra.analisar_caminhos()
        resposta = "há" if existe_saida else "NÃO há"
        self._mensagens = ""
        self._registrar_evento(
            f"Análise da masmorra: {quantidade} casas alcançáveis; {resposta} caminho até a saída")
        return quantidade, existe_saida

    # =======================================================================
    # PONTUAÇÃO E FIM DE PARTIDA
    # =======================================================================
    def _calcular_pontuacao(self):
        
        positivos = self.pontos_monstros + self.inventario.calcular_valor_total()
        if self.estado == VITORIA:
            bonus_tempo = max(0, TEMPO_BONUS_MAXIMO - self.tempo_decorrido())
            positivos += BONUS_VITORIA
            positivos += self.jogador.vida_atual * PONTOS_POR_VIDA
            positivos += bonus_tempo
        total = int(positivos * (1 + self.bonus_pontuacao)) - self.penalidades
        return max(0, total)

    def _atualizar_pontuacao(self):
        self.jogador.pontuacao = self._calcular_pontuacao()

    def pontuacao_atual(self):
        return self._calcular_pontuacao()

    def tempo_decorrido(self):
        if self.tempo_final is not None:
            return self.tempo_final
        return int(self.relogio() - self.inicio_tempo)

    def _finalizar(self, venceu):
        if self.estado != JOGANDO:
            return                                  
        self.estado = VITORIA if venceu else DERROTA
        self.tempo_final = self.tempo_decorrido()   
        self.pontuacao_final = self._calcular_pontuacao()
        self.jogador.pontuacao = self.pontuacao_final

        resultado = "VITÓRIA" if venceu else "DERROTA"
        self._registrar_evento(
            f"Fim da partida: {resultado} com {self.pontuacao_final} pontos "
            f"em {self.tempo_final}s")

        if self.registrar_ranking:
            salvar_partida(self.jogador.nome, self.pontuacao_final, venceu, self.tempo_final)
            self.ranking = carregar_historico()   
            self.ranking_ordenado = None          

    # =======================================================================
    # RANKING: ORDENAÇÃO E BUSCAS
    # =======================================================================
    def recarregar_ranking(self):
        self.ranking = carregar_historico()
        self.ranking_ordenado = None
        return self.ranking

    def ordenar_ranking(self, algoritmo="Merge Sort", crescente=False):
        if algoritmo in ALGORITMOS_ORDENACAO:
            nome_metodo = ALGORITMOS_ORDENACAO[algoritmo]
        elif algoritmo in ALGORITMOS_ORDENACAO.values():
            nome_metodo = algoritmo             
        else:
            raise ValueError(f"Algoritmo desconhecido: {algoritmo}")

        metodo = getattr(self.algoritmos_ordenacao, nome_metodo)
        self.ranking_ordenado = metodo(self.ranking, crescente)
        return self.ranking_ordenado

    def buscar_pontuacao(self, pontuacao_alvo):
        
        if self.ranking_ordenado is None:
            raise ValueError("Ordene o ranking antes de usar a busca binária.")
        return busca_binaria_pontuacao(self.ranking_ordenado, pontuacao_alvo)

    def buscar_jogador(self, nome_jogador):
        return busca_sequencial_jogador(self.ranking, nome_jogador)

    # =======================================================================
    # CONSULTAS PARA A INTERFACE
    # =======================================================================
    def obter_matriz_exibicao(self):
        matriz = self.masmorra.obter_matriz_exibicao()   
        vivos = self.monstros_ativos()
        for i in range(len(vivos)):
            monstro = vivos[i]
            matriz[monstro.posicao_y][monstro.posicao_x] = "B" if monstro.tipo == "Boss" else "M"
        return matriz

    def exibir_mapa(self):
        for linha in self.obter_matriz_exibicao():
            print("".join(linha))

    # =======================================================================
    # AUXILIARES INTERNOS
    # =======================================================================
    def _iniciar_turno(self):
        self.turno += 1

    def _encerrar_turno(self):
        if self.estado == JOGANDO:
            self._turno_dos_monstros()
        self._atualizar_pontuacao()

    def _sincronizar_jogador(self):
        self.jogador.posicao_x = self.masmorra.posicao_x
        self.jogador.posicao_y = self.masmorra.posicao_y

    def _recusar(self, mensagem):
        return ResultadoAcao(False, mensagem, self.estado)

    def _resultado_ok(self, mensagem_padrao="Ação realizada."):
        texto = self._mensagens if self._mensagens != "" else mensagem_padrao
        return ResultadoAcao(True, texto, self.estado)


# ===========================================================================
# FUNÇÕES AUXILIARES 
# ===========================================================================
def _sinal(numero):
    if numero > 0:
        return 1
    if numero < 0:
        return -1
    return 0


def _descrever_movimento(movimento):
    anterior_x, anterior_y, novo_x, novo_y, direcao = movimento
    return f"{direcao}: ({anterior_x}, {anterior_y}) -> ({novo_x}, {novo_y})"
