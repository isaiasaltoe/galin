"""Busca no conhecimento do Galin: transforma texto em vetor e acha os trechos mais próximos.

Para testar no terminal: python src/busca.py "quem fez o gol do título de 2009?"
"""
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from openai import OpenAI

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

BANCO = os.environ["DATABASE_URL"]
QUANTIDADE = 3
CORTE = 0.47  # escolhido com evals/busca.py; rever quando o conhecimento crescer

embedder = OpenAI(api_key="ollama", base_url=os.environ["EMBED_BASE_URL"])


def vetorizar(textos):
    """Devolve um vetor por texto, no formato que o pgvector lê."""
    resposta = embedder.embeddings.create(model=os.environ["EMBED_MODEL"], input=textos)
    return [str(item.embedding) for item in resposta.data]


def buscar(pergunta, corte=CORTE):
    """Devolve [(similaridade, texto)], do mais próximo ao mais distante."""
    vetor = vetorizar([pergunta])[0]
    with psycopg.connect(BANCO) as conexao:
        # <=> é a distância de cosseno do pgvector: quanto menor, mais parecido.
        linhas = conexao.execute(
            "SELECT 1 - (vetor <=> %s::vector) AS similaridade, texto FROM trechos"
            " ORDER BY similaridade DESC LIMIT %s",
            (vetor, QUANTIDADE),
        ).fetchall()
    return [linha for linha in linhas if linha[0] >= corte]


if __name__ == "__main__":
    for similaridade, texto in buscar(sys.argv[1], corte=0):
        print(f"{similaridade:.2f}  {texto}")
