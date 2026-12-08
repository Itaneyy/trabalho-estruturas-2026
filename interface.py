"""
interface.py - Interface gráfica de Crônicas da Masmorra.

TECLAS
    W A S D = mover (contra um monstro, ataca)      Z = desfazer movimento
"""

import time
import tkinter as tk
from tkinter import ttk, messagebox

from jogo import Jogo, JOGANDO, VITORIA, ALGORITMOS_ORDENACAO, nomes_dos_mapas

# ---------------------------------------------------------------------------
# APARÊNCIA
# ---------------------------------------------------------------------------
TAMANHO_CELULA = 36      
COR_FUNDO_MAPA = "#14141f"
COR_CHAO = "#2a2a3d"
COR_GRADE = "#1f1f2e"
COR_PAREDE = "#5a5f80"
COR_PAREDE_BORDA = "#3f4361"
COR_JOGADOR = "#4cc9f0"
COR_MONSTRO = "#e63946"
COR_CHEFE = "#9d0208"
COR_TESOURO = "#ffd166"
COR_TESOURO_BORDA = "#b8860b"
COR_ARMADILHA = "#f77f00"
COR_SAIDA = "#06d6a0"
COR_TEXTO_ESCURO = "#101018"
COR_VIDA_FUNDO = "#4a1d1d"
COR_VIDA = "#57cc99"

COR_MENSAGEM_OK = "#1b4332"
COR_MENSAGEM_ERRO = "#b00020"

FONTE_LISTA = ("Courier", 10)
FONTE_TITULO = ("Helvetica", 11, "bold")

TECLAS_MOVIMENTO = {"w": "W", "a": "A", "s": "S", "d": "D"}


class Interface:

    # =======================================================================
    # CONSTRUÇÃO
    # =======================================================================
    def __init__(self, raiz, jogo=None, perguntar_inicio=True):
        """
        raiz             : janela principal (tk.Tk)
        jogo             : objeto Jogo já criado (se None, cria um novo)
        perguntar_inicio : True abre a janela "Nova partida" ao iniciar
        """
        self.raiz = raiz
        self.jogo = jogo if jogo is not None else Jogo()
        self.fim_anunciado = False      
        self.janela_ranking = None     

        raiz.title("Crônicas da Masmorra: A Última Expedição")
        raiz.resizable(False, False)

        self._construir_tela()
        raiz.bind("<Key>", self._ao_pressionar_tecla)

        self.atualizar()
        self._tique_relogio()

        if perguntar_inicio:
            raiz.after(200, self.acao_nova_partida)

    def _construir_tela(self):
        raiz = self.raiz

        barra = tk.Frame(raiz)
        barra.pack(fill="x", padx=8, pady=(8, 4))

        self.var_mapa = tk.StringVar()
        tk.Label(barra, textvariable=self.var_mapa, font=FONTE_TITULO).pack(side="left")

        tk.Label(barra, text="   Vida:").pack(side="left")
        self.barra_vida = ttk.Progressbar(barra, length=150, mode="determinate")
        self.barra_vida.pack(side="left", padx=4)
        self.var_vida = tk.StringVar()
        tk.Label(barra, textvariable=self.var_vida, width=8).pack(side="left")

        self.var_ataque = tk.StringVar()
        tk.Label(barra, textvariable=self.var_ataque).pack(side="left", padx=6)
        self.var_pontos = tk.StringVar()
        tk.Label(barra, textvariable=self.var_pontos, font=FONTE_TITULO).pack(side="left", padx=6)
        self.var_tempo = tk.StringVar()
        tk.Label(barra, textvariable=self.var_tempo).pack(side="left", padx=6)
        self.var_turno = tk.StringVar()
        tk.Label(barra, textvariable=self.var_turno).pack(side="left", padx=6)

        corpo = tk.Frame(raiz)
        corpo.pack(fill="both", expand=True, padx=8)

        esquerda = tk.Frame(corpo)
        esquerda.pack(side="left", anchor="n")

        self.canvas = tk.Canvas(esquerda, width=300, height=300,
                                bg=COR_FUNDO_MAPA, highlightthickness=0)
        self.canvas.pack()

        tk.Label(esquerda, anchor="w", fg="#555555",
                 text="P você | M monstro | B chefe | baú = tesouro | ! armadilha | E saída\n"
                      "Teclas: W A S D mover (contra monstro, ataca) | Z desfazer").pack(fill="x", pady=(4, 0))

        controles = tk.Frame(esquerda)
        controles.pack(fill="x", pady=6)

        direcional = tk.Frame(controles)
        direcional.pack(side="left")
        tk.Button(direcional, text="W", width=4, command=lambda: self.acao_mover("W")).grid(row=0, column=1)
        tk.Button(direcional, text="A", width=4, command=lambda: self.acao_mover("A")).grid(row=1, column=0)
        tk.Button(direcional, text="S", width=4, command=lambda: self.acao_mover("S")).grid(row=1, column=1)
        tk.Button(direcional, text="D", width=4, command=lambda: self.acao_mover("D")).grid(row=1, column=2)

        acoes = tk.Frame(controles)
        acoes.pack(side="left", padx=14)
        tk.Button(acoes, text="Desfazer (Z)", width=16, command=self.acao_desfazer).pack(pady=1)
        tk.Button(acoes, text="Analisar caminhos", width=16, command=self.acao_analisar).pack(pady=1)

        acoes2 = tk.Frame(controles)
        acoes2.pack(side="left")
        tk.Button(acoes2, text="Nova partida", width=14, command=self.acao_nova_partida).pack(pady=1)
        tk.Button(acoes2, text="Ranking", width=14, command=self.acao_abrir_ranking).pack(pady=1)

        direita = tk.Frame(corpo)
        direita.pack(side="left", fill="both", expand=True, anchor="n", padx=(10, 0))

        self._construir_painel_inventario(direita)
        self._construir_painel_eventos(direita)
        self._construir_painel_movimentos(direita)

        self.var_mensagem = tk.StringVar(value="Bem-vindo, explorador! Chegue até a saída (E).")
        self.rotulo_mensagem = tk.Label(raiz, textvariable=self.var_mensagem, anchor="w",
                                        justify="left", wraplength=860, fg=COR_MENSAGEM_OK)
        self.rotulo_mensagem.pack(fill="x", padx=8, pady=6)

    def _lista_com_barra(self, pai, altura, largura):
        quadro = tk.Frame(pai)
        quadro.pack(fill="both", expand=True)
        barra = tk.Scrollbar(quadro)
        barra.pack(side="right", fill="y")
        lista = tk.Listbox(quadro, height=altura, width=largura, font=FONTE_LISTA,
                           exportselection=False, yscrollcommand=barra.set)
        lista.pack(side="left", fill="both", expand=True)
        barra.config(command=lista.yview)
        return lista

    def _construir_painel_inventario(self, pai):
        quadro = tk.LabelFrame(pai, text=" Inventário (lista encadeada) ")
        quadro.pack(fill="x")

        self.lista_inventario = self._lista_com_barra(quadro, 5, 52)

        self.var_total_inventario = tk.StringVar()
        tk.Label(quadro, textvariable=self.var_total_inventario, anchor="w").pack(fill="x")

        botoes = tk.Frame(quadro)
        botoes.pack(fill="x", pady=2)
        tk.Button(botoes, text="Usar", width=9, command=self.acao_usar_item).pack(side="left")
        tk.Button(botoes, text="Descartar", width=9, command=self.acao_descartar_item).pack(side="left", padx=4)
        self.entrada_item = tk.Entry(botoes, width=14)
        self.entrada_item.pack(side="left", padx=(10, 2))
        tk.Button(botoes, text="Buscar item", command=self.acao_buscar_item).pack(side="left")

    def _construir_painel_eventos(self, pai):
        quadro = tk.LabelFrame(pai, text=" Eventos recentes (deque) ")
        quadro.pack(fill="both", expand=True, pady=6)

        self.lista_eventos = self._lista_com_barra(quadro, 9, 52)

        self.var_ordem_inversa = tk.BooleanVar(value=False)
        tk.Checkbutton(quadro, text="Mais recentes primeiro (ordem inversa)",
                       variable=self.var_ordem_inversa,
                       command=self._atualizar_eventos).pack(anchor="w")

        botoes = tk.Frame(quadro)
        botoes.pack(fill="x", pady=2)
        tk.Button(botoes, text="Ver pontas", command=self.acao_ver_pontas).pack(side="left")
        tk.Button(botoes, text="Remover mais antigo", command=self.acao_remover_antigo).pack(side="left", padx=4)
        tk.Button(botoes, text="Remover mais recente", command=self.acao_remover_recente).pack(side="left")

    def _construir_painel_movimentos(self, pai):
        quadro = tk.LabelFrame(pai, text=" Movimentos (pilha) ")
        quadro.pack(fill="x")

        self.var_ultimo_movimento = tk.StringVar()
        tk.Label(quadro, textvariable=self.var_ultimo_movimento, anchor="w").pack(fill="x")
        self.lista_movimentos = self._lista_com_barra(quadro, 4, 52)

    # =======================================================================
    # ATUALIZAÇÃO DA TELA
    # =======================================================================
    def atualizar(self):
        """Redesenha tudo a partir do estado atual do Jogo."""
        self._atualizar_status()
        self._desenhar_mapa()
        self._atualizar_inventario()
        self._atualizar_eventos()
        self._atualizar_movimentos()

    def _atualizar_status(self):
        jogo = self.jogo
        jogador = jogo.jogador
        self.var_mapa.set(f"{jogo.nome_mapa} - {jogador.nome}")
        self.barra_vida["maximum"] = jogador.vida_maxima
        self.barra_vida["value"] = jogador.vida_atual
        self.var_vida.set(f"{jogador.vida_atual}/{jogador.vida_maxima}")
        self.var_ataque.set(f"Ataque: {jogador.ataque}")
        self.var_pontos.set(f"Pontos: {jogo.pontuacao_atual()}")
        self.var_tempo.set(f"Tempo: {jogo.tempo_decorrido()}s")
        self.var_turno.set(f"Turno: {jogo.turno}")

    def _tique_relogio(self):
        self.var_tempo.set(f"Tempo: {self.jogo.tempo_decorrido()}s")
        self.raiz.after(1000, self._tique_relogio)

    def _desenhar_mapa(self):
        matriz = self.jogo.obter_matriz_exibicao()
        tam = TAMANHO_CELULA
        altura = len(matriz)
        largura = len(matriz[0])

        self.canvas.config(width=largura * tam, height=altura * tam)
        self.canvas.delete("all")

        for y in range(altura):
            for x in range(len(matriz[y])):
                self._desenhar_casa(matriz[y][x], x * tam, y * tam)

        # Barra de vida em cima de cada monstro vivo
        vivos = self.jogo.monstros_ativos()
        for i in range(len(vivos)):
            self._desenhar_vida_monstro(vivos[i])

        if self.jogo.estado != JOGANDO:
            self._desenhar_faixa_final(largura * tam, altura * tam)

    def _desenhar_casa(self, simbolo, x0, y0):
        tam = TAMANHO_CELULA
        x1 = x0 + tam
        y1 = y0 + tam
        meio_x = x0 + tam // 2
        meio_y = y0 + tam // 2
        margem = 5
        canvas = self.canvas

        if simbolo == "#":
            canvas.create_rectangle(x0, y0, x1, y1, fill=COR_PAREDE, outline=COR_PAREDE_BORDA)
            return

        canvas.create_rectangle(x0, y0, x1, y1, fill=COR_CHAO, outline=COR_GRADE)

        if simbolo == "E":      
            canvas.create_rectangle(x0 + 3, y0 + 3, x1 - 3, y1 - 3, fill=COR_SAIDA, outline="")
            canvas.create_text(meio_x, meio_y, text="E", fill=COR_TEXTO_ESCURO, font=("Helvetica", 14, "bold"))
        elif simbolo == "T":    
            canvas.create_rectangle(x0 + margem, y0 + 10, x1 - margem, y1 - margem,
                                    fill=COR_TESOURO, outline=COR_TESOURO_BORDA, width=2)
            canvas.create_line(x0 + margem, meio_y, x1 - margem, meio_y, fill=COR_TESOURO_BORDA, width=2)
        elif simbolo == "C":    
            canvas.create_polygon(meio_x, y0 + 5, x1 - 5, y1 - 6, x0 + 5, y1 - 6,
                                  fill=COR_ARMADILHA, outline="")
            canvas.create_text(meio_x, meio_y + 4, text="!", fill=COR_TEXTO_ESCURO, font=("Helvetica", 12, "bold"))
        elif simbolo == "M":    
            canvas.create_oval(x0 + 4, y0 + 4, x1 - 4, y1 - 4, fill=COR_MONSTRO, outline="")
            canvas.create_text(meio_x, meio_y, text="M", fill="white", font=("Helvetica", 12, "bold"))
        elif simbolo == "B":   
            canvas.create_oval(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill=COR_CHEFE, outline="#ffba08", width=2)
            canvas.create_text(meio_x, meio_y, text="B", fill="white", font=("Helvetica", 14, "bold"))
        elif simbolo == "P":   
            canvas.create_oval(x0 + 4, y0 + 4, x1 - 4, y1 - 4, fill=COR_JOGADOR, outline="white", width=2)
            canvas.create_text(meio_x, meio_y, text="P", fill=COR_TEXTO_ESCURO, font=("Helvetica", 12, "bold"))

    def _desenhar_vida_monstro(self, monstro):
        tam = TAMANHO_CELULA
        x0 = monstro.posicao_x * tam + 4
        y0 = monstro.posicao_y * tam + 1
        largura = tam - 8
        proporcao = monstro.vida / monstro.vida_maxima
        self.canvas.create_rectangle(x0, y0, x0 + largura, y0 + 4, fill=COR_VIDA_FUNDO, outline="")
        self.canvas.create_rectangle(x0, y0, x0 + int(largura * proporcao), y0 + 4, fill=COR_VIDA, outline="")

    def _desenhar_faixa_final(self, largura, altura):
        venceu = self.jogo.estado == VITORIA
        texto = "VITÓRIA!" if venceu else "DERROTA"
        cor = COR_SAIDA if venceu else COR_MONSTRO
        centro_x = largura // 2
        centro_y = altura // 2
        self.canvas.create_rectangle(0, centro_y - 40, largura, centro_y + 40,
                                     fill=COR_FUNDO_MAPA, outline=cor, width=3)
        self.canvas.create_text(centro_x, centro_y - 8, text=texto, fill=cor, font=("Helvetica", 26, "bold"))
        self.canvas.create_text(centro_x, centro_y + 22, text=f"{self.jogo.pontuacao_final} pontos",
                                fill="white", font=("Helvetica", 12))

    def _atualizar_inventario(self):
        selecionado = self._nome_item_selecionado()
        linhas = self.jogo.listar_inventario()

        self.lista_inventario.delete(0, "end")
        for i in range(len(linhas)):
            self.lista_inventario.insert("end", linhas[i])
            if selecionado is not None and _nome_da_linha(linhas[i]) == selecionado:
                self.lista_inventario.selection_set(i)

        self.var_total_inventario.set(
            f"Valor total dos itens: {self.jogo.valor_total_inventario()} pts")

    def _atualizar_eventos(self):
        cronologico = not self.var_ordem_inversa.get()
        textos = self.jogo.listar_eventos(cronologico)

        self.lista_eventos.delete(0, "end")
        for i in range(len(textos)):
            self.lista_eventos.insert("end", textos[i])
        self.lista_eventos.see("end" if cronologico else 0)

    def _atualizar_movimentos(self):
        ultimo = self.jogo.consultar_ultimo_movimento()
        self.var_ultimo_movimento.set(f"Último movimento: {ultimo if ultimo else 'nenhum'}")

        textos = self.jogo.listar_historico_movimentos()
        self.lista_movimentos.delete(0, "end")
        for i in range(len(textos)):
            self.lista_movimentos.insert("end", textos[i])

    def _mostrar_mensagem(self, texto, sucesso=True):
        self.var_mensagem.set(texto)
        self.rotulo_mensagem.config(fg=COR_MENSAGEM_OK if sucesso else COR_MENSAGEM_ERRO)

    # =======================================================================
    # AÇÕES
    # =======================================================================
    def _ao_pressionar_tecla(self, evento):
        try:
            foco = self.raiz.focus_get()
            if foco is not None and foco.winfo_class() in ("Entry", "TEntry", "TCombobox"):
                return
        except KeyError:
            pass                      

        tecla = evento.keysym.lower()
        if tecla in TECLAS_MOVIMENTO:
            self.acao_mover(TECLAS_MOVIMENTO[tecla])
        elif tecla == "z":
            self.acao_desfazer()

    def _executar(self, resultado):
        self.atualizar()
        self._mostrar_mensagem(resultado.mensagem, resultado.sucesso)
        self._verificar_fim()

    def acao_mover(self, tecla):
        self._executar(self.jogo.mover(tecla))

    def acao_desfazer(self):
        self._executar(self.jogo.desfazer_movimento())

    def acao_analisar(self):
        quantidade, existe_saida = self.jogo.analisar_masmorra()
        self.atualizar()
        situacao = "existe caminho até a saída." if existe_saida else "NÃO existe caminho até a saída!"
        self._mostrar_mensagem(
            f"Análise recursiva: {quantidade} casas alcançáveis a partir daqui; {situacao}")

    def _nome_item_selecionado(self):
        selecao = self.lista_inventario.curselection()
        if len(selecao) == 0:
            return None
        return _nome_da_linha(self.lista_inventario.get(selecao[0]))

    def acao_usar_item(self):
        nome = self._nome_item_selecionado()
        if nome is None:
            self._mostrar_mensagem("Selecione um item na lista do inventário.", False)
            return
        self._executar(self.jogo.usar_item(nome))

    def acao_descartar_item(self):
        nome = self._nome_item_selecionado()
        if nome is None:
            self._mostrar_mensagem("Selecione um item na lista do inventário.", False)
            return
        if not messagebox.askyesno("Descartar item", f"Descartar todas as unidades de '{nome}'?"):
            return
        self._executar(self.jogo.descartar_item(nome))

    def acao_buscar_item(self):
        nome = self.entrada_item.get().strip()
        if nome == "":
            self._mostrar_mensagem("Digite o nome do item para buscar.", False)
            return
        item = self.jogo.buscar_item(nome)
        if item is None:
            self._mostrar_mensagem(f"'{nome}' não está no inventário.", False)
        else:
            self._mostrar_mensagem(
                f"Encontrado: {item.nome} ({item.tipo}) x{item.quantidade_item} - "
                f"{item.valor_pontos} pts cada")

    def acao_ver_pontas(self):
        antigo = self.jogo.consultar_evento_mais_antigo()
        recente = self.jogo.consultar_evento_mais_recente()
        messagebox.showinfo(
            "Pontas do deque",
            f"Mais antigo (início):\n{antigo or '(vazio)'}\n\n"
            f"Mais recente (fim):\n{recente or '(vazio)'}")

    def acao_remover_antigo(self):
        removido = self.jogo.remover_evento_mais_antigo()
        self._atualizar_eventos()
        self._mostrar_mensagem(f"Removido do início: {removido}" if removido else "O deque está vazio.",
                               removido is not None)

    def acao_remover_recente(self):
        removido = self.jogo.remover_evento_mais_recente()
        self._atualizar_eventos()
        self._mostrar_mensagem(f"Removido do fim: {removido}" if removido else "O deque está vazio.",
                               removido is not None)

    def acao_nova_partida(self):
        escolha = self._perguntar_nova_partida()
        if escolha is None:
            return
        nome, indice = escolha
        self.jogo.nova_partida(indice, nome)
        self.fim_anunciado = False
        self.atualizar()
        self._mostrar_mensagem(f"Nova partida em '{self.jogo.nome_mapa}'. Boa sorte, {self.jogo.nome_jogador}!")

    def _perguntar_nova_partida(self):
        janela = tk.Toplevel(self.raiz)
        janela.title("Nova partida")
        janela.transient(self.raiz)
        janela.resizable(False, False)
        resposta = {}

        tk.Label(janela, text="Nome do explorador:").pack(anchor="w", padx=12, pady=(12, 0))
        entrada = tk.Entry(janela, width=28)
        entrada.insert(0, self.jogo.nome_jogador)
        entrada.pack(padx=12, pady=4)

        tk.Label(janela, text="Mapa:").pack(anchor="w", padx=12)
        seletor = ttk.Combobox(janela, values=nomes_dos_mapas(), state="readonly", width=26)
        seletor.current(self.jogo.indice_mapa)
        seletor.pack(padx=12, pady=4)

        def confirmar():
            resposta["nome"] = entrada.get().strip()
            resposta["indice"] = seletor.current()
            janela.destroy()

        botoes = tk.Frame(janela)
        botoes.pack(pady=12)
        tk.Button(botoes, text="Começar", width=10, command=confirmar).pack(side="left", padx=4)
        tk.Button(botoes, text="Cancelar", width=10, command=janela.destroy).pack(side="left", padx=4)

        janela.bind("<Return>", lambda evento: confirmar())
        entrada.focus_set()
        janela.wait_visibility()
        janela.grab_set()               
        self.raiz.wait_window(janela)

        if "indice" not in resposta:
            return None
        return resposta["nome"], resposta["indice"]

    def _verificar_fim(self):
        if self.jogo.estado == JOGANDO or self.fim_anunciado:
            return
        self.fim_anunciado = True
        self.raiz.update_idletasks()      

        jogo = self.jogo
        if jogo.estado == VITORIA:
            titulo = "Vitória!"
            texto = "Você alcançou a saída da masmorra!"
        else:
            titulo = "Derrota"
            texto = "Você foi derrotado na masmorra..."
        messagebox.showinfo(
            titulo,
            f"{texto}\n\nPontuação final: {jogo.pontuacao_final}\n"
            f"Tempo: {jogo.tempo_final}s\n"
            f"Monstros derrotados: {jogo.jogador.monstros_derrotados}\n"
            f"Tesouros coletados: {jogo.jogador.tesouros_coletados}\n\n"
            "A partida foi salva no ranking.")

        if self.janela_ranking is not None:
            self.janela_ranking.recarregar()
        if messagebox.askyesno("Nova partida", "Deseja jogar novamente?"):
            self.acao_nova_partida()

    def acao_abrir_ranking(self):
        if self.janela_ranking is not None and self.janela_ranking.esta_aberta():
            self.janela_ranking.recarregar()
            self.janela_ranking.trazer_para_frente()
        else:
            self.janela_ranking = JanelaRanking(self.raiz, self.jogo)


class JanelaRanking:

    def __init__(self, raiz, jogo):
        self.jogo = jogo
        self.vetor_exibido = []       

        self.janela = tk.Toplevel(raiz)
        self.janela.title("Ranking de Exploradores")
        self._construir()
        self.recarregar()

    def esta_aberta(self):
        try:
            return bool(self.janela.winfo_exists())
        except tk.TclError:
            return False

    def trazer_para_frente(self):
        self.janela.lift()

    def _construir(self):
        janela = self.janela

        ordenacao = tk.LabelFrame(janela, text=" Ordenação ")
        ordenacao.pack(fill="x", padx=10, pady=(10, 4))

        tk.Label(ordenacao, text="Algoritmo:").pack(side="left", padx=(8, 2))
        self.seletor_algoritmo = ttk.Combobox(ordenacao, values=list(ALGORITMOS_ORDENACAO),
                                              state="readonly", width=16)
        self.seletor_algoritmo.current(3)           
        self.seletor_algoritmo.pack(side="left", padx=4)

        self.var_ordem = tk.StringVar(value="decrescente")
        tk.Radiobutton(ordenacao, text="Decrescente", variable=self.var_ordem,
                       value="decrescente").pack(side="left", padx=(10, 0))
        tk.Radiobutton(ordenacao, text="Crescente", variable=self.var_ordem,
                       value="crescente").pack(side="left")
        tk.Button(ordenacao, text="Ordenar", command=self.ordenar).pack(side="left", padx=10, pady=4)

        quadro_tabela = tk.Frame(janela)
        quadro_tabela.pack(fill="both", expand=True, padx=10, pady=4)
        barra = tk.Scrollbar(quadro_tabela)
        barra.pack(side="right", fill="y")

        colunas = ("pos", "jogador", "pontos", "resultado", "tempo")
        self.tabela = ttk.Treeview(quadro_tabela, columns=colunas, show="headings",
                                   height=12, yscrollcommand=barra.set)
        titulos = ("#", "Jogador", "Pontuação", "Resultado", "Tempo")
        larguras = (40, 180, 90, 90, 70)
        for i in range(len(colunas)):
            self.tabela.heading(colunas[i], text=titulos[i])
            self.tabela.column(colunas[i], width=larguras[i], anchor="center")
        self.tabela.pack(side="left", fill="both", expand=True)
        barra.config(command=self.tabela.yview)

        buscas = tk.LabelFrame(janela, text=" Buscas ")
        buscas.pack(fill="x", padx=10, pady=4)

        linha1 = tk.Frame(buscas)
        linha1.pack(fill="x", pady=2)
        tk.Label(linha1, text="Pontuação (busca binária):", width=26, anchor="w").pack(side="left", padx=4)
        self.entrada_pontuacao = tk.Entry(linha1, width=12)
        self.entrada_pontuacao.pack(side="left", padx=4)
        tk.Button(linha1, text="Buscar", command=self.buscar_pontuacao).pack(side="left")

        linha2 = tk.Frame(buscas)
        linha2.pack(fill="x", pady=2)
        tk.Label(linha2, text="Jogador (busca sequencial):", width=26, anchor="w").pack(side="left", padx=4)
        self.entrada_jogador = tk.Entry(linha2, width=12)
        self.entrada_jogador.pack(side="left", padx=4)
        tk.Button(linha2, text="Buscar", command=self.buscar_jogador).pack(side="left")

        self.var_status = tk.StringVar()
        tk.Label(janela, textvariable=self.var_status, anchor="w", justify="left",
                 wraplength=470).pack(fill="x", padx=10, pady=(4, 10))

    def recarregar(self):
        self.jogo.recarregar_ranking()
        self._preencher(self.jogo.ranking)
        if len(self.jogo.ranking) == 0:
            self.var_status.set("Nenhuma partida registrada ainda. Termine uma partida para aparecer aqui.")
        else:
            self.var_status.set(f"{len(self.jogo.ranking)} partidas, na ordem em que foram jogadas. "
                                "Escolha um algoritmo e clique em Ordenar.")

    def _preencher(self, vetor):
        self.vetor_exibido = vetor
        self.tabela.delete(*self.tabela.get_children())
        for i in range(len(vetor)):
            partida = vetor[i]
            self.tabela.insert("", "end", iid=str(i), values=(
                i + 1,
                partida.get("nome_jogador", "?"),
                partida.get("pontuacao", 0),
                partida.get("status_vitoria", "?"),
                f"{partida.get('tempo', 0)}s"))

    def _selecionar(self, partida):
        for i in range(len(self.vetor_exibido)):
            if self.vetor_exibido[i] is partida:
                self.tabela.selection_set(str(i))
                self.tabela.see(str(i))
                return i + 1
        return None

    def ordenar(self):
        if len(self.jogo.ranking) == 0:
            messagebox.showinfo("Ranking", "Não há partidas para ordenar.")
            return
        algoritmo = self.seletor_algoritmo.get()
        crescente = self.var_ordem.get() == "crescente"

        inicio = time.perf_counter()
        ordenado = self.jogo.ordenar_ranking(algoritmo, crescente)
        milissegundos = (time.perf_counter() - inicio) * 1000

        self._preencher(ordenado)
        self.var_status.set(
            f"Ordenado com {algoritmo} ({'crescente' if crescente else 'decrescente'}): "
            f"{len(ordenado)} partidas em {milissegundos:.3f} ms. "
            "Agora a busca binária está liberada.")

    def buscar_pontuacao(self):
        texto = self.entrada_pontuacao.get().strip()
        if not texto.lstrip("-").isdigit():
            messagebox.showwarning("Busca binária", "Digite uma pontuação (número inteiro).")
            return
        try:
            partida = self.jogo.buscar_pontuacao(int(texto))
        except ValueError as erro:
            messagebox.showwarning("Busca binária", str(erro)) 
            return

        if partida is None:
            self.var_status.set(f"Busca binária: nenhuma partida com {texto} pontos.")
            return
        posicao = self._selecionar(partida)
        self.var_status.set(
            f"Busca binária: {partida['nome_jogador']} fez {partida['pontuacao']} pontos "
            f"(posição {posicao} da tabela).")

    def buscar_jogador(self):
        nome = self.entrada_jogador.get().strip()
        if nome == "":
            messagebox.showwarning("Busca sequencial", "Digite o nome de um jogador.")
            return
        partida = self.jogo.buscar_jogador(nome)
        if partida is None:
            self.var_status.set(f"Busca sequencial: '{nome}' não encontrado.")
            return
        posicao = self._selecionar(partida)
        self.var_status.set(
            f"Busca sequencial: {partida['nome_jogador']} - {partida['pontuacao']} pontos, "
            f"{partida['status_vitoria']} (posição {posicao} da tabela).")


# ===========================================================================
# FUNÇÕES AUXILIARES
# ===========================================================================
def _nome_da_linha(linha):
    return linha.rsplit(" (", 1)[0]


def main():
    raiz = tk.Tk()
    Interface(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
