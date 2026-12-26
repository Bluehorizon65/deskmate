"""What the support agent sees for a customer message: a suggested reply with its source, or a clear handover."""
import re

from .knowledge import ALWAYS_HUMAN, ARTICLES
from .search import Index, words

BY_ID = {a[0]: a for a in ARTICLES}
PRIVATE = [("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")), ("card number", re.compile(r"\b(?:\d[ -]?){13,19}\b")),
           ("phone number", re.compile(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")), ("password", re.compile(r"(?<=password is )\S+", re.I))]
UPSET = re.compile(r"\b(angry|furious|useless|worst|terrible|ridiculous|fed up|third time|again and again|unacceptable|disgusting|pathetic)\b|!{2,}", re.I)


def mask(message: str) -> tuple[str, list[str]]:
    found = []
    for name, rx in PRIVATE:
        message, n = rx.subn(f"[{name}]", message)
        found += [name] * bool(n)
    return message, found


def assist(index: Index, cutoff: float, message: str) -> dict:
    clean, masked = mask(message)
    upset = bool(UPSET.search(clean))
    base = {"message": clean, "masked": masked, "upset": upset, "suggestion": None}
    for pattern, reason in ALWAYS_HUMAN.values():
        if re.search(pattern, clean, re.I):
            return {**base, "handover": reason, "related": []}
    question = re.sub(r"\[[a-z ]+\]", " ", clean)  # the masks are for the reader; as search words they would hide the question
    hits = index.search(question)
    related = [{"id": i, "title": BY_ID[i][1], "score": s} for i, s in hits if s > 0]
    if hits[0][1] < cutoff:
        return {**base, "handover": "Not covered by the help centre", "related": related}
    _, title, text, reply, steps = BY_ID[hits[0][0]]
    asked = set(words(question, expand=True))
    quote = max(re.split(r"(?<=\.)\s+", text), key=lambda s: len(asked & set(words(s))))  # the policy line closest to the question
    opening = "I understand this has been frustrating, and I want to put it right. " if upset else ""
    return {**base, "handover": None, "related": related,
            "suggestion": {"id": hits[0][0], "title": title, "reply": opening + reply, "quote": quote, "steps": steps, "score": hits[0][1]}}
