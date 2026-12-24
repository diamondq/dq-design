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
"""`dq-design consolidate <id>`: repoint the citations of the decisions that the decision `<id>` supersedes (TC-D110).

The AI runs it by hand after the user has approved `<id>` and `dq-design archive` has run. In the design tree and in the
sources, each citation of a decision named by the `supersedes` clause of `<id>` becomes a citation of `<id>`. It leaves
alone the tags, the text of `<id>` itself, the text of a superseded decision, `archive.md`, the files under the history
folder (and the change and goal files, which record history) and a citation inside a history sentence (the sentences the
`cites-superseded` check also excuses). An approved decision whose citation changed gains `; revised <today>` in its tag,
which the approval guard accepts as a revision (CX-D24). A second run finds nothing to change.
"""
import datetime
import glob
import os
import re

from . import languages
from .archive_move import _blocks, design_files
from .checks.approval import TAG_RE
from .checks.source import HISTORY_WORDS, sentence_at
from .grammar import ARCHIVE_FILE
from .model.docs import change_files, goal_files, read_tag_line
from .tag_grammar import ItemTag

SEPARATOR = re.compile(r"\s*,\s*|\s+and\s+")


class ConsolidateError(Exception):
    """A decision that cannot be consolidated (unknown, not approved, no `supersedes` clause)."""


def superseded_by(grammar, ident):
    """The decisions that the `supersedes` clause of the approved decision `ident` names, in the order written."""
    if not grammar.decision_id_re.fullmatch(ident):
        raise ConsolidateError("%s is not a decision id" % ident)
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for found, word, start, _end in _blocks(lines, grammar):
            if found != ident:
                continue
            if word != "approved":
                raise ConsolidateError("%s is %s, not approved; only an approved decision is consolidated"
                                       % (ident, word or "untagged"))
            read = read_tag_line(lines[start])
            clause = read.clauses.get("supersedes", "") if isinstance(read, ItemTag) else ""
            old = list(dict.fromkeys(grammar.decision_id_re.findall(clause)))
            if not old:
                raise ConsolidateError("%s has no `supersedes` clause in its tag; there is nothing to repoint" % ident)
            return old
    raise ConsolidateError("%s is not a decision of this project" % ident)


def repoint_line(line, grammar, old, new):
    """(new line, [old ids replaced]) for one line. A run of old ids separated by `, ` or ` and ` becomes one `new`."""
    defined = grammar.def_re.match(line)
    tag = TAG_RE.search(line) if defined else None
    eligible = []
    for m in grammar.id_re.finditer(line):
        ident = "%s-%s%s" % m.groups()
        if ident not in old or (defined and m.start() == defined.start(1)):
            continue
        if tag and tag.start() <= m.start() < tag.end():
            continue
        if HISTORY_WORDS.search(sentence_at(line, m.start())):
            continue
        eligible.append((m, ident))
    if not eligible:
        return line, []
    runs = [[eligible[0]]]
    for item in eligible[1:]:
        prev = runs[-1][-1][0]
        if SEPARATOR.fullmatch(line[prev.end():item[0].start()]):
            runs[-1].append(item)
        else:
            runs.append([item])
    out = line
    for run in reversed(runs):
        out = out[:run[0][0].start()] + new + out[run[-1][0].end():]
    return out, [ident for run in runs for _m, ident in run]


def _read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _write(path, text):
    with open(path, "wb") as fh:
        fh.write(text.encode("utf-8"))


def _doc_files(grammar):
    """The markdown files of the design tree that are rewritten."""
    docs, cfg = grammar.docs, grammar.cfg
    skip = {os.path.normcase(os.path.abspath(p)) for p in list(change_files(grammar)) + list(goal_files(grammar))}
    out = []
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, docs).replace("\\", "/")
        if rel in grammar.top_level or "/%s/" % cfg.history_dir in "/" + rel or os.path.basename(path) == ARCHIVE_FILE:
            continue
        if os.path.normcase(os.path.abspath(path)) in skip:
            continue
        out.append(path)
    return out


def _source_files(grammar):
    cfg = grammar.cfg
    adapters = languages.by_extension(cfg.languages)
    out = []
    for top in cfg.source_roots:
        for root, dirs, files in os.walk(os.path.join(grammar.repo, top)):
            dirs[:] = [d for d in dirs if d not in cfg.skip_dirs]
            out.extend(os.path.join(root, f) for f in sorted(files) if os.path.splitext(f)[1] in adapters)
    return out


def _mark_revised(line, ident, today):
    """The first line of an approved decision with `; revised <today>` added to its tag."""
    pattern = r"^(\s*-\s+\*\*%s\*\*\s*\*\([^)]*)\)\*" % re.escape(ident)
    return re.sub(pattern, lambda m: "%s; revised %s)*" % (m.group(1), today.isoformat()), line, count=1)


def consolidate_file(path, grammar, old, new, today, is_design):
    """Repoints one file. Returns ([(line number, old id)], [approved decisions revised]); writes only when it changed."""
    text = _read(path)
    if text is None:
        return [], []
    lines = text.split("\n")
    blocks = _blocks([l.rstrip("\r") for l in lines], grammar) if is_design else []
    protected = set()
    for ident, word, start, end in blocks:
        if ident == new or word == "superseded":
            protected.update(range(start, end))
    changes, touched = [], set()
    for n, line in enumerate(lines):
        if n in protected:
            continue
        fixed, replaced = repoint_line(line, grammar, old, new)
        if replaced:
            lines[n] = fixed
            changes.extend((n + 1, ident) for ident in replaced)
            touched.add(n)
    revised = []
    for ident, word, start, end in blocks:
        if word == "approved" and ident != new and any(start <= n < end for n in touched):
            lines[start] = _mark_revised(lines[start], ident, today)
            revised.append(ident)
    if changes:
        _write(path, "\n".join(lines))
    return changes, revised


def run(grammar, ident, today=None):
    """`dq-design consolidate <id>`: prints each change as file, line, old id and new id. Exit code 0, or 2 on an error."""
    today = today or datetime.date.today()
    try:
        old = superseded_by(grammar, ident)
    except ConsolidateError as e:
        print("error: %s" % e)
        return 2
    designs = {os.path.normcase(os.path.abspath(p)) for p in design_files(grammar)}
    total, files = 0, 0
    for path in _doc_files(grammar) + _source_files(grammar):
        is_design = os.path.normcase(os.path.abspath(path)) in designs
        changes, revised = consolidate_file(path, grammar, old, ident, today, is_design)
        for n, was in changes:
            print("%s:%d: %s -> %s" % (grammar.rel(path), n, was, ident))
        for r in revised:
            print("%s: %s is approved; its tag gains `revised %s`" % (grammar.rel(path), r, today.isoformat()))
        total += len(changes)
        files += bool(changes)
    print("%d citation%s repointed to %s in %d file%s" % (total, "" if total == 1 else "s", ident, files,
                                                          "" if files == 1 else "s"))
    return 0
