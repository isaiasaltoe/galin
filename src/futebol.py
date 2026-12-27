"""Dados de futebol da ESPN. É a API do site deles, não oficial: se ela mudar, só este arquivo muda."""
import json
import time
import urllib.request
from datetime import datetime, timedelta, timezone

URL = "https://site.api.espn.com/apis"
FLAMENGO = "819"
BRASILIA = timezone(timedelta(hours=-3))
VALIDADE = 300  # segundos que uma resposta fica guardada
SEM_DADO = "Sem o dado agora: a consulta falhou. Diga que não sabe, sem chutar."

_cache = {}  # endereço → (hora em que buscou, resposta)


def _baixar(endereco):
    with urllib.request.urlopen(endereco, timeout=10) as resposta:
        return json.load(resposta)


def _buscar(endereco):
    if endereco in _cache:
        hora, dados = _cache[endereco]
        if time.monotonic() - hora < VALIDADE:
            return dados
    dados = _baixar(endereco)
    _cache[endereco] = (time.monotonic(), dados)
    return dados


def _hoje():
    return datetime.now(BRASILIA)


def _temporadas():
    """Ano atual e, para quando ele ainda não teve jogo, o anterior."""
    return _hoje().year, _hoje().year - 1


def ver_classificacao():
    for ano in _temporadas():
        dados = _buscar(f"{URL}/v2/sports/soccer/bra.1/standings?season={ano}")
        times = []
        for item in dados["children"][0]["standings"]["entries"]:
            numeros = {s["name"]: s.get("value") for s in item["stats"]}
            times.append(
                (int(numeros["rank"]), item["team"]["displayName"], int(numeros["points"]), int(numeros["gamesPlayed"]))
            )
        if any(jogos for *_, jogos in times):
            rodadas = 2 * (len(times) - 1)
            acabou = all(jogos == rodadas for *_, jogos in times)
            situacao = "encerrado, o 1º é o campeão" if acabou else f"em andamento, são {rodadas} rodadas"
            linhas = [f"{pos}º {nome}: {pontos} pontos, {jogos} jogos" for pos, nome, pontos, jogos in sorted(times)]
            return f"Brasileirão {ano} ({situacao}):\n" + "\n".join(linhas)
    return SEM_DADO


def ver_ultimo_jogo():
    for ano in _temporadas():
        dados = _buscar(f"{URL}/site/v2/sports/soccer/all/teams/{FLAMENGO}/schedule?season={ano}")
        encerrados = [j for j in dados["events"] if j["competitions"][0]["status"]["type"]["completed"]]
        if encerrados:
            return _descrever(max(encerrados, key=lambda j: j["date"]))
    return SEM_DADO


def _descrever(jogo):
    lados = {c["homeAway"]: c for c in jogo["competitions"][0]["competitors"]}
    casa, fora = lados["home"], lados["away"]
    data = datetime.fromisoformat(jogo["date"]).astimezone(BRASILIA)
    texto = (
        f"Último jogo do Flamengo ({jogo['league']['name']}, {data:%d/%m/%Y}): {casa['team']['displayName']} "
        f"{casa['score']['displayValue']} x {fora['score']['displayValue']} {fora['team']['displayName']}"
    )
    if jogo["competitions"][0]["status"]["type"]["name"] == "STATUS_FINAL_PEN":
        texto += f" (pênaltis: {casa['score']['shootoutScore']:.0f} x {fora['score']['shootoutScore']:.0f})"
    return f"{texto}. Hoje é {_hoje():%d/%m/%Y}."


# O modelo só vê o nome e a descrição; é por ela que ele decide o que pedir.
FERRAMENTAS = {
    "ver_classificacao": (
        ver_classificacao,
        "Tabela atual do Campeonato Brasileiro: posição, pontos e jogos dos 20 times. "
        "Use para posição, pontos, líder, campeão, briga pelo título ou rebaixamento.",
    ),
    "ver_ultimo_jogo": (
        ver_ultimo_jogo,
        "Placar, adversário, data e campeonato do jogo mais recente do Flamengo. "
        "Use sempre que o assunto for um jogo recente do Flamengo, mesmo sem pedirem o placar.",
    ),
}


def descricoes():
    """A lista de ferramentas no formato que a API do modelo espera."""
    return [
        {
            "type": "function",
            "function": {
                "name": nome,
                "description": descricao,
                "parameters": {"type": "object", "properties": {}},
            },
        }
        for nome, (_, descricao) in FERRAMENTAS.items()
    ]


def executar(nome):
    """Roda a ferramenta pedida. Qualquer falha vira "sem o dado", para o Galin não inventar."""
    if nome not in FERRAMENTAS:
        return SEM_DADO
    try:
        return FERRAMENTAS[nome][0]()
    except (OSError, ValueError, LookupError, TypeError, AttributeError):  # rede, ou a ESPN mudou o formato
        return SEM_DADO
