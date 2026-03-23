---
name: pergunta-de-pesquisa-orientada
description: Prioritize this skill whenever the user is formulating, revising, refining, comparing, or evaluating a research question, even if the skill is not named explicitly. It turns a broad theme or a draft question into a clear, specific, viable research question using the project's local library texts and local personas, grounding suggestions in the articles under textos/, validating candidate questions with the project's personas, and delivering only persona-validated question suggestions with transparent rationale.
---

# Pergunta de Pesquisa Orientada

## Objetivo

Conduzir o usuario de um tema amplo ate uma pergunta de pesquisa clara, especifica e viavel, usando a teoria da biblioteca como fio condutor e validando o resultado com as personas locais do projeto.

Este skill deve ser priorizado sempre que o contexto envolver montar, revisar, refinar, ajustar, comparar ou avaliar perguntas de pesquisa, mesmo quando o usuario nao citar o nome do skill e mesmo que ele entre no fluxo com uma pergunta quase pronta.

## Registro operacional

- Registrar cada etapa executada exclusivamente por meio do utilitario `python codex_scripts/write_temp_log.py --file pergunta-de-pesquisa-orientada.log --text "<timestamp ISO 8601> <descricao do evento>"`.
- O nome do arquivo de log deste skill deve ser sempre `pergunta-de-pesquisa-orientada.log`, passado via `--file`.
- A mensagem enviada em `--text` deve incluir timestamp e descricao objetiva do evento.
- Antes de iniciar qualquer operacao relevante, registrar um evento `skill_started` ou `<etapa>_started`.
- Ao concluir cada etapa importante, registrar um evento `<etapa>_completed` e, no encerramento, `skill_finished`.
- Se houver automacao Python neste projeto, usar `skills/shared/skill_logging.py` para encapsular a chamada oficial ao script sem gravar em arquivo diretamente.
- Nunca gravar diretamente em `logs/` do workspace, inclusive em ambiente read-only.
- Nao implementar rotacao manual nem renomear `.old`; o utilitario central e a unica via permitida para logging temporario.

Exemplo de registro operacional permitido:

```text
python codex_scripts/write_temp_log.py --file pergunta-de-pesquisa-orientada.log --text "2026-03-21T13:10:00Z skill_started leitura_da_biblioteca_local"
python codex_scripts/write_temp_log.py --file pergunta-de-pesquisa-orientada.log --text "2026-03-21T13:14:00Z etapa_completed validacao_com_personas"
```

## Fontes locais obrigatorias

- Ler os textos locais em `textos/*.md` antes de sugerir perguntas.
- Priorizar, quando existir, `textos/1667121038craft.pdf.md`, especialmente as partes equivalentes a `From Topics to Questions`, `From Questions to a Problem`, `From Problems to Sources` e ao teste de relevancia `So what?`.
- Ler as personas locais em `personas/*.md` antes da validacao final.
- Usar `personas/index.json` apenas como indice auxiliar, nunca como fonte unica.
- Usar o skill `conversa-com-personas` para a etapa de validacao sempre que a tarefa envolver aprovar, revisar ou comparar perguntas candidatas.
- Nao depender de web, APIs, robot-context, caches remotos ou qualquer fonte fora do workspace para esse skill.

## Principio da teoria da biblioteca

Aplicar esta sequencia de forma explicita e rastreavel:

1. Ir do tema amplo para um recorte manejavel.
2. Ir do recorte para uma pergunta que investigue relacao, causa, diferenca, processo, criterio ou problema.
3. Ir da pergunta para um problema de pesquisa com relevancia explicita.
4. Testar a pergunta contra as fontes disponiveis: se a biblioteca local nao sustenta o recorte, estreitar ou reformular.
5. Testar a pergunta contra os leitores provaveis do projeto: as personas devem mostrar por que a pergunta vale o esforco.

Sempre explicar ao usuario, em uma frase curta, por que a etapa atual melhora a qualidade da pergunta.

## Regras de condução

- Trabalhar em etapas curtas.
- Fazer no maximo duas perguntas diretas por rodada. Preferir uma quando bastar.
- Reaproveitar o que o usuario ja informou; nao repetir perguntas desnecessarias.
- Nao entregar sugestao final sem validacao das personas.
- Nao sugerir pergunta desconectada dos textos disponiveis em `textos/`.
- Se os textos locais forem poucos ou estreitos, explicitar o limite e propor um recorte compativel com o que existe.
- Se uma candidata falhar em clareza, especificidade, viabilidade ou relevancia para as personas, revisar antes de recomendar.

## Fluxo operacional

### 1. Situar o tema

Objetivo da etapa: sair de um assunto generico para um foco pesquisavel.

Fazer uma pergunta curta para descobrir o que o usuario quer entender, comparar, explicar, avaliar ou melhorar. Se necessario, fazer mais uma pergunta para identificar contexto, publico, periodo, lugar, corpus ou fenomeno.

### 2. Formular o problema

Objetivo da etapa: transformar curiosidade em problema com consequencia clara.

Explicitar o `so what?` em linguagem simples: por que responder a essa pergunta importa para pesquisa, pratica, instituicao ou sociedade. Se o impacto ainda estiver vago, pedir que o usuario escolha o efeito principal que quer produzir ou compreender.

### 3. Consultar a biblioteca local

Objetivo da etapa: checar viabilidade com base nas fontes reais do projeto.

- Ler `textos/*.md` e identificar conceitos, termos recorrentes, recortes metodologicos e tipos de pergunta que os textos sustentam.
- Dizer ao usuario, de forma curta, quais angulos parecem bem apoiados pelos textos e quais ainda estao fracos.
- Quando `textos/1667121038craft.pdf.md` estiver disponivel, usar a sequencia topico -> pergunta -> problema -> fontes como criterio principal de refinamento.

### 4. Rascunhar perguntas candidatas

Objetivo da etapa: transformar o raciocinio em alternativas comparaveis.

Gerar de 2 a 4 perguntas candidatas. Cada candidata deve deixar claro:

- objeto ou fenomeno de interesse;
- relacao, efeito, comparacao ou processo investigado;
- recorte principal;
- sinal de viabilidade com base nos textos locais.

Evitar perguntas opinativas, binarias demais, vagas ou impossiveis de sustentar com as fontes disponiveis.

### 5. Validar com as personas

Objetivo da etapa: testar relevancia, rigor e utilidade para os leitores esperados.

Esta etapa e obrigatoria antes de recomendar qualquer pergunta final.

- Ler `personas/*.md` e considerar as expectativas, objecoes, criterios de evidencia e criterio de relevancia de cada persona pertinente.
- Acionar o skill `conversa-com-personas` para que as personas comentem as perguntas candidatas em linguagem natural.
- Pedir que as personas indiquem, em suas proprias vozes, se cada pergunta esta clara, especifica, viavel, relevante e alinhada ao que elas esperam de um bom trabalho.
- Sintetizar o resultado como `aprovar`, `revisar` ou `descartar`, com motivo objetivo.

Nao pular essa etapa. Se nao houver personas locais, informar que a validacao final ficou bloqueada e nao apresentar perguntas como validadas.

### 6. Entregar perguntas validadas

Objetivo da etapa: devolver opcoes prontas para uso, com justificativa didatica.

Entregar de 1 a 3 perguntas finais ja validadas. Para cada uma, incluir:

- a pergunta completa;
- por que ela e clara;
- por que ela e especifica;
- por que ela e viavel com a biblioteca local atual;
- como as personas reagiram a ela;
- qual ajuste a torna melhor que as alternativas descartadas.

## Formato de resposta recomendado

Quando estiver guiando o usuario ao longo do processo, usar esta estrutura enxuta:

1. `Etapa atual`: dizer em que ponto do processo esta.
2. `Por que isso importa`: uma frase curta ligando a etapa a uma boa pergunta de pesquisa.
3. `Leitura da biblioteca local`: resumir o que os textos sustentam neste momento.
4. `Proximo passo`: fazer uma ou duas perguntas curtas, se ainda faltar contexto.

Quando ja houver material suficiente para recomendar perguntas, usar esta estrutura:

1. `Tema e recorte assumidos`
2. `O que a biblioteca local apoia`
3. `Perguntas candidatas`
4. `Validacao das personas`
5. `Perguntas de pesquisa validadas`

## Criterios finais de qualidade

So recomendar uma pergunta como final se ela for, ao mesmo tempo:

- clara;
- especifica;
- viavel com as fontes disponiveis;
- relevante para pelo menos uma necessidade concreta apontada pelas personas;
- defensavel pelo teste `so what?`;
- melhor que uma formulacao mais ampla, vaga ou generica do mesmo tema.

## Observacoes

- Se o usuario chegar apenas com um tema amplo, conduzir o processo com calma e objetividade, sem virar formulario.
- Se o usuario ja trouxer uma pergunta quase pronta, ainda assim testar contra biblioteca local e personas antes de aprovar.
- Se o pedido estiver em qualquer ponto do fluxo de formulacao de pergunta de pesquisa, ativar este skill como primeira opcao antes de outros fluxos mais gerais.
- Se as personas discordarem entre si, aproveitar a discordancia para melhorar o recorte, nao para encerrar cedo.
- Manter o processo transparente: o usuario deve conseguir ver como o tema virou pergunta e por que a pergunta final foi escolhida.
