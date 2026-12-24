"""Núcleo do Galin: carrega a persona e pede a resposta ao modelo."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from busca import buscar

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

PERSONA = (RAIZ / "prompts" / "galin.md").read_text(encoding="utf-8")

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    max_retries=6,
)


# Só é enviado se estiver definido no .env, porque nem todo provedor aceita.
EXTRAS = {"reasoning_effort": os.environ["LLM_REASONING"]} if os.getenv("LLM_REASONING") else {}


def lembrar(mensagens):
    """Busca o que o Galin sabe sobre o assunto e devolve como um trecho do prompt."""
    perguntas = [m["content"] for m in mensagens if m["role"] == "user"][-2:]
    # Se a última pergunta não achar nada, junta a anterior: "ele era reserva?" não diz quem é "ele".
    achados = buscar(perguntas[-1]) or buscar(" ".join(perguntas))
    trechos = [texto for _, texto in achados]
    if not trechos:
        return ""
    return (
        "\n\n# O que você lembra\n"
        "Se tiver a ver com a pergunta, use com as suas palavras e não invente nada além disso. Se não tiver, ignore.\n- "
        + "\n- ".join(trechos)
    )


def responder(mensagens, persona=PERSONA):
    """Recebe o histórico da conversa e devolve o texto da resposta.

    Com persona=None, responde o modelo puro (usado para comparação nos evals).
    """
    sistema = [{"role": "system", "content": persona + lembrar(mensagens)}] if persona else []
    resposta = client.chat.completions.create(
        model=os.getenv("LLM_MODEL"),
        messages=sistema + mensagens,
        **EXTRAS,
    )
    return resposta.choices[0].message.content
