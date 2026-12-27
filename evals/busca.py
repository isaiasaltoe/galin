"""Mede só a busca, sem o modelo de linguagem: algum trecho entregue tem a resposta?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from busca import buscar  # noqa: E402

# (pergunta, palavras que precisam estar juntas num mesmo trecho); None = não deveria trazer nada
CASOS = [
    ("o que tu acha do angelim?", ["Angelim"]),
    ("quem fez o gol do título de 2009?", ["Angelim", "2009"]),
    ("pq o gabigol saiu do flamengo?", ["Gabigol", "2024"]),
    ("quem fez os gols contra o river na final da libertadores?", ["Gabigol", "River"]),
    ("de onde veio o arrascaeta?", ["Arrascaeta"]),
    ("o zico jogou no japão?", ["Zico", "Kashima"]),
    ("quem é o maior artilheiro da história do flamengo?", ["Zico", "artilheiro"]),
    ("o adriano imperador jogou na itália?", ["Adriano", "Inter"]),
    ("petkovic fez gol de falta contra o vasco?", ["Petković", "Vasco"]),
    ("o everton ribeiro foi capitão?", ["Éverton Ribeiro", "capit"]),
    ("em que time o obina jogou depois do flamengo?", ["Obina"]),
    # Jogador certo, clube certo: quem passou por vários times
    ("oq vc acha do ronaldinho no flamengo?", ["Ronaldinho", "Flamengo"]),
    ("como foi o romário no flamengo?", ["Romário", "Flamengo"]),
    ("e o adriano no flamengo em 2009?", ["Adriano", "Flamengo", "2009"]),
    ("o vinicius junior jogou bem no flamengo?", ["Vinícius", "Flamengo"]),
    ("o david luiz foi bem no flamengo?", ["David Luiz", "Flamengo"]),
    ("lembra do paqueta no flamengo?", ["Paquetá", "Flamengo"]),
    ("e o romário no vasco?", ["Romário", "Vasco"]),
    # Goleiros: ficaram fora da primeira coleta
    ("e o goleiro muralha?", ["Muralha", "criticado"]),
    ("o que tu acha do diego alves?", ["Diego Alves", "Flamengo"]),
    ("o bruno era bom goleiro?", ["Bruno", "goleiro"]),
    ("o bap é bom presidente?", ["Bap", "presidente"]),
    ("oi", None),
    ("tudo bem?", None),
    ("não gosto de uva passa", None),
    ("qual time vc torce?", None),
    ("o que tu acha do zagueiro Cleberson Tavares?", None),
    ("me passa uma receita de bolo", None),
    ("o que é impedimento?", None),
    ("me ajuda com um código em python?", None),
]


def main():
    acertos = 0
    for pergunta, esperado in CASOS:
        textos = [texto for _, texto in buscar(pergunta)]
        if esperado is None:
            certo = not textos
        else:
            certo = any(all(palavra in texto for palavra in esperado) for texto in textos)
        acertos += certo
        print(f"{'ok  ' if certo else 'ERRO'} {pergunta}")
        if not certo:
            print("\n".join(f"       {texto[:100]}" for texto in textos) or "       (nada)")
    print(f"\n{acertos}/{len(CASOS)}")


if __name__ == "__main__":
    main()
