import csv
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import psycopg
from pgvector.psycopg import register_vector

from resolve import resolve
from search import model

RESULTS = ROOT / "eval" / "results.csv"
FIELDS = ["change", "chunk_chars", "chunks", "hit@1", "hit@5", "hit@5_pct", "mrr", "ingest_s", "query_ms"]


def reload_chunks(size):
    """Re-runs ingest.py with the given chunk size. Returns (chunks, seconds)."""
    start = time.time()
    out = subprocess.run(
        ["uv", "run", "ingest.py", "docs"], cwd=ROOT, capture_output=True, text=True,
        env={**os.environ, "CHUNK_CHARS": str(size)},
    )
    if out.returncode != 0:
        sys.exit(out.stderr[-800:])
    return int(re.search(r"Saved (\d+) chunks", out.stdout).group(1)), time.time() - start


def score():
    """hit@1, hit@5 and MRR over the questions that have an answer, using the top 20 chunks."""
    conn = psycopg.connect(os.getenv("DATABASE_URL"))
    register_vector(conn)
    ranks, times = [], []
    for q in resolve():
        if not q["doc"] or q["status"].startswith(("doc not", "heading not", "ambiguous")):
            continue
        start = time.time()
        rows = conn.execute(
            "SELECT doc, section FROM chunks ORDER BY embedding <=> %s LIMIT 20", (model.encode(q["question"]),)
        ).fetchall()
        times.append((time.time() - start) * 1000)
        ranks.append(next((i + 1 for i, r in enumerate(rows) if r == (q["doc"], q["section"])), None))
    n = len(ranks)
    hit1 = sum(1 for r in ranks if r == 1)
    hit5 = sum(1 for r in ranks if r and r <= 5)
    mrr = sum(1 / r for r in ranks if r) / n
    return hit1, hit5, n, mrr, sum(times) / len(times)


if __name__ == "__main__":
    sizes = [int(s) for s in sys.argv[1:]] or [1000]
    new = not RESULTS.exists()
    with open(RESULTS, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            writer.writeheader()
        for size in sizes:
            chunks, ingest_s = reload_chunks(size)
            hit1, hit5, n, mrr, query_ms = score()
            row = {"change": f"chunk size {size}", "chunk_chars": size, "chunks": chunks,
                   "hit@1": f"{hit1}/{n}", "hit@5": f"{hit5}/{n}", "hit@5_pct": f"{hit5 / n:.0%}",
                   "mrr": f"{mrr:.3f}", "ingest_s": f"{ingest_s:.0f}", "query_ms": f"{query_ms:.0f}"}
            writer.writerow(row)
            f.flush()
            print(row)
