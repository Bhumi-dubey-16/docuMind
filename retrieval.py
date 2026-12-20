import os
import re

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import CrossEncoder, SentenceTransformer

load_dotenv()
model = SentenceTransformer("all-MiniLM-L6-v2")
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

STOP = set("a an the is are was were be do does did i im my me we you it to of in on for and or but if so how what when where which who why can could should would there their this that with at by from as about any some than then not no".split())
RRF_K = 60


def connect():
    conn = psycopg.connect(os.getenv("DATABASE_URL"))
    register_vector(conn)
    return conn


def vector_search(conn, question, company_id,n=20):
    return conn.execute(
        "SELECT id, doc, section,  content FROM chunks where company_id =%s ORDER BY embedding <=> %s LIMIT %s",
        (company_id ,model.encode(question), n,),
    ).fetchall()


def keyword_search(conn, question,company_id, n=20):
    words = [w for w in re.findall(r"[a-z0-9]+", question.lower()) if w not in STOP and len(w) > 2]
    if not words:
        return []
    query = " | ".join(words)
    return conn.execute(
        """SELECT id, doc, section,content FROM chunks
           WHERE to_tsvector('english', section || ' ' || content) @@ to_tsquery('english', %s) and company_id=%s
           ORDER BY ts_rank_cd(to_tsvector('english', section || ' ' || content), to_tsquery('english', %s)) DESC
           LIMIT %s""",
        (query,company_id, query, n,),
    ).fetchall()


def hybrid_search(conn, question, company_id,n=20):
    scores, rows = {}, {}
    for results in (vector_search(conn, question,company_id, 50), keyword_search(conn, question, company_id,50)):
        for rank, row in enumerate(results, 1):
            scores[row[0]] = scores.get(row[0], 0) + 1 / (RRF_K + rank)
            rows[row[0]] = row
    best = sorted(scores, key=scores.get, reverse=True)[:n]
    return [rows[i] for i in best]


def rerank(question,candidates, n=20):
    pairs = [(question, f"{row[2]}\n{row[3]}") for row in candidates]
    order = reranker.predict(pairs).argsort()[::-1]
    return [candidates[i] for i in order[:n]]


def hybrid_rerank(conn, question,company_id	, n=20):
    return rerank(question, hybrid_search(conn, question,company_id, 30), n)


def vector_rerank(conn, question,company_id	, n=20):
    return rerank(question, vector_search(conn, question, company_id,30), n)
