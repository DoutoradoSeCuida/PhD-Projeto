const defaultDownloadDir = 'busca_cientifica/pdfs';

function createPdfRecordTemplate() {
  return {
    titulo: '',
    autores: [],
    ano: '',
    revista_ou_site: '',
    doi: '',
    url_do_artigo: '',
    url_da_pagina: '',
    url_do_pdf: '',
    origem_do_download: '',
    local_de_download: defaultDownloadDir,
    idioma: '',
    resumo: '',
    tema: '',
    palavras_chave: [],
    relevancia: '',
    motivo_da_escolha: '',
    observacoes: '',
    validacao_pdf: ''
  };
}

function createResultadoBuscaTemplate() {
  return {
    pergunta_original: 'Como posso usar a IA para produzir material cientifico para combater a desinformacao?',
    data_geracao: '',
    estrategia_resumida: 'Busca em camadas iniciando por bases academicas amplas e confiaveis, com refinamento por citacoes, referencias e validacao de PDF.',
    fontes_consultadas: [
      'Google Scholar',
      'Semantic Scholar',
      'PubMed',
      'SciELO',
      'CORE',
      'arXiv',
      'JSTOR',
      'ResearchGate como fonte secundaria'
    ],
    criterios_selecao: [
      'Aderencia direta a pergunta de pesquisa',
      'Qualidade da fonte',
      'PDF real e legivel',
      'Correspondencia entre referencia e arquivo',
      'Atualidade quando relevante'
    ],
    criterios_descarte: [
      'Links quebrados',
      'HTML disfarcado de PDF',
      'Arquivos truncados ou corrompidos',
      'Preprints sem status claro quando isso compromete a selecao',
      'Resultados tangenciais ou pouco relevantes'
    ],
    raciocinio_busca: 'busca_cientifica/raciocinio_busca.md',
    resultados: [],
    pdfs_encontrados: []
  };
}

function createResultadoPdfEncontrado(overrides = {}) {
  return {
    ...createPdfRecordTemplate(),
    ...overrides
  };
}

module.exports = {
  defaultDownloadDir,
  createPdfRecordTemplate,
  createResultadoBuscaTemplate,
  createResultadoPdfEncontrado
};
