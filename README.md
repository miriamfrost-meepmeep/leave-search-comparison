# Leave search comparison: keywords vs meaning

Which search finds the right passage? This compares three ways to search the same 77 passages from my Leave Policy Assistant: the Chicago Paid Leave FAQ, the Illinois Paid Leave for All Workers Act FAQ and the DOL FMLA guide.

- **bm25:** keyword search, what the assistant uses today.
- **embed:** meaning search with a small free model (BAAI/bge-small-en-v1.5).
- **hybrid:** both lists merged by rank.
- **_bal versions:** the top 6 always holds 2 passages from each of the 3 laws.

No AI answers are generated, so there's no API key and no cost. This tests search only: did the right passage land in the top 6 that the assistant reads?

## Run it

1. `pip install -r requirements.txt`
2. `python eval_search.py`

The first run downloads the embedding model (about 70 MB).

## How it's scored

`gold.json` lists the passages that hold each answer, for the 15 questions the sources can answer. A "depends" question needs a passage from each law it depends on. The 5 questions the sources can't answer have no right passage, so they're not in this test.

## Results

| Method | As is | Balanced by law |
| --- | --- | --- |
| BM25 (keywords) | 10 of 15 | 10 of 15 |
| Embeddings (meaning) | 8 of 15 | 6 of 15 |
| Hybrid (both) | 11 of 15 | 8 of 15 |

Embeddings alone did worse than keywords on these legal FAQs. Hybrid won by 1 question. Most remaining misses were questions that don't say where the person works, which search can't fix. See CASE_STUDY.md.
