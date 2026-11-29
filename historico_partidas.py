
import json


def carregar_historico():
    try:
        with open("ranking.json", "r", encoding="utf-8") as arquivo:
            historico = json.load(arquivo)

        return historico

    except FileNotFoundError:
        return []


def salvar_partida(nome_jogador, pontuacao, status_vitoria, tempo):
    historico = carregar_historico()
    
    if status_vitoria:
        status_vitoria = "True"
        status_vitoria = "Vitória"
    else:
        status_vitoria = "False"
        status_vitoria = "Derrota"

    registro = {
        "nome_jogador": nome_jogador,
        "pontuacao": pontuacao,
        "status_vitoria": status_vitoria,
        "tempo": tempo
    }

    historico.append(registro)

    with open("ranking.json", "w", encoding="utf-8") as arquivo:
        json.dump(historico, arquivo, indent=4, ensure_ascii=False)


#if __name__ == "__main__":
#    salvar_partida("Aventureiro", 250, True, 320)
#    salvar_partida("Explorador", 120, False, 180)

#    historico = carregar_historico()

#    print("=== HISTÓRICO DE PARTIDAS ===")

#    for partida in historico:
#        print(partida)
