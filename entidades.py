#       Nó

class No:
    def __init__(self, dado):
        self.dado = dado
        self.proximo = None


#if __name__ == "__main__":
 #   no1 = No("Espada")
#    print(no1.dado)
 #   print(no1.proximo)

#       Jogador


class Jogador:
    def __init__(self, nome):
        self.nome = nome

        self.vida_maxima = 100
        self.vida_atual = self.vida_maxima
        self.ataque = 10

        self.posicao_x = 0
        self.posicao_y = 0

        self.pontuacao = 0
        self.monstros_derrotados = 0
        self.tesouros_coletados = 0

    def receber_dano(self, quantidade_dano):
        self.vida_atual -= quantidade_dano

        if self.vida_atual < 0:
            self.vida_atual = 0

    def curar(self, quantidade_cura):
        self.vida_atual += quantidade_cura

        if self.vida_atual > self.vida_maxima:
            self.vida_atual = self.vida_maxima

    def esta_vivo(self):
        return self.vida_atual > 0

    
#if __name__ == "__main__":
 #   jogador = Jogador("Gabriel")

  #  print("Nome:", jogador.nome)
   # print("Vida:", jogador.vida_atual)

    #jogador.receber_dano(30)
    #print("Vida após dano:", jogador.vida_atual)

    #jogador.curar(20)
    #print("Vida após cura:", jogador.vida_atual)

    #print("Está vivo?", jogador.esta_vivo())


#       Monstros

class Monstro:
    def __init__(self, nome, tipo, vida, ataque, pontos_recompensa, posicao_x, posicao_y):
        self.nome = nome
        self.tipo = tipo
        self.vida = vida
        self.ataque = ataque
        self.pontos_recompensa = pontos_recompensa
        self.posicao_x = posicao_x
        self.posicao_y = posicao_y

#       Monstros Caverna do Dragão
morcego = Monstro("Morcego", "Fraco", 20, 3, 15, 0, 0)
bebe_dragao = Monstro("Bebê Dragão", "Intermediário", 60, 12, 50, 0, 0)
mae_dragao = Monstro("Mãe Dragão", "Boss", 150, 25, 150, 0, 0)

#       Monstros Cemitério
esqueleto = Monstro("Esqueleto", "Fraco", 30, 5, 20, 0, 0)
esqueleto_guerreiro = Monstro("Esqueleto Guerreiro", "Intermediário", 80, 15, 60, 0, 0)
rei_esqueleto = Monstro("Rei Esqueleto", "Boss", 200, 30, 200, 0, 0)

#if __name__ == "__main__":
#    morcego = Monstro("Morcego", "Fraco", 20, 3, 15, 0, 0)
#    bebe_dragao = Monstro("Bebê Dragão", "Intermediário", 60, 12, 50, 0, 0)
#    mae_dragao = Monstro("Mãe Dragão", "Boss", 150, 25, 150, 0, 0)

#    print(morcego.nome, morcego.vida, morcego.ataque)
#    print(bebe_dragao.nome, bebe_dragao.vida, bebe_dragao.ataque)
#    print(mae_dragao.nome, mae_dragao.vida, mae_dragao.ataque)


class Item:
    def __init__(self, nome, tipo, valor_pontos, quantidade_item=1,
                 efeito_vida=0, atributo_buff=None, valor_buff=0):
        self.nome = nome
        self.tipo = tipo
        self.valor_pontos = valor_pontos
        self.quantidade_item = quantidade_item
        self.efeito_vida = efeito_vida
        self.atributo_buff = atributo_buff
        self.valor_buff = valor_buff


def criar_itens():
    pocao = Item("Poção de Cura", "Cura", 10, 1, 30)

    bau = Item("Baú de Ouro", "Tesouro", 100, 1)

    rlq_coracao = Item("Coração do Titã", "Relíquia", 50, 1, 0, "vida_maxima", 30)

    rlq_garra = Item("Garra do Dragão", "Relíquia", 75, 1, 0, "ataque", 5)

    rlq_cristal = Item("Cristal do Arcano", "Relíquia", 100, 1, 0, "pontuacao", 0.25)

    return pocao, bau, rlq_coracao, rlq_garra, rlq_cristal


#if __name__ == "__main__":
#    pocao, bau, rlq_coracao, rlq_garra, rlq_cristal = criar_itens()

#    print(pocao.nome, pocao.efeito_vida)
#    print(bau.nome, bau.valor_pontos)
#    print(rlq_coracao.nome, rlq_coracao.atributo_buff, rlq_coracao.valor_buff)
#    print(rlq_garra.nome, rlq_garra.atributo_buff, rlq_garra.valor_buff)
#    print(rlq_cristal.nome, rlq_cristal.atributo_buff, rlq_cristal.valor_buff)

