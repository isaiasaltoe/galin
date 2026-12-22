import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
  api_key=os.getenv("LLM_API_KEY"),
  base_url=os.getenv("LLM_BASE_URL"),
)

model=os.getenv("LLM_MODEL")

mensagens = []

while True:
  pergunta = input("Você: ")
  if pergunta.lower() == "sair":
    break
  
  mensagens.append({"role": "user", "content": pergunta})

  resposta = client.chat.completions.create(model=model, messages=mensagens)
        
  texto = resposta.choices[0].message.content
  mensagens.append({"role": "assistant", "content": texto})

  print(f"\nIA: {texto}\n")
