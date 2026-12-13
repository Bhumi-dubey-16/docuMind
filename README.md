# DocuMind

A document assistant: a company uploads its documents, then asks questions and gets answers with sources. The goal is one app that many companies can use, with each company seeing only its own data.

**Status: in progress.** DocuMind starts from the code of [GoAified](https://github.com/Bhumi-dubey-16/goaified), an HR and IT helper (RAG over policy documents, Postgres tools through MCP, an agent, and guardrails). Work planned from here:

- [x] Measure the search on about 30 pages of the [GitLab handbook](https://handbook.gitlab.com/) and improve it (hit@5 before and after)
- [ ] Automatic tests, streaming answers, logs of time and cost
- [ ] Upload files and process them in the background
- [ ] Login, and separate data for each company
- [ ] Load test, then deploy on AWS

The README will be rewritten with real results as each part is finished.

## Documents

The test documents are 33 pages of the [GitLab handbook](https://handbook.gitlab.com/) (about 620 KB of text). The handbook pages carry a Creative Commons BY-SA 4.0 licence badge, and GitLab is the author of the text. The pages are not stored in this repository. To download them into `docs/`:

```bash
uv run fetch_docs.py
```

## Search quality

Measured on 53 hand-written questions that each have one correct handbook section (51 scored; 7 more questions have no answer in the handbook). hit@5 means the right section is in the top 5 results.

| Search | hit@1 | hit@5 | MRR | Time per query |
|---|---|---|---|---|
| Vector only (starting point) | 27/51 | 75% | 0.622 | 33 ms |
| Keyword only | 18/51 | 69% | 0.510 | 58 ms |
| Hybrid (vector + keyword, RRF) | 28/51 | 76% | 0.653 | 77 ms |
| Vector + reranker | 30/51 | 86% | 0.709 | 111 ms |
| **Hybrid + reranker (used)** | **33/51** | **88%** | **0.751** | 191 ms |

Chunk size (300, 600, 1000 characters) changed hit@5 by at most 2 questions on the first 29 questions, so it was not the bottleneck.

Limits: the reranker gives high scores to related but unanswered questions, so a score cutoff cannot tell them apart. The language model's "I don't know" does that instead. Small question set, written by one person.

Run it: `uv run python eval/compare.py`
