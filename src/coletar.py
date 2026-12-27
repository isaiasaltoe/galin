"""Baixa da Wikipédia as páginas dos jogadores e presidentes do Flamengo para conhecimento/wikipedia/.

Conteúdo da Wikipédia, licença CC BY-SA 4.0. Pede 50 páginas por vez para não sobrecarregar o site.
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import mwparserfromhell

PASTA = Path(__file__).resolve().parent.parent / "conhecimento" / "wikipedia"
# Na Wikipédia, os goleiros ficam numa categoria à parte.
CATEGORIAS = [
    "Categoria:Futebolistas do Clube de Regatas do Flamengo",
    "Categoria:Goleiros do Clube de Regatas do Flamengo",
    "Categoria:Presidentes do Clube de Regatas do Flamengo",
]


def consultar(**parametros):
    """Faz a consulta e segue as continuações, devolvendo cada resposta."""
    parametros |= {"action": "query", "format": "json", "formatversion": 2}
    continuar = {}
    while continuar is not None:
        pedido = urllib.request.Request(
            "https://pt.wikipedia.org/w/api.php",
            data=urllib.parse.urlencode(parametros | continuar).encode(),
            headers={"User-Agent": "coletor-rag-de-estudo/0.2"},
        )
        try:
            with urllib.request.urlopen(pedido, timeout=60) as resposta:
                dados = json.load(resposta)
        except urllib.error.HTTPError as erro:
            if erro.code != 429:
                raise
            espera = int(erro.headers.get("Retry-After", 30))
            print(f"Limite da Wikipédia, esperando {espera}s", flush=True)
            time.sleep(espera)
            continue
        yield dados["query"]
        continuar = dados.get("continue")
        time.sleep(1)


def limpar(wikitexto):
    """Tira a marcação da Wikipédia. Cada seção começa com "§ seção, subseção"."""
    # {{Futebol Flamengo}} é como a Wikipédia escreve o nome do clube; sem isso, ele sumiria da frase.
    wikitexto = re.sub(r"\{\{Futebol ([^{}|]+)[^{}]*\}\}", r"\1", wikitexto)
    codigo = mwparserfromhell.parse(wikitexto)
    descartar = codigo.filter_tags(matches=lambda no: no.tag == "table") + codigo.filter_wikilinks(
        matches=lambda no: str(no.title).lower().startswith(("ficheiro:", "imagem:", "file:", "categoria:"))
    )
    for no in descartar:
        if codigo.contains(no):  # pode já ter saído junto com a tabela de fora
            codigo.remove(no)
    caminho = {}  # nível -> título; guarda as seções de cima, para "Chegada" virar "Flamengo, Chegada"
    for secao in codigo.filter_headings():
        caminho = {nivel: titulo for nivel, titulo in caminho.items() if nivel < secao.level}
        caminho[secao.level] = secao.title.strip_code().strip()
        if codigo.contains(secao):
            codigo.replace(secao, f"\n§ {', '.join(caminho.values())}\n")
    # Sobras de ficha técnica que a biblioteca não conseguiu interpretar.
    linhas = codigo.strip_code().split("\n")
    return "\n".join(linha for linha in linhas if not linha.strip().startswith(("|", "{{", "}}"))).strip()


def main():
    PASTA.mkdir(parents=True, exist_ok=True)
    ids = {}  # dicionário para não repetir quem está nas duas categorias
    for categoria in CATEGORIAS:
        for dados in consultar(list="categorymembers", cmtitle=categoria, cmtype="page", cmlimit=500):
            ids |= {str(pagina["pageid"]): None for pagina in dados["categorymembers"]}
    ids = list(ids)
    for inicio in range(0, len(ids), 50):
        lote = "|".join(ids[inicio : inicio + 50])
        for dados in consultar(prop="revisions", rvprop="content", rvslots="main", pageids=lote):
            for pagina in dados["pages"]:
                if "revisions" in pagina:
                    texto = limpar(pagina["revisions"][0]["slots"]["main"]["content"])
                    (PASTA / f"{pagina['pageid']}.txt").write_text(f"{pagina['title']}\n{texto}", encoding="utf-8")
        print(f"{min(inicio + 50, len(ids))}/{len(ids)}", flush=True)


if __name__ == "__main__":
    main()
