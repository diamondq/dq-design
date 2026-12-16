import re, sys, pathlib, collections

root = pathlib.Path(sys.argv[1])
docs = root / "design"
item = re.compile(r"^- \*\*([A-Za-z0-9-]+)\*\*\s*(?:\*\(([^)]*)\)\*)?")
total = collections.Counter()
files = collections.defaultdict(collections.Counter)
nitems = collections.Counter()
for p in sorted(docs.rglob("*.md")):
    rel = p.relative_to(docs).as_posix()
    if rel.startswith(("history", "changes/")) or "/research/" in rel:
        continue
    if rel in ("STATUS.md", "changes.md", "goals.md", "IMPLEMENTATION.md"):
        continue
    kind = "impl" if p.name == "implementation.md" else "design"
    cur = "other"
    for line in p.read_text(encoding="utf-8").splitlines(keepends=True):
        m = item.match(line)
        if m:
            tag = (m.group(2) or "none").split(":")[0].split(" by")[0].strip()
            cur = kind + ":" + tag
            nitems[cur] += 1
        elif line.startswith("#") or line.startswith("|") and kind == "design":
            cur = kind + ":other"
        n = len(line.encode())
        total[cur] += n
        files[rel][cur] += n
all_b = sum(total.values())
print("total bytes", all_b)
for k, v in sorted(total.items(), key=lambda x: -x[1]):
    print(f"{k:35} {v:8} {100*v/all_b:5.1f}%  items={nitems[k]}")
print()
for rel, c in sorted(files.items(), key=lambda x: -sum(x[1].values()))[:6]:
    s = sum(c.values())
    settled = sum(v for k, v in c.items() if any(t in k for t in ("superseded", "done", "settled", "approved", "implemented", "rejected")))
    print(f"{rel:45} {s:7} settled-ish {settled} ({100*settled//s}%)")
