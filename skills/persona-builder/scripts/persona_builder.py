#!/usr/bin/env python3
"""Guided CLI to create and persist research personas as Markdown.

This script follows a Craft of Research spirit: focus on reader needs,
problem significance, evidence expectations, and the "so what?" criterion.
"""

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path


SHARED_SKILLS_DIR = Path(__file__).resolve().parents[2] / "shared"
if str(SHARED_SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_SKILLS_DIR))

from skill_logging import SkillLogger


LOGGER = SkillLogger(
    "persona-builder",
    project_root=Path(__file__).resolve().parents[3],
)


QUESTION_ANSWER_MAP = [
    ('1) Nome da persona', ('persona_name', 'nome')),
    ('2) Papel/funcao (ex: estudante, gestor, pesquisador)', ('role', 'papel')),
    ('3) Nivel de conhecimento previo sobre o tema', ('prior_knowledge_level', 'nivel_experiencia')),
    ('4) O que essa persona ja sabe sobre o tema?', ('known_about_topic', 'conhecimento_previo', 'entende_bem')),
    ('5) O que ela ainda nao entende ou precisa decidir?', ('unknown_or_decision', 'precisa_decidir')),
    ('6) Qual problema pratico ou conceitual ela deseja resolver?', ('practical_or_conceptual_problem', 'problema_que_quer_resolver')),
    ('7) Por que esse assunto importa para ela agora?', ('current_relevance', 'por_que_importa')),
    ('8) Que linguagem, tom e nivel de profundidade ela espera?', ('expected_language_tone_depth', 'linguagem_esperada')),
    ('9) Quais objecoes, resistencias ou duvidas ela pode ter?', ('objections_resistances_doubts', 'objecoes')),
    ('10) O que faria ela considerar o conteudo util, confiavel e relevante?', ('useful_trustworthy_relevant_criteria', 'utilidade')),
    ('11) Que tipo de evidencia ela valoriza (dados, casos, autoridades etc.)?', ('valued_evidence_type', 'evidencias_que_convencem')),
    ('12) Qual o criterio de relevancia (so what?) para essa persona?', ('so_what_relevance_criterion', 'so_what')),
]


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def log_event(action, **details):
    LOGGER.log(action, **details)


def slugify(text):
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_text = ascii_text.lower()
    ascii_text = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return ascii_text or "persona"


def ask_non_empty(prompt, min_len=2):
    while True:
        log_event("prompt_presented", prompt=prompt, min_len=min_len)
        value = input(f"{prompt}\n> ").strip()
        if len(value) >= min_len:
            log_event("prompt_answer_accepted", prompt=prompt, answer_length=len(value))
            return value
        log_event(
            "prompt_answer_rejected",
            prompt=prompt,
            answer_length=len(value),
            min_len=min_len,
        )
        print("Ainda esta curto demais. Me da um pouco mais de contexto.")


def ask_yes_no(prompt):
    while True:
        log_event("yes_no_prompt_presented", prompt=prompt)
        raw = input(f"{prompt} [s/n]\n> ").strip().lower()
        if raw in {"s", "sim", "y", "yes"}:
            log_event("yes_no_answer_accepted", prompt=prompt, answer=raw, decision=True)
            return True
        if raw in {"n", "nao", "no"}:
            log_event("yes_no_answer_accepted", prompt=prompt, answer=raw, decision=False)
            return False
        log_event("yes_no_answer_rejected", prompt=prompt, answer=raw)
        print("Me responde com 'sim' ou 'nao'.")


def ask_with_context(context, prompt, min_len=2):
    if context:
        print(context)
        log_event("context_displayed", context=context)
    return ask_non_empty(prompt, min_len=min_len)


def ask_pair(context, first_prompt, second_prompt, first_min_len=2, second_min_len=2):
    if context:
        print(context)
        log_event("context_displayed", context=context)
    first = ask_non_empty(first_prompt, min_len=first_min_len)
    second = ask_non_empty(second_prompt, min_len=second_min_len)
    log_event(
        "prompt_pair_completed",
        first_prompt=first_prompt,
        second_prompt=second_prompt,
    )
    return first, second


def ask_knowledge_level(context=None):
    prompt = (
        'Pensando no ponto de partida dela, ela se parece mais com alguem iniciante, '
        'intermediaria, avancada ou especialista nesse tema? Se outro rotulo fizer '
        'mais sentido, use esse.'
    )
    return ask_with_context(context, prompt, min_len=3)


def load_index(index_path):
    if not index_path.exists():
        log_event("index_missing", index_path=str(index_path))
        return {"version": 1, "updated_at": None, "personas": []}

    try:
        content = json.loads(index_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        log_event("index_load_failed", index_path=str(index_path))
        return {"version": 1, "updated_at": None, "personas": []}

    if isinstance(content, list):
        log_event("index_loaded_legacy", index_path=str(index_path), persona_count=len(content))
        return {"version": 1, "updated_at": None, "personas": content}
    if isinstance(content, dict) and isinstance(content.get("personas"), list):
        content.setdefault("version", 1)
        content.setdefault("updated_at", None)
        log_event(
            "index_loaded",
            index_path=str(index_path),
            persona_count=len(content.get("personas", [])),
        )
        return content
    log_event("index_structure_invalid", index_path=str(index_path))
    return {"version": 1, "updated_at": None, "personas": []}


def save_index(index_path, data):
    data["updated_at"] = now_iso()
    index_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    log_event("index_saved", index_path=str(index_path), persona_count=len(data.get("personas", [])))


def first_non_empty(persona, keys, fallback='_Nao informado._'):
    for key in keys:
        value = persona.get(key)
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return fallback


def persona_to_markdown(persona):
    persona_id = first_non_empty(persona, ('id',), fallback='sem-id')
    title = first_non_empty(persona, ('persona_name', 'nome', 'id'), fallback='Persona sem nome')
    created_at = first_non_empty(persona, ('created_at',), fallback='Nao informado')
    updated_at = first_non_empty(persona, ('updated_at',), fallback='Nao informado')

    lines = [
        f'# Persona: {title}',
        '',
        f'- **ID:** `{persona_id}`',
        f'- **Criada em:** {created_at}',
        f'- **Atualizada em:** {updated_at}',
        '',
        '---',
        '',
    ]

    for question, keys in QUESTION_ANSWER_MAP:
        answer = first_non_empty(persona, keys)
        lines.extend([
            f'**{question}**',
            '',
            answer,
            '',
        ])

    lines.extend(['---', ''])
    return '\n'.join(lines)


def save_persona_markdown(markdown_path, persona):
    markdown_path.write_text(persona_to_markdown(persona), encoding='utf-8')
    log_event(
        "persona_markdown_saved",
        markdown_path=str(markdown_path),
        persona_id=persona.get("id", ""),
    )


def resolve_markdown_file_name(index_entry, persona=None):
    markdown_file = str(index_entry.get("markdown_file", "")).strip()
    if markdown_file:
        return markdown_file

    if persona is not None:
        persona_name = first_non_empty(persona, ('persona_name', 'nome'), fallback='').strip()
        if persona_name:
            return f'{slugify(persona_name)}.md'

        persona_id = str(persona.get("id", "")).strip()
        if persona_id:
            return f'{persona_id}.md'

    entry_id = str(index_entry.get("id", "")).strip()
    if entry_id:
        return f'{entry_id}.md'

    return 'persona.md'


def sync_existing_markdowns(output_dir, index):
    log_event(
        "sync_existing_markdowns_skipped",
        output_dir=str(output_dir),
        indexed_personas=len(index.get("personas", [])),
    )
    return False, 0


def build_persona():
    log_event("persona_build_started")
    print('\nVamos montar essa persona em conversa curta, com ritmo natural.')
    print('Vou avancar em rodadas curtas, reaproveitando o que voce ja disser.\n')

    name, role = ask_pair(
        "Para comecar, quero situar a pessoa sem apressar a conversa.",
        "Se essa persona tivesse um nome ficticio, qual combinaria melhor?",
        "E em que papel ou contexto ela aparece no seu trabalho?",
        first_min_len=2,
        second_min_len=3,
    )
    prior_knowledge_level = ask_knowledge_level("Agora quero entender de onde ela parte nesse tema sem deixar a conversa pesada.")
    known_about_topic = ask_non_empty(
        "O que ela ja traz de repertorio ou ja enxerga com clareza sobre esse assunto?",
        min_len=6,
    )
    unknown_or_decision, practical_or_conceptual_problem = ask_pair(
        "Agora quero separar o que ja esta claro do que ainda pede decisao.",
        "O que ainda permanece em aberto para ela?",
        "E qual e o problema pratico ou conceitual que ela esta tentando resolver no fim das contas?",
        first_min_len=6,
        second_min_len=6,
    )
    current_relevance, expected_language_tone_depth = ask_pair(
        "Tambem ajuda entender por que isso pesa justamente agora e como ela prefere receber esse tipo de conteudo.",
        "O que torna esse assunto urgente no momento dela?",
        "Quando ela le algo sobre isso, que tom ou profundidade costuma funcionar melhor?",
        first_min_len=6,
        second_min_len=6,
    )
    objections_resistances_doubts, valued_evidence_type = ask_pair(
        "Antes de fechar, quero ver o que pode travar a adesao e o que costuma convencer.",
        "Que tipo de duvida, resistencia ou desconfiança voce imagina que ela teria?",
        "E que tipo de evidencia costuma convencer mais essa pessoa?",
        first_min_len=6,
        second_min_len=4,
    )
    useful_trustworthy_relevant_criteria, so_what_relevance_criterion = ask_pair(
        "Para fechar, falta amarrar o criterio que faz isso realmente valer a pena para ela.",
        "O que faria esse conteudo parecer realmente util e confiavel para ela?",
        "Se voce resumisse o criterio de relevancia dela em uma frase, como ficaria?",
        first_min_len=6,
        second_min_len=6,
    )

    created_at = now_iso()
    persona_id = f"{slugify(name)}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

    log_event("persona_build_completed", persona_id=persona_id, persona_name=name)

    return {
        "id": persona_id,
        "created_at": created_at,
        "updated_at": created_at,
        "persona_name": name,
        "role": role,
        "prior_knowledge_level": prior_knowledge_level,
        "known_about_topic": known_about_topic,
        "unknown_or_decision": unknown_or_decision,
        "practical_or_conceptual_problem": practical_or_conceptual_problem,
        "current_relevance": current_relevance,
        "expected_language_tone_depth": expected_language_tone_depth,
        "objections_resistances_doubts": objections_resistances_doubts,
        "useful_trustworthy_relevant_criteria": useful_trustworthy_relevant_criteria,
        "valued_evidence_type": valued_evidence_type,
        "so_what_relevance_criterion": so_what_relevance_criterion,
        "craft_of_research_alignment": {
            "reader_centered": True,
            "problem_driven": True,
            "relevance_test": "so what",
            "evidence_expectation_defined": True,
        },
    }


def main():
    parser = argparse.ArgumentParser(
        description="Create and persist audience personas for research projects."
    )
    parser.add_argument(
        "--output",
        default="personas",
        help="Directory where persona Markdown files and index.json are stored.",
    )
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    index_path = output_dir / "index.json"

    log_event("skill_started", output_dir=str(output_dir.resolve()), index_path=str(index_path.resolve()))

    index = load_index(index_path)
    index_changed, synced_count = sync_existing_markdowns(output_dir, index)
    if index_changed:
        save_index(index_path, index)
        log_event("index_sync_applied", synced_count=synced_count)

    print("Persona Builder")
    print("==============")
    if synced_count:
        print(f"{synced_count} persona(s) existente(s) com markdown sincronizado.")
        log_event("existing_markdowns_synced", synced_count=synced_count)

    while True:
        log_event("persona_creation_cycle_started")
        persona = build_persona()
        markdown_name = resolve_markdown_file_name({"id": persona["id"]}, persona)
        markdown_path = output_dir / markdown_name

        save_persona_markdown(markdown_path, persona)

        index_entry = {
            "id": persona["id"],
            "name": persona["persona_name"],
            "role": persona["role"],
            "created_at": persona["created_at"],
            "markdown_file": markdown_name,
        }

        index["personas"] = [
            entry for entry in index.get("personas", []) if entry.get("id") != persona["id"]
        ]
        index["personas"].append(index_entry)
        save_index(index_path, index)
        log_event(
            "persona_persisted",
            persona_id=persona["id"],
            markdown_file=markdown_name,
            output_dir=str(output_dir),
        )

        print(f"Markdown da persona salvo em: {markdown_path}")
        print(f"Indice atualizado em: {index_path}\n")

        if not ask_yes_no("Deseja criar outra persona?"):
            log_event("persona_creation_cycle_finished", continue_creating=False)
            break
        log_event("persona_creation_cycle_finished", continue_creating=True)

    print("Fluxo finalizado.")
    log_event("skill_finished")


if __name__ == "__main__":
    main()
