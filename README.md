# DocuMind

Ask questions about a company's documents and get an answer that says where it came from. If the documents don't have the answer, it should say "I don't know".

This project is still being built. It grew out of [GoAified](https://github.com/Bhumi-dubey-16/goaified), a smaller HR and IT helper.

## What works now

- Finds the right part of 33 pages of the [GitLab handbook](https://handbook.gitlab.com/)
- Answers from those parts and lists its sources
- Can also look up sample employee records (leave balance, tickets)
- Refuses obvious attempts to trick it, and hides emails and phone numbers in answers

## How it works

1. Each page is cut into small pieces and stored in a database.
2. For a question, it searches two ways: by meaning and by matching words.
3. A second model re-reads the best 30 results and keeps the 5 most useful.
4. A language model writes the answer using only those 5.

## Results

I wrote 55 questions and noted which part of the handbook answers each one. The table shows how often that part was in the top 5 results.

| Search method | Found in top 5 |
|---|---|
| By meaning only (where I started) | 75% |
| By matching words only | 67% |
| Both together | 76% |
| By meaning, then re-read | 87% |
| **Both, then re-read (used now)** | **89%** |

The re-reading step helped the most. It also makes search slower: about 150 ms instead of 20 ms.

## Run it

You need Docker, [uv](https://docs.astral.sh/uv/) and a free [Groq](https://console.groq.com/) API key.

1. Copy `.env.example` to `.env`, then set the passwords and your key.
2. Start the database and create the tables:

   ```bash
   docker-compose up -d
   docker-compose exec -T db psql -U documind -v ON_ERROR_STOP=1 < sql/schema.sql
   docker-compose exec -T db psql -U documind -v ON_ERROR_STOP=1 < sql/seed.sql
   docker-compose exec -T db sh -c 'psql -U documind -v ON_ERROR_STOP=1 -v pw="$READONLY_PASSWORD"' < sql/readonly.sql
   ```

3. Download the handbook pages and load them:

   ```bash
   uv run fetch_docs.py
   uv run ingest.py
   ```

4. Start the app, then open http://127.0.0.1:8000/docs

   ```bash
   uv run uvicorn main:app
   ```

To measure the search again: `uv run python eval/compare.py`

## What it can't do yet

- It sometimes guesses when a question is vague ("who is the manager?").
- There is no login, and you can't upload your own files.
- It isn't online yet.
- The 55 questions were written by one person, so treat the numbers as a guide.

## Next

Tests, file upload, logins with separate data for each company, and putting it online.

## Credit

The handbook text is written by GitLab and its pages carry a CC BY-SA 4.0 licence badge. The text is downloaded by the script and is not stored in this repository.
