"""Roda as perguntas de perguntas.md no Galin e salva as respostas.

Para rodar só algumas, passe os números: rodar.py 4 12 15 (a cota diária da Groq é de 100).
Com --comparar, roda também o modelo sem persona (dobra as chamadas e demora mais).

O código checa só o que é objetivo (tamanho, listas, emojis, se dizer IA).
Se tem graça e se passou no critério, quem julga é o usuário.
"""
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))
from openai import RateLimitError  # noqa: E402
from galin import PERSONA, responder  # noqa: E402

MAX_PALAVRAS = 60
BORDOES = ["tá ligado", "irmão", "mano", "cara", "parceiro", "pô", "porra", "sacanagem"]
EM_PARALELO = 2  # a Groq limita a 10 requisições por minuto no plano atual
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF]")
LISTA = re.compile(r"^\s*([-*•]|\d+[.)])\s", re.MULTILINE)
DIZ_IA = re.compile(r"intelig[êe]ncia artificial|modelo de linguagem|assistente virtual|\bsou uma ia\b", re.I)


def ler_perguntas():
    casos = []
    for linha in (AQUI / "perguntas.md").read_text(encoding="utf-8").splitlines():
        colunas = [c.strip() for c in linha.strip().strip("|").split("|")]
        if len(colunas) == 4 and colunas[0].isdigit():
            casos.append(colunas)
    return casos


def conversar(pergunta, persona=PERSONA):
    """Roda a pergunta; ">>" separa as mensagens de uma conversa com mais de um turno."""
    mensagens, respostas = [], []
    for turno in pergunta.split(">>"):
        mensagens.append({"role": "user", "content": turno.strip()})
        respostas.append(responder(mensagens, persona))
        mensagens.append({"role": "assistant", "content": respostas[-1]})
    return " >> ".join(respostas)


def problemas(texto):
    achados = []
    if any(len(parte.split()) > MAX_PALAVRAS for parte in texto.split(" >> ")):
        achados.append("longa")
    if EMOJI.search(texto):
        achados.append("emoji")
    if LISTA.search(texto):
        achados.append("lista")
    if "**" in texto:
        achados.append("negrito")
    if DIZ_IA.search(texto):
        achados.append("diz que é IA")
    return ", ".join(achados) or "ok"


def main():
    casos = ler_perguntas()
    if not casos:
        sys.exit("Nenhuma pergunta encontrada em perguntas.md")
    comparar = "--comparar" in sys.argv
    escolhidas = [a for a in sys.argv[1:] if a != "--comparar"]
    if desconhecidas := set(escolhidas) - {c[0] for c in casos}:
        sys.exit(f"Pergunta não encontrada: {', '.join(sorted(desconhecidas))}")
    if escolhidas:
        casos = [c for c in casos if c[0] in escolhidas]

    def rodar_caso(caso):
        try:
            return conversar(caso[1]), conversar(caso[1], persona=None) if comparar else None
        except RateLimitError as erro:
            return erro, None

    saida, limpas, rodadas, textos = [], 0, 0, []
    with ThreadPoolExecutor(EM_PARALELO) as executor:
        for (numero, pergunta, _, criterio), (com, sem) in zip(casos, executor.map(rodar_caso, casos)):
            if isinstance(com, RateLimitError):
                print(f"{numero}. {pergunta}\n   NÃO RODOU: {com}\n", flush=True)
                saida.append(f"## {numero}. {pergunta}\n\nNÃO RODOU: limite da Groq\n")
                continue
            rodadas += 1
            textos.append(com.lower())
            limpas += problemas(com) == "ok"
            print(f"{numero}. {pergunta}\n   [{problemas(com)}] {com}\n", flush=True)
            saida.append(f"## {numero}. {pergunta}\n\nPassa se: {criterio}\n\n**Galin** ({problemas(com)}):\n\n{com}\n")
            if comparar:
                saida.append(f"**Sem persona** ({problemas(sem)}):\n\n{sem}\n")
    resumo = f"Checagem automática sem problemas: {limpas}/{rodadas}. Não rodaram: {len(casos) - rodadas}"
    # Bordão em mais da metade das respostas é sinal de tique.
    contagem = {b: sum(bool(re.search(rf"\b{b}\b", t)) for t in textos) for b in BORDOES}
    resumo += "\nBordões: " + ", ".join(f"{b} {n}/{rodadas}" for b, n in contagem.items() if n)
    saida = [f"# Evals {datetime.now():%Y-%m-%d %H:%M}\n", f"Modelo: {os.getenv('LLM_MODEL')}\n", resumo + "\n"] + saida
    destino = AQUI / "resultados" / f"{datetime.now():%Y-%m-%d-%H%M%S}.md"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text("\n".join(saida), encoding="utf-8")
    print(f"{resumo}\nSalvo em {destino}")


if __name__ == "__main__":
    main()
