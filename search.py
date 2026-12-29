"""Three ways to find passages for a question. No AI model calls, so no API key and no cost.

bm25       keyword search (what the Leave Policy Assistant uses today)
embed      meaning search with a small free model (BAAI/bge-small-en-v1.5)
hybrid     both lists merged by rank (reciprocal rank fusion)
*_bal      same, but the top 6 always holds 2 passages from each of the 3 laws
"""
import json
from pathlib import Path

from rank_bm25 import BM25Okapi

ROOT = Path(__file__).parent
CHUNKS = json.load(open(ROOT / "docs" / "chunks.json"))
DOCS = [c["level"] + " " + c["title"] + " " + c["text"] for c in CHUNKS]


def tokens(text):
    return [w for w in "".join(c.lower() if c.isalnum() else " " for c in text).split() if len(w) > 1]


_bm25 = BM25Okapi([tokens(d) for d in DOCS])


def bm25(question):
    scores = _bm25.get_scores(tokens(question))
    return sorted(range(len(CHUNKS)), key=lambda i: scores[i], reverse=True)


_model, _vecs = None, None
MODEL = "BAAI/bge-small-en-v1.5"   # small, free, runs on a laptop CPU


def _unit(v):
    import numpy as np
    v = np.asarray(v, dtype="float32")
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def embed(question):
    global _model, _vecs
    if _model is None:
        from fastembed import TextEmbedding
        _model = TextEmbedding(model_name=MODEL)
        _vecs = _unit(list(_model.embed([c["text"] for c in CHUNKS])))
    q = _unit(list(_model.query_embed(question))[0])   # adds the model's search prefix
    scores = _vecs @ q
    return sorted(range(len(CHUNKS)), key=lambda i: scores[i], reverse=True)


def hybrid(question, k=60):
    score = {}
    for order in (bm25(question), embed(question)):
        for rank, i in enumerate(order):
            score[i] = score.get(i, 0) + 1 / (k + rank + 1)
    return sorted(score, key=score.get, reverse=True)


def balanced(fn, per_source=2):
    """Your rule from the original project: the top 2 passages from each law first, then the rest."""
    def run(question):
        order = fn(question)
        picked = []
        for src in dict.fromkeys(c["source_id"] for c in CHUNKS):
            picked += [i for i in order if CHUNKS[i]["source_id"] == src][:per_source]
        picked.sort(key=order.index)
        return picked + [i for i in order if i not in picked]
    return run


METHODS = {"bm25": bm25, "embed": embed, "hybrid": hybrid,
           "bm25_bal": balanced(bm25), "embed_bal": balanced(embed), "hybrid_bal": balanced(hybrid)}
