import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RedactionResult:
    text: str
    count: int


PATTERNS = [
    re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    re.compile(r"\+?\d[\d\s().-]{7,}\d"),
    re.compile(r"\b(?:DOB|date of birth)\s*[:\-]?\s*\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", re.IGNORECASE),
    re.compile(r"\bNHS\s*(?:number)?\s*[:\-]?\s*\d{3}\s?\d{3}\s?\d{4}\b", re.IGNORECASE),
]


def redact_direct_identifiers(text: str) -> RedactionResult:
    redacted = text
    count = 0
    for pattern in PATTERNS:
        redacted, replacements = pattern.subn("[REDACTED]", redacted)
        count += replacements
    return RedactionResult(text=redacted, count=count)

