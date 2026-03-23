const defaultDownloadDir = 'busca_cientifica/pdfs';

function createValidacaoPdfTemplate() {
  return {
    cabecalho_http: '',
    abriu_sem_erro: false,
    nao_e_html_disfarcado: false,
    corresponde_a_referencia: false,
    observacoes: ''
  };
}

function createPdfRecordTemplate() {
  return {
    titulo: '',
    autores: [],
    data_publicacao: '',
    ano: '',
    revista_ou_site: '',
    fonte: '',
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
    validacao_pdf: createValidacaoPdfTemplate()
  };
}

function createPdfResumoParaRespostaTemplate() {
  return {
    titulo: '',
    autores: [],
    data_publicacao: '',
    fonte: '',
    url_do_pdf: '',
    relevancia: '',
    justificativa_resumida: ''
  };
}

function createRespostaUsuarioTemplate() {
  return {
    resumo_dos_achados: '',
    principais_pontos: [],
    lista_de_pdfs: [],
    conclusao_ou_orientacao_pratica: '',
    limites_da_busca: '',
    formato: 'lista_ou_tabela',
    tom: 'amigavel_e_estruturado'
  };
}

function createResultadoBuscaTemplate() {
  return {
    pergunta_original: '',
    data_geracao: '',
    estrategia_resumida: '',
    fontes_consultadas: [],
    criterios_selecao: [],
    criterios_descarte: [],
    raciocinio_busca: 'busca_cientifica/raciocinio_busca.md',
    resumo_dos_achados: '',
    resultados: [],
    pdfs_encontrados: [],
    resposta_ao_usuario: createRespostaUsuarioTemplate()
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
  createValidacaoPdfTemplate,
  createPdfRecordTemplate,
  createPdfResumoParaRespostaTemplate,
  createRespostaUsuarioTemplate,
  createResultadoBuscaTemplate,
  createResultadoPdfEncontrado
};
