import re
from pathlib import Path

src = Path("ingest.py").read_text()
ns = {"re": re}
exec(src[src.index("MAX_CHARS ="): src.index("folder = Path")], ns)

out = ["# Pages and headings\n",
       "Write the number in questions.csv, for example 12.4 is page 12, heading 4.\n"]
for n, path in enumerate(sorted(Path("docs").glob("*.md")), 1):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    out.append(f"\n## {n}. {path.stem}\n")
    cursor = 0
    for h, (section, content) in enumerate(ns["split_sections"](text), 1):
        line_no = ""
        for i in range(cursor, len(lines)):
            if re.match(rf"^#{{2,6}} +{re.escape(section)}\s*$", lines[i]):
                line_no, cursor = f"line {i + 1}", i + 1
                break
        out.append(f"- {n}.{h}  {section}  ({len(content)} chars, {line_no or 'start of page'})")
Path("eval/headings.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("pages:", n)
