"""Measure where an AI agent's tokens go when it works with a dq-design tree (TC-R3, P-C75).

Read-only. Two parts, both print JSON to stdout:

    python tools/token_measure.py static  --root <repo>        sizes of guide text and command output
    python tools/token_measure.py sessions --dir <transcripts>  what agents read in Claude Code transcripts
    python tools/token_measure.py calibrate --dir <transcripts> real tokens per result, from recorded API usage

Sizes are bytes of UTF-8 text plus a word count; bytes / 4 is the rough token proxy that TC-R3 checks against real
counts. Run `static` against this repository and against healthly (it only runs read-only dq-design commands).
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import subprocess
import sys
from pathlib import Path

COMMANDS = {
    "skill": ["skill"],
    "skill --implement": ["skill", "--implement"],
    "skill --implement --worktrees": ["skill", "--implement", "--worktrees"],
    "ready --ai": ["ready", "--ai"],
    "ready --next --ai": ["ready", "--next", "--ai"],
    "ready --json": ["ready", "--json"],
    # `build` is left out: it writes the overview files, and this script must stay read-only. The size of what build
    # prints comes from the transcripts (`sessions`), and the files it writes are in "files" below.
    "check": ["check"],
}
REFERENCES = ["conventions.md", "model-files.md", "readme-format.md", "migrate.md"]


def size(text: str) -> dict:
    return {"bytes": len(text.encode("utf-8")), "words": len(text.split())}


def run(args: list[str], root: Path) -> str:
    env = dict(os.environ)
    src = Path(__file__).resolve().parent.parent / "src"
    env["PYTHONPATH"] = str(src)
    out = subprocess.run([sys.executable, "-m", "dq_design", *args, "--root", str(root)],
                         capture_output=True, text=True, env=env, encoding="utf-8", errors="replace")
    return out.stdout + out.stderr


def static(root: Path) -> dict:
    result = {"commands": {}, "references": {}, "files": {}}
    for name, args in COMMANDS.items():
        result["commands"][name] = size(run(args, root))
    for ref in REFERENCES:
        result["references"][ref] = size(run(["skill", "--reference", ref], root))
    for rel in ["AGENTS.md", "CLAUDE.md", ".claude/skills/dq-design/SKILL.md"]:
        path = root / rel
        if path.is_file():
            result["files"][rel] = size(path.read_text(encoding="utf-8", errors="replace"))
    docs = root / "design"
    if docs.is_dir():
        for path in sorted(docs.rglob("*.md")):
            rel = path.relative_to(root).as_posix()
            if "/history/" in rel or "/changes/" in rel:
                continue
            result["files"][rel] = size(path.read_text(encoding="utf-8", errors="replace"))
    return result


DQ = re.compile(r"dq_design|dq-design")


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict):
            if block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif "content" in block:
                parts.append(text_of(block["content"]))
    return "".join(parts)


SUBCOMMANDS = ("skill", "build", "check", "ready", "show", "state", "baseline", "init", "notify", "import", "worktree")
CLASSIFY = re.compile(r"(?:dq_design(?:\.exe)?|dq-design)\s+(?:--root\s+\S+\s+)?(" + "|".join(SUBCOMMANDS) + r")\b([^|;&>\n]*)")


def classify(command: str) -> str | None:
    """Name the dq-design subcommand a shell command runs, with its flags (not their values)."""
    m = CLASSIFY.search(command)
    if not m:
        return None
    flags = sorted({f for f in re.findall(r"(?<!\S)(--[a-z-]+)", m.group(2)) if f != "--root"})
    return " ".join(["dq-design", m.group(1), *flags])


READ_VERBS = re.compile(r"(?<![\w-])(grep|rg|sed|cat|head|tail|awk|wc|less|more|type|Get-Content|Select-String|gc|sls)(?![\w-])")
DESIGN_PATH = re.compile(r"(?<![\w-])design[/\\]")  # the design folder, not a folder named like dq-design
DESIGN_DIR = re.compile(r"(?:^|/)design(?:/|$)")


def session_lines(path: Path):
    """Yield (line, from_subagent) for a session transcript and for the transcripts of its subagents."""
    for line in path.open(encoding="utf-8", errors="replace"):
        yield line, False
    for sub in sorted((path.parent / path.stem / "subagents").glob("*.jsonl")):
        for line in sub.open(encoding="utf-8", errors="replace"):
            yield line, True


def sessions(directory: Path) -> dict:
    cmd_total = collections.defaultdict(lambda: {"calls": 0, "bytes": 0})
    reads = collections.defaultdict(lambda: {"calls": 0, "bytes": 0})
    reads_twice = 0
    skill_loads = 0
    totals: collections.Counter = collections.Counter()
    sessions_with_dq = 0
    skill_twice = 0
    builds_per_session: list[int] = []
    nsessions = 0
    per_session = []
    for path in sorted(directory.glob("*.jsonl")):
        pending: dict[str, tuple[str, str]] = {}
        seen_reads: set[str] = set()
        ranged_ids: set[str] = set()
        sub_ids: set[str] = set()
        counts: collections.Counter = collections.Counter()
        skill_calls_in_session = 0
        nsessions += 1
        session_bytes = 0
        for line, from_sub in session_lines(path):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msg = rec.get("message")
            if not isinstance(msg, dict):
                continue
            content = msg.get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_use":
                    name, inp = block.get("name"), block.get("input") or {}
                    if from_sub:
                        sub_ids.add(block["id"])
                    if name in ("Bash", "PowerShell"):
                        command = inp.get("command", "")
                        kind = classify(command)
                        if kind:
                            pending[block["id"]] = ("cmd", kind)
                        elif READ_VERBS.search(command) and DESIGN_PATH.search(command):
                            pending[block["id"]] = ("other", "shell")
                    elif name == "Grep":
                        where = (inp.get("path") or "").replace("\\", "/")
                        if DESIGN_DIR.search(where):
                            pending[block["id"]] = ("other", "grep_tool_in_design")
                        elif not where or where.rstrip("/").endswith("dq-design"):
                            pending[block["id"]] = ("other", "grep_tool_repo_wide")
                    elif name == "Read":
                        fp = inp.get("file_path", "").replace("\\", "/")
                        if "/design/" in fp or fp.endswith("README.md"):
                            pending[block["id"]] = ("read", fp)
                            if inp.get("offset") or inp.get("limit"):
                                ranged_ids.add(block["id"])
                    elif name == "Skill" and inp.get("skill") == "dq-design":
                        skill_loads += 1
                elif block.get("type") == "tool_result":
                    hit = pending.pop(block.get("tool_use_id"), None)
                    if not hit:
                        continue
                    n = len(text_of(block.get("content")).encode("utf-8"))
                    session_bytes += n
                    if block.get("tool_use_id") in sub_ids:
                        totals["bytes_in_subagents"] += n
                    if hit[0] == "other":
                        totals[hit[1] + "_calls"] += 1
                        totals[hit[1] + "_bytes"] += n
                    elif hit[0] == "cmd":
                        cmd_total[hit[1]]["calls"] += 1
                        cmd_total[hit[1]]["bytes"] += n
                        counts[hit[1]] += 1
                        if hit[1] == "dq-design skill":
                            skill_calls_in_session += 1
                    else:
                        key = "ranged" if block.get("tool_use_id") in ranged_ids else "whole"
                        totals[key + "_reads"] += 1
                        totals[key + "_read_bytes"] += n
                        reads[hit[1]]["calls"] += 1
                        reads[hit[1]]["bytes"] += n
                        if hit[1] in seen_reads:
                            reads_twice += 1
                        seen_reads.add(hit[1])
        per_session.append({"session": path.stem, "bytes": session_bytes})
        if counts:
            sessions_with_dq += 1
            builds_per_session.append(counts["dq-design build --strict"] + counts["dq-design build --strict --target"])
        if skill_calls_in_session > 1:
            skill_twice += 1
    return {
        "sessions": nsessions,
        "sessions_running_dq_design": sessions_with_dq,
        "sessions_loading_guide_more_than_once": skill_twice,
        "build_strict_calls_per_dq_session": round(sum(builds_per_session) / max(1, len(builds_per_session)), 1),
        "read_totals": dict(totals),
        "skill_tool_loads": skill_loads,
        "dq_design_commands": dict(sorted(cmd_total.items(), key=lambda kv: -kv[1]["bytes"])),
        "design_file_reads": dict(sorted(reads.items(), key=lambda kv: -kv[1]["bytes"])[:25]),
        "design_file_rereads_in_a_session": reads_twice,
        "top_sessions": sorted(per_session, key=lambda s: -s["bytes"])[:5],
    }


def context_size(usage: dict) -> int:
    return (usage.get("input_tokens", 0) + usage.get("cache_read_input_tokens", 0)
            + usage.get("cache_creation_input_tokens", 0))


def calibrate(directory: Path) -> dict:
    """Real token counts from the API usage a transcript records.

    For a user turn holding exactly one tool result, the growth of the context between the assistant message before
    and the one after, less the output of the one before, is the size of that result in tokens (plus a few tokens of
    wrapping). Only turns with one result and no other new user text are used. Returns one sample per result.
    """
    samples = []
    for path in sorted(directory.glob("*.jsonl")):
        pending: dict[str, str] = {}
        prev_usage = None
        waiting = None  # (kind, bytes, prev_usage) for a result whose next assistant message is not seen yet
        for line in path.open(encoding="utf-8", errors="replace"):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msg = rec.get("message")
            if not isinstance(msg, dict) or rec.get("isSidechain"):
                continue
            content = msg.get("content")
            if msg.get("role") == "assistant" and isinstance(msg.get("usage"), dict):
                usage = msg["usage"]
                if waiting and isinstance(content, list):
                    kind, nbytes, before = waiting
                    grown = context_size(usage) - context_size(before) - before.get("output_tokens", 0)
                    if grown > 0:
                        samples.append({"kind": kind, "bytes": nbytes, "tokens": grown})
                    waiting = None
                prev_usage = usage
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "tool_use":
                            name, inp = block.get("name"), block.get("input") or {}
                            if name in ("Bash", "PowerShell"):
                                kind = classify(inp.get("command", ""))
                                if kind:
                                    pending[block["id"]] = kind
                            elif name == "Read" and "/design/" in inp.get("file_path", "").replace("\\", "/"):
                                pending[block["id"]] = "Read design file"
            elif msg.get("role") == "user" and isinstance(content, list):
                results = [b for b in content if isinstance(b, dict) and b.get("type") == "tool_result"]
                others = [b for b in content if isinstance(b, dict) and b.get("type") != "tool_result"]
                if len(results) == 1 and not others and prev_usage and results[0].get("tool_use_id") in pending:
                    nbytes = len(text_of(results[0].get("content")).encode("utf-8"))
                    waiting = (pending.pop(results[0]["tool_use_id"]), nbytes, prev_usage)
                else:
                    waiting = None
    ratios = sorted(s["bytes"] / s["tokens"] for s in samples if s["tokens"] >= 200)
    summary = {}
    if ratios:
        summary = {"samples_over_200_tokens": len(ratios), "bytes_per_token_min": round(ratios[0], 2),
                   "bytes_per_token_p10": round(ratios[len(ratios) // 10], 2),
                   "bytes_per_token_median": round(ratios[len(ratios) // 2], 2),
                   "bytes_per_token_p90": round(ratios[len(ratios) * 9 // 10], 2),
                   "bytes_per_token_max": round(ratios[-1], 2)}
    return {"summary": summary, "samples": samples}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("static")
    s.add_argument("--root", type=Path, default=Path("."))
    t = sub.add_parser("sessions")
    t.add_argument("--dir", type=Path, required=True)
    c = sub.add_parser("calibrate")
    c.add_argument("--dir", type=Path, required=True)
    args = ap.parse_args()
    if args.mode == "static":
        data = static(args.root.resolve())
    elif args.mode == "sessions":
        data = sessions(args.dir)
    else:
        data = calibrate(args.dir)
    json.dump(data, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
