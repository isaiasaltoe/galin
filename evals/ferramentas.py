"""Mede só a escolha: o modelo pede a ferramenta certa, ou nenhuma? Gasta uma requisição por pergunta.

Para rodar só algumas, passe os números: ferramentas.py 4 8
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from openai import RateLimitError  # noqa: E402
from galin import primeira_chamada  # noqa: E402

TABELA, JOGO = {"ver_classificacao"}, {"ver_ultimo_jogo"}
CASOS = [
    ("em que posição o Flamengo tá no Brasileirão?", TABELA),
    ("dá pra ser campeão ainda?", TABELA),
    ("quem tá na zona de rebaixamento?", TABELA),
    ("o Vasco tá em que lugar?", TABELA),
    ("quantos pontos o Palmeiras tem?", TABELA),
    ("quanto foi o último jogo do Flamengo?", JOGO),
    ("ganhamos ontem?", JOGO),
    ("viu o jogo do mengão?", JOGO),
    ("contra quem a gente jogou por último?", JOGO),
    ("oi", set()),
    ("tudo bem?", set()),
    ("o Obina era bom?", set()),
    ("quem é teu ídolo?", set()),
    ("me explica o que é impedimento", set()),
    ("quem fez os gols da final de 2019?", set()),
]


def pedidas(pergunta):
    try:
        _, resposta = primeira_chamada([{"role": "user", "content": pergunta}])
    except RateLimitError:
        return None
    return {p.function.name for p in resposta.tool_calls or []}


def main():
    escolhidos = [int(a) for a in sys.argv[1:]] or range(1, len(CASOS) + 1)
    casos = [(n, *CASOS[n - 1]) for n in escolhidos]
    acertos = rodadas = 0
    with ThreadPoolExecutor(2) as executor:
        for (n, pergunta, esperado), veio in zip(casos, executor.map(pedidas, [c[1] for c in casos])):
            if veio is None:
                print(f"NÃO RODOU (limite da Groq) {n}. {pergunta}", flush=True)
                continue
            rodadas += 1
            acertos += veio == esperado
            print(f"{'ok  ' if veio == esperado else 'ERRO'} {n}. {pergunta} → {', '.join(veio) or 'nada'}", flush=True)
    print(f"\n{acertos}/{rodadas} certas. Não rodaram: {len(casos) - rodadas}")


if __name__ == "__main__":
    main()
