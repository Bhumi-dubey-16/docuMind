import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import retrieval
from resolve import resolve

STRATEGIES = {
    "vector only": retrieval.vector_search,
    "keyword only": retrieval.keyword_search,
    "hybrid (RRF)": retrieval.hybrid_search,
    "vector + reranker": retrieval.vector_rerank,
    "hybrid + reranker": retrieval.hybrid_rerank,
}


def score(strategy, conn, questions):
    ranks, times = [], []
    for q in questions:
        start = time.time()
        rows = strategy(conn, q["question"], 1)  # company 1 holds the handbook
        times.append((time.time() - start) * 1000)
        ranks.append(next((i + 1 for i, r in enumerate(rows) if (r[1], r[2]) == (q["doc"], q["section"])), None))
    n = len(ranks)
    return (sum(r == 1 for r in ranks), sum(bool(r) and r <= 5 for r in ranks), sum(bool(r) and r <= 10 for r in ranks),
            n, sum(1 / r for r in ranks if r) / n, sum(times) / n, ranks)


if __name__ == "__main__":
    conn = retrieval.connect()
    questions = [q for q in resolve() if q["doc"] and not q["status"].startswith(("doc not", "heading not", "ambiguous"))]
    path = ROOT / "eval" / "results.csv"
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for name, fn in STRATEGIES.items():
            h1, h5, h10, n, mrr, ms, ranks = score(fn, conn, questions)
            print(f"{name:<20} hit@1 {h1}/{n}  hit@5 {h5}/{n} ({h5 / n:.0%})  hit@10 {h10}/{n}  MRR {mrr:.3f}  {ms:.0f} ms/query")
            w.writerow([name, "600", "", f"{h1}/{n}", f"{h5}/{n}", f"{h5 / n:.0%}", f"{mrr:.3f}", "", f"{ms:.0f}"])
