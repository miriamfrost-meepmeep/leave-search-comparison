"""Scores each search method at the passage level, against gold.json.

For each question, gold.json lists the passages that hold the answer.
A "depends" question needs a passage from each law it depends on.

Run:  python eval_search.py              all three methods
      python eval_search.py bm25         one method (runs anywhere, no downloads)
"""
import json
import sys
from pathlib import Path

from search import CHUNKS, METHODS

ROOT = Path(__file__).parent
TOP_K = 6   # the assistant reads the top 6 passages
GOLD = json.load(open(ROOT / "gold.json"))
QS = {q["id"]: q["q"] for q in json.load(open(ROOT / "questions.json"))}
IDS = [c["chunk_id"] for c in CHUNKS]


def run(name):
    fn = METHODS[name]
    rows, found, mrr = [], 0, 0.0
    for qid, g in GOLD.items():
        order = [IDS[i] for i in fn(QS[qid])]
        ranks = [min(order.index(p) + 1 for p in group) for group in g["must"]]
        ok = all(r <= TOP_K for r in ranks)
        found += ok
        mrr += 1 / max(ranks)
        rows.append((qid, ranks, ok))
    return rows, found, mrr / len(GOLD)


def main(names):
    results = {n: run(n) for n in names}
    print(f"Passage found in the top {TOP_K} (all needed laws for 'depends' questions)\n")
    print("question  " + "  ".join(f"{n:>12}" for n in names))
    for idx, qid in enumerate(GOLD):
        cells = []
        for n in names:
            _, ranks, ok = results[n][0][idx]
            cells.append(f"{'/'.join(map(str, ranks)):>9} {'ok' if ok else '--'}")
        print(f"{qid:<9} " + "  ".join(cells) + "   " + QS[qid][:55])
    print()
    for n in names:
        rows, found, mrr = results[n]
        print(f"{n:<7} found {found} of {len(GOLD)}   average rank score {mrr:.2f} (1.00 = always first)")
    out = {n: {"found": results[n][1], "of": len(GOLD), "mrr": round(results[n][2], 3),
               "ranks": {qid: ranks for qid, ranks, _ in results[n][0]}} for n in names}
    Path(ROOT / "results").mkdir(exist_ok=True)
    tag = "_".join(names)
    (ROOT / "results" / f"search_{tag}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:] or list(METHODS))
