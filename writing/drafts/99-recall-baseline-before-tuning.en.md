# Measure Recall Before Tuning It: A Knowledge-Base Evaluation Baseline

> Column: Knowledge Garden | Collection: Engineering Tools | Source: Enterprise knowledge-base recall evaluation baseline (2026-12-11, desensitized) | Status: Drafted · Coming soon

The conclusion first: whether a knowledge base answers well cannot be judged by asking a few questions and going by feel. Build a question set with standard evidence first, measure a baseline, then talk about tuning. In the first production run on 2026-12-11, all 19 questions were valid with 0 execution failures: Recall@1 was 55.3%, Recall@3 was 71.1%, and Recall@5 was 73.7%. Those numbers are not pretty, but they turn "feels fine" into a per-question list that can be held to account.

## Questions first, scores second

The evaluation set covers 18 documents with 19 questions, each paired with standard evidence: the passages a correct answer must cite. Without standard evidence, all you measure is how many results came back, not whether the right ones did.

One easily skipped step happens before the run: locating each standard citation in the actual text chunks. Documents are chunked on ingest, so if standard evidence is recorded only at the document level, a hit on an unrelated chunk of the same document counts as correct. Locating it in the chunk makes the judgment land on the evidence itself.

Equivalent sources occupy a single evidence group. When the same content appears in several places, hitting any one of them covers the group, but hitting two equivalent sources must not inflate the coverage. The unit of scoring is the evidence group, not the number of hits.

## How the score is computed

For each question, compute the share of evidence groups covered by the top K results, then average over the valid questions. Recall@1 shows how often the first result is already right; Recall@3 and Recall@5 show how much a few more slots recover.

The gaps between the tiers are information themselves: from @1 to @3 gained about 16 percentage points, while @3 to @5 gained only about 3. Much of the evidence sits in second or third place, so ranking still has room; at the same time, 5 questions had no standard evidence covered in the top 5 at all. Those cannot be saved by re-ranking — the suspects are chunking, embedding, or the question itself.

Execution errors are listed separately and kept out of the average. A question that failed to run because the pipeline errored and a question that ran but retrieved wrongly are entirely different problems: one is a system fault, the other is retrieval quality. Mixed into one score, the number can guide neither tuning nor fault repair.

## Measure on the production path, not a side path

The evaluation runs on the platform's existing single-library retrieval path, the same route real use takes. However accurate a side script is, it measures the side path: if parameters, filters, or permission scope differ anywhere, the score no longer represents what users actually get.

The dashboard also keeps more than the score: each question's actual hit order, anchors, and source text, plus the processing time of the corresponding documents at the parsing, chunking, and embedding stages. The score tells you which question failed; the hit order and source text tell you why. Without the latter, an evaluation is just a report card, and tuning is still guessing.

## A baseline holds only for its moment

These numbers represent only this version of the annotations, this batch of corpus, and the retrieval configuration at the time. Add or remove documents, change the chunking strategy, revise the annotations — any one change means the old score cannot be compared directly with a new one. The value of a baseline is not the number itself; it is being able to re-measure after the next change with the same question set and the same scoring rule, so every rise and fall has a source.

The question set must also grow with the corpus: 19 questions over 18 documents is a starting size. If documents multiply and the set does not, the coverage measures only that small slice of the corpus, and however good the score looks, it cannot speak for the whole library.

## In short

Measure before tuning: locate standard evidence in chunks, merge equivalent sources into evidence groups, score execution errors apart from retrieval quality, evaluate on the production path, and archive the hit order alongside the score. An ugly baseline is not the problem; without a baseline, every tuning change is a blind one.
