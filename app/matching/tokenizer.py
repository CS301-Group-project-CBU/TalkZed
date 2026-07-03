import re

WORD_RE = re.compile(r"[a-zA-Z']+")


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def tokenize(text: str) -> list[str]:
    return WORD_RE.findall(text.lower())
