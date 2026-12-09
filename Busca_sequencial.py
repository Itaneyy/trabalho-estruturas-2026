#Pesquisa
from lista_encadeada import ListaEncadeada 
def busca_sequencial_inventario(lista_encadeada :ListaEncadeada, nome_item):
   return lista_encadeada.consultar_item(nome_item)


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
