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
"""`dq-design migrate tags`: rewrite a project's design files from the old tag spellings to the new grammar (TC-D89).

A dry run prints each edit as a diff and changes nothing; `--write` applies them. The pure rewrite of one line is in
`tag_grammar.py` (MI-I20); this module is the walk over the files, the `modified by` that each decision named by an old
`extends` or `adds to` gains, the diffs, the refusal over uncommitted changes and the list of the lines it leaves alone.
"""
import difflib
import glob
import os
import re
import sys

from . import change_grammar, git, item_grammar, tag_grammar
from .model import docs

_ITEM_HEAD = re.compile(r"^[ ]*-[ ]\*\*(?P<id>[A-Z]{2,3}-(?P<kind>[DQR])\d+)\*\*")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_CHANGE_QUESTION = re.compile(r"^(?P<lead>\s{0,3}\d+[.)]\s+)")  # the tag after it is found by `tag_grammar.find_tag`


class Plan:
    """What the migration would do: `files` maps a repo-relative path to (absolute path, old text, new text), `left` lists
    (path, line, id, reason) for every line it cannot rewrite."""

    def __init__(self):
        self.files = {}
        self.left = []


def _split(text):
    """The lines of a text without their line ends, and the line end of each (so that CRLF files keep theirs)."""
    parts = text.split("\n")
    body = parts[:-1] if parts[-1] == "" else parts
    ends = ["\n"] * len(body)
    lines = []
    for i, line in enumerate(body):
        if line.endswith("\r"):
            line, ends[i] = line[:-1], "\r\n"
        lines.append(line)
    return lines, ends


def _join(lines, ends, no_final_newline):
    out = "".join(l + e for l, e in zip(lines, ends))
    if no_final_newline and out.endswith("\n"):
        out = out[:-2] if out.endswith("\r\n") else out[:-1]
    return out


def design_files(grammar):
    """Every markdown file the tool registers: the design files, the files under `history/` and the change files. The
    files at the top of the docs folder (README, the generated pages) and the implementation files hold no design record item tags."""
    paths = []
    for path in sorted(glob.glob(os.path.join(grammar.docs, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, grammar.docs).replace("\\", "/")
        if rel in grammar.top_level or os.path.basename(path) == grammar.cfg.implementation_file:
            continue
        paths.append(path)
    return paths


def impl_files(grammar):
    """Every implementation file outside the history folder."""
    paths = []
    for path in sorted(glob.glob(os.path.join(grammar.docs, "**", grammar.cfg.implementation_file), recursive=True)):
        rel = os.path.relpath(path, grammar.docs).replace("\\", "/")
        if "/%s/" % grammar.cfg.history_dir in "/" + rel:
            continue
        paths.append(path)
    return paths


def plan(grammar):
    """Read every file and work out the edits (TC-D89 (2)) and the lines left alone (TC-D89 (3)). Writes nothing."""
    result = Plan()
    changes = docs.changes_folder(grammar)
    goals = os.path.join(grammar.docs, *grammar.cfg.goals_folder.split("/"))
    grammar_files = []  # (rel, "change" or "goal") of the files MI-D43 reads
    state = {}  # rel -> [path, old text, lines, ends, no_final_newline]
    heads = {}  # decision id -> (rel, index of its line)
    pending = []  # (base id, id that names it, rel, line number of the one that names it)
    for path in design_files(grammar):
        rel = grammar.rel(path)
        try:
            with open(path, encoding="utf-8", newline="") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as e:
            result.left.append((rel, 0, "", "the file cannot be read as UTF-8 (%s)" % e))
            continue
        lines, ends = _split(text)
        no_final = bool(text) and not text.endswith("\n")
        history = "/%s/" % grammar.cfg.history_dir in "/" + os.path.relpath(path, grammar.docs).replace("\\", "/")
        in_changes = os.path.normcase(path).startswith(os.path.normcase(changes) + os.sep)
        in_goals = os.path.normcase(path).startswith(os.path.normcase(goals) + os.sep)
        if (in_changes or in_goals) and os.path.basename(path).lower() != "readme.md":
            grammar_files.append((rel, "change" if in_changes else "goal"))
        state[rel] = [path, text, lines, ends, no_final]
        fence = None
        in_questions = False
        for i, line in enumerate(lines):
            f = _FENCE.match(line)
            if f:
                fence = None if fence == f.group(1)[0] else (fence or f.group(1)[0])
                continue
            if fence:
                continue
            if in_goals:
                summary = tag_grammar.rewrite_change_summary(line, "goal")
                if summary is not None:
                    lines[i] = summary  # MI-D43 (7): one space between the parts
                continue
            if in_changes:
                summary = tag_grammar.rewrite_change_summary(line)
                if summary is not None:
                    lines[i] = summary  # MI-D43 (7): the old spellings of the status and one space between the parts
                    continue
                if docs.QUESTIONS_HEAD_RE.match(line):
                    in_questions = True
                elif line.startswith("## "):
                    in_questions = False
                if in_questions:
                    m = _CHANGE_QUESTION.match(line)
                    span = tag_grammar.find_tag(line, m.end()) if m else None
                    if span is not None and span.inner.startswith("settled by "):
                        r = tag_grammar.rewrite_tag(span.inner, "change-question")
                        if r is not None:
                            lines[i] = "%s*(%s)*%s" % (m.group("lead"), r[0], line[span.end:])
                    continue
            head = _ITEM_HEAD.match(line)
            if head is None:
                continue
            rewritten = tag_grammar.rewrite_line(line)
            if rewritten is not None:
                lines[i] = line = rewritten.line
                for base in rewritten.modified_ids:
                    pending.append((base, head.group("id"), rel, i + 1))
            if head.group("kind") == "D":
                heads[head.group("id")] = (rel, i)
            read = tag_grammar.read_item_line(line)
            if isinstance(read, tag_grammar.Malformed):
                if history and read.rule != "tag-malformed":
                    continue  # TC-D89 (4): a preserved design record item may have no tag at all
                result.left.append((rel, i + 1, read.id or head.group("id"), "; ".join(read.reasons)))
    impl_rels = []
    for path in impl_files(grammar):  # MI-D44 (5): the Summary line and the ids fields of an implementation item
        rel = grammar.rel(path)
        try:
            with open(path, encoding="utf-8", newline="") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as e:
            result.left.append((rel, 0, "", "the file cannot be read as UTF-8 (%s)" % e))
            continue
        lines, ends = _split(text)
        state[rel] = [path, text, lines, ends, bool(text) and not text.endswith("\n")]
        impl_rels.append(rel)
        fence = None
        for i, line in enumerate(lines):
            f = _FENCE.match(line)
            if f:
                fence = None if fence == f.group(1)[0] else (fence or f.group(1)[0])
                continue
            if fence:
                continue
            new = (item_grammar.rewrite_summary(line, grammar.cfg.prefix, grammar.cfg.project_prefix)
                   or item_grammar.rewrite_field(line, grammar.cfg.prefix, grammar.cfg.project_prefix))
            if new is not None:
                lines[i] = new
    for base, by, rel, lineno in pending:
        where = heads.get(base)
        if where is None:
            result.left.append((rel, lineno, by, "it modifies %s, which is not a decision in this tree, so no `modified by %s` "
                                "is written" % (base, by)))
            continue
        brel, bi = where
        old = state[brel][2][bi]
        new = tag_grammar.add_modified_by(old, by)
        if new is None:
            result.left.append((rel, lineno, by, "it modifies %s, which is not approved, so it takes no `modified by %s` "
                                "(MI-D38 (2))" % (base, by)))
            continue
        state[brel][2][bi] = new
    for rel, kind in grammar_files:  # MI-D43 (7): every other rejected line is listed for a person
        for p in change_grammar.read_file(kind, state[rel][2], grammar.cfg.project_prefix).problems:
            result.left.append((rel, p.line, p.id, "; ".join(p.reasons)))
    for rel in impl_rels:  # every other rejected line of an implementation item is listed for a person
        read = item_grammar.read_file(state[rel][2], grammar.cfg.prefix, grammar.cfg.project_prefix)
        for p in read.strays + [q for it in read.items for q in it.problems]:
            result.left.append((rel, p.line, p.id, "; ".join(p.reasons)))
    for rel, (path, text, lines, ends, no_final) in state.items():
        new_text = _join(lines, ends, no_final)
        if new_text != text:
            result.files[rel] = (path, text, new_text)
    result.left.sort(key=lambda x: (x[0], x[1]))
    return result


def _diff(rel, old, new):
    a, b = old.splitlines(keepends=True), new.splitlines(keepends=True)
    lines = list(difflib.unified_diff(a, b, "a/" + rel, "b/" + rel, n=0))
    return "".join(l if l.endswith("\n") else l + "\n" for l in lines)


def write_plan(result):
    """Write the new text of every file of the plan (the command with `--write`, and the Migration Step
    `tag-spellings`, TC-D147)."""
    for rel in sorted(result.files):
        path, old, new = result.files[rel]
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new)


def uncommitted(grammar, rels):
    """The files among `rels` with uncommitted changes (modified, staged or untracked), or None when git cannot say."""
    out = git.run_git(grammar.repo, "status", "--porcelain", "--", *rels)
    if out is None:
        return None
    return [l[3:].strip().strip('"') for l in out.splitlines() if l.strip()]


def run(grammar, write, out=None, err=None):
    """The command. Exit 0 when it printed the diffs (or `nothing to migrate`) or wrote them, 2 when `--write` was
    refused or the files could not be written."""
    out = out or sys.stdout
    err = err or sys.stderr
    result = plan(grammar)
    if not result.files:
        print("nothing to migrate", file=out)
        _print_left(result, out)
        return 0
    if write:
        dirty = uncommitted(grammar, sorted(result.files))
        if dirty is None:
            print("error: cannot read the git status, so --write cannot tell whether the files it would touch have "
                  "uncommitted changes", file=err)
            return 2
        if dirty:
            print("error: refusing to --write: uncommitted changes to files the migration would touch (%s); commit or "
                  "stash them first, so that the diff of the migration commit is the migration (TC-D89 (1))"
                  % ", ".join(dirty), file=err)
            return 2
    for rel in sorted(result.files):
        path, old, new = result.files[rel]
        if not write:
            out.write(_diff(rel, old, new))
    if write:
        write_plan(result)
    changed = sum(1 for _, (_, old, new) in result.files.items()
                  for a, b in zip(old.splitlines(), new.splitlines()) if a != b)
    print("%s %d line(s) in %d file(s)%s" % ("rewrote" if write else "would rewrite", changed, len(result.files),
                                              "" if write else "; run with --write to apply"), file=out)
    _print_left(result, out)
    return 0


def _print_left(result, out):
    if not result.left:
        return
    print("%d line(s) the migration cannot rewrite and leaves for a person to fix or to baseline:" % len(result.left),
          file=out)
    for rel, line, ident, reason in result.left:
        print("  %s:%d: %s: %s" % (rel, line, ident or "-", reason), file=out)
