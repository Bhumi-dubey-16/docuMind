import math

from retrieval import connect, hybrid_search, model, reranker


def search(question, company_id, n=5):
    with connect() as conn:
        candidates = hybrid_search(conn, question, company_id, 30)
    pairs = [(question, f"{row[2]}\n{row[3]}") for row in candidates]
    scores = reranker.predict(pairs)
    best = sorted(zip(scores, candidates), key=lambda x: x[0], reverse=True)[:n]
    return [(*row, 1 / (1 + math.exp(-float(score)))) for score, row in best]


if __name__ == "__main__":
    for row in search("how do I enter PTO?", 1):
        print(round(row[4], 2), "|", row[1], "|", row[2])
