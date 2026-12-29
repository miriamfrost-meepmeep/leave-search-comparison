# Keywords vs Meaning: why I didn't switch my leave assistant to embeddings

Miriam Frost, December 2026. A follow-up to my Leave Policy Assistant. My own project, designed and tested end to end.

## The question

My Leave Policy Assistant answers questions about leave from 3 official sources: the DOL FMLA guide, the Illinois Paid Leave for All Workers Act FAQ and the Chicago Paid Leave FAQ. That's 77 passages. It uses keyword search (BM25) to pick the 6 passages Claude reads.

Two questions failed because search never found the answer. The case study ended with "try embeddings next." Embeddings search by meaning instead of exact words. Interviewers ask "why not embeddings?" I wanted numbers, not a guess.

## What I tested

- **3 search methods** on the same 77 passages:
  - **BM25:** keyword search, what the assistant uses today.
  - **Embeddings:** meaning search with a small free model (BAAI/bge-small-en-v1.5).
  - **Hybrid:** both result lists merged by rank.
- **Each method twice:** as is, and with the rule from my original project, which puts the top 2 passages from each law in the top 6.
- **A passage-level answer key.** My original project taught me to check whether search found the right passage, not just the right document. I marked which of the 77 passages hold each answer. That covers 15 questions: 10 the sources answer and 5 where the answer depends on where you work or your employer's size. A "depends" question needs a passage from each law it depends on. The 5 questions the sources can't answer were left out, because there's no right passage to find.
- **Search only.** No AI answers, so no API key and no cost. The model runs on a laptop CPU.

## Results

Right passage in the top 6 the assistant reads:

| Method | As is | Balanced by law |
| --- | --- | --- |
| BM25 (keywords) | 10 of 15 | 10 of 15 |
| Embeddings (meaning) | **8 of 15** | 6 of 15 |
| Hybrid (both) | **11 of 15** | 8 of 15 |

**Embeddings alone did worse than keywords.** They helped where the question's words differ from the document's. "Is FMLA leave paid?" moved from 11th to 7th, and hybrid got it to 6th. They hurt where exact legal terms matter. "Can I use Illinois paid leave for any reason?" dropped from 3rd to 13th. Government FAQs repeat the exact phrases employees search for, and keywords match those well.

**Hybrid won by 1 question.** On 15 questions, 1 question is close to noise. It's not proof that hybrid is better.

**My balancing rule backfired.** Forcing 2 passages from each law into a top 6 leaves only 2 slots for the law the question is actually about. "Any reason" fell to 15th with balanced embeddings. Balancing only helps a question that spans laws, and most don't.

## What search can't fix

Hybrid still missed 4 questions. Looking at them changed my answer.

**"I just started a job in Chicago two weeks ago. Can I use Paid Sick Leave yet?"** The answer passage says Chicago workers can begin using Paid Sick Leave on their 30th day. It ranked 22nd, 14th and 18th. Getting from "two weeks" to "30th day" takes arithmetic, not search. That's a job for the model after search, or for a rewrite that turns "two weeks ago" into "days of employment."

**3 of the "depends" questions.** "How much paid leave do I earn each year?" doesn't say where the person works. Chicago and the rest of Illinois have different rules, and no search method can know which passage matters when the question leaves out the place. The Chicago passage ranked 44th with keywords and 7th at best with meaning.

**The fix is a product decision, not a search decision:** ask "Where do you work?" before searching. One clarifying question does what no search method can.

## My answer to "why not embeddings?"

On this set, embeddings alone found fewer right passages than keywords: 8 of 15 vs 10 of 15. Hybrid found 11. The remaining misses were missing facts and arithmetic, not wording. So I'd keep keyword search, test hybrid on a bigger question set, and spend the effort on a clarifying question about where the person works.

## Limits

- 15 questions, one run. Search is the same every run, but 15 is small.
- One small embedding model. A larger one might do better.
- 77 passages from 3 documents. With thousands of documents, the trade-offs could change.
- I marked the answer passages myself.

## What I'd do next

- Add a "Where do you work?" step for questions that don't name a place, and rerun the 5 "depends" questions.
- Balance by law only when a question mentions more than one place or law.
- Grow the set to 50 questions and test 2 more embedding models before deciding on hybrid.
