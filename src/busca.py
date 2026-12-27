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
QUANTIDADE = 4
CORTE = 0.47  # escolhido com evals/busca.py; rever quando o conhecimento crescer
BONUS = 0.005  # a mais para trecho de seção do Flamengo: sem dizer o clube, é dele que se fala. Ver evals/busca.py
BONUS_NOME = 0.01  # a mais quando a pergunta cita o nome que está no título da página

embedder = OpenAI(api_key="ollama", base_url=os.environ["EMBED_BASE_URL"])


def vetorizar(textos):
    """Devolve um vetor por texto, no formato que o pgvector lê."""
    resposta = embedder.embeddings.create(model=os.environ["EMBED_MODEL"], input=textos)
    return [str(item.embedding) for item in resposta.data]


# Duas buscas: por sentido (vetor) e por palavra. Cada uma dá 1/(60 + posição) pontos ao trecho, e a soma
# ordena o resultado (RRF). As palavras da pergunta são ligadas por "ou", para uma que falte não zerar tudo.
CONSULTA = """
WITH sentido AS (
    SELECT id, row_number() OVER (ORDER BY vetor <=> %(vetor)s::vector) AS posicao
    FROM trechos ORDER BY posicao LIMIT 50
), termos AS (
    SELECT string_agg(quote_literal(lexeme), ' | ')::tsquery AS consulta
    FROM unnest(to_tsvector('portuguese', unaccent(%(pergunta)s)))
), palavra AS (
    SELECT id, row_number() OVER (ORDER BY ts_rank(palavras, consulta) DESC) AS posicao
    FROM trechos, termos WHERE palavras @@ consulta ORDER BY posicao LIMIT 50
)
SELECT 1 - (vetor <=> %(vetor)s::vector) AS similaridade, texto
FROM trechos LEFT JOIN sentido USING (id) LEFT JOIN palavra USING (id)
WHERE sentido.id IS NOT NULL OR palavra.id IS NOT NULL
ORDER BY coalesce(1.0 / (60 + sentido.posicao), 0) + coalesce(1.0 / (60 + palavra.posicao), 0)
    + CASE WHEN split_part(texto, ':', 1) LIKE '%%Flamengo%%' THEN %(bonus)s ELSE 0 END
    + CASE WHEN to_tsvector('portuguese', unaccent(split_part(titulo, ' (', 1))) @@ (SELECT consulta FROM termos)
      THEN %(bonus_nome)s ELSE 0 END DESC
"""


def buscar(pergunta, corte=CORTE):
    """Devolve os melhores trechos como [(similaridade, texto)], ou nada se o assunto não estiver na base."""
    with psycopg.connect(BANCO) as conexao:
        valores = {"vetor": vetorizar([pergunta])[0], "pergunta": pergunta, "bonus": BONUS, "bonus_nome": BONUS_NOME}
        linhas = conexao.execute(CONSULTA, valores).fetchall()
    # O RRF só ordena. Quem diz se a base tem algo sobre o assunto é a melhor similaridade.
    if max(similaridade for similaridade, _ in linhas) < corte:
        return []
    return linhas[:QUANTIDADE]


if __name__ == "__main__":
    for similaridade, texto in buscar(sys.argv[1], corte=0):
        print(f"{similaridade:.2f}  {texto}")
