# P-C140 The guide files use "item" alone for an implementation item

Summary: P-C140 Status: done Scope: TC Desc: the bundled skill text uses the bare word "item" for an implementation item in many places, although "item" is the parent of every kind of record (change, goal, question, decision, implementation item), so an agent reading it assumes the narrow meaning.

- *Created:* 2026-12-31
- *Spawned:* `MI-D58`, `TC-D136`, `TC-D137`, `TC-D138`, `MI-I37`, `TC-I137`, `TC-I138`, `TC-I139`, `TC-I140`, `TC-I141`
- *Outcome:* "Item" stays the generic word; a decision, question or research topic is a "design record item" and an
  implementation item is always written in full (`MI-D58`). The bundled skill text, the docs and the tool's own messages
  follow it (`MI-I37`, `TC-I137`). The kind of an implementation item is `implementation` in `--kind` (`item` still
  accepted) and in the JSON output (`TC-D136`, `TC-I138`); the template conditions are `commit-per-implementation-item`
  and `no-commit-per-implementation-item` (`TC-I139`). The finding kinds that said "item" are renamed (`TC-D137`,
  `TC-I140`), and the old names in a baseline or a `[checks]` setting are still read (`TC-D138`, `TC-I141`). One
  `CHANGELOG.md` entry covers the change. Not reworded, on purpose: the approved decisions, the change, research and
  history files, and the lines the first pass could not place (listed in `MI-I37`'s report, not recorded in the tree).

Raised by the user on 2026-12-31. The user has said repeatedly that "item" is the parent of a change, goal, question,
decision and implementation item, yet the AI keeps using it for an implementation item. The cause found the same day is
the bundled skill text the AI reads each session. The `SKILL.md` description and prose (five phrases, fixed the same day
in `src/dq_design/skill/SKILL.md` and its three tracked copies) said "item" where an implementation item was meant. The
rest of the bundle was not changed and still does:

- `guide.md`, `implement.md` and `implement-worktrees.md` write "item", "each finished item", "item by item", "the
  item's `Blocked By`" and the `{{item}}` placeholders for an implementation item.
- `references/conventions.md` (about 127 bare uses) and `references/model-files.md` (about 50) use "item" alone in
  places for an implementation item and in others for any record ("items (of any kind)"), so the reader cannot tell
  which.
- `references/consolidating.md`, `decisions.md`, `migrate.md` and `readme-format.md` have a few more.

The config key `commit_per_implementation_item` and the `list --type item` filter value already name the kind in full or
are command values; this change does not rename them.

## What the user wants

- Where the text means an implementation item, it says "implementation item" (or the `-I<n>` id); where it means any
  record, it says "item" and nothing narrower, and a reader can tell which.

## Notes for the questions below

- A wording change to the bundled text only, in `src/dq_design/skill/` and the copies made from it (`skills/`,
  `.agents/skills/`, `.claude/skills/`); no finding kind or subject changes. Tests that compare the text with the
  generated copies, and any test that looks for a phrase with the bare word, are part of the work.
- The `{{item}}` placeholders of `implement.md` are rendered by `render.py`; renaming them (for example to
  `{{implementation_item}}`) changes the template contract, so it is its own question.

## Questions to settle when accepted

1. *(done; by `MI-I37`)* Does the text need a one-line definition of "item" near the top of `guide.md` (the parent of every record kind),
   beside the "Item types" heading, or is fixing the uses enough?
2. *(done; by `TC-D136`)* Are the `{{item}}` placeholders and the headings such as "Implement, one item at a time"
   renamed, or only the prose around them? (Answered 2026-12-31: the template conditions change, `TC-D136` (3); the
   headings and prose follow `MI-D58`.)
3. *(done; by `MI-D58`)* Does `guide.md`'s heading "Item types" stay, given it lists every kind (which fits the parent meaning)?

## Earlier work

`P-C71` (done, 2026-12-15) raised the same confusion: it kept "item" as the generic word, renamed `Depends on items` to
`Implementation Item Dependencies` (`MI-D32`) and set the wording rule of `MI-D33`. It left approved decisions and the
change and research files alone, and the guide text it reworded has regressed or was missed in places. This change is
a second pass at it.

## Finding every bare "item" (a record of how the cases were listed, 2026-12-31)

The user asked for every bare use of "item" in the whole git repository, history and approved files included (the user
approved the override for reading them), so each case can be judged as the generic word or as an implementation item.

Process:

1. List the tracked files with `git ls-files -z` (so `.venv`, build output and other ignored files are out), and skip
   any file with a NUL byte in its first 8000 bytes.
2. Find each whole word `item` or `items`, case-insensitively. An underscore counts as part of a word, so
   `implementation_item` and `item_grammar` do not match; a hyphen and a slash do not, so `item-line-malformed` and
   `design/model/items/` do.
3. Drop a match when the word before it is `change(s)`, `goal(s)`, `question(s)`, `decision(s)` or `implementation`,
   or when the two words before it are `design record` (added 2026-12-31 once `MI-D58` made "design record item" a
   name). The words before are taken over the whole text, so a line wrap does not hide them, and spaces, `` ` ``, `*`,
   `_`, `>`, `#`, `-`, `|`, `(`, `"` and `'` between them are skipped.
4. Write one `path:line: text` entry per matching line, grouped by file, and print the counts per file.
5. Triage in this order: the bundled skill text and the user-facing docs (`src/dq_design/skill/**`, `docs/`), then the
   strings of the tool's messages and help texts (`src/dq_design/**/*.py`), then the design decisions (each needs the
   user's approval to change), then the tests, research and history files, most of which stay as they are. Mark each
   case generic, implementation item or unclear, and ask the user only about the unclear ones.

Result on 2026-12-31 (a worktree with this change and the `SKILL.md` edits uncommitted): 4,559 cases in 241 files.
The largest were `tests/test_checks.py` (531), `design/tool/cli/design.md` (166), `docs/conventions.md` and its copy
`src/dq_design/skill/references/conventions.md` (139 each), `CHANGELOG.md` (135), `src/dq_design/checks/cross.py`
(123), `src/dq_design/model/ready.py` (105), `design/tool/cli/implementation.md` (104), `tools/perf.py` (100) and
`design/model/items/design.md` (98). Many cases are in research files that discuss other tools' "items", and in the
generated HTML copies.

The script (run as `python -I bare_item.py <repo root> <report file>`):

```python
import re
import subprocess
import sys
from collections import Counter

repo = sys.argv[1]
out_path = sys.argv[2]
PREV = {"change", "changes", "goal", "goals", "question", "questions", "decision", "decisions", "implementation"}
pat = re.compile(r"(?<![\w])(items?)(?![\w])", re.IGNORECASE)
files = subprocess.run(["git", "-C", repo, "ls-files", "-z"], capture_output=True, check=True).stdout.split(b"\0")
counts = Counter()
total = 0
with open(out_path, "w", encoding="utf-8", newline="\n") as out:
    for raw in files:
        if not raw:
            continue
        rel = raw.decode("utf-8", "replace")
        try:
            with open(f"{repo}/{rel}", "rb") as fh:
                data = fh.read()
        except OSError:
            continue
        if b"\0" in data[:8000]:
            continue
        text = data.decode("utf-8", "replace")
        lines = text.split("\n")
        hits = []
        for m in pat.finditer(text):
            before = text[: m.start()].rstrip(" \t\r\n`*_>#-|(\"'")
            words = re.findall(r"\w+", before[-80:].lower())
            if words and (words[-1] in PREV or words[-2:] == ["design", "record"]):
                continue
            hits.append(text.count("\n", 0, m.start()) + 1)
        seen = []
        for h in hits:
            if h not in seen:
                seen.append(h)
        if not seen:
            continue
        counts[rel] = len(hits)
        total += len(hits)
        out.write(f"=== {rel} ({len(hits)})\n")
        for h in seen:
            out.write(f"{rel}:{h}: {lines[h - 1].strip()[:300]}\n")
print("total", total, "files", len(counts))
for rel, n in counts.most_common():
    print(n, rel)
```
