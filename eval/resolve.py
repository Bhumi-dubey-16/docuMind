import csv
import difflib
import os
import re
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()
HERE = Path(__file__).parent


def normal(text):
    """Lowercase, drop a leading number like '5.' or '3.1', collapse spaces."""
    text = re.sub(r"^\s*\d+(\.\d+)*[.)]?\s*", "", text.strip().lower())
    return re.sub(r"\s+", " ", text)


def load_sections():
    """doc -> list of section names, as they are stored in the chunks table."""
    with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
        rows = conn.execute("SELECT DISTINCT doc, section FROM chunks").fetchall()
    sections = {}
    for doc, section in rows:
        sections.setdefault(doc, []).append(section)
    return sections


def find_doc(name, sections):
    name = name.strip()
    if name in sections:
        return name, "exact"
    close = difflib.get_close_matches(name, list(sections), n=2, cutoff=0.8)
    if len(close) == 1 or (len(close) == 2 and difflib.SequenceMatcher(None, name, close[0]).ratio() - difflib.SequenceMatcher(None, name, close[1]).ratio() > 0.05):
        return close[0], "fixed doc name"
    return None, f"doc not found: {name!r}"


def find_section(name, doc, sections):
    options = sections[doc]
    name = name.strip()
    if name in options:
        return name, "exact"
    wanted = normal(name)
    same = [s for s in options if normal(s) == wanted]
    if len(same) == 1:
        return same[0], "fixed heading"
    if len(same) > 1:
        return None, f"ambiguous, could be any of {same}"
    close = difflib.get_close_matches(wanted, [normal(s) for s in options], n=1, cutoff=0.8)
    if close:
        match = [s for s in options if normal(s) == close[0]][0]
        return match, "closest heading (check it)"
    return None, f"heading not found: {name!r}"


def resolve(path=HERE / "questions.csv"):
    sections = load_sections()
    resolved = []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            question = (row.get("question") or "").strip()
            if not question:
                continue
            doc_in, section_in = (row.get("doc") or "").strip(), (row.get("section") or "").strip()
            if not doc_in and not section_in:
                resolved.append({"question": question, "doc": "", "section": "", "status": "no answer expected"})
                continue
            doc, note = find_doc(doc_in, sections)
            if doc is None:
                resolved.append({"question": question, "doc": doc_in, "section": section_in, "status": note})
                continue
            section, note2 = find_section(section_in, doc, sections)
            status = note2 if section else note2
            if section and note != "exact":
                status = f"{note}; {note2}"
            repeated = section and sum(1 for s in sections[doc] if s == section) > 1
            resolved.append({"question": question, "doc": doc, "section": section or section_in,
                             "status": status + (" (heading appears twice)" if repeated else "")})
    return resolved


if __name__ == "__main__":
    rows = resolve()
    with open(HERE / "questions_resolved.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["question", "doc", "section", "status"])
        writer.writeheader()
        writer.writerows(rows)
    usable = [r for r in rows if r["status"] in ("exact", "no answer expected") or not r["status"].startswith(("doc not", "heading not", "ambiguous"))]
    for i, r in enumerate(rows, 1):
        print(f"{i:>2}  {r['status']:<40} {r['doc'][-34:]:<34} | {r['section'][:40]}")
    print(f"\n{len(rows)} questions, {len(usable)} usable, {len(rows) - len(usable)} need a look")
