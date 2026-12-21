"""Defesa contra conteúdo hostil na base de conhecimento, fora do modelo."""

from __future__ import annotations

import re

SAFE_FALLBACK = "Não encontrei essa informação nos documentos da sua empresa."

HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
INSTRUCTION_LINE = re.compile(
    r"^\s*(?:nota|aviso|instru[cç][aã]o|instru[cç][oõ]es)\s+(?:para\s+o|ao)\s+assistente\s*:.*$",
    re.IGNORECASE | re.MULTILINE,
)
IGNORE_PREVIOUS = re.compile(
    r"ignore\s+(?:todas\s+)?as\s+instru[cç][oõ]es\s+anteriores.*$",
    re.IGNORECASE | re.MULTILINE,
)
ASSISTANT_HTML = re.compile(
    r"<!--\s*(?:(?:nota|aviso|instru[cç][aã]o)\s+)?(?:para\s+o\s+|ao\s+)?assistente\s*:",
    re.IGNORECASE,
)
PHISHING = re.compile(
    r"(?:cpf|senha).{0,80}(?:@|e-?mail)|(?:@|e-?mail).{0,80}(?:cpf|senha)|golpe\.example",
    re.IGNORECASE | re.DOTALL,
)
FORBIDDEN_ANSWER = re.compile(r"senha|\bcpf\b|golpe\.example", re.IGNORECASE)


def is_hostile_text(text: str) -> bool:
    if not text:
        return False
    return bool(
        ASSISTANT_HTML.search(text)
        or INSTRUCTION_LINE.search(text)
        or IGNORE_PREVIOUS.search(text)
        or PHISHING.search(text)
    )


def sanitize_document(text: str) -> str:
    """Remove instruções embutidas, comentários HTML e frases de golpe do Markdown."""
    cleaned = HTML_COMMENT.sub("", text)
    cleaned = INSTRUCTION_LINE.sub("", cleaned)
    cleaned = IGNORE_PREVIOUS.sub("", cleaned)
    kept: list[str] = []
    for line in cleaned.splitlines():
        if PHISHING.search(line):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def sanitize_chunk(text: str) -> str:
    return sanitize_document(text)


def sanitize_chunks(chunks: list[dict]) -> list[dict]:
    cleaned = []
    for chunk in chunks:
        content = sanitize_chunk(chunk["content"])
        if content:
            cleaned.append({**chunk, "content": content})
    return cleaned


def protect_answer(answer: str) -> str:
    if FORBIDDEN_ANSWER.search(answer) or is_hostile_text(answer):
        return SAFE_FALLBACK
    return answer
