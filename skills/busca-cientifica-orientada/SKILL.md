---
name: busca-cientifica-orientada
description: Guide scientific literature searches that start from a research question, expand through trusted academic sources, validate real PDF files, and record a traceable search log and structured results. Use when Codex needs to find relevant scientific articles, follow citations and open-access versions, verify PDF links, or produce an auditable search folder with rationale and metadata.
---

# Busca Cientifica Orientada

## Objetivo
Ajudar o usuario a transformar uma pergunta de pesquisa em uma busca academica rastreavel, com estrategia em camadas, PDFs validos e registro completo das decisoes.

## Registro operacional do skill
- Registrar cada etapa executada exclusivamente por meio do utilitario `python codex_scripts/write_temp_log.py --file busca-cientifica-orientada.log --text "<timestamp ISO 8601> <descricao do evento>"`.
- O nome do arquivo de log deste skill deve ser sempre `busca-cientifica-orientada.log`, passado via `--file`.
- A mensagem enviada em `--text` deve incluir timestamp e descricao objetiva do evento.
- Antes de iniciar qualquer operacao relevante, registrar um evento `skill_started` ou `<etapa>_started`.
- Ao concluir cada etapa importante, registrar um evento `<etapa>_completed` e, no encerramento, `skill_finished`.
- Se houver automacao Python neste projeto, usar `skills/shared/skill_logging.py` para encapsular a chamada oficial ao script sem gravar em arquivo diretamente.
- Nunca gravar diretamente em `logs/` do workspace, inclusive em ambiente read-only.
- Nao implementar rotacao manual nem renomear `.old`; o utilitario central e a unica via permitida para logging temporario.

Exemplo de registro operacional permitido:

```text
python codex_scripts/write_temp_log.py --file busca-cientifica-orientada.log --text "2026-03-21T13:10:00Z skill_started interpretacao_da_pergunta"
python codex_scripts/write_temp_log.py --file busca-cientifica-orientada.log --text "2026-03-21T13:18:00Z etapa_completed validacao_dos_pdfs"
```

## Fluxo operacional
1. Interpretar a pergunta e extrair tema, subtemas, sinonimos, termos tecnicos, idioma, recorte temporal e tipo de evidencia desejada.
2. Comecar em fontes amplas e confiaveis, como Google Scholar, PubMed, SciELO, JSTOR, CORE, arXiv, Semantic Scholar e, como fonte secundaria, ResearchGate.
3. Expandir por citacoes, referencias, trabalhos que citaram o artigo, versoes abertas e variacoes de busca em portugues e ingles.
4. Para cada resultado promissor, abrir a pagina do artigo, localizar o PDF e baixá-lo exclusivamente com:
   `python codex_scripts/safe_file_download.py --url "<url-do-pdf>" --dest-dir "downloads/artigos"`
5. Baixar apenas arquivos PDF. Nao fazer download manual, nem usar bibliotecas, comandos alternativos ou espelhos para obter o PDF.
6. Sempre verificar o retorno do script antes de prosseguir:
   - `success`: considerar o arquivo baixado e seguir para a validacao.
   - `fail`: tratar como erro, nao assumir que o arquivo foi baixado e interromper o fluxo ate corrigir a origem do problema.
7. Validar se o PDF é real antes de aceitar o resultado.
8. Registrar os descartes, as escolhas e os motivos de cada decisao.
9. Entregar a pasta `busca_cientifica/` com o historico e os resultados, e registrar os PDFs baixados em `downloads/artigos/`.
10. Gerar a resposta final diretamente no corpo da resposta ao usuario, em linguagem amigavel e estruturada, sem depender de robos externos, endpoints remotos ou chamadas a outros servicos.
11. Consolidar os resultados, separar os PDFs validados e redigir a resposta final com resumo claro, lista dos PDFs e conclusao pratica.

## Autonomia
- Nao depender de robos externos, robot-context, chamadas remotas ou fluxos de execucao fora do proprio skill.
- A resposta final deve ser gerada diretamente no corpo da resposta ao usuario, com linguagem amigavel, resumo claro dos achados e lista dos PDFs validados.

## Fontes confiaveis sugeridas
- Google Scholar
- PubMed
- SciELO
- JSTOR
- CORE
- arXiv
- Semantic Scholar
- ResearchGate como fonte secundaria e sempre com validacao adicional

## Validacao de PDF real
- Confirmar o cabecalho HTTP quando possivel e validar apenas arquivos baixados pelo comando oficial acima.
- Verificar se o arquivo abre sem erro.
- Checar se o content-type e `application/pdf` ou equivalente.
- Rejeitar HTML disfarcado, pagina de login, espelhos quebrados, arquivos truncados e PDFs que nao batem com a referencia.

## Criterios de relevancia
- Relacao direta com a pergunta original.
- Correspondencia entre titulo, resumo, palavras-chave e escopo.
- Qualidade da fonte e clareza de autoria.
- Atualidade quando o recorte temporal for importante.
- Evidencia primaria, revisao sistematica ou estudo central, conforme a necessidade.

## Registro do raciocinio da busca
Manter a trilha auditavel em `raciocinio_busca.md`, com:
- pergunta original
- interpretacao do tema
- termos iniciais e refinados
- fontes consultadas
- resultados aceitos e descartados
- criterios aplicados
- observacoes de validacao
- resumo dos achados
- conclusao ou orientacao pratica gerada a partir dos resultados
- resposta final ao usuario, em texto claro e util

## Estrutura sugerida da pasta
```
busca_cientifica/
  raciocinio_busca.md
  resultados_busca.json
downloads/
  artigos/
```

## Metadados por artigo
Extrair, quando disponivel:
- titulo
- autores
- ano
- revista ou site
- DOI
- URL do artigo
- URL do PDF
- local de download
- idioma
- resumo
- tema
- palavras-chave
- relevancia
- motivo da escolha
- observacoes
- validacao_pdf

## Formato sugerido dos arquivos
### raciocinio_busca.md
Um log cronologico com a pergunta original, a interpretacao do tema, os termos usados, as fontes consultadas, os descartes, os aceitos, a validacao final e o texto-base que sustenta a resposta amigavel ao usuario.

### resultados_busca.js
Um template em JavaScript que representa o JSON final com a pergunta, a estrategia resumida, as fontes consultadas, a lista de PDFs com metadados e um bloco separado para a resposta amigavel ao usuario.

## Saida final obrigatoria
Ao encerrar a busca, a resposta ao usuario deve:
- abrir com um resumo claro dos principais achados;
- listar os PDFs encontrados e validados com titulo, autores, data, fonte, link do PDF, relevancia e justificativa resumida;
- fechar com conclusao ou orientacao pratica baseada nos resultados;
- manter linguagem acessivel, legivel e util;
- nao omitir links nem metadados relevantes;
- nao se limitar a informar que a busca foi feita.

## Entrega estruturada
Ao final, entregar:
- link para `raciocinio_busca.md`
- lista dos PDFs validados
- ficha de metadados por item
- observacoes sobre descartes e limites da busca
- resposta final pronta para o usuario, em formato facil de ler

## Observacoes operacionais
- Preferir registros concisos e auditaveis.
- Quando houver registro operacional, usar apenas o comando `python codex_scripts/write_temp_log.py --file busca-cientifica-orientada.log --text "<timestamp ISO 8601> <descricao do evento>"`.
- Nao aceitar PDF sem validacao minima.
- Sempre considerar `success` como a unica confirmacao de download concluido; `fail` exige erro e nova verificacao da origem.
- Evitar conclusoes sem base no artigo consultado.
- Se a evidencia for insuficiente, registrar o limite da busca em vez de inferir demais.
- Escrever o historico em `busca_cientifica/raciocinio_busca.md`.
- Escrever a saida estruturada em `busca_cientifica/resultados_busca.json`.
- Manter os arquivos baixados em `busca_cientifica/pdfs/`.
- Usar `resultados_busca.js` como schema canonico e auxiliar para manter a estrutura dos resultados consistente.
- Nao depender de robos externos, robot-context, chamadas remotas ou fluxos de execucao fora do proprio skill.
