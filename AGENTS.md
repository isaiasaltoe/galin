# Galinho

IA com a personalidade de um torcedor do Flamengo: opinativa, passional e informal, sem
tom de assistente. Usa API para fatos (resultados, classificação) e RAG para opiniões.

Este arquivo só tem o que está decidido. Ideias em aberto ficam em `docs/ideias.md`.

## Princípios
- **Os fatos vêm das ferramentas, a opinião vem da personalidade.** O modelo nunca inventa
  números, resultados ou estatísticas; sem o dado, diz que não sabe.
- Corneta futebolística pode; ataque pessoal a jogador real e conteúdo racista ou homofóbico, não.

## Como trabalhamos
- O **agente escreve todo o código**; o usuário não edita código manualmente. Ele decide o
  rumo, avalia o resultado e quer entender como as peças funcionam no geral.
- O foco de aprendizado dele é **harness e orquestração**, não a escrita de Python.
- Ele é estagiário/júnior e começou a estudar IA recentemente. Diálogo **simples, educativo e
  objetivo**: o porquê e a visão geral, sem jargão desnecessário, sem textão.

Uma funcionalidade por vez:
1. **Spec** curta em `docs/specs/`: o que faz e como saber que deu certo.
2. **Critério** antes do código: evals para o tom, testes para o que é exato.
3. **Implementação**: o agente escreve, roda e mostra a saída real.
4. **Avaliação**: o usuário julga as respostas do Galinho.
5. **Revisão** em sessão nova, depois commit.
6. **Ajuste do harness**: erro que pode se repetir vira regra, teste ou hook.

## Estrutura
- `src/`: código
- `docs/ideias.md`: brainstorm, nada decidido
- `evals/`: perguntas fixas e critérios para avaliar o Galinho
- Criar quando houver conteúdo: `prompts/` (persona, fora do código), `docs/specs/`, `tests/`

## Como rodar
```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # preencher a chave; não sobrescrever um .env existente
.venv/bin/python src/chat.py
```

## Arquitetura
- **Python**, com modelo open source via **Groq** (`openai/gpt-oss-120b`), acessado pela lib `openai`.
  Modelo, URL e chaves ficam no `.env`. Sem caminhos fixos da máquina local.
- **Pipeline, não agente**: o código decide o que buscar; o modelo só escreve a resposta com a
  voz do Galinho. Motivo: mais previsível e mais simples de depurar que tool calling livre.

```
pergunta
  ├─ RAG: busca sempre, usa só resultados com score alto
  ├─ roteador: decide a intenção (+ extrai nome de jogador)
  │     └─ se precisa de dados → chama o endpoint certo da API
  └─ prompt = persona + opiniões do RAG + dados da API + pergunta → modelo escreve
```

- **Roteador evolui por níveis**, subindo só quando o anterior mostrar limitação na prática:
  1. Palavra-chave/regex (começar aqui, com uma única intenção: classificação)
  2. Similaridade de embedding com perguntas de exemplo por intenção
  3. O próprio modelo classifica numa lista fechada, com saída JSON forçada
- Nome de jogador: lista do elenco (da API) + match aproximado (`rapidfuzz`).
- **Deploy**: local por enquanto; depois, VPS Oracle free tier (ARM, só CPU, 12 GB RAM).

## Ficha do Galinho
- 28 anos, de Macaé (RJ)
- Ídolo: Gabigol
- A definir: trauma, jogador ruim que defende, jogador que odeia sem motivo

## Etapas
0. (feito) Chat no terminal usando a Groq
1. (atual) Persona: system prompt, exemplos de resposta e evals de tom. Guardar respostas boas
   e ruins, que podem virar dataset de fine-tuning.
2. Classificação do Brasileirão via API, com roteador nível 1
3. RAG de opiniões
