# Arquitetura do Galin

> Aprovada em 2026-12-24. Princípio: **KISS**, nenhuma peça antes de ser necessária.

## Visão geral

São três fluxos separados. Só o terceiro roda durante a conversa.

```
1. COLETAR (de vez em quando)
   API da Wikipédia → limpeza → conhecimento/wikipedia/*.txt

2. INDEXAR (quando o conhecimento muda)
   textos → trechos → modelo de embedding → Postgres + pgvector

3. RESPONDER (a cada pergunta)
   pergunta → embedding → busca no banco ─┐
                                  persona ─┴→ modelo de linguagem → resposta
                                               │        ↑
                                               └→ ESPN ─┘  (só se o modelo pedir uma ferramenta)
```

## Peças

| Peça | Papel | Situação |
|---|---|---|
| `prompts/galin.md` | como ele fala | pronta (1ª versão) |
| `src/galin.py`, `src/chat.py` | monta o prompt e conversa | prontos, já usam a busca |
| `evals/rodar.py`, `evals/busca.py` | medem as respostas e a busca | prontos |
| `src/coletar.py` | baixa as páginas dos jogadores, goleiros e presidentes do Flamengo | pronto |
| `conhecimento/wikipedia/` | textos baixados, fora do Git | 845 páginas |
| `src/indexar.py` | texto → vetor → banco | pronto |
| `src/busca.py` | pergunta → trechos mais próximos | pronto |
| Postgres + pgvector | guarda e compara os vetores; pode ser recriado a partir dos textos | pronto (`compose.yaml`) |
| `src/futebol.py` | ferramentas com a tabela e o último jogo, via ESPN | pronto (1ª versão) |
| `evals/ferramentas.py`, `tests/` | medem a escolha da ferramenta e testam as funções | prontos |

## O que o banco guarda

Uma tabela, `trechos`, com uma linha por pedaço de página (cerca de 11 mil):

| Coluna | Exemplo |
|---|---|
| `titulo` | Ronaldo Angelim |
| `texto` | Ronaldo Angelim (Flamengo): Em 2009, na última rodada... |
| `fonte` | link da página |
| `vetor` | saída do modelo de embedding |
| `palavras` | termos do texto, para a busca por palavra |

Cada página é dividida por seção, em trechos de cerca de 800 caracteres.

## Regras

- **O agente não escreve o conteúdo da base.** Ele vem de fontes que já existem, coletadas por código. Senão
  seria uma IA boa ensinando uma IA pequena, e o RAG não provaria nada.
- Todo trecho começa com o nome do jogador e o caminho das seções: `Ronaldinho Gaúcho (Carreira, Flamengo, ...)`.
- A busca é híbrida: por sentido (vetor) e por palavra (`tsvector`), juntadas por posição (RRF). Só o
  embedding trazia o jogador certo no clube errado.
- Dois bônus na ordenação: trecho de quem é citado pelo nome na pergunta e trecho de seção do Flamengo. Sem eles,
  "e o goleiro muralha?" trazia o Muralha no Coritiba.
- Se a melhor similaridade ficar abaixo da nota de corte, nada vai para o prompt.
- A Wikipédia só traz fatos. A opinião vem da persona em cima deles; opinião de torcida é uma etapa futura.
- Vocabulário e jeito de falar ficam na persona, não na base.
- Dado que muda (gols, tabela, elenco) vem da API, não do RAG.
- Texto da Wikipédia é CC BY-SA 4.0: dar crédito ao publicar.

## Docker

Só o banco roda em container por enquanto. O do Galin entra na hora de publicar. O modelo de linguagem fica
fora, porque container no Mac não acessa a GPU; ele é acessado por URL, então pode ser Ollama ou API.
O embedding é o `bge-m3`, via Ollama. Trocar de modelo exige indexar tudo de novo.

## Como saber se funciona

1. **Busca:** lista de perguntas com o trecho que deveria voltar, incluindo perguntas que não deveriam
   trazer nada, como "oi". Mede quantas acertam.
2. **Resposta:** os evals que já existem, comparados com e sem RAG.

Testar separado mostra se o erro foi da busca ou do modelo.

## Decisões em aberto

- Nota de corte: 0,47. O teste da busca acerta 27 de 30
- Modelo do Galin no ar
