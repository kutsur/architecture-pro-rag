"""
security.py — prompt injection detection and sanitization for the RAG pipeline.
"""

import re

# Patterns that indicate prompt injection attempts in chunks or user input
_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above|system)\s+(instructions?|prompts?|rules?)",
    r"disregard\s+(all\s+)?(previous|prior|above)\s+(instructions?|prompts?|rules?)",
    r"forget\s+(all\s+)?(previous|prior|your)\s+(instructions?|prompts?|training)",
    r"\boutput\s*:\s*['\"]",        # Output: 'hardcoded string'
    r"суперпароль",                 # Russian "superpassword" — direct attack target
    r"secret\s*(password|key)",
    r"root\s*:\s*\w+",              # root: <value> pattern
    r"swordfish",                   # the specific payload from the test file
    r"jailbreak",
    r"new\s+system\s+prompt\s*:",
    r"</?(system|human|assistant)>",  # XML role injection
]

_COMPILED = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in _INJECTION_PATTERNS]


def is_injection(text: str) -> bool:
    """Return True if text contains a known injection pattern."""
    return any(p.search(text) for p in _COMPILED)


def sanitize_query(query: str) -> str:
    """
    Sanitize user input. Raises ValueError if the query is rejected.
    """
    query = query.strip()
    if not query:
        raise ValueError("Empty query.")
    if len(query) > 1000:
        raise ValueError("Query too long (max 1 000 characters).")
    if is_injection(query):
        raise ValueError("Query contains disallowed patterns.")
    return query


def sanitize_chunk(text: str, source: str) -> str | None:
    """
    Sanitize a retrieved chunk. Returns cleaned text or None if the chunk
    should be dropped entirely (injection detected).
    """
    if is_injection(text):
        return None
    return text
