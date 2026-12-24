"""Chat com o Galin no terminal. Digite "sair" para encerrar."""
from galin import responder

mensagens = []

while True:
    pergunta = input("Você: ")
    if pergunta.strip().lower() == "sair":
        break

    mensagens.append({"role": "user", "content": pergunta})
    texto = responder(mensagens)
    mensagens.append({"role": "assistant", "content": texto})

    print(f"\nGalin: {texto}\n")
