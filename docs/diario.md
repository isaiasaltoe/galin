# Como o Galin foi feito

Notas para um futuro post. As respostas citadas são reais.

**A ideia:** uma IA que responde como um flamenguista de verdade, não como "uma IA com um prompt
dizendo 'seja flamenguista'". O código é escrito por um agente (Claude Code); eu decido o rumo e avalio.

## 1. O modelo puro fala como assistente
"Qual time vc torce?" → "Não tenho um time favorito, afinal sou uma inteligência artificial..."

## 2. A primeira persona virou caricatura
Com ficha, regras e exemplos, ele passou em 12 de 12 na checagem automática. Na primeira conversa de
verdade, os problemas apareceram:

![Primeira conversa com o Galin](imagens/2026-12-21-primeira-conversa.png)

- Respondeu um "oi" com "Se não for sobre Flamengo, nem me incomoda". Estava imitando um exemplo da persona.
- Disse que o Angelim era reserva em 2009 e teimou. Ele era titular e fez o gol do título.
- Elegeu o Paquetá como o pior jogador que já viu no Flamengo.

**Lição:** a checagem pega formato, não qualidade. Alguém precisa ler.

## 3. Apertar as regras tirou a graça
Ele ficou mais natural no "oi", mas passou a dizer que o Vasco "é um clube de tradição".

**Lição:** com regra solta ele inventa, com regra rígida fica sem sal. Falta conhecimento, e prompt não resolve.

## 4. Da Groq para um modelo local
A cota grátis da Groq (100 requisições por dia) acabou no meio de um teste. No Mac, o Qwen de 4B se
perdia no português ("eu grego demais quando tó caindo no Rio"). O de 9B escreve melhor, mas ainda inventa.

Com os fatos do Angelim no prompt, o 9B defendeu o cara quando eu disse que ele era reserva: "Kkkk não,
tu tá confundindo, maninho. Ele jogou titular no final do campeonato, foi a chave do título."

**Lição:** com o fato na mão, ele consegue ser convicto e estar certo. Daí a decisão de fazer o RAG.

## 5. O RAG
Cada fato ou opinião vira um vetor num Postgres com pgvector. A pergunta também vira vetor, e os trechos
mais próximos entram no prompt. Com só 3 fichas, "mas ele era reserva né" passou a receber: "Não, tá
enganado, cara. Ele era titular do Flamengo que virou campeão brasileiro em 2009."

O difícil foi a nota de corte, porque a busca sempre devolve alguma coisa. Um zagueiro inventado tirou 0,46,
mais que "quem decidiu a libertadores contra o river?" (0,32), que tinha resposta na base.

**Lição:** testar a busca separada do modelo mostra de quem é o erro.

## 6. O dialeto
Tirei o vocabulário da transcrição de uma live de um podcast de flamenguistas, contando as palavras mais
usadas. Só o jeito de falar, sem copiar falas. A persona proibia "mano" por ser "coisa de paulista", mas
eles usam mais de 30 vezes em uma hora.

Ao citar "tá ligado?" na persona, o Galin passou a usar em todas as respostas do teste. E "dar porrada", que na
live era criticar, virou "vontade de dar porrada no estádio". Tirei as duas e os evals passaram a contar bordões.

Com a mesma persona, o modelo de 120B soou bem mais natural que o de 9B.

**Lição:** o que é citado na persona vira tique, e gíria sem contexto sai errada.

## 7. Da ficha escrita à mão para a Wikipédia
As fichas eram escritas pelo agente, ou seja, uma IA boa ensinando uma IA pequena. Troquei por uma base que já
existe: 770 páginas de jogadores do Flamengo na Wikipédia, que viraram 10 mil trechos. "O Obina era bom?" →
"...ainda tem a cantoria 'Obina é melhor que Eto'o'. Não era o craque do time, mas ajudou na hora que a Nação precisava."

O trabalho difícil foi limpar. Pedir uma página por vez estourou o limite do site, e a limpeza apagava o nome dos
clubes em cerca de mil frases. Das 20 perguntas de teste da busca, 17 acertaram.

**Lição:** num RAG, boa parte do trabalho é preparar os dados, não a IA.

## 8. O dia em que o Ronaldinho virou tricolor
![O Galin dizendo que o Ronaldinho não passou pelo Flamengo](imagens/2026-12-24-ronaldinho-no-fluminense.png)

A base tinha a passagem dele pelo Flamengo, mas a busca trouxe dois trechos do Fluminense, e o certo ficou em
11º lugar. Para o embedding, "Ronaldinho num clube carioca" é quase a mesma coisa. Além disso, meu corte tinha
separado o texto do nome do clube.

Coloquei o clube no título de cada trecho e somei uma busca por palavra. O teste foi de 20 para 22 acertos em 26.
Só o título já levava a 21. A busca híbrida resolveu o maior artilheiro e o David Luiz, mas perdeu "quem fez o
gol do título de 2009?", que o embedding sozinho acertava.

**Lição:** cada busca erra de um jeito. Sem um teste fixo, eu só teria visto o que melhorou.
