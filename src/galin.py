"""Núcleo do Galin: carrega a persona e pede a resposta ao modelo."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from busca import buscar
from futebol import descricoes, executar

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
        "Se tiver a ver com a pergunta, use só os fatos e não invente nada além disso. O texto é de enciclopédia: não copie "
        "o jeito de escrever, fale do seu. Se for sobre outra pessoa ou outro assunto, ignore.\n- "
        + "\n- ".join(trechos)
    )


def _chamar(mensagens, **opcoes):
    resposta = client.chat.completions.create(model=os.getenv("LLM_MODEL"), messages=mensagens, **EXTRAS, **opcoes)
    return resposta.choices[0].message


def primeira_chamada(mensagens, persona=PERSONA):
    """Manda a conversa com a lista de ferramentas. O modelo responde direto ou pede uma delas."""
    conversa = [{"role": "system", "content": persona + lembrar(mensagens)}] + mensagens
    return conversa, _chamar(conversa, tools=descricoes())


def responder(mensagens, persona=PERSONA):
    """Recebe o histórico da conversa e devolve o texto da resposta.

    Com persona=None, responde o modelo puro (usado para comparação nos evals).
    """
    if not persona:
        return _chamar(mensagens).content

    conversa, resposta = primeira_chamada(mensagens, persona)
    if not resposta.tool_calls:
        return resposta.content

    conversa.append({
        "role": "assistant",
        "content": resposta.content or "",
        "tool_calls": [
            {"id": p.id, "type": "function", "function": {"name": p.function.name, "arguments": p.function.arguments}}
            for p in resposta.tool_calls
        ],
    })
    for pedido in resposta.tool_calls:
        conversa.append({"role": "tool", "tool_call_id": pedido.id, "content": executar(pedido.function.name)})
    # tool_choice="none": agora ele só pode responder, o que impede um loop de ferramentas.
    return _chamar(conversa, tools=descricoes(), tool_choice="none").content
