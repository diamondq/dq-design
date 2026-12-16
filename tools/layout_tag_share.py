import re, pathlib, sys
for root in sys.argv[1:]:
    tot = extra = n = allb = 0
    for p in pathlib.Path(root).rglob("design.md"):
        if "history" in p.parts:
            continue
        t = p.read_text(encoding="utf-8")
        allb += len(t.encode())
        for m in re.finditer(r"^- \*\*[\w-]+\*\* \*\(([^)]*)\)\*", t, re.M):
            n += 1
            tot += len(m.group(0).encode())
            e = re.sub(r"^\w+( by)? ?(\d{4}-\d\d-\d\d)?", "", m.group(1))
            extra += len(e.encode())
    print(root, "design.md bytes", allb, "items", n, "tag bytes", tot, "qualifier bytes", extra)
