#!/usr/bin/env python3
"""Shared logger that delegates all writes to the temporary log utility."""

import json
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path


def default_project_root():
    return Path(__file__).resolve().parents[2]


def resolve_script_path(project_root=None):
    candidate_roots = []
    if project_root is not None:
        candidate_roots.append(Path(project_root).resolve())

    fallback_root = default_project_root()
    if fallback_root not in candidate_roots:
        candidate_roots.append(fallback_root)

    for root in candidate_roots:
        script_path = root / "codex_scripts" / "write_temp_log.py"
        if script_path.exists():
            return root, script_path

    searched_paths = ", ".join(
        str(root / "codex_scripts" / "write_temp_log.py")
        for root in candidate_roots
    )
    raise FileNotFoundError(f"missing log utility: {searched_paths}")


def utc_timestamp():
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


class SkillLogger:
    """Delegate skill logs to codex_scripts/write_temp_log.py."""

    def __init__(self, skill_name, project_root=None):
        self.skill_name = skill_name
        self.project_root, self.script_path = resolve_script_path(project_root)
        self.log_file = f"{self.skill_name}.log"
        self._lock = threading.Lock()

        self.log(
            "logger_initialized",
            log_file=self.log_file,
            transport=str(self.script_path.relative_to(self.project_root)),
        )

    def _build_message(self, action, details):
        parts = [
            f"timestamp={utc_timestamp()}",
            f"skill={self.skill_name}",
            f"action={action}",
        ]
        if details:
            parts.append(
                "details=" + json.dumps(details, ensure_ascii=False, sort_keys=True)
            )
        return " ".join(parts)

    def log(self, action, **details):
        message = self._build_message(action, details)
        with self._lock:
            subprocess.run(
                [
                    sys.executable,
                    str(self.script_path),
                    "--file",
                    self.log_file,
                    "--text",
                    message,
                ],
                cwd=str(self.project_root),
                check=True,
            )

    def close(self):
        return None
