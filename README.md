# Galin

Uma IA que conversa como um torcedor do Flamengo: informal, parcial e com memória dos jogadores que
passaram pelo clube. A ideia é fugir da "IA normal com um prompt dizendo 'seja flamenguista'".

> **quem foi luisinho lemos?**
> Luisinho Lemos, o Luisinho Tombo, foi atacante do America, o maior artilheiro da história do clube com
> 333 gols, jogou também no Flamengo nos anos 70, virou técnico depois e morreu em 2019.

É um projeto de estudo, em andamento. Ele ainda erra.

## Como funciona

```mermaid
flowchart TD
    subgraph indexacao["Indexação"]
        W["Wikipédia<br/>770 páginas de jogadores"] -->|coletar.py| T["Texto limpo"]
        T -->|indexar.py| C["~10 mil trechos<br/>até ~800 caracteres, por seção"]
        C --> E1["Embedding<br/>bge-m3"]
        C --> TS["Termos<br/>tsvector em português"]
    end

    E1 --> DB[("Postgres + pgvector")]
    TS --> DB

    subgraph conversa["Conversa"]
        P["Pergunta"] --> E2["Embedding<br/>bge-m3"]
        E2 --> V["Busca por sentido<br/>distância de cosseno, top 50"]
        P --> K["Busca por palavra<br/>ts_rank, top 50"]
        V --> R["Fusão RRF<br/>1 / (60 + posição)"]
        K --> R
        R --> F{"Similaridade<br/>≥ 0,47?"}
        F -->|sim| M["Prompt<br/>persona + 3 trechos + histórico"]
        F -->|não| N["Prompt<br/>persona + histórico"]
        M --> L["LLM<br/>gpt-oss-120b via Groq"]
        N --> L
        L --> A["Resposta do Galin"]
    end

    DB --> V
    DB --> K
```

Mais detalhes na [arquitetura](docs/arquitetura.md).

## Licença

Código sob a licença [MIT](LICENSE). Os textos da Wikipédia não estão neste repositório; eles são baixados por
um script e seguem a licença [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br).

Projeto de fã, sem ligação com o Clube de Regatas do Flamengo.
