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
alone the tags (but for the `see` clause, TC-D111), the text of `<id>` itself, the text of a superseded decision,
`archive.md`, the files under the history folder (and the change and goal files and the research findings files, which
record history) and a citation inside a history sentence (the sentences the `cites-superseded` check also excuses). An approved decision whose citation changed gains `; revised <today>` in its tag,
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

RESEARCH_DIR = "research"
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


def _see_spans(line, tag):
    """[(start, end)] of the text of each `see` clause in the tag match `tag` of `line`."""
    out, pos = [], tag.start() + 2
    for clause in line[pos:tag.end() - 2].split("; "):
        if clause.startswith("see "):
            out.append((pos + 4, pos + len(clause)))
        pos += len(clause) + 2
    return out


def repoint_line(line, grammar, old, new):
    """(new line, [old ids replaced]) for one line. A run of old ids separated by `, ` or ` and ` becomes one `new`."""
    defined = grammar.def_re.match(line)
    tag = TAG_RE.search(line) if defined else None
    see = _see_spans(line, tag) if tag else []
    eligible = []
    for m in grammar.id_re.finditer(line):
        ident = "%s-%s%s" % m.groups()
        if ident not in old or (defined and m.start() == defined.start(1)):
            continue
        if tag and tag.start() <= m.start() < tag.end():
            if any(a <= m.start() < b for a, b in see):  # TC-D111 (1): the `see` clause is repointed, the others are not
                eligible.append((m, ident))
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
        if RESEARCH_DIR in rel.split("/")[:-1]:  # the findings files record history (TC-D111 (2))
            continue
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


def spelling(ident):
    """The lower-case spelling of an id that test names carry: `TC-D108` -> `tc_d108`."""
    return ident.lower().replace("-", "_")


def name_pattern(old):
    """The test names that carry the spelling of an old id, with or without the `test_` prefix: groups are (lead, id
    spelling, rest of the name). The rest is empty for a wildcard such as `tc_d108_*`."""
    spellings = "|".join(re.escape(spelling(i)) for i in old)
    return re.compile(r"(?<!\w)((?:test_)?)(%s)(?=_)(\w*)" % spellings)


def rename_names(line, pattern, new, skip):
    """(new line, [(old name, new name)], [old names skipped]) for one line: a test name carrying an old spelling takes the
    spelling of `new`, unless it is in `skip` (the names that collide)."""
    renamed, left = [], []

    def swap(m):
        was = m.group(0)
        if was in skip:
            left.append(was)
            return was
        now = m.group(1) + spelling(new) + m.group(3)
        renamed.append((was, now))
        return now

    return pattern.sub(swap, line), renamed, left


def repeated_rows(path, grammar, new):
    """The coverage rows and `Covers:` fields of a design file that hold `new` more than once: [(line number, text)]."""
    text = _read(path)
    if text is None:
        return []
    lines = text.split("\n")
    out, rows = [], []
    for n, line in enumerate(lines, 1):
        row = grammar.cov_row_re.match(line.rstrip("\r"))
        if row and row.group(1) == new:
            rows.append((n, line.strip()))
        elif re.search(r"\bCovers:", line) and sum(1 for m in grammar.id_re.finditer(line)
                                                  if "%s-%s%s" % m.groups() == new) > 1:
            out.append((n, line.strip()))
    if len(rows) > 1:
        out = rows + out
    return sorted(out)


def consolidate_file(path, grammar, old, new, today, is_design, pattern=None, collided=None, is_source=False):
    """Repoints one file. Returns ([(line number, old, new)], [approved decisions revised], [(line number, name)]
    collisions); writes only when it changed. A test name carrying an old spelling is renamed (TC-D110); in a source
    file a name whose new spelling already exists in the same file is left and reported; a design file renames a name
    outside the decisions (the approval guard accepts only an id as the edit of an approved one)."""
    text = _read(path)
    if text is None:
        return [], [], []
    lines = text.split("\n")
    blocks = _blocks([l.rstrip("\r") for l in lines], grammar) if is_design else []
    protected = set()
    for ident, word, start, end in blocks:
        if ident == new or word == "superseded":
            protected.update(range(start, end))
    in_block = {n for _i, _w, start, end in blocks for n in range(start, end)}
    taken = set(re.findall(r"\w+", text)) if is_source and pattern else set()
    skip = set() if is_source else set(collided or ())
    if pattern:
        for m in pattern.finditer(text):
            was = m.group(0)
            if m.group(3) and is_source and m.group(1) + spelling(new) + m.group(3) in taken:
                skip.add(was)
    changes, touched, clashes = [], set(), []
    for n, line in enumerate(lines):
        if n in protected:
            continue
        fixed, replaced = repoint_line(line, grammar, old, new)
        if replaced:
            changes.extend((n + 1, ident, new) for ident in replaced)
            touched.add(n)
        if pattern and n not in in_block:
            fixed, names, left = rename_names(fixed, pattern, new, skip)
            changes.extend((n + 1, was, now) for was, now in names)
            clashes.extend((n + 1, was) for was in left)
        if fixed != line:
            lines[n] = fixed
    if collided is not None:
        collided.update(skip)
    revised = []
    for ident, word, start, end in blocks:
        if word == "approved" and ident != new and any(start <= n < end for n in touched):
            lines[start] = _mark_revised(lines[start], ident, today)
            revised.append(ident)
    if changes:
        _write(path, "\n".join(lines))
    return changes, revised, clashes


def run(grammar, ident, today=None):
    """`dq-design consolidate <id>`: prints each change as file, line, old id and new id. Exit code 0, or 2 on an error."""
    today = today or datetime.date.today()
    try:
        old = superseded_by(grammar, ident)
    except ConsolidateError as e:
        print("error: %s" % e)
        return 2
    designs = {os.path.normcase(os.path.abspath(p)) for p in design_files(grammar)}
    pattern, collided = name_pattern(old), set()
    sources = _source_files(grammar)
    total, files, clashes = 0, 0, []
    # the sources first: the names that collide there stay in the design tree too
    for path in sources + _doc_files(grammar):
        is_design = os.path.normcase(os.path.abspath(path)) in designs
        changes, revised, left = consolidate_file(path, grammar, old, ident, today, is_design, pattern, collided,
                                                  path in sources)
        for n, was, now in changes:
            print("%s:%d: %s -> %s" % (grammar.rel(path), n, was, now))
        for r in revised:
            print("%s: %s is approved; its tag gains `revised %s`" % (grammar.rel(path), r, today.isoformat()))
        clashes.extend((grammar.rel(path), n, name) for n, name in left)
        total += len(changes)
        files += bool(changes)
    print("%d citation%s repointed to %s in %d file%s" % (total, "" if total == 1 else "s", ident, files,
                                                          "" if files == 1 else "s"))
    if clashes:
        print("Not renamed, because the new name already exists in the same file:")
        for rel, n, name in dict.fromkeys(clashes):
            print("  %s:%d: %s (%s)" % (rel, n, name, pattern.sub(lambda m: m.group(1) + spelling(ident) + m.group(3), name)))
    repeated = [(grammar.rel(p), n, text) for p in _doc_files(grammar) for n, text in repeated_rows(p, grammar, ident)]
    if repeated:
        print("Rows that now hold %s more than once (merge them by hand; `check` reports them as `coverage-repeated`, "
              "CX-D41):" % ident)
        for rel, n, text in repeated:
            print("  %s:%d: %s" % (rel, n, text))
    return 0
