# -*- coding: utf-8 -*-
"""MYRA persistent memory — separate from chat history and API settings."""

import json
import unicodedata
import os
import re
import threading
from pathlib import Path

DIR = Path(os.environ.get("MYRA_TERMUX_HOME") or (Path.home() / ".myra_termux"))
FILE = DIR / "memory.json"
LOCK = threading.Lock()
MAX_ITEMS = 100
MAX_TEXT = 500


def load():
    with LOCK:
        try:
            data = json.loads(FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}


def save(data):
    if not isinstance(data, dict):
        raise TypeError("Memory must be a dictionary")

    clean = {}
    for key, value in list(data.items())[:MAX_ITEMS]:
        if isinstance(key, str) and isinstance(value, str):
            k = re.sub(r"[\x00-\x1f\x7f]", "", key).strip()[:80]
            v = re.sub(r"[\x00-\x1f\x7f]", "", value).strip()[:MAX_TEXT]
            if k and v:
                clean[k] = v

    with LOCK:
        DIR.mkdir(parents=True, exist_ok=True)
        temp = FILE.with_suffix(".tmp")
        temp.write_text(
            json.dumps(clean, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        os.chmod(temp, 0o600)
        os.replace(temp, FILE)


def remember(key, value):
    key = str(key or "").strip()[:80]
    value = str(value or "").strip()[:MAX_TEXT]

    if not key or not value:
        return "❌ তথ্য বা বিষয় খালি রাখা যাবে না।"

    data = load()
    data[key] = value
    save(data)
    return "✅ মনে রাখলাম: " + key


def recall(query=""):
    data = load()
    query = str(query or "").strip().lower()

    def tokens(text):
        result = set()
        current = ""
        for ch in text.lower():
            if unicodedata.category(ch)[0] in ("L", "M", "N"):
                current += ch
            else:
                if current:
                    result.add(current)
                    current = ""
        if current:
            result.add(current)
        return result

    if query:
        words = tokens(query)
        color_words = {"রং", "রঙ", "color", "colour", "rong"}
        food_words = {"খাবার", "খাদ্য", "food", "khabar"}

        wants_color = bool(words & color_words)
        wants_food = bool(words & food_words)

        if wants_color or wants_food:
            filtered = {}
            for key, value in data.items():
                key_words = tokens(key)
                if wants_color and key_words & color_words:
                    filtered[key] = value
                elif wants_food and key_words & food_words:
                    filtered[key] = value
            for aliases, preferred_words in (
                (color_words, {"রং", "রঙ"}),
                (food_words, {"খাবার", "খাদ্য"}),
            ):
                matches = {
                    k: v for k, v in filtered.items()
                    if tokens(k) & aliases
                }
                preferred = {
                    k: v for k, v in matches.items()
                    if tokens(k) & preferred_words
                }
                if preferred:
                    for key in matches:
                        filtered.pop(key, None)
                    filtered.update(preferred)

            data = filtered
        else:
            data = {
                key: value for key, value in data.items()
                if words & (tokens(key) | tokens(value))
            }

    if not data:
        return "এই বিষয়ে কোনো সংরক্ষিত তথ্য নেই।"

    return chr(10).join(
        f"{key}: {value}" for key, value in data.items()
    )


def forget(query=""):
    query = str(query or "").strip().lower()
    if not query:
        return "❌ কোন তথ্য মুছতে হবে তা বলো।"

    data = load()
    matched = [
        k for k, v in data.items()
        if query in k.lower() or query in v.lower()
    ]

    if not matched:
        return "মুছে ফেলার মতো কোনো মিল পাওয়া যায়নি।"

    for key in matched:
        del data[key]

    save(data)
    return f"✅ {len(matched)}টি তথ্য মুছে ফেলা হয়েছে।"


def clear():
    with LOCK:
        try:
            FILE.unlink()
        except FileNotFoundError:
            pass
