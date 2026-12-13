# DocuMind

A document assistant: a company uploads its documents, then asks questions and gets answers with sources. The goal is one app that many companies can use, with each company seeing only its own data.

**Status: in progress.** DocuMind starts from the code of [GoAified](https://github.com/Bhumi-dubey-16/goaified), an HR and IT helper (RAG over policy documents, Postgres tools through MCP, an agent, and guardrails). Work planned from here:

- [ ] Measure the search on about 30 pages of the [GitLab handbook](https://handbook.gitlab.com/) and improve it (hit@5 before and after)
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
