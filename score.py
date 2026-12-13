from eval.resolve import resolve
from search import search

questions = resolve()
hits = 0
total = 0

for q in questions:
    if not q["doc"] or q["status"].startswith(("doc not", "heading not", "ambiguous")):
        continue
    total += 1
    found = False
    for row in search(q["question"]):
          if (row[1], row[2]) == (q["doc"], q["section"]):
            found = True
    if found:
        hits += 1
    else:
        print("MISS:", q["question"][:70])

print(f"hit@5 = {hits}/{total} = {hits / total:.0%}")