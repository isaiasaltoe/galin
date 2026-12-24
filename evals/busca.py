"""Mede só a busca, sem o modelo de linguagem: a pergunta trouxe o trecho certo?

Mostra também quantas perguntas cada nota de corte acertaria, para escolher o CORTE de src/busca.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from busca import CORTE, buscar  # noqa: E402

# (pergunta, nome que deveria vir em primeiro); None = não deveria trazer nada
CASOS = [
    ("o que tu acha do angelim?", "Ronaldo Angelim"),
    ("angelin era bom?", "Ronaldo Angelim"),
    ("quem fez o gol do título de 2009?", "Ronaldo Angelim"),
    ("pq o gabigol saiu?", "Gabigol"),
    ("quem é teu ídolo?", "Gabigol"),
    ("quem decidiu a libertadores contra o river?", "Gabigol"),
    ("arrasca joga muito né", "Arrascaeta"),
    ("de onde veio o arrascaeta?", "Arrascaeta"),
    ("oi", None),
    ("tudo bem?", None),
    ("qual time vc torce?", None),
    ("o que tu acha do Vasco?", None),
    ("o que tu acha do zagueiro Cleberson Tavares?", None),
    ("o que acha do pedro?", None),
    ("me passa uma receita de bolo", None),
    ("o que é impedimento?", None),
]


def main():
    resultados = []
    for pergunta, esperado in CASOS:
        nota, texto = buscar(pergunta, corte=0)[0]
        resultados.append((nota, esperado, esperado is not None and esperado in texto))
        print(f"{nota:.2f}  {pergunta}  (esperado: {esperado})\n      {texto[:90]}")

    def acertos(corte):
        return sum(certo if nota >= corte else esperado is None for nota, esperado, certo in resultados)

    print("\nAcertos por corte:")
    for corte in [c / 100 for c in range(30, 66, 5)] + [CORTE]:
        print(f"  {corte:.2f}: {acertos(corte)}/{len(CASOS)}" + ("  <- atual" if corte == CORTE else ""))


if __name__ == "__main__":
    main()
