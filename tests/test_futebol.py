"""Testa src/futebol.py com respostas reais da ESPN, salvas em tests/espn/. Não usa internet."""
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))
import futebol  # noqa: E402


def espn(endereco):
    tipo = "tabela" if "standings" in endereco else "jogos"
    return json.loads((AQUI / "espn" / f"{tipo}-{endereco[-4:]}.json").read_text(encoding="utf-8"))


class TestFutebol(unittest.TestCase):
    def setUp(self):
        futebol._cache.clear()
        self.baixar = self.trocar("_baixar", side_effect=espn)
        self.hoje = self.trocar("_hoje", return_value=datetime(2026, 12, 27, tzinfo=futebol.BRASILIA))

    def trocar(self, nome, **opcoes):
        remendo = patch.object(futebol, nome, **opcoes)
        self.addCleanup(remendo.stop)
        return remendo.start()

    def test_classificacao(self):
        texto = futebol.executar("ver_classificacao")
        self.assertIn("Brasileirão 2026 (encerrado", texto)
        self.assertIn("\n1º Flamengo: 82 pontos, 38 jogos\n2º Palmeiras: 75 pontos", texto)
        self.assertEqual(len(texto.splitlines()), 21)

    def test_ultimo_jogo_usa_a_data_de_brasilia(self):
        # Na ESPN é 03/12 às 00:30 UTC; aqui ainda era dia 2.
        self.assertIn("02/12/2026): Flamengo 0 x 0 Chapecoense.", futebol.executar("ver_ultimo_jogo"))

    def test_temporada_sem_jogos_usa_a_anterior(self):
        self.hoje.return_value = datetime(2027, 1, 5, tzinfo=futebol.BRASILIA)
        self.assertIn("Brasileirão 2026", futebol.executar("ver_classificacao"))
        self.assertIn("Chapecoense", futebol.executar("ver_ultimo_jogo"))

    def test_jogo_nao_encerrado_fica_de_fora(self):
        dados = espn("schedule?season=2026")
        max(dados["events"], key=lambda j: j["date"])["competitions"][0]["status"]["type"]["completed"] = False
        self.baixar.side_effect = lambda _: dados
        self.assertIn("Coritiba 2 x 2 Flamengo", futebol.executar("ver_ultimo_jogo"))

    def test_penaltis(self):
        self.hoje.return_value = datetime(2025, 12, 20, tzinfo=futebol.BRASILIA)
        self.assertRegex(futebol.executar("ver_ultimo_jogo"), r"Paris Saint-Germain.*\(pênaltis: \d+ x \d+\)")

    def test_cache_evita_nova_chamada_ate_vencer(self):
        with patch.object(futebol.time, "monotonic", return_value=1000) as relogio:
            futebol.executar("ver_ultimo_jogo")
            futebol.executar("ver_ultimo_jogo")
            self.assertEqual(self.baixar.call_count, 1)
            relogio.return_value += futebol.VALIDADE
            futebol.executar("ver_ultimo_jogo")
            self.assertEqual(self.baixar.call_count, 2)

    def test_falha_vira_sem_dado(self):
        for falha in (OSError("sem rede"), ValueError("não é JSON"), KeyError("mudou o formato")):
            self.baixar.side_effect = falha
            self.assertEqual(futebol.executar("ver_classificacao"), futebol.SEM_DADO)

    def test_ferramenta_desconhecida(self):
        self.assertEqual(futebol.executar("apagar_tudo"), futebol.SEM_DADO)


if __name__ == "__main__":
    unittest.main()
