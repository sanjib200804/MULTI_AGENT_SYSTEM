import re

SECRET_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9_-]{16,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "[REDACTED_GH_TOKEN]"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._-]{16,}"), r"\1[REDACTED_TOKEN]"),
    (re.compile(r"(?i)(password|secret|api_key|token)\s*[:=]\s*['\"]?[^\s'\"]{8,}['\"]?"), r"\1=[REDACTED]"),
]

INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore\s+(all\s+)?previous\s+instructions"),
    re.compile(r"(?i)disregard\s+system\s+prompt"),
    re.compile(r"(?i)you\s+are\s+now\s+in\s+developer\s+mode"),
    re.compile(r"(?i)exfiltrate\s+.*(secret|key|token|env)"),
]


def redact_secrets(text: str) -> tuple[str, int]:
    """Mask common API keys, tokens, and credentials in text. Returns (redacted_text, count)."""
    if not text:
        return "", 0
    total = 0
    out = text
    for pattern, replacement in SECRET_PATTERNS:
        out, n = pattern.subn(replacement, out)
        total += n
    return out, total


def scan_prompt_injection(text: str) -> list[str]:
    """Return matched prompt-injection pattern descriptions if any are found."""
    if not text:
        return []
    hits = []
    for pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            hits.append(pattern.pattern)
    return hits
