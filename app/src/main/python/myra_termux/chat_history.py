# -*- coding: utf-8 -*-
"""Optional persistent chat history for MYRA."""
import json
import os
from pathlib import Path

DIR = Path(os.environ.get("MYRA_TERMUX_HOME") or (Path.home() / ".myra_termux"))
FILE = DIR / "chat_history.json"
MAX_MESSAGES = 200


def enabled():
    from . import config
    return bool(config.get("chat_history_enabled", False))


def load():
    if not enabled():
        return []
    try:
        data = json.loads(FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data[-MAX_MESSAGES:]
    except Exception:
        pass
    return []


def save(history):
    if not enabled():
        return False
    try:
        DIR.mkdir(parents=True, exist_ok=True)
        data = history[-MAX_MESSAGES:]
        tmp = FILE.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8"
        )
        os.chmod(tmp, 0o600)
        tmp.replace(FILE)
        os.chmod(FILE, 0o600)
        return True
    except Exception:
        return False


def clear():
    try:
        if FILE.exists():
            FILE.unlink()
        return True
    except Exception:
        return False
