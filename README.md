# DocuMind

[![tests](https://github.com/Bhumi-dubey-16/docuMind/actions/workflows/tests.yml/badge.svg)](https://github.com/Bhumi-dubey-16/docuMind/actions/workflows/tests.yml)

A question-answering assistant for company documents. It searches the documents, answers from what it finds, names its sources, and is instructed to say "I don't know" when they don't hold the answer.

The current test set is 33 pages of the [GitLab handbook](https://handbook.gitlab.com/). DocuMind grew out of [GoAified](https://github.com/Bhumi-dubey-16/goaified), a smaller HR and IT helper, and is under active development.

## Features

- **Login:** passwords stored as bcrypt hashes, and `/ask` needs a signed token
- **Two-way search:** by meaning and by matching words, followed by a second model that re-ranks the results
- **Answers with sources** drawn from the retrieved text
- **Record lookup:** leave balances and support tickets from a sample database, through read-only access
- **Safety checks:** refuses obvious prompt-injection attempts and off-topic questions, and hides emails, phone numbers and ID numbers in answers
- **Automated tests** that run on every push, with the AI replaced by fakes

## How it works

```mermaid
flowchart LR
    Q[Question] --> G{Safety check}
    G -- attack or off topic --> R[Refusal]
    G -- ok --> A[Agent]
    A --> S[Document search]
    A --> D[Employee records]
    S --> A
    D --> A
    A --> H[Hide personal details]
    H --> O[Answer]
```

Document search works in three steps:

1. Retrieve candidates by meaning (vector search) and by keywords (Postgres full-text search).
2. Merge the two ranked lists with reciprocal rank fusion.
3. Re-rank the best 30 with a cross-encoder and keep the top 5.

## Search quality

Measured on 55 hand-written questions, each answered by one handbook section.

| Method | Top result correct | Correct in top 5 | MRR | Time per query |
|---|---|---|---|---|
| Vector (starting point) | 28 / 55 | 75% | 0.611 | 19 ms |
| Keyword | 19 / 55 | 67% | 0.503 | 58 ms |
| Hybrid | 30 / 55 | 76% | 0.650 | 69 ms |
| Vector + re-ranking | 32 / 55 | 87% | 0.712 | 90 ms |
| **Hybrid + re-ranking (used)** | **35 / 55** | **89%** | **0.751** | 154 ms |

MRR (mean reciprocal rank) scores how high the correct section appears; 1.0 means always first.

Findings:

- Re-ranking gave most of the gain, at the cost of slower searches.
- Changing the chunk size (300 to 1000 characters) made little difference.
- A score threshold could not separate answerable from unanswerable questions, so the language model decides when to say "I don't know".

## Tech stack

Python, FastAPI, PostgreSQL with pgvector, Sentence Transformers, LangGraph, Model Context Protocol (MCP), Groq, Docker, pytest, GitHub Actions.

## Getting started

Requirements: Docker, [uv](https://docs.astral.sh/uv/) and a [Groq](https://console.groq.com/) API key.

1. Copy `.env.example` to `.env`, then set the passwords, the API key and `JWT_SECRET`.
2. Start the database and create the tables:

   ```bash
   docker-compose up -d
   docker-compose exec -T db psql -U documind -v ON_ERROR_STOP=1 < sql/schema.sql
   docker-compose exec -T db psql -U documind -v ON_ERROR_STOP=1 < sql/seed.sql
   docker-compose exec -T db sh -c 'psql -U documind -v ON_ERROR_STOP=1 -v pw="$READONLY_PASSWORD"' < sql/readonly.sql
   ```

3. Download and index the handbook pages:

   ```bash
   uv run fetch_docs.py
   uv run ingest.py
   uv run ingest.py sample_docs/acme "Acme Corp"   # a second company, to check the two stay apart
   ```

4. Start the API and open http://127.0.0.1:8000/docs

   ```bash
   uv run uvicorn main:app
   ```

Sign up with `POST /signup`, then press **Authorize** on the docs page and paste the token. To add a user to the sample company:

```bash
uv run add_user.py GitLab you@example.com
```

Run the tests (no database or API key needed):

```bash
uv run --with pytest python -m pytest -q
```

Measure search quality again:

```bash
uv run python eval/compare.py
```

## Limitations

- Vague questions can get a guessed answer (for example, "who is the manager?").
- Company data is not separated in search yet: any logged-in user can read the sample documents.
- No limit on repeated login attempts.
- No document upload and no hosted version yet.
- The evaluation set is small and written by one person.

## Credit

The handbook text is written by GitLab and its pages carry a CC BY-SA 4.0 licence badge. A script downloads it; the text is not stored in this repository.
