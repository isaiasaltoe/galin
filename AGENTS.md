# Galinho — contexto do projeto

> Este arquivo guarda o contexto de uma conversa inicial de brainstorm (2026-11-10).
> As seções marcadas "(decidido)" foram confirmadas pelo usuário. O resto são ideias
> e direções discutidas, não especificações: confirme antes de assumir como definido.

## A ideia

Uma IA com a personalidade de um torcedor do Flamengo, chamada **Galinho**.
O objetivo é que ela responda como um flamenguista de verdade (opinativa, passional,
informal), e não como "uma IA normal com um prompt dizendo 'seja flamenguista'",
porque isso costuma ficar sem sal.

Exemplo do que se quer: ao perguntar sobre um jogador muito específico e muito ruim,
ela responderia algo como "pô, esse cara é muito perna de pau".

Além da personalidade, ela deve usar APIs pra perguntas que envolvem dados
(resultados, estatísticas, classificação etc.).

## Estrutura discutida (não decidida)

O nome mais preciso para o "híbrido" é um **agente com tool calling**, em que as ferramentas são:
- **API de futebol**: dados ao vivo (fatos)
- **RAG**: base de "cultura flamenguista" e opiniões (memória)
- **Persona**: o jeito de falar (voz)

Princípio central: **os fatos vêm das ferramentas, a opinião vem da personalidade.**
O modelo nunca deve inventar números ou estatísticas.

### Como a IA saberia que um jogador é "perna de pau"
1. Tabela de opiniões curada (via RAG): mais controle
2. Opinião derivada de dados (nota média/estatísticas da API + regras)
3. Os dois combinados

### APIs que foram citadas (verificar a cobertura do plano gratuito)
- API-Football (api-sports.io)
- football-data.org

## Personalidade: por que "seja flamenguista" fica sem sal

LLMs são treinados como assistentes (educados, equilibrados, completos), e isso vaza.
Um torcedor real tem:
1. **Memória específica** (jogos, traumas, ídolos), não frases genéricas
2. **Viés e emoção** (injusto, exagerado, o humor muda com o último resultado)
3. **Forma de falar** (curta, informal, sem ponderar os dois lados)

### Técnicas discutidas
- Criar um **personagem concreto** (o Galinho): nome, idade, bairro, ídolo de infância,
  trauma, jogador que defende mesmo sendo ruim, jogador que odeia sem motivo
- **Mostrar em vez de descrever**: muitos exemplos de resposta (few-shot)
- **Proibir o tom de assistente**: nada de "Como torcedor...", listas, "por outro lado", emojis de assistente
- **Estado emocional**: injetar o último resultado (via API) pra afetar o humor

### Fine-tuning
Fine-tuning é a ferramenta certa pra **voz/estilo** (não pra conhecimento).
- Fine-tuning → voz (como fala)
- RAG → memória (o que lembra e acha)
- API → fatos (o que está acontecendo)

Fontes de dados de voz consideradas (não precisa ser Twitter):
- Comentários de YouTube (gols, pós-jogo)
- Fóruns e subreddits de torcida
- Transcrições de podcasts e lives de torcedores
- Áudios de amigos flamenguistas transcritos (provavelmente o melhor material)

Converter em pares de pergunta → resposta, filtrar o que for ofensivo, treinar com LoRA
num modelo open source (Llama, Qwen). De 300 a 1000 bons exemplos já fazem diferença.

Cuidados: torcida online tem muito conteúdo racista, homofóbico e ofensivo, então filtrar.
Corneta futebolística pode, ataque pessoal a jogador real não.
Scraping do X/Twitter vai contra os termos de uso e a API é cara.

## Arquitetura (decidido em 2026-11-10)

- **Modelo open source via Groq** (decidido em 2026-12-21, no lugar do Ollama local): `openai/gpt-oss-120b`,
  acessado pela lib `openai`. Modelo, URL e chave ficam no `.env`, então trocar de provedor não exige mudar código.
  Os fatos continuam vindo do contexto (RAG + API), não do modelo.
- **Pipeline, não agente**: o código decide o que buscar; o modelo só escreve a resposta
  com a voz do Galinho. Motivo: mais previsível e mais simples de depurar que tool calling livre.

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

## Ficha do Galinho (decidido em 2026-12-21)

- 28 anos, de Macaé (RJ)
- Ídolo: Gabigol
- A definir mais pra frente: trauma, jogador ruim que defende, jogador que odeia sem motivo

## Primeiros passos (decidido)

0. (feito) Chat no terminal (`chat.py`) usando a Groq.
1. Chat só com a persona (sem dados):
   - O agente propõe o system prompt e uns 10 pares pergunta → resposta a partir da ficha;
     o usuário avalia o tom.
   - Script simples de chat no terminal com system prompt + few-shot.
   - Guardar respostas boas e ruins num arquivo (futuro dataset de fine-tuning).
2. Primeira intenção com dados: classificação do Brasileirão, roteador nível 1 (regex).
3. RAG de opiniões.

Linguagem: Python.
Deploy: roda local por enquanto (Mac Air M5); o plano é subir numa VPS Oracle free tier (ARM, só CPU, 12 GB RAM) em breve. Manter configs
(URL do provedor de LLM, chaves de API) em variáveis de ambiente desde o início, sem caminhos
fixos da máquina local. O LLM roda na Groq, então a VPS só
precisa rodar o código Python (e o RAG).
Repositório: github.com/isaiasaltoe/galinho (privado).

## Ordem de construção sugerida (não decidida)
1. Chat simples só com a persona: testar o tom
2. Uma ferramenta de API (ex: classificação do Brasileirão): aprender tool calling
3. Base de opiniões com RAG: aprender embeddings e busca vetorial
4. Opinião baseada em estatística
5. Fine-tuning da voz, usando como dataset as respostas boas e ruins guardadas nas etapas anteriores

## Como trabalhamos (decidido em 2026-12-21)
- O **agente escreve todo o código**; o usuário não edita código manualmente.
- O usuário decide o rumo, avalia o resultado e quer entender como as peças funcionam no geral.
- O foco de aprendizado do usuário é **harness e orquestração** (instruções, testes, evals,
  skills, hooks, subagentes), não a escrita de Python.
- Ao terminar uma mudança, o agente roda o que mudou e mostra a saída real.

## Sobre o usuário
Estagiário/júnior que começou a estudar IA recentemente. O diálogo deve ser **simples,
educativo e objetivo**: explicar o porquê e a visão geral, sem jargão desnecessário, sem textão.
