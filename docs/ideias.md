# Ideias e brainstorm

> Nada aqui está decidido. São direções discutidas em 2026-11-10; o que vale está no `AGENTS.md`.
> Confirme com o usuário antes de implementar algo daqui.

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

## Ordem de construção sugerida (não decidida)
1. Chat simples só com a persona: testar o tom
2. Uma ferramenta de API (ex: classificação do Brasileirão): aprender tool calling
3. Base de opiniões com RAG: aprender embeddings e busca vetorial
4. Opinião baseada em estatística
5. Fine-tuning da voz, usando como dataset as respostas boas e ruins guardadas nas etapas anteriores

## Histórico de jogos e temporadas (2026-12-27)
- **Placares e tabelas antigos numa tabela SQL**, no mesmo Postgres, e não no RAG: placares são quase iguais entre si
  para o embedding, e a busca não sabe contar. Seria uma ferramenta com parâmetros, tipo `buscar_jogos(adversario, ano)`.
  Falta achar a fonte dos dados. Só depois das duas primeiras ferramentas.
- **Páginas da Wikipédia sobre temporadas e finais no RAG**, para dar mais memória de torcedor. Hoje só há jogadores.
