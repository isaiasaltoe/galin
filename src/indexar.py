"""Lê conhecimento/*.md, gera os vetores e recria a tabela do banco.

Cada linha "- tipo | assunto | texto | fonte" vira um trecho. Rodar sempre que o conhecimento mudar.
"""
import psycopg

from busca import BANCO, RAIZ, vetorizar


def ler_trechos():
    trechos = []
    for arquivo in sorted((RAIZ / "conhecimento").glob("*.md")):
        linhas = arquivo.read_text(encoding="utf-8").splitlines()
        entidade = linhas[0].removeprefix("# ")
        for linha in linhas:
            if linha.startswith("- "):
                tipo, assunto, texto, fonte = linha[2:].split(" | ")
                trechos.append((entidade, assunto, tipo, texto, fonte))
    return trechos


def main():
    trechos = ler_trechos()
    vetores = vetorizar([trecho[3] for trecho in trechos])
    # Tudo numa transação: se algo falhar, a tabela antiga continua valendo.
    with psycopg.connect(BANCO) as conexao:
        conexao.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conexao.execute("DROP TABLE IF EXISTS trechos")
        # A chave primária garante uma opinião só por assunto.
        conexao.execute(
            "CREATE TABLE trechos (entidade text, assunto text, tipo text, texto text, fonte text,"
            " vetor vector, PRIMARY KEY (entidade, assunto, tipo))"
        )
        conexao.cursor().executemany(
            "INSERT INTO trechos VALUES (%s, %s, %s, %s, %s, %s)",
            [(*trecho, vetor) for trecho, vetor in zip(trechos, vetores)],
        )
    print(f"{len(trechos)} trechos indexados")


if __name__ == "__main__":
    main()
