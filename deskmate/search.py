"""Find the help article that answers a message: BM25 over word stems, plus character-level similarity.

Words catch exact terms. Character pieces catch typos and word forms ("payments" / "paying").
"""
import math
import re
from collections import Counter

from .knowledge import ARTICLES, DEV, TEST

STOP = set("a an the is are was were be been am i im my me we our us you your it its this that to of in on at for with and or but if so do does did can could will would should have has had "
           "please what when where which who how why there here from by as not no just get got need want like".split())
# Everyday words customers use for things the articles call something else.
SAYS = {"wifi": "wi fi", "bill": "invoice bill", "engineer": "technician", "lagging": "slow", "buffering": "slow", "lag": "slow", "down": "outage", "offline": "outage",
        "shifting": "moving", "shift": "move", "flat": "home", "house": "home", "close": "cancel", "leave": "cancel leaving", "leaving": "cancel leaving", "twice": "duplicate",
        "hold": "pause", "freeze": "pause", "abroad": "away", "travel": "away", "fixed": "static", "reschedule": "change appointment", "rename": "change name",
        "broken": "faulty", "dead": "faulty", "deducted": "charge", "charged": "charge", "faster": "upgrade", "cheaper": "downgrade", "autopay": "automatic payment", "subscription": "service"}
MODES = ("words", "characters", "both")


def words(text: str, expand: bool = False) -> list[str]:
    raw = re.findall(r"[a-z0-9]+", text.lower().replace("'", ""))
    if expand:
        raw = [w for r in raw for w in [r, *SAYS.get(r, "").split()]]
    return [re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in raw if w not in STOP]


def pieces(text: str) -> Counter:
    s = " ".join(words(text))
    return Counter(f" {s} "[i:i + 4] for i in range(len(s) - 1))


class Index:
    def __init__(self, k1: float = 1.2, b: float = 0.5):
        self.k1, self.b = k1, b
        self.docs = [Counter(words(f"{title} {title} {text}")) for _, title, text, _, _ in ARTICLES]
        self.avg = sum(sum(d.values()) for d in self.docs) / len(self.docs)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in Counter(w for d in self.docs for w in d).items()}
        grams = [pieces(f"{title} {title} {text}") for _, title, text, _, _ in ARTICLES]
        self.gidf = {g: math.log(1 + n / c) for g, c in Counter(g for d in grams for g in d).items()}
        self.vecs = [self._unit(g) for g in grams]

    def _unit(self, grams: Counter) -> dict:
        v = {g: (1 + math.log(c)) * self.gidf[g] for g, c in grams.items() if g in self.gidf}
        size = math.sqrt(sum(x * x for x in v.values())) or 1
        return {g: x / size for g, x in v.items()}

    def _words(self, q: list[str]) -> list[float]:
        # Divided by the best score this question could get, so scores are comparable between questions.
        known = max(self.idf.values())
        best = sum(self.idf.get(w, known) * (self.k1 + 1) for w in set(q)) or 1
        out = []
        for d in self.docs:
            norm = self.k1 * (1 - self.b + self.b * sum(d.values()) / self.avg)
            out.append(sum(self.idf[w] * d[w] * (self.k1 + 1) / (d[w] + norm) for w in set(q) if w in d) / best)
        return out

    def search(self, message: str, mode: str = "both", k: int = 3) -> list[tuple[str, float]]:
        a = self._words(words(message, expand=True))
        qv = self._unit(pieces(" ".join(words(message, expand=True))))
        b = [sum(x * v.get(g, 0) for g, x in qv.items()) for v in self.vecs]
        score = {"words": a, "characters": b, "both": [x + y for x, y in zip(a, b)]}[mode]
        return sorted(((ARTICLES[i][0], round(s, 3)) for i, s in enumerate(score)), key=lambda t: -t[1])[:k]


def choose_cutoff(index: Index, mode: str = "both") -> float:
    """The cutoff with the most right outcomes on DEV: correct answers given plus unanswerable messages handed over."""
    top = [(index.search(q, mode)[0], want) for q, want in DEV]
    options = sorted({s for (_, s), _ in top})
    return max(options, key=lambda c: sum((got == want) if s >= c else (want is None) for (got, s), want in top))


def evaluate(index: Index, mode: str, cutoff: float) -> dict:
    rows = [(q, want, index.search(q, mode)) for q, want in TEST]
    can = [r for r in rows if r[1]]
    cannot = [r for r in rows if not r[1]]
    shown = [r for r in rows if r[2][0][1] >= cutoff]
    return {"mode": mode, "cutoff": cutoff, "answerable": len(can), "unanswerable": len(cannot),
            "right_first": sum(r[2][0][0] == r[1] for r in can), "right_in_3": sum(r[1] in [i for i, _ in r[2]] for r in can),
            "suggested": len(shown), "suggested_right": sum(r[2][0][0] == r[1] for r in shown),
            "handed_over_correctly": sum(r[2][0][1] < cutoff for r in cannot),
            "misses": [{"message": q, "wanted": w, "got": t[0][0], "score": t[0][1]} for q, w, t in rows if (t[0][1] >= cutoff and t[0][0] != w)]}
