#!/usr/bin/env python3
"""Compatibility entrypoint for the persona-builder skill script."""

from pathlib import Path
import runpy


def main():
    root = Path(__file__).resolve().parent
    script_path = root / 'skills' / 'persona-builder' / 'scripts' / 'persona_builder.py'
    if not script_path.exists():
        script_path = root / '.codex' / 'skills' / 'persona-builder' / 'scripts' / 'persona_builder.py'
    runpy.run_path(str(script_path), run_name="__main__")


if __name__ == "__main__":
    main()
