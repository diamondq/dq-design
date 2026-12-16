import re, sys, pathlib, collections

root = pathlib.Path(sys.argv[1]) / "design"
head = re.compile(r"^### ([A-Z]+-I\d+)\b")
summ = re.compile(r"^Summary: (\S+) Status: (\S+) Blocked By:.*?Desc: ", re.S)
by = collections.Counter()
n = collections.Counter()
summ_overhead = 0
evid = 0
manual_none = 0
deps_none = 0
tot = 0
fixed_labels = 0
for p in root.rglob("implementation.md"):
    if "history" in p.parts or p.parent == root:
        continue
    cur = None
    st = "pre"
    for line in p.read_text(encoding="utf-8").splitlines(keepends=True):
        if head.match(line):
            cur = "item"
            st = "unknown"
            n["items"] += 1
        m = re.match(r"^Summary: \S+ Status: (\S+)", line)
        if m:
            st = m.group(1)
            sm = re.match(r"^Summary: \S+ Status: \S+ Blocked By:[^\n]*?Desc: ", line)
            if sm:
                summ_overhead += len(sm.group(0).encode())
        b = len(line.encode())
        by[st] += b
        tot += b
        if re.match(r"\s*- \*Manual:\* `none", line) or re.match(r"\s*- Manual: `none", line):
            manual_none += b
        if re.match(r"- \*Implementation Item Dependencies:\* nothing", line):
            deps_none += b
        if re.match(r"- \*Evidence:\*", line):
            evid += b
        for lab in ("- *Covers:*", "- *Deliverables:*", "- *Done when:*", "- *Implementation Item Dependencies:*", "- *Evidence:*", "  - Code:", "  - Unit tests:", "  - Manual:"):
            if line.startswith(lab):
                fixed_labels += len(lab)
print("total impl bytes", tot, "items", n["items"])
for k, v in by.most_common():
    print(f"{k:12} {v:8} {100*v/tot:5.1f}%")
print("Summary line overhead (before Desc text)", summ_overhead, f"{100*summ_overhead/tot:.1f}%")
print("fixed label bytes", fixed_labels, f"{100*fixed_labels/tot:.1f}%")
print("Manual none lines", manual_none, "deps nothing", deps_none, "evidence lines", evid)
