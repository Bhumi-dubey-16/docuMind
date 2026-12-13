import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()
model = SentenceTransformer("all-MiniLM-L6-v2")

def search(question):
    q = model.encode(question)
    with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
        register_vector(conn)
        return conn.execute(
            """SELECT id, doc, section, content, 1 - (embedding <=> %s) AS score
               FROM chunks
               ORDER BY score DESC
               LIMIT 5""",
            (q,),
        ).fetchall()

if __name__ == "__main__":
    for row in search("how to apply for leave ?"):
        print(round(row[4], 2), "|", row[1], "|", row[2])