# Galin

Uma IA que conversa como um torcedor do Flamengo: informal, parcial e com memória dos jogadores que
passaram pelo clube. A ideia é fugir da "IA normal com um prompt dizendo 'seja flamenguista'".

> **quem foi luisinho lemos?**
> Luisinho Lemos, o Luisinho Tombo, foi atacante do America, o maior artilheiro da história do clube com
> 333 gols, jogou também no Flamengo nos anos 70, virou técnico depois e morreu em 2019.

É um projeto de estudo, em andamento. Ele ainda erra.

## Como funciona

```mermaid
flowchart LR
    W[Wikipédia] --> E[Embedding] --> DB[(pgvector)]
    P[Pergunta] --> B[Busca híbrida] --> L[Persona + LLM] --> R[Resposta]
    DB --> B
```

Mais detalhes na [arquitetura](docs/arquitetura.md).

## Licença

Código sob a licença [MIT](LICENSE). Os textos da Wikipédia não estão neste repositório; eles são baixados por
um script e seguem a licença [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br).

Projeto de fã, sem ligação com o Clube de Regatas do Flamengo.
