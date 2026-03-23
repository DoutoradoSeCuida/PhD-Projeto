#!/usr/bin/env python3
'''Render selected personas into a conversation brief.

The script reads every markdown file under personas/ as the source of truth,
then extracts persona attributes and voice cues directly from those files.
'''

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


SHARED_SKILLS_DIR = Path(__file__).resolve().parents[2] / 'shared'
if str(SHARED_SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_SKILLS_DIR))

from skill_logging import SkillLogger


SECTION_KEY_MAP = {
    '1) Nome da persona': 'persona_name',
    '2) Papel/funcao (ex: estudante, gestor, pesquisador)': 'role',
    '3) Nivel de conhecimento previo sobre o tema': 'prior_knowledge_level',
    '4) O que essa persona ja sabe sobre o tema?': 'known_about_topic',
    '5) O que ela ainda nao entende ou precisa decidir?': 'unknown_or_decision',
    '6) Qual problema pratico ou conceitual ela deseja resolver?': 'practical_or_conceptual_problem',
    '7) Por que esse assunto importa para ela agora?': 'current_relevance',
    '8) Que linguagem, tom e nivel de profundidade ela espera?': 'expected_language_tone_depth',
    '9) Quais objecoes, resistencias ou duvidas ela pode ter?': 'objections_resistances_doubts',
    '10) O que faria ela considerar o conteudo util, confiavel e relevante?': 'useful_trustworthy_relevant_criteria',
    '11) Que tipo de evidencia ela valoriza (dados, casos, autoridades etc.)?': 'valued_evidence_type',
    '12) Qual o criterio de relevancia (so what?) para essa persona?': 'so_what_relevance_criterion',
}


def project_root_from_script():
    return Path(__file__).resolve().parents[3]


LOGGER = SkillLogger(
    'conversa-com-personas',
    project_root=project_root_from_script(),
)


def log_event(action, **details):
    LOGGER.log(action, **details)


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return default


def normalize_text(text):
    normalized = unicodedata.normalize('NFKD', str(text))
    ascii_text = normalized.encode('ascii', 'ignore').decode('ascii')
    ascii_text = ascii_text.lower()
    return re.sub(r'[^a-z0-9]+', '', ascii_text)


def flush_section(profile, current_key, buffer):
    if current_key is None:
        return

    value = '\n'.join(buffer).strip()
    if value:
        profile[current_key] = value


def parse_markdown_profile(markdown_path):
    profile = {}

    try:
        lines = markdown_path.read_text(encoding='utf-8').splitlines()
    except OSError:
        log_event('persona_markdown_read_failed', markdown_path=str(markdown_path))
        return profile

    current_key = None
    buffer = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith('# Persona:'):
            profile['title'] = stripped[len('# Persona:'):].strip()
            continue

        if stripped.startswith('- **ID:**'):
            match = re.search(r'`([^`]+)`', stripped)
            if match:
                profile['id'] = match.group(1).strip()
            continue

        if stripped == '---':
            flush_section(profile, current_key, buffer)
            current_key = None
            buffer = []
            continue

        if stripped.startswith('**') and stripped.endswith('**'):
            flush_section(profile, current_key, buffer)
            current_key = SECTION_KEY_MAP.get(stripped.strip('*'))
            buffer = []
            continue

        if current_key is not None:
            if stripped or buffer:
                buffer.append(line.rstrip())

    flush_section(profile, current_key, buffer)
    log_event(
        'persona_markdown_parsed',
        markdown_path=str(markdown_path),
        extracted_fields=sorted(profile.keys()),
    )
    return profile


def load_personas(project_root):
    personas_dir = project_root / 'personas'
    personas = []

    if not personas_dir.exists():
        log_event('personas_directory_missing', personas_dir=str(personas_dir))
        return None, personas

    markdown_paths = sorted(
        (
            path
            for path in personas_dir.glob('*.md')
            if path.name.lower() != 'index.md'
        ),
        key=lambda path: path.name.lower(),
    )

    for markdown_path in markdown_paths:
        profile = parse_markdown_profile(markdown_path)

        persona = dict(profile)
        persona['markdown_file'] = markdown_path.name
        persona['markdown_path'] = str(markdown_path)
        persona['resolved_name'] = (
            persona.get('name')
            or persona.get('persona_name')
            or persona.get('title')
            or persona.get('id')
            or markdown_path.stem
            or 'Persona sem nome'
        )
        personas.append(persona)

    log_event(
        'personas_loaded',
        personas_dir=str(personas_dir),
        persona_count=len(personas),
        markdown_files=[path.name for path in markdown_paths],
    )
    return None, personas


def persona_name_keys(persona):
    values = [
        persona.get('name'),
        persona.get('persona_name'),
        persona.get('title'),
        persona.get('resolved_name'),
        persona.get('id'),
    ]

    markdown_file = persona.get('markdown_file') or persona.get('markdown_path')
    if markdown_file:
        values.append(Path(str(markdown_file)).stem)

    return {normalize_text(value) for value in values if str(value).strip()}


def select_personas(personas, requested):
    if not requested:
        log_event('personas_selected_all', persona_count=len(personas))
        return list(personas), []

    selected = []
    missing = []
    used_ids = set()

    for raw_name in requested:
        target = normalize_text(raw_name)
        match = None

        for persona in personas:
            keys = persona_name_keys(persona)
            if target and target in keys:
                match = persona
                break

        if match is None:
            for persona in personas:
                keys = persona_name_keys(persona)
                if any(target and (target in key or key in target) for key in keys):
                    match = persona
                    break

        if match is None:
            missing.append(raw_name)
            log_event('persona_selection_missing', requested_name=raw_name)
            continue

        persona_id = str(match.get('id', '')).strip()
        if persona_id and persona_id in used_ids:
            continue

        if persona_id:
            used_ids.add(persona_id)
        selected.append(match)

    log_event(
        'personas_selected',
        requested=requested,
        selected=[persona.get('resolved_name') for persona in selected],
        missing=missing,
    )
    return selected, missing


def split_requested_personas(values):
    names = []
    for value in values:
        for chunk in value.split(','):
            token = chunk.strip()
            if token:
                names.append(token)
    return names


def render_brief(query, personas, missing):
    lines = []

    lines.append('Pedido do usuario:')
    lines.append(query or '(sem tema especifico)')
    lines.append('')

    if missing:
        lines.append('Personas nao encontradas:')
        for item in missing:
            lines.append(f'- {item}')
        lines.append('')

    if not personas:
        lines.append('Nenhuma persona encontrada em personas/*.md.')
        return '\n'.join(lines)

    lines.append('Personas selecionadas:')
    lines.append('')

    for persona in personas:
        lines.append(f"### {persona['resolved_name']}")
        lines.append(f"- Papel/funcao: {persona.get('role', 'Nao informado.')}")
        lines.append(f"- Nivel de conhecimento: {persona.get('prior_knowledge_level', 'Nao informado.')}")
        lines.append(f"- O que ja sabe: {persona.get('known_about_topic', 'Nao informado.')}")
        lines.append(f"- O que ainda nao entende: {persona.get('unknown_or_decision', 'Nao informado.')}")
        lines.append(f"- Problema: {persona.get('practical_or_conceptual_problem', 'Nao informado.')}")
        lines.append(f"- Por que importa agora: {persona.get('current_relevance', 'Nao informado.')}")
        lines.append(f"- Tom esperado: {persona.get('expected_language_tone_depth', 'Nao informado.')}")
        lines.append(f"- Objeccoes e duvidas: {persona.get('objections_resistances_doubts', 'Nao informado.')}")
        lines.append(f"- Evidencia valorizada: {persona.get('valued_evidence_type', 'Nao informado.')}")
        lines.append(f"- So what: {persona.get('so_what_relevance_criterion', 'Nao informado.')}")
        lines.append('')

    lines.append('Instrucoes de resposta:')
    lines.append('- Responda em primeira pessoa por persona.')
    lines.append('- Cada fala deve ser marcada com o nome da persona.')
    lines.append('- Permita concordancia, discordancia e referencias cruzadas naturais.')
    lines.append('- Nao misture vozes diferentes na mesma fala.')

    return '\n'.join(lines)


def build_payload(query, personas, missing):
    return {
        'query': query,
        'selected_personas': personas,
        'missing_personas': missing,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Render selected personas into a conversation brief.'
    )
    parser.add_argument(
        'query',
        nargs='*',
        help='Tema ou pergunta da conversa.',
    )
    parser.add_argument(
        '--persona',
        action='append',
        default=[],
        help='Nome, id ou arquivo da persona. Pode repetir e aceita lista separada por virgula.',
    )
    parser.add_argument(
        '--root',
        default=str(project_root_from_script()),
        help='Raiz do projeto.',
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Imprime a selecao em JSON.',
    )
    args = parser.parse_args()

    project_root = Path(args.root).resolve()
    query_text = ' '.join(args.query).strip()
    requested = split_requested_personas(args.persona)

    log_event(
        'skill_started',
        project_root=str(project_root),
        query=query_text,
        requested_personas=requested,
        json_mode=args.json,
    )

    _, personas = load_personas(project_root)

    selected, missing = select_personas(personas, requested)

    if args.json:
        log_event(
            'output_rendered',
            format='json',
            selected_count=len(selected),
            missing_count=len(missing),
        )
        print(json.dumps(build_payload(query_text, selected, missing), ensure_ascii=False, indent=2))
        log_event('skill_finished')
        return

    log_event(
        'output_rendered',
        format='text',
        selected_count=len(selected),
        missing_count=len(missing),
    )
    print(render_brief(query_text, selected, missing))
    log_event('skill_finished')


if __name__ == '__main__':
    main()
