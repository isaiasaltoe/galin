"""Divide os textos de conhecimento/wikipedia/ em trechos, gera os vetores e recria a tabela do banco.

Rodar sempre que o conhecimento mudar.
"""
import psycopg

from busca import BANCO, RAIZ, vetorizar

TAMANHO = 800  # caracteres por trecho, aproximado
IGNORAR = {"referências", "ligações externas", "ver também", "notas", "bibliografia", "notas e referências"}


def dividir(titulo, texto):
    """Junta parágrafos da mesma seção até chegar perto de TAMANHO."""
    trechos = []
    for bloco in f"§ \n{texto}".split("§ ")[1:]:
        secao, _, corpo = bloco.partition("\n")
        if secao.strip().lower().split(", ")[0] in IGNORAR:
            continue
        cabecalho = f"{titulo} ({secao.strip()}): " if secao.strip() else f"{titulo}: "
        atual = ""
        for paragrafo in filter(None, map(str.strip, corpo.split("\n"))):
            if atual and len(atual) + len(paragrafo) > TAMANHO:
                trechos.append(cabecalho + atual)
                atual = ""
            atual += paragrafo + " "
        if len(atual) > 40:  # descarta sobras sem conteúdo
            trechos.append(cabecalho + atual)
    return trechos


def main():
    linhas = []
    for arquivo in sorted((RAIZ / "conhecimento" / "wikipedia").glob("*.txt")):
        titulo, _, texto = arquivo.read_text(encoding="utf-8").partition("\n")
        fonte = f"https://pt.wikipedia.org/?curid={arquivo.stem}"
        linhas += [(titulo, trecho, fonte) for trecho in dividir(titulo, texto)]

    # Gera os vetores antes de mexer no banco, para o Galin continuar respondendo enquanto isso.
    vetores = []
    for inicio in range(0, len(linhas), 64):
        vetores += vetorizar([texto for _, texto, _ in linhas[inicio : inicio + 64]])
        if inicio % 1280 == 0:
            print(f"{inicio}/{len(linhas)}", flush=True)

    # Tudo numa transação: se algo falhar, a tabela antiga continua valendo.
    with psycopg.connect(BANCO) as conexao:
        conexao.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conexao.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
        conexao.execute("DROP TABLE IF EXISTS trechos")
        conexao.execute(
            "CREATE TABLE trechos (id serial PRIMARY KEY, titulo text, texto text, fonte text,"
            " vetor vector, palavras tsvector)"
        )
        conexao.cursor().executemany(
            "INSERT INTO trechos (titulo, texto, fonte, vetor, palavras)"
            " VALUES (%s, %s, %s, %s, to_tsvector('portuguese', unaccent(%s)))",
            [(*linha, vetor, linha[1]) for linha, vetor in zip(linhas, vetores)],
        )
    print(f"{len(linhas)} trechos indexados")


if __name__ == "__main__":
    main()
