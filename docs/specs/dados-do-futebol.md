# Dados do futebol via tool calling

## O que faz
Quando a pergunta pede a tabela do Brasileirão ou o último jogo do Flamengo, o Galin responde com o dado real.

```
pergunta → modelo pede uma ferramenta → o código busca na ESPN → modelo responde com o dado
```

- `ver_classificacao`: os 20 times, com posição, pontos e jogos.
- `ver_ultimo_jogo`: o jogo encerrado mais recente do Flamengo, em qualquer campeonato, com a data de Brasília.

## Regras
- O modelo só pede. Quem executa é o código, e só o que está na lista de ferramentas.
- Uma rodada de ferramentas por pergunta.
- Vale a temporada do ano atual. Se ela ainda não tem jogo, vale a anterior.
- Se a ESPN falhar, a ferramenta diz que está sem o dado. Não usa dado vencido.
- Cache de 5 minutos na memória do programa.

## Fonte
API do site da ESPN: grátis e sem chave, mas **não oficial**. Pode mudar sem aviso, por isso só `src/futebol.py`
sabe que ela existe. Conferir os termos de uso antes de colocar o Galin no ar.

## Como saber que deu certo
1. `tests/test_futebol.py`: as funções, com respostas reais da ESPN salvas em `tests/espn/`. Sem internet.
2. `evals/ferramentas.py`: o modelo pede a ferramenta certa, ou nenhuma?
3. Evals 7 e 8 de `evals/perguntas.md`: o placar e a posição batem com o dado.

## Fora
Placar ao vivo, próximo jogo, artilheiros, tabela das copas e placares antigos.
