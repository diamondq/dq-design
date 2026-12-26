"""Count the hand-written searches over design/ in a folder of Claude Code session logs, by kind.

Usage: python tools/session_greps.py <folder of session .jsonl logs>

TC-I120 / P-C123. The P-C123 analysis sorted the `grep` calls the logs showed an agent making over the design tree.
This tool repeats it, so a sample taken after a release shows the share that `show`, `list` and `search` replace.

Kinds (the first that fits wins):
  id       a pattern holding an id such as TC-D10 (`show <id>`, or `search <id>` for who cites it)
  outline  a pattern that lists headings, fields or the ids of a file (`list`)
  status   a pattern on status words or Summary fields (`list --status`, `ready`)
  topic    anything else: words about a subject (`search <term>...`)

Counted: the Grep tool and shell `grep` or `rg` calls whose path is under design/ (or names a design file, the
changelog or STATUS.md). Each distinct (session, pattern, path) counts once. Calls that read only src/ are skipped.
The folder is read as UTF-8, a line that is not JSON is skipped, and nothing in it is run or imported.
"""
import collections
import json
import os
import re
import sys

ID = r"[A-Z]{1,3}-[DQRICG]\d+"
SHELL_SEARCH = re.compile(r"\b(?:grep|rg)\b((?:\s+-[a-zA-Z]+)*)\s+(\"[^\"]+\"|'[^']+')([^|;&]*)")
DESIGN_PATH = re.compile(r"(?<![_a-z-])design[/\\]|(?<![_a-z])design\.md|implementation\.md|CHANGELOG|STATUS\.md")
KINDS = ("id", "outline", "status", "topic")


def classify(pattern):
    """The kind of one search pattern."""
    if re.search(ID, pattern):
        return "id"
    if re.search(r"Status:|\\\*Status|Summary|\((?:open|todo|proposed|accepted|approved)|Spawned|Outcome|Questions to",
                 pattern):
        return "status"
    if re.search(r"\^#|\^- \\\*\\\*|\^\\\|", pattern):
        return "outline"
    return "topic"


def under_design(path, glob=""):
    low = (path or "").lower().replace("/", "\\")
    if "\\design" in low or low.endswith(("changelog.md", "status.md")):
        return True
    return not path and "design" in (glob or "")


def searches(folder):
    """Yield (session, pattern) for each distinct hand-written search over the design."""
    seen = set()
    for dirpath, _dirs, names in os.walk(folder):
        for name in sorted(names):
            if not name.endswith(".jsonl"):
                continue
            session = name[:8]
            try:
                fh = open(os.path.join(dirpath, name), encoding="utf-8", errors="replace")
            except OSError:
                continue
            with fh:
                for line in fh:
                    try:
                        obj = json.loads(line)
                    except ValueError:
                        continue
                    message = obj.get("message") if isinstance(obj, dict) else None
                    content = message.get("content") if isinstance(message, dict) else None
                    if not isinstance(content, list):
                        continue
                    for block in content:
                        if not isinstance(block, dict) or block.get("type") != "tool_use":
                            continue
                        found = block_searches(block)
                        for pattern, where in found:
                            key = (session, pattern, where)
                            if key not in seen:
                                seen.add(key)
                                yield session, pattern


def block_searches(block):
    tool = block.get("name")
    args = block.get("input")
    if not isinstance(args, dict):
        return []
    if tool == "Grep":
        path = args.get("path") or ""
        if under_design(path, args.get("glob") or "") and isinstance(args.get("pattern"), str):
            return [(args["pattern"], path)]
        return []
    if tool in ("Bash", "PowerShell"):
        command = args.get("command")
        if not isinstance(command, str):
            return []
        found = []
        for m in SHELL_SEARCH.finditer(command):
            rest = m.group(3)
            if DESIGN_PATH.search(rest) and not re.search(r"\bsrc[/\\]", rest):
                found.append((m.group(2)[1:-1], rest.strip()))
        return found
    return []


def main(argv):
    if len(argv) != 2 or not os.path.isdir(argv[1]):
        print("usage: python tools/session_greps.py <folder of session .jsonl logs>", file=sys.stderr)
        return 2
    counts = collections.Counter()
    sessions = set()
    for session, pattern in searches(argv[1]):
        counts[classify(pattern)] += 1
        sessions.add(session)
    total = sum(counts.values())
    print(f"hand-written searches over design/: {total} in {len(sessions)} sessions")
    for kind in KINDS:
        share = 100 * counts[kind] / total if total else 0
        print(f"  {kind:8} {counts[kind]:5}  {share:5.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
