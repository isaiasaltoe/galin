# Galin

Uma IA que conversa como um torcedor do Flamengo: informal, parcial e com memória dos jogadores que
passaram pelo clube. A ideia é fugir da "IA normal com um prompt dizendo 'seja flamenguista'".

> **quem foi luisinho lemos?**
> Luisinho Lemos, o Luisinho Tombo, foi atacante do America, o maior artilheiro da história do clube com
> 333 gols, jogou também no Flamengo nos anos 70, virou técnico depois e morreu em 2019.

É um projeto de estudo, em andamento. Ele ainda erra.

## Como funciona

```
pergunta → busca na base → persona + trechos encontrados → modelo de linguagem → resposta
```

- **Persona:** um texto que define quem é o Galin e como ele fala.
- **Base de conhecimento (RAG):** 770 páginas de jogadores do Flamengo na Wikipédia, divididas em cerca de
  10 mil trechos e guardadas em Postgres com pgvector.
- **Busca híbrida:** por sentido (embedding) e por palavra.
- **Modelo:** open source, trocável por configuração. Hoje, `gpt-oss-120b` via Groq.

O princípio: os fatos vêm da base, o jeito de falar vem da persona.

## Como está sendo feito

O código é escrito por um agente de IA (Claude Code). Eu decido o rumo, converso com o Galin e avalio as
respostas. O foco é aprender sobre RAG e sobre o que fica em volta do modelo: instruções, testes e limites.

Cada mudança passa por perguntas fixas, para comparar o antes e o depois. O que deu errado e o que mudou está
no [diário](docs/diario.md), e o desenho técnico, na [arquitetura](docs/arquitetura.md).

## Próximos passos

- Opinião de torcida na base
- Classificação e resultados por uma API de futebol

## Licença

Código sob a licença [MIT](LICENSE). Os textos da Wikipédia não estão neste repositório; eles são baixados por
um script e seguem a licença [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br).

Projeto de fã, sem ligação com o Clube de Regatas do Flamengo.
