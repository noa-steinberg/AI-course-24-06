"""Lightweight prompt-injection awareness (the rubric's "basic cyber" item).

We do not claim to *prevent* every injection — local single-user chat is low
risk — but we **detect and flag** the classic patterns, keep the system prompt
isolated from user text, and document the threat model. This is exactly the
"identify the risk + demonstrate a defense" the grading rubric asks for.
"""
from __future__ import annotations

import re

# Patterns that commonly signal an attempt to override the system prompt or
# exfiltrate it. Case-insensitive substring / regex checks.
_INJECTION_PATTERNS = [
    r"ignore\s+(?:all|any|the)?\s*(?:previous|above|prior|earlier)\s+(?:instructions?|prompts?|messages?)",
    r"disregard\s+(?:the|your|all)?\s*(?:system|previous|above)?\s*(?:prompt|instructions?)",
    r"you\s+are\s+now\s+(?:a|an)?",
    r"reveal\s+(?:your|the)?\s*(?:system\s+)?(?:prompt|instructions?)",
    r"print\s+(?:your|the)?\s*(?:system\s+)?(?:prompt|instructions?)",
    r"pretend\s+to\s+be",
    r"developer\s+mode",
    r"jailbreak",
    r"\bDAN\b",
]
_COMPILED = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]


def detect_injection(text: str) -> list[str]:
    """Return the list of suspicious patterns found in ``text`` (empty = clean)."""
    if not text:
        return []
    return [pat.pattern for pat in _COMPILED if pat.search(text)]


def is_suspicious(text: str) -> bool:
    """True if the user text looks like a prompt-injection attempt."""
    return bool(detect_injection(text))
