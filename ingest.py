import os
import re
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()
model = SentenceTransformer("all-MiniLM-L6-v2")

# all-MiniLM-L6-v2 reads about 256 tokens (roughly 1,000 characters) and ignores the rest
MAX_CHARS = int(os.getenv("CHUNK_CHARS", "1000"))
HEADING = re.compile(r"^#{2,6} +(.+)$", re.M)


def split_sections(text):
    """Returns (heading, content) pairs. Level 1 is the page title and is skipped."""
    text = "\n".join(
        line for line in text.splitlines() if not line.startswith(("Source:", "License:"))
    )
    matches = list(HEADING.finditer(text))
    sections = []
    first = text[: matches[0].start()] if matches else text
    first = re.sub(r"^# .+$", "", first, flags=re.M).strip()
    if first:
        sections.append(("Introduction", first))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[match.end():end].strip()
        if content:
            sections.append((match.group(1).strip(), content))
    return sections


def split_long(content):
    """Cuts content into pieces of at most MAX_CHARS, breaking between lines."""
    pieces, current = [], ""
    for line in content.splitlines():
        while len(line) > MAX_CHARS:
            if current:
                pieces.append(current)
                current = ""
            pieces.append(line[:MAX_CHARS])
            line = line[MAX_CHARS:]
        if current and len(current) + len(line) + 1 > MAX_CHARS:
            pieces.append(current)
            current = ""
        current = f"{current}\n{line}" if current else line
    if current.strip():
        pieces.append(current)
    return pieces


folder = Path(sys.argv[1] if len(sys.argv) > 1 else "docs")

with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
    register_vector(conn)
    total = 0
    for path in sorted(folder.glob("*.md")):
        conn.execute("DELETE FROM chunks WHERE doc = %s", (path.stem,))
        count = 0
        for section, content in split_sections(path.read_text(encoding="utf-8")):
            for piece in split_long(content):
                embedding = model.encode(f"{path.stem}: {section}\n{piece}")
                conn.execute(
                    "INSERT INTO chunks (doc, section, content, embedding) VALUES (%s, %s, %s, %s)",
                    (path.stem, section, piece, embedding),
                )
                count += 1
        total += count
        print(f"{count:>4} chunks  {path.stem}")

print(f"Saved {total} chunks")
