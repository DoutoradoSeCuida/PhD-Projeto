const QUESTION_ANSWER_MAP = [ 
  ['1) Nome da persona', ['persona_name', 'nome']],
  ['2) Papel/funcao (ex: estudante, gestor, pesquisador)', ['role', 'papel']],
  ['3) Nivel de conhecimento previo sobre o tema', ['prior_knowledge_level', 'nivel_experiencia']],
  ['4) O que essa persona ja sabe sobre o tema?', ['known_about_topic', 'conhecimento_previo', 'entende_bem']],
  ['5) O que ela ainda nao entende ou precisa decidir?', ['unknown_or_decision', 'precisa_decidir']],
  ['6) Qual problema pratico ou conceitual ela deseja resolver?', ['practical_or_conceptual_problem', 'problema_que_quer_resolver']],
  ['7) Por que esse assunto importa para ela agora?', ['current_relevance', 'por_que_importa']],
  ['8) Que linguagem, tom e nivel de profundidade ela espera?', ['expected_language_tone_depth', 'linguagem_esperada']],
  ['9) Quais objecoes, resistencias ou duvidas ela pode ter?', ['objections_resistances_doubts', 'objecoes']],
  ['10) O que faria ela considerar o conteudo util, confiavel e relevante?', ['useful_trustworthy_relevant_criteria', 'utilidade']],
  ['11) Que tipo de evidencia ela valoriza (dados, casos, autoridades etc.)?', ['valued_evidence_type', 'evidencias_que_convencem']],
  ['12) Qual o criterio de relevancia (so what?) para essa persona?', ['so_what_relevance_criterion', 'so_what']]
];

function firstNonEmpty(persona, keys, fallback = '_Nao informado._') {
  for (const key of keys) {
    const value = persona[key];
    if (value === undefined || value === null) {
      continue;
    }
    const text = String(value).trim();
    if (text) {
      return text;
    }
  }
  return fallback;
}

function markdownFileNameForPersona(persona, fallbackTimestamp = 'YYYYMMDDHHMMSS') {
  const explicit = firstNonEmpty(persona, ['markdown_file'], '').trim();
  if (explicit) {
    return explicit;
  }

  const id = firstNonEmpty(persona, ['id'], '').trim();
  if (id) {
    return `${id}.md`;
  }

  const jsonFile = firstNonEmpty(persona, ['file'], '').trim();
  if (jsonFile.toLowerCase().endsWith('.json')) {
    return `${jsonFile.slice(0, -5)}.md`;
  }

  const baseName = firstNonEmpty(persona, ['persona_name', 'nome'], 'persona')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[^\w\s-]/g, '')
    .replace(/\s+/g, '-')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '');

  const safeBaseName = baseName || 'persona';
  return `${safeBaseName}-${fallbackTimestamp}.md`;
}

function personaToMarkdown(persona) {
  const personaId = firstNonEmpty(persona, ['id'], 'sem-id');
  const title = firstNonEmpty(persona, ['persona_name', 'nome', 'id'], 'Persona sem nome');
  const createdAt = firstNonEmpty(persona, ['created_at'], 'Nao informado');
  const updatedAt = firstNonEmpty(persona, ['updated_at'], 'Nao informado');

  const lines = [
    `# Persona: ${title}`,
    '',
    `- **ID:** \`${personaId}\``,
    `- **Criada em:** ${createdAt}`,
    `- **Atualizada em:** ${updatedAt}`,
    '',
    '---',
    ''
  ];

  for (const [question, keys] of QUESTION_ANSWER_MAP) {
    const answer = firstNonEmpty(persona, keys);
    lines.push(`**${question}**`);
    lines.push('');
    lines.push(answer);
    lines.push('');
  }

  lines.push('---');
  lines.push('');
  return lines.join('\n');
}

module.exports = {
  QUESTION_ANSWER_MAP,
  markdownFileNameForPersona,
  personaToMarkdown
};
