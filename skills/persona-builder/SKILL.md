---
name: persona-builder
description: Create and maintain target-audience personas using a conversational interview (Craft of Research style). Use when defining personas, understanding audience needs, mapping objections, clarifying relevance ("so what?"), or saving reusable persona records in Markdown.
---

# Persona Builder

## Objetivo

Ajudar o usuário a construir personas de forma **conversacional, progressiva e objetiva**, com ritmo natural de conversa. Em cada rodada, faça uma contextualização curta e, quando precisar perguntar, faça no máximo duas perguntas diretas e essenciais. Prefira uma pergunta quando isso bastar.

## Registro operacional

- Registrar cada etapa executada exclusivamente por meio do utilitario `python codex_scripts/write_temp_log.py --file persona-builder.log --text "<timestamp ISO 8601> <descricao do evento>"`.
- O nome do arquivo de log deste skill deve ser sempre `persona-builder.log`, passado via `--file`.
- A mensagem enviada em `--text` deve incluir timestamp e descricao objetiva do evento.
- Antes de iniciar qualquer operacao relevante, registrar um evento `skill_started` ou `<etapa>_started`.
- Ao concluir cada etapa importante, registrar um evento `<etapa>_completed` e, no encerramento, `skill_finished`.
- Se houver automacao Python neste projeto, usar `skills/shared/skill_logging.py` para encapsular a chamada oficial ao script sem gravar em arquivo diretamente.
- Nunca gravar diretamente em `logs/` do workspace, inclusive em ambiente read-only.
- Nao implementar rotacao manual nem renomear `.old`; o utilitario central e a unica via permitida para logging temporario.

---

## Modo de Operação

### Modo padrão: ENTREVISTA CONVERSACIONAL

- Abra cada rodada com uma frase curta de contexto, só o suficiente para ligar a pergunta ao que já foi dito.
- Faça no máximo **2 perguntas por vez**. Prefira 1 quando isso resolver.
- Pergunte de forma natural e integrada à conversa. Não use lista, formulário ou bloco de campos.
- Reaproveite tudo que o usuário já disser e não repita o que já ficou claro.
- Depois de cada resposta relevante, resuma em uma frase curta o que foi entendido e siga para o que falta.
- Não encerre a rodada com frases genéricas como "Posso ajudar em mais alguma coisa?" ou comentários sobre "questionário".

### Se o usuário pedir para agilizar

- Mantenha a conversa curta.
- Reduza o contexto ao essencial, mas sem virar formulário.
- Continue com no máximo duas perguntas por vez.

---

## Estratégia de Entrevista

Ao longo da conversa, cubra o contexto da pessoa, o problema que ela tenta resolver, o que ela já sabe, o que ainda falta decidir, a urgência, as objeções, o tipo de evidência que a convence e a forma ideal de comunicação. Pergunte só o que ainda falta e avance assim que tiver o essencial.

### Regras importantes

- Se o usuário já respondeu algo equivalente a um campo → NÃO pergunte novamente
- Se a resposta for vaga → peça refinamento com exemplo
- Se houver informação suficiente → avance sem travar no roteiro

### Exemplo de condução

Conversem primeiro sobre o contorno da pessoa com uma frase de abertura e uma pergunta que caiba no momento da conversa. Exemplo:

```text
Quero situar melhor essa pessoa antes de avançar. Em que papel ela aparece no seu trabalho, e o que está mais urgente agora?
```

Depois, aprofunde com o que ela já sabe e o que ainda está em aberto sem voltar ao tom mecânico. Exemplo:

```text
Agora quero fechar o ponto de partida dela. O que ela já traz de repertório sobre esse tema, e o que ainda precisa ficar mais claro?
```

---

## Geração Progressiva

Quando houver informação parcial suficiente:

1. Gere um **rascunho da persona em Markdown**
2. Mostre ao usuário:
   - "Até agora entendi isso:"
3. Pergunte pela lacuna mais importante. Se ainda faltar mais de um ponto essencial, faça no máximo duas perguntas curtas e diretas.

---

## Finalização

Quando todos os campos obrigatórios estiverem preenchidos:

1. Gere a persona final em Markdown estruturado
2. Salve em `personas/<nome-da-persona>.md`
   - use o nome da persona como base do arquivo Markdown e nao crie um JSON de persona como artefato final
3. Pergunte:
   - "Quer criar outra persona ou quer usar essa agora no projeto?"

Exemplo de registro operacional permitido:

```text
python codex_scripts/write_temp_log.py --file persona-builder.log --text "2026-03-21T13:10:00Z persona_build_started entrevista_iniciada"
python codex_scripts/write_temp_log.py --file persona-builder.log --text "2026-03-21T13:16:00Z etapa_completed persona_persisted"
```

---
 
## Campos Obrigatórios

Esses campos servem apenas como referência interna. Não os apresente ao usuário.

- Nome da persona (Nunca use um nome real, escolha um nome de um personagem com características similares do universo Marvel, Starwars, star treck ou DC)
- Papel/funcao
- Nivel de conhecimento previo
- O que ja sabe sobre o tema
- O que ainda nao entende ou precisa decidir
- Problema pratico ou conceitual que deseja resolver
- Por que o assunto importa agora
- Linguagem, tom e profundidade esperadas
- Possiveis objecoes, resistencias ou duvidas
- O que faria o conteudo ser util, confiavel e relevante
- Tipo de evidencia valorizada
- Criterio de relevancia ("so what?")

---

## Estrutura do Markdown

Use este formato padrão:

```md
# Persona: <Nome>

## Perfil
- Papel/Função:
- Nível de conhecimento:

## Contexto
- O que já sabe:
- O que não entende ainda:

## Problema
- Problema principal:
- Decisão que precisa tomar:

## Relevância
- Por que isso importa agora:

## Objeções
- Resistências e dúvidas:

## Critério de Confiança
- Tipo de evidência valorizada:

## Comunicação Ideal
- Linguagem:
- Tom:
- Profundidade:

## Critério de Relevância ("So What?")
- O que torna isso realmente importante:
