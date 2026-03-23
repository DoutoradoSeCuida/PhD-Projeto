---
name: investigacao-orientada-por-evidencias
description: Orchestrate web fact finding, persona validation, research question refinement, and scientific literature search with PDF validation and explicit source-to-argument traceability. Use when Codex receives a practical problem, question, or news excerpt and must turn it into a traceable evidence-backed answer.
---

# Investigacao Orientada por Evidencias

## Objetivo
Receber um problema pratico, pergunta ou recorte de noticia e transforma-lo em uma resposta estruturada, com checagem de fatos, perguntas de pesquisa validadas, bibliografia cientifica rastreavel, PDFs validos e referencias explicitamente ligadas a cada argumento, com links clicaveis inseridos no proprio trecho em que a afirmacao e sustentada.

## Registro operacional
- Registrar cada etapa executada exclusivamente por meio do utilitario `python codex_scripts/write_temp_log.py --file investigacao-orientada-por-evidencias.log --text <timestamp ISO 8601> <descricao do evento>`.
- O nome do arquivo de log deste skill deve ser sempre `investigacao-orientada-por-evidencias.log`.
- A mensagem registrada deve incluir timestamp e descricao objetiva do evento.
- Antes de iniciar qualquer operacao relevante, registrar `skill_started` ou `<etapa>_started`.
- Ao concluir cada etapa importante, registrar `<etapa>_completed` e, no encerramento, `skill_finished`.
- Se houver automacao Python de apoio, usar `skills/shared/skill_logging.py` para encapsular a chamada oficial ao script sem gravar em arquivo diretamente.
- Nunca gravar diretamente em `logs/` do workspace, inclusive em ambiente read-only.
- Nao implementar rotacao manual nem renomear `.old`; o utilitario central e a unica via permitida para logging temporario.

## Ordem das chamadas
1. `persona-builder` se o projeto nao tiver personas adequadas para o problema ou se o publico precisar ser redefinido.
2. `conversa-com-personas` para transformar o problema em perguntas de pesquisa consensuais.
3. `pergunta-de-pesquisa-orientada` para consolidar as perguntas candidatas em uma pergunta prioritaria.
4. `busca-cientifica-orientada` para localizar, validar e registrar PDFs reais e rastreaveis.
5. `conversa-com-personas` novamente para avaliar o material encontrado e ajudar na sintese final. Em seguida, mapear cada argumento pro, contra e conclusivo para uma ou mais referencias especificas, deixando claro quando a referencia sustenta, limita ou contesta a afirmacao.

## Fluxo operacional detalhado
### 1. Interpretar a entrada
- Se a entrada for um problema pratico, identificar decisao, publico, contexto, risco, urgencia e restricoes.
- Se a entrada for um recorte de noticia, identificar afirmacoes centrais, atores, data, local, conflito e pontos ainda nao verificados.
- Separar fato, inferencia, opiniao e duvida antes de seguir.

### 2. Pesquisar na internet
- Usar a web para mapear argumentos pro e contra, contexto atual e alegacoes verificaveis.
- Priorizar fontes oficiais, documentos primarios, paginas institucionais, bases tecnicas e cobertura jornalistica confiavel.
- Registrar o que esta confirmado, contestado e ainda em aberto.
- Anotar data de publicacao e data de consulta para claims sensiveis ao tempo.
- Tratar esta etapa como framing e checagem preliminar, nao como base final de evidencias.

### 3. Construir ou atualizar personas quando necessario
- Se o workspace nao tiver personas suficientes para o tema ou para o publico afetado, acionar `persona-builder` antes da conversa principal.
- Se as personas ja existirem e forem adequadas, seguir sem criar novas.
- Usar esta etapa apenas para garantir que a validacao posterior tenha vozes relevantes e nao para inflar o conjunto de personas sem necessidade.

### 4. Extrair 5 perguntas consensuais com as personas
- Acionar `conversa-com-personas` e pedir que as personas proponham 5 perguntas de pesquisa que aprofundem a questao inicial.
- Manter a conversa natural, sem checklist, e limitar cada fala a no maximo duas perguntas novas.
- Fazer as perguntas cobrirem mecanismo, efeito, comparacao, processo, implicacao ou criterio de decisao.
- Registrar convergencias, divergencias e tensoes entre as personas.

### 5. Consolidar a pergunta prioritaria
- Acionar `pergunta-de-pesquisa-orientada` com as 5 perguntas extraidas.
- Produzir uma unica pergunta prioritaria, clara, especifica e viavel.
- Se as 5 perguntas apontarem para eixos diferentes, devolver uma formulacao prioritaria com subperguntas em vez de forcar um compromisso artificial.
- Validar a pergunta contra a biblioteca local e contra o teste de relevancia do projeto.

### 6. Levantar bibliografia com PDFs validos
- Acionar `busca-cientifica-orientada` usando a pergunta prioritaria como eixo central.
- Comecar por fontes academicas e repositórios confiaveis, expandir por citacoes e versoes abertas, e registrar todo o raciocinio em `busca_cientifica/`.
- Aceitar somente PDFs validos, rastreaveis e coerentes com a referencia bibliografica.
- Guardar para cada item a origem do artigo, o link do PDF, o local de download, o motivo da escolha e a validacao do arquivo, alem de registrar para cada artigo qual argumento ele sustenta, qual ele enfraquece e qual papel cumpre na sintese final.
- Se a evidencia ficar fraca, registrar o limite da busca e continuar de forma conservadora.

### 7. Reavaliar o material com as personas
- Voltar a `conversa-com-personas` com os PDFs validados e os pontos centrais da busca.
- Pedir que as personas avaliem suficiencia, lacunas, contradicoes, utilidade pratica, base teorica e a consistencia entre cada argumento e suas referencias.
- Usar essa avaliacao para decidir se a resposta final precisa de mais busca, mais recorte ou mais cautela.

### 8. Verificar fatos e referencias
- Cruzar as alegacoes da web com os artigos encontrados e com fontes primarias quando possivel.
- Preferir fontes primarias para claims instaveis e documentos oficiais para fatos recentes.
- Marcar cada afirmacao como verificada, parcialmente sustentada, disputada ou nao verificada. Para cada afirmacao pro ou contra, explicitar a referencia que a embasa ou a contesta.
- Rejeitar links quebrados, paginas de login, HTML disfarcado de PDF, arquivos truncados e referencias com metadados inconsistentes.
- Quando nao houver confirmacao suficiente, dizer isso explicitamente em vez de inferir demais.

## Regras de integracao
- Usar a web para enquadrar o problema e checar fatos; usar a literatura cientifica para sustentar a resposta final.
- Nao misturar opiniao, noticia e evidencia academica sem deixar clara a origem de cada uma.
- Se a web e os artigos disserem coisas diferentes, explicar a diferenca e priorizar a fonte mais adequada para cada tipo de claim.
- Se houver conflito forte entre as personas, preservar a discordancia como dado analitico em vez de apagar o conflito.

## Saida final obrigatoria
A resposta final deve incluir, nesta ordem:
- a pergunta inicial do usuario;
- os problemas praticos envolvidos;
- os problemas teoricos envolvidos;
- as 5 perguntas de pesquisa possiveis ou a sua condensacao em uma pergunta prioritaria;
- a estrategia de busca e a base teorica usada;
- os artigos e PDFs validados, com referencias rastreaveis e com a indicacao de qual argumento cada um sustenta, limita ou contesta, sempre com links clicaveis inseridos diretamente no proprio trecho em que a fonte sustenta a afirmacao;
- a checagem de fatos e o status das referencias, com links diretos para cada fonte usada no corpo do texto, incluindo sites e PDFs, sempre que ela embasar um dado, fato ou interpretacao;
- uma sintese final clara, util e conservadora, incluindo interpretacao/conclusao fundamentada nas referencias apresentadas, sem concentrar as referencias apenas no final ou em lista separada.

## Criterios de qualidade
- Cada afirmacao importante sustentada por fonte deve trazer o link clicavel no proprio trecho, e cada argumento pro ou contra deve citar a referencia correspondente no mesmo ponto do texto, explicando como ela sustenta, limita ou refuta a ideia.
- Cada PDF deve ser validado antes de entrar na resposta.
- Cada decisao de descarte deve ter motivo explicito.
- Cada etapa deve preservar rastreabilidade suficiente para auditar o processo depois.
- Se a resposta nao puder ser sustentada por evidencia suficiente, o skill deve dizer isso e parar de ampliar conclusoes; a sintese final tambem deve explicitar o papel de cada referencia no raciocinio e na conclusao.
