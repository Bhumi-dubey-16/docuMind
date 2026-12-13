import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()
model = SentenceTransformer("all-MiniLM-L6-v2")

with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
    register_vector(conn)
    for path in sorted(Path("policies").glob("*.md")):
        conn.execute("DELETE FROM chunks WHERE doc = %s", (path.stem,))
        text = path.read_text(encoding="utf-8")
        parts = text.split("\n## ")
        for part in parts[1:]:
            section, content = part.split("\n", 1)
            content = content.strip()
            full_text = f"{path.stem}: {section}\n{content}"
            embedding = model.encode(full_text)
            conn.execute(
                "INSERT INTO chunks (doc, section, content, embedding) VALUES (%s, %s, %s, %s)",
                (path.stem, section, content, embedding),
            )

print("Saved!")