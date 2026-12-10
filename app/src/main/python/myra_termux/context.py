# -*- coding: utf-8 -*-
"""MYRA smart conversation context builder."""

import re

MAX_HISTORY_MESSAGES = 30
MAX_CONTEXT_CHARS = 18000
MAX_QUERY_WORDS = 40
RECENT_TURNS = 6
RELEVANT_TURNS = 8


def _text(message):
    """Extract readable text from Gemini message format."""
    if not isinstance(message, dict):
        return ""

    parts = message.get("parts", [])
    if not isinstance(parts, list):
        return ""

    output = []

    for part in parts:
        if isinstance(part, dict):
            value = part.get("text")
            if isinstance(value, str):
                output.append(value)

    return " ".join(output).strip()


def _words(text):
    """Normalize text into searchable terms."""
    found = re.findall(
        r"[a-zA-Z0-9_]+|[\u0980-\u09FF]+|[\u0900-\u097F]+",
        text
    )

    suffixes = (
        "গুলোর", "গুলিকে", "গুলোকে",
        "গুলি", "গুলো", "দের",
        "টির", "টার", "টিরও", "টারও",
        "ের", "কে", "তে", "টা", "টি"
    )

    words = set()

    for word in found[:MAX_QUERY_WORDS]:
        word = word.lower()

        if len(word) <= 1:
            continue

        words.add(word)

        for suffix in suffixes:
            if word.endswith(suffix):
                stem = word[:-len(suffix)]

                if len(stem) > 1:
                    words.add(stem)
                break

        if word.endswith("ির") and len(word) > 3:
            words.add(word[:-1])

    return words


def _make_groups(history):
    """Keep complete user turns and their tool-call exchanges together."""
    groups = []
    current = []

    for message in history:
        if not isinstance(message, dict):
            continue

        role = message.get("role")

        if role not in ("user", "model"):
            continue

        # A user message containing text starts a new conversation turn.
        if role == "user" and _text(message):
            if current:
                groups.append(current)
            current = [message]
        else:
            # Includes model functionCall and user functionResponse.
            if not current:
                current = []
            current.append(message)

    if current:
        groups.append(current)

    return groups


def _group_text(group):
    return " ".join(_text(message) for message in group)


def _score(query_words, group):
    content_words = _words(_group_text(group))

    if not query_words or not content_words:
        return 0

    return len(query_words & content_words) / len(query_words)


def build(history, current_text, max_messages=MAX_HISTORY_MESSAGES):
    """Build relevant history without breaking tool-call sequences."""
    if not isinstance(history, list) or not history:
        return []

    groups = _make_groups(history)

    if not groups:
        return []

    # Keep the most recent conversation turns.
    groups = groups[-max_messages:]

    query_words = _words(current_text)

    scored = []

    for index, group in enumerate(groups):
        score = _score(query_words, group)

        if score > 0:
            scored.append((score, index))

    selected = set(
        range(max(0, len(groups) - RECENT_TURNS), len(groups))
    )

    relevant = sorted(
        scored,
        key=lambda item: (item[0], item[1]),
        reverse=True
    )[:RELEVANT_TURNS]

    selected.update(index for _, index in relevant)

    # Restore original chronological order.
    chosen = [groups[i] for i in sorted(selected)]

    def group_size(group):
        return sum(len(str(message)) for message in group)

    # If over budget, remove oldest selected turns first.
    while len(chosen) > 1:
        total = sum(group_size(group) for group in chosen)

        if total <= MAX_CONTEXT_CHARS:
            break

        chosen.pop(0)

    # Never split a tool-call/function-response sequence.
    return [
        message
        for group in chosen
        for message in group
    ]
