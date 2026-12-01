#Pesquisa

def busca_sequencial_inventario(lista_encadeada, nome_item):

    atual = lista_encadeada.cabeca

    while atual is not None:

        if atual.dado.nome.lower() == nome_item.lower():
            return atual.dado

        atual = atual.proximo

    return None


def busca_sequencial_jogador(vetor_partidas, nome_jogador):

    for partida in vetor_partidas:

        if partida["nome_jogador"].lower() == nome_jogador.lower():
            return partida

    return None


if __name__ == "__main__":

    vetor_partidas = [
        {"nome_jogador": "Isaac", "pontuacao": 500},
        {"nome_jogador": "Gabriel", "pontuacao": 700},
        {"nome_jogador": "Itaney", "pontuacao": 400}
    ]

    resultado = busca_sequencial_jogador(vetor_partidas, "Gabriel")

    if resultado is not None:
        print("Jogador encontrado:", resultado)
    else:
        print("Jogador não encontrado.")
