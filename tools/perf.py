#!/usr/bin/env python
# Copyright 2026 DiamondQ Consulting Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Performance tracking for dq-design (TC-D85). A development tool, not part of a release.

    python tools/perf.py generate --items 1000 --seed 1 --out <new folder>

`generate` builds a throwaway git repository of a stated number of design items with a realistic mix (TC-D85, TC-I72):
decisions of every status that cite each other, questions, research topics, implementation items of every status that
block and depend on each other, changes that spawn items and decisions, and source and test files that cite ids. The
same seed gives the same files. The repository passes `dq-design build --strict` with no problems.

The items are decisions, questions, research topics, changes and implementation items together: the number stated is
their total. The sizes the baseline uses are 100, 1000 and 5000 (the `baseline` and `compare` subcommands come with
TC-I74).
"""
import argparse
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")

# The share of the items that each kind makes up; the implementation items take what is left.
SHARE_DECISIONS = 0.40
SHARE_QUESTIONS = 0.08
SHARE_RESEARCH = 0.04
SHARE_CHANGES = 0.10
MIN_ITEMS = 20
MAX_SUBSYSTEMS = 48
ITEMS_PER_SUBSYSTEM = 40
LAYERS = "ABCDEF"

WORDS = ("reads writes parses renders checks builds names orders ranks lists counts merges splits keeps drops marks "
         "finds opens closes starts stops sorts joins files folders items status scope layer subsystem baseline "
         "summary overview report finding option setting path index table section heading link anchor").split()


class Sub:
    """One generated subsystem: its prefix, folder and the items it holds."""

    def __init__(self, number, layer, letter, name):
        self.layer = layer
        self.prefix = layer + letter
        self.name = name
        self.folder = "layer-%s/%s" % (layer.lower(), name)
        self.number = number
        self.decisions = []  # [status, text, extra]; the number is the position + 1
        self.questions = []
        self.research = []
        self.items = []  # dicts, see _plan_items

    def did(self, n):
        return "%s-D%d" % (self.prefix, n)

    def iid(self, n):
        return "%s-I%d" % (self.prefix, n)


def _phrase(rng, count=5):
    return " ".join(rng.choice(WORDS) for _ in range(count))


def _split(total, parts):
    """total divided into parts, the remainder going to the first ones."""
    base, rest = divmod(total, parts)
    return [base + (1 if i < rest else 0) for i in range(parts)]


def _date(n):
    return "2026-%02d-%02d" % (1 + (n // 28) % 12, 1 + n % 28)


def _plan(items, rng):
    """The subsystems with every decision, question, research topic and implementation item decided."""
    count = max(2, min(MAX_SUBSYSTEMS, items // ITEMS_PER_SUBSYSTEM))
    n_dec = int(items * SHARE_DECISIONS)
    n_que = int(items * SHARE_QUESTIONS)
    n_res = int(items * SHARE_RESEARCH)
    n_chg = int(items * SHARE_CHANGES)
    n_imp = items - n_dec - n_que - n_res - n_chg
    subs = []
    per_layer = -(-count // len(LAYERS))
    for k in range(count):
        layer = LAYERS[k // per_layer]
        letter = chr(ord("A") + k % per_layer)
        subs.append(Sub(k + 1, layer, letter, "sub-%s%s" % (layer.lower(), letter.lower())))
    for sub, nd, nq, nr, ni in zip(subs, _split(n_dec, count), _split(n_que, count), _split(n_res, count),
                                   _split(n_imp, count)):
        _plan_decisions(sub, max(nd, 1), rng)
        _plan_design(sub, nq, nr, rng)
        _plan_items(sub, max(ni, 1), rng)
    return subs, n_chg


def _plan_decisions(sub, count, rng):
    """Approved, proposed and superseded decisions; the first is approved, so that something can supersede and cover."""
    approved = [0]
    for n in range(count):
        if n == 0:
            status = "approved"
        else:
            roll = rng.random()
            status = "approved" if roll < 0.70 else "proposed" if roll < 0.85 else "superseded"
        if status == "approved" and n:
            approved.append(n)
        sub.decisions.append({"status": status, "text": _phrase(rng, 7), "by": None, "cites": []})
    for n, dec in enumerate(sub.decisions):
        if dec["status"] == "superseded":
            dec["by"] = rng.choice(approved)
        elif n:  # a decision cites earlier approved ones of its own subsystem
            earlier = [a for a in approved if a < n]
            if earlier and rng.random() < 0.5:
                dec["cites"] = sorted({rng.choice(earlier) for _ in range(rng.randint(1, 2))})
    sub.approved = approved


def _plan_design(sub, n_questions, n_research, rng):
    for n in range(n_questions):
        roll = rng.random()
        kind = "open" if roll < 0.40 else "settled" if roll < 0.80 else "deferred" if roll < 0.90 else "dropped"
        sub.questions.append({"status": kind, "text": _phrase(rng, 6), "by": rng.choice(sub.approved)})
    for n in range(n_research):
        roll = rng.random()
        sub.research.append({"status": "done" if roll < 0.5 else "todo" if roll < 0.85 else "deferred",
                             "text": _phrase(rng, 4)})


def _plan_items(sub, count, rng):
    """Implementation items: each approved decision is covered by a first item that is not dropped."""
    for n in range(count):
        roll = rng.random()
        status = ("done" if roll < 0.40 else "in progress" if roll < 0.50 else "todo" if roll < 0.75
                  else "blocked" if roll < 0.90 else "dropped")
        if n < len(sub.approved) and status == "dropped":
            status = "todo"
        covers = sub.approved[n % len(sub.approved)]
        sub.items.append({"status": status, "text": _phrase(rng, 6), "covers": covers, "deps": [], "blocked": []})
    unfinished = []  # numbers (0-based) of earlier items that are neither done nor dropped
    done = []
    for n, item in enumerate(sub.items):
        if item["status"] == "blocked":
            if unfinished:
                item["blocked"] = sorted({rng.choice(unfinished) for _ in range(rng.randint(1, 2))})
            else:
                open_q = [q for q in range(len(sub.questions)) if sub.questions[q]["status"] == "open"]
                if open_q:
                    item["blocked_q"] = [rng.choice(open_q)]
                else:
                    item["status"] = "todo"
        if done and item["status"] != "dropped" and rng.random() < 0.4:
            item["deps"] = sorted({rng.choice(done) for _ in range(rng.randint(1, 2))})
        if item["status"] == "done":
            done.append(n)
        elif item["status"] in ("todo", "in progress", "blocked"):
            unfinished.append(n)


def _test_name(sub, decision_number):
    return "%s_d%d" % (sub.prefix.lower(), decision_number + 1)


def _design_text(sub, rng_unused=None):
    out = ["# %s" % sub.name, "", "*Depends on:* nothing.", "*Used by:* nothing.", "", "## Decisions", ""]
    for n, dec in enumerate(sub.decisions):
        ident = sub.did(n + 1)
        if dec["status"] == "approved":
            tag = "*(approved %s)*" % _date(n + sub.number)
        elif dec["status"] == "proposed":
            tag = "*(proposed)*"
        else:
            tag = "*(superseded by %s)*" % sub.did(dec["by"] + 1)
        cite = ""
        if dec["cites"]:
            cite = " It follows %s." % ", ".join(sub.did(c + 1) for c in dec["cites"])
        out.append("- **%s** %s The tool %s.%s" % (ident, tag, dec["text"], cite))
    out += ["", "## Questions", ""]
    for n, que in enumerate(sub.questions):
        if que["status"] == "settled":
            tag = "*(settled by %s)*" % sub.did(que["by"] + 1)
        else:
            tag = "*(%s)*" % que["status"]
        out.append("- **%s-Q%d** %s How does it %s?" % (sub.prefix, n + 1, tag, que["text"]))
    out += ["", "## Research", ""]
    for n, res in enumerate(sub.research):
        ident = "%s-R%d" % (sub.prefix, n + 1)
        if res["status"] == "done":
            tag = "*(done: research/%s-topic.md)*" % ident
        else:
            tag = "*(%s)*" % res["status"]
        out.append("- **%s** %s Survey of %s." % (ident, tag, res["text"]))
    return "\n".join(out) + "\n"


def _impl_text(sub, spawned_note=None):
    statuses = [i["status"] for i in sub.items]
    live = [s for s in statuses if s != "dropped"]
    if live and all(s == "done" for s in live):
        header = "done"
    elif any(s in ("done", "in progress") for s in statuses):
        header = "in progress"
    else:
        header = "todo"
    out = ["# %s: implementation" % sub.name, "",
           "*Subsystem `%s` (%s). Design: `design.md`. Implementation item IDs are `%s-I<n>`.*"
           % (sub.prefix, sub.name, sub.prefix), "", "*Status:* %s  (as of 2026-12-01)" % header, "",
           "## Seams", "", "- *Needs:* nothing.", "- *Offers:* nothing.", "", "## Items", ""]
    for n, item in enumerate(sub.items):
        ident = sub.iid(n + 1)
        blockers = [sub.iid(b + 1) for b in item["blocked"]] + ["%s-Q%d" % (sub.prefix, q + 1)
                                                                  for q in item.get("blocked_q", [])]
        code, test = _paths(sub, n)
        out += ["### %s %s" % (ident, item["text"].capitalize()), "",
                "Summary: %s Status: %s Blocked By: %s Desc: The tool %s." % (
                    ident, item["status"], ", ".join(blockers), item["text"]), "",
                "- *Covers:* `%s`" % sub.did(item["covers"] + 1),
                "- *Deliverables:*",
                "  - Code: `%s`" % code,
                "  - Unit tests: `%s` (`%s_*`)" % (test, _test_name(sub, item["covers"])),
                "  - Api: rustdoc.", "  - End-to-end: none, pure logic.", "  - Manual: none: internal",
                "- *Done when:*", "  - It works.",
                "- *Implementation Item Dependencies:* %s" % (
                    ", ".join("`%s`" % sub.iid(d + 1) for d in item["deps"]) or "nothing")]
        if item["status"] == "done":
            out.append("- *Evidence:* `%s`, `%s` (1 test)." % (code, test))
        elif item["status"] == "dropped":
            out.append("- *Evidence:* Dropped: no longer needed.")
        else:
            out.append("- *Evidence:*")
        out.append("")
    out += ["## Coverage", "", "| Decision | Item | Test names |", "|---|---|---|"]
    for n, dec in enumerate(sub.decisions):
        if dec["status"] == "superseded":
            continue
        items = [sub.iid(i + 1) for i, it in enumerate(sub.items) if it["covers"] == n]
        if dec["status"] == "approved" and items:
            out.append("| `%s` | %s | `%s_*` |" % (sub.did(n + 1), ", ".join("`%s`" % i for i in items),
                                                   _test_name(sub, n)))
        else:
            out.append("| `%s` | none | no code: %s |" % (sub.did(n + 1), dec["status"]))
    return "\n".join(out) + "\n"


def _paths(sub, n):
    base = "%s/%s-i%d" % (sub.name, sub.prefix.lower(), n + 1)
    return "src/%s.rs" % base, "tests/%s.rs" % base


def _write(root, files, path, text):
    files[path] = text


def _changes(subs, count, rng, files):
    """Changes: open and rejected ones spawn nothing, accepted ones spawn anything, done ones only finished things."""
    for number in range(1, count + 1):
        sub = subs[(number - 1) % len(subs)]
        roll = rng.random()
        status = "open" if roll < 0.20 else "rejected" if roll < 0.25 else "accepted" if roll < 0.60 else "done"
        spawned, finished = [], True
        if status in ("accepted", "done"):
            pool = []
            for i, it in enumerate(sub.items):
                if it["status"] != "dropped" and not it.get("spawned"):
                    pool.append((sub.iid(i + 1), it, it["status"] == "done"))
            for d, dec in enumerate(sub.decisions):
                if dec["status"] in ("approved", "proposed") and not dec.get("spawned"):
                    pool.append((sub.did(d + 1), dec, dec["status"] == "approved"))
            if status == "done":
                pool = [p for p in pool if p[2]]
            rng.shuffle(pool)
            for ident, obj, ok in pool[:rng.randint(1, 3)]:
                obj["spawned"] = True
                spawned.append(ident)
                finished = finished and ok
            if not spawned:
                status = "open"
        outcome = ""
        if status == "done":
            outcome = "Done (`%s`)." % spawned[0]
        elif status == "rejected":
            outcome = "Nobody needs it."
        ident = "P-C%d" % number
        text = "\n".join([
            "# %s Change %d" % (ident, number), "",
            "Summary: %s Status: %s Scope: %s Desc: The tool %s." % (ident, status, sub.prefix, _phrase(rng, 5)), "",
            "- *Created:* %s" % _date(number),
            "- *Spawned:* %s" % ", ".join("`%s`" % s for s in spawned),
            "- *Outcome:* %s" % outcome, "",
            "Someone asked for this.", "",
            "## Questions to settle when accepted", "", "None.", ""])
        files["design/changes/2026/%s-change-%d.md" % (ident, number)] = text


def _sources(subs, rng, files):
    """A source file and a test file for each done item, citing its decision and sometimes an earlier approved one."""
    for sub in subs:
        for n, item in enumerate(sub.items):
            if item["status"] not in ("done", "in progress"):
                continue
            code, test = _paths(sub, n)
            ids = [sub.did(item["covers"] + 1)]
            other = [a for a in sub.approved if a != item["covers"]]
            if other and rng.random() < 0.5:
                ids.append(sub.did(rng.choice(other) + 1))
            files[code] = "// %s\npub fn item_%d() {}\n" % (", ".join(ids), n + 1)
            if item["status"] == "done":
                files[test] = "// %s\n#[test]\nfn %s_works() {}\n" % (ids[0], _test_name(sub, item["covers"]))


def _readme(subs):
    out = ["# Generated design", "", "A repository made by tools/perf.py, for timing the tool.", ""]
    for layer in LAYERS:
        mine = [s for s in subs if s.layer == layer]
        if not mine:
            continue
        out += ["## %s: Layer %s" % (layer, layer), "", "| Prefix | Name | Folder |", "|---|---|---|"]
        for s in mine:
            out.append("| `%s-` | %s | `%s/` |" % (s.prefix, s.name, s.folder))
        out.append("")
    return "\n".join(out)


def build_files(items, seed):
    """The files of a generated repository, as {relative path: text}; the same for one (items, seed)."""
    if items < MIN_ITEMS:
        raise ValueError("at least %d items" % MIN_ITEMS)
    rng = random.Random(seed)
    subs, n_changes = _plan(items, rng)
    files = {"design/README.md": _readme(subs), "dq-design.toml": "schema = 1\n"}
    _changes(subs, n_changes, rng, files)
    _sources(subs, rng, files)
    for sub in subs:
        files["design/%s/design.md" % sub.folder] = _design_text(sub)
        files["design/%s/implementation.md" % sub.folder] = _impl_text(sub)
        for n, res in enumerate(sub.research):
            if res["status"] == "done":
                ident = "%s-R%d" % (sub.prefix, n + 1)
                files["design/%s/research/%s-topic.md" % (sub.folder, ident)] = "# %s Findings\n" % ident
    return files


def _git(cwd, *args):
    cmd = ["git", "-c", "user.name=perf", "-c", "user.email=perf@example.com", "-c", "commit.gpgsign=false", *args]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), r.stderr))


def generate(out, items, seed, build=True):
    """Writes the repository into the folder `out` (new or empty), commits it, and returns the folder."""
    files = build_files(items, seed)
    if os.path.isdir(out) and os.listdir(out):
        raise ValueError("%s is not empty" % out)
    for path, text in files.items():
        full = os.path.join(out, *path.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    _git(out, "init", "-q")
    _git(out, "add", "-A")
    _git(out, "commit", "-q", "-m", "generated")
    if build:
        # The overview pages are generated, and a clean tree has them current.
        env = dict(os.environ, PYTHONPATH=SRC)
        html = os.path.join(tempfile.mkdtemp(prefix="perf-html-"), "status.html")
        r = subprocess.run([sys.executable, "-m", "dq_design", "build", "--root", out, "-o", html],
                           capture_output=True, text=True, encoding="utf-8", env=env)
        if r.returncode != 0:
            raise RuntimeError("build failed: %s%s" % (r.stdout, r.stderr))
        _git(out, "add", "-A")
        _git(out, "commit", "-q", "-m", "status")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog="perf.py", description="Performance tracking for dq-design (TC-D85).")
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="build a throwaway git repository of a stated number of design items",
                         description="Builds a git repository of ITEMS design items (decisions, questions, research "
                                     "topics, changes and implementation items together) with a realistic mix. "
                                     "The same seed gives the same files; `build --strict` on it reports nothing.")
    gen.add_argument("--items", type=int, default=1000, help="number of items (at least %d; default 1000)" % MIN_ITEMS)
    gen.add_argument("--seed", type=int, default=1, help="seed of the random mix (default 1)")
    gen.add_argument("--out", help="a new or empty folder (default: a new temporary folder)")
    args = parser.parse_args(argv)
    if args.command == "generate":
        out = args.out or tempfile.mkdtemp(prefix="dq-perf-%d-" % args.items)
        try:
            print(generate(out, args.items, args.seed))
        except ValueError as exc:
            parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
