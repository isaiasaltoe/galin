# Arquitetura do Galin

> Aprovada em 2026-12-24. Princípio: **KISS**, nenhuma peça antes de ser necessária.

## Visão geral

São três fluxos separados. Só o terceiro roda durante a conversa.

```
1. COLETAR (de vez em quando, feito pelo agente)
   web → filtro → reescrita → conhecimento/*.md

2. INDEXAR (quando o conhecimento muda)
   conhecimento/*.md → trechos → modelo de embedding → Postgres + pgvector

3. RESPONDER (a cada pergunta)
   pergunta → embedding → busca no banco ─┐
                    API de futebol (depois) ─┤
                                  persona ─┴→ modelo de linguagem → resposta
```

## Peças

| Peça | Papel | Situação |
|---|---|---|
| `prompts/galin.md` | como ele fala | pronta (1ª versão) |
| `src/galin.py`, `src/chat.py` | monta o prompt e conversa | prontos, já usam a busca |
| `evals/rodar.py`, `evals/busca.py` | medem as respostas e a busca | prontos |
| `conhecimento/` | fatos e opiniões, em texto; é a fonte da verdade | 3 fichas de teste |
| `src/indexar.py` | texto → vetor → banco | pronto |
| `src/busca.py` | pergunta → trechos mais próximos | pronto |
| Postgres + pgvector | guarda e compara os vetores; pode ser recriado a partir dos textos | pronto (`compose.yaml`) |
| API de futebol | tabela e resultados | etapa seguinte |

## O que o banco guarda

Uma tabela, `trechos`, com uma linha por fato ou opinião:

| Coluna | Exemplo |
|---|---|
| `entidade` | Ronaldo Angelim |
| `assunto` | título de 2009 |
| `tipo` | fato ou opinião |
| `texto` | Ronaldo Angelim fez o gol do título de 2009. |
| `fonte` | link de onde veio |
| `vetor` | saída do modelo de embedding |

`entidade + assunto + tipo` não se repete. É assim que "a primeira opinião vale" vira regra do banco.

## Regras

- Uma opinião por assunto. Ela é adotada na coleta, nunca durante a conversa.
- Só entra opinião defensável, sem fato falso, preconceito ou ataque pessoal.
- Guardamos a ideia reescrita, sem copiar o texto nem citar o autor. O link serve só para conferência.
- Todo trecho começa com o nome da entidade.
- A busca usa só embedding por enquanto. Busca por nome entra se os testes mostrarem confusão.
- Abaixo da nota de corte, nada vai para o prompt, e o Galin diz que não conhece.
- Dado que muda (gols, tabela, elenco) não entra no RAG. Vem da API.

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

- Nota de corte: 0,47 acerta 15 de 16 perguntas com 3 fichas; rever quando a base crescer
- Modelo do Galin no ar
