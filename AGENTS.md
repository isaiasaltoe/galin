# Galin

Repositório: github.com/isaiasaltoe/galin (público). A pasta local ainda pode se chamar `galinho`, nome antigo.

IA com a personalidade de um torcedor do Flamengo: opinativa, passional e informal, sem
tom de assistente. Usa API para fatos (resultados, classificação) e RAG para opiniões.

Este arquivo só tem o que está decidido. Ideias em aberto ficam em `docs/ideias.md`.

## Princípios
- **KISS**: a solução mais simples que resolve, sem peça ou abstração antes de precisar.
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
4. **Avaliação**: o usuário julga as respostas do Galin.
5. **Revisão** em sessão nova, depois commit.
6. **Ajuste do harness**: erro que pode se repetir vira regra, teste ou hook.
7. **Diário**: ao fechar uma etapa, acrescentar um trecho curto em `docs/diario.md`: o que deu errado, o
   que mudou e a lição. Organizar por etapa, não por dia, sem detalhar demais. Só citar resposta real.

## Estrutura
- `src/`: código
- `conhecimento/wikipedia/`: textos baixados por `src/coletar.py`, fora do Git. O agente não escreve conteúdo da base
- `docs/arquitetura.md`: como as peças se ligam e as regras do RAG; ler antes de mexer no RAG
- `docs/diario.md`: diário do projeto, base de um futuro post de blog; prints em `docs/imagens/`
- `docs/ideias.md`: brainstorm, nada decidido
- `prompts/galin.md`: persona, fora do código. Frase citada ali vira tique: citar pouco e conferir a contagem
  de bordões em `evals/rodar.py`
- `evals/perguntas.md`: perguntas fixas e critérios; `evals/rodar.py` roda e salva em `evals/resultados/`
- `docs/specs/`: spec de cada funcionalidade
- `src/futebol.py`: ferramentas do modelo e o único arquivo que conhece a ESPN (API não oficial, sem chave)
- `tests/`: testes sem internet, com respostas da ESPN salvas em `tests/espn/`

## Como rodar
```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # preencher a chave; não sobrescrever um .env existente
docker-compose up -d   # banco, na porta 5433
ollama pull bge-m3     # modelo de embedding
.venv/bin/python src/coletar.py   # baixa a base da Wikipédia (~1 min)
.venv/bin/python src/indexar.py   # gera os vetores (~5 min); rodar quando a base mudar
.venv/bin/python src/chat.py
.venv/bin/python evals/rodar.py   # rodar a cada mudança na persona
.venv/bin/python evals/rodar.py 4 12   # só algumas perguntas
.venv/bin/python evals/busca.py   # mede só a busca do RAG
.venv/bin/python evals/ferramentas.py   # mede se o modelo pede a ferramenta certa (15 requisições)
.venv/bin/python -m unittest discover tests   # testes, sem internet nem cota
```

## Arquitetura
- **Python**, com modelo open source acessado pela lib `openai`.
  - Reserva, sem cota: `qwen3.5:9b` local via **Ollama** (usa ~10 GB de memória). Se perde em papo furado.
  - Em uso: `openai/gpt-oss-120b` via **Groq**. Limites da conta: 10 requisições por
    minuto e 100 por dia, e 8 mil tokens por minuto (uns 2 mil por requisição, então na prática são 3 ou 4 por
    minuto). Uma rodada completa dos evals gasta pelo menos 17; pergunta que usa ferramenta gasta 2.
  - Modelo do Galin no ar: a decidir.
  Modelo, URL e chaves ficam no `.env`. Sem caminhos fixos da máquina local.
- **Tool calling para dados de futebol**: o modelo pede a ferramenta, o nosso código executa e devolve o resultado.
  Motivo: palavra-chave não cobre os jeitos de perguntar ("dá pra ser campeão ainda?"). Decidido em 2026-12-27, no
  lugar do roteador por níveis.
  - Começar com duas, sem parâmetros: `ver_classificacao` e `ver_ultimo_jogo`.
  - No máximo uma rodada de ferramentas por pergunta.
  - Se a API falhar, a ferramenta devolve que está sem o dado, e o Galin diz que não sabe.
  - Um teste fixo mede se o modelo pede a ferramenta certa, ou nenhuma. Trava no código só se ele errar na prática.
- **O RAG não é ferramenta**: o código busca sempre, sem depender de o modelo lembrar.

```
pergunta
  ├─ RAG: busca sempre, usa só resultados com score alto
  └─ persona + trechos do RAG + pergunta + lista de ferramentas → modelo
        ├─ responde direto
        └─ pede ferramenta → código chama a API → modelo responde com o dado
```

- **RAG**: Postgres + pgvector, busca híbrida (embedding + palavra).
- **Deploy**: local por enquanto; depois, VPS Oracle free tier (ARM, só CPU, 12 GB RAM).

## Ficha do Galin
- 28 anos, de Macaé (RJ)
- Ídolo: Gabigol. Ficou chateado com a saída, mas já perdoou
- Palavrão liberado
- Soa como pessoa normal, não caricatura: a paixão aparece quando o assunto pede
- Convicto sobre o Flamengo e os rivais. Sobre jogador, parte do que veio do RAG e pode ponderar; sem nada na base, diz que não lembra
  (decidido em 2026-12-24: modelo pequeno não tem repertório para cravar opinião sozinho)
- Fora de futebol, zoa, diz que não entende e não ajuda
- Se pedirem para xingar jogador, desvia sem pegar leve
- O texto que o modelo recebe fica em `prompts/galin.md`
- A definir: trauma, jogador ruim que defende, jogador que odeia sem motivo

## Etapas
0. (feito) Chat no terminal
1. (primeira versão pronta) Persona: system prompt, exemplos de resposta e evals de tom. Guardar respostas boas
   e ruins, que podem virar dataset de fine-tuning.
2. (primeira versão pronta) RAG. Funciona com 770 páginas da Wikipédia; falta opinião de torcida. Veio antes da API porque o modelo inventa sobre
   jogador que não conhece
3. (atual) Classificação do Brasileirão e último jogo do Flamengo via API, com tool calling
