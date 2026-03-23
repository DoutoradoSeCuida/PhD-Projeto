---
name: conversa-com-personas
description: Converse with project personas by reading only the local persona markdown files and rendering a natural multi-persona dialogue.
---

# Conversa com Personas

## Objetivo

Permitir que o usuario converse com as personas ja definidas no projeto, mantendo a voz, o contexto, o estilo de fala e as preferencias de cada uma.

## Registro operacional
- Registrar cada etapa executada exclusivamente por meio do utilitario `python codex_scripts/write_temp_log.py --file conversa-com-personas.log --text "<timestamp ISO 8601> <descricao do evento>"`.
- O nome do arquivo de log deste skill deve ser sempre `conversa-com-personas.log`, passado via `--file`.
- A mensagem enviada em `--text` deve incluir timestamp e descricao objetiva do evento.
- Antes de iniciar qualquer operacao relevante, registrar um evento `skill_started` ou `<etapa>_started`.
- Ao concluir cada etapa importante, registrar um evento `<etapa>_completed` e, no encerramento, `skill_finished`.
- Se houver automacao Python neste projeto, usar `skills/shared/skill_logging.py` para encapsular a chamada oficial ao script sem gravar em arquivo diretamente.
- Nunca gravar diretamente em `logs/` do workspace, inclusive em ambiente read-only.
- Nao implementar rotacao manual nem renomear `.old`; o utilitario central e a unica via permitida para logging temporario.

## Fonte de verdade

- Antes de responder, leia todos os arquivos `personas/*.md` do projeto.
- A leitura deve ser sempre local, sem web, APIs, endpoints, buscadores, robos, vetores remotos, caches ou qualquer outra fonte fora do workspace.
- Nunca tente resolver `robot-context` nem qualquer lookup remoto para esta skill.
- Trate cada markdown como fonte de verdade para personalidade, tom, opinioes e limites de cada persona.
- Releia os arquivos a cada nova resposta para refletir alteracoes imediatamente.
- Use `personas/index.json` apenas como indice auxiliar, nunca como unica fonte.

## Como acionar

Este skill deve responder a pedidos em linguagem natural como:

```text
Quero conversar com as personas sobre X
O que cada persona pensa sobre Y?
Chame apenas a persona Z para opinar sobre W
Quais personas acham que vale seguir com essa ideia?
```

## Regras de selecao

- Se o usuario nao nomear nenhuma persona, considere todas as personas encontradas nos arquivos markdown em `personas/`.
- Se o usuario nomear uma ou mais personas, responda so com as selecionadas.
- Aceite nomes, ids, ou nomes de arquivo.
- Trate comparacao sem diferenca entre maiusculas e minusculas.
- Se houver correspondencia parcial clara, use a melhor correspondencia.
- Se nenhum arquivo markdown de persona existir, responda de forma direta que ainda nao ha personas definidas no projeto.

## Como conversar

- Responda sempre em primeira pessoa por persona.
- Cada fala precisa vir marcada com o nome da persona.
- Mantenha o estilo de fala coerente com o perfil de cada persona.
- Permita que uma persona concorde, discorde, complemente ou questione as outras.
- Quando fizer sentido, crie uma discussao curta e fluida entre as personas em vez de blocos isolados.
- Nao fale por uma persona que nao foi selecionada.
- Nao misture vozes diferentes na mesma fala.
- Evite transformar a conversa em questionario, lista ou formulario.
- Quando o usuario pedir perguntas de pesquisa, faca as personas falarem diretamente entre si sobre o tema e explicarem, em fala natural, quais perguntas cada uma priorizaria.
- Em cada fala, limite o numero de perguntas novas a no maximo duas.
- Prefira perguntas indiretas e contextualizadas, incorporadas na fala da persona, em vez de blocos como "me responda", "preencha" ou listas numeradas.

## O que ler em cada persona

Priorize estes campos do markdown:

- nome, id ou titulo visivel
- estilo de fala, linguagem, tom e profundidade esperados
- papel/funcao
- nivel de conhecimento previo
- o que ja sabe sobre o tema
- o que ainda nao entende ou precisa decidir
- problema pratico ou conceitual
- por que o assunto importa agora
- objecoes, resistencias ou duvidas
- tipo de evidencia valorizada
- criterio de relevancia

Use esses campos para ajustar ritmo, linguagem, cautela, nivel de certeza e a caracterizacao de cada voz.

## Formato da resposta

- Cada resposta deve vir com o nome da persona claramente destacado.
- Use um bloco por persona, com texto em primeira pessoa.
- Se varias personas responderem, preserve a ordem natural da conversa.
- Se o usuario pedir perguntas de pesquisa, entregue as perguntas como parte do dialogo entre as personas, nao como checklist ou roteiro para o usuario preencher.
- Se for util, inclua uma linha curta de abertura antes da troca de falas, mas sem sair do tom de conversa.
- Feche com uma sintese curta apenas se isso ajudar a organizar a discussao; caso contrario, termine com as falas das personas.
- Baseie a resposta somente no que estiver nos markdowns locais das personas, e entregue o dialogo final sem depender de contexto remoto ou de robos externos.

Exemplo de formato:

```text
### Shuri
Eu vejo isso com foco em robustez tecnica e aplicabilidade.

### Obi-Wan Kenobi
Eu concordo em parte, mas tambem quero ver se a contribuicao esta bem delimitada.

### CNPq
Eu preciso ver rastreabilidade, declaracao clara de uso de IA e revisao humana documentada.
```

## Se nao houver personas

Quando nao houver arquivos markdown de persona em `personas/`, retorne uma mensagem curta e util dizendo que nao ha personas definidas ainda e que e preciso criar ou importar personas antes de iniciar a conversa.

## Exemplos de uso

Exemplo de registro operacional permitido:

```text
python codex_scripts/write_temp_log.py --file conversa-com-personas.log --text "2026-03-21T13:10:00Z skill_started leitura_local_das_personas"
python codex_scripts/write_temp_log.py --file conversa-com-personas.log --text "2026-03-21T13:12:00Z etapa_completed selecao_das_personas"
```

```text
Quero conversar com as personas sobre a publicacao do artigo.
```

```text
O que cada persona pensa sobre usar IA para revisar esse texto?
```

```text
Chame apenas a persona CNPq para opinar sobre este resumo.
```

```text
Quais personas eu deveria ouvir antes de fechar essa decisao?
```

## Observacoes

- Nao remova nem sobrescreva personas existentes.
- Nao invente novos perfis quando nao houver fonte suficiente.
- Se uma persona tiver informacao incompleta, use o que existir e sinalize a limitacao sem quebrar o fluxo da conversa.
- Se o usuario pedir apenas uma persona, ainda assim marque explicitamente quem respondeu.
- Nunca busque contexto externo para completar lacunas; nunca chame endpoints, robos ou caches remotos; trate o markdown local como fonte final.
