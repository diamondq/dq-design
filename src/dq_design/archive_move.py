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
"""`dq-design archive`: move the body of every superseded or replaced decision into `archive.md`, leave the stub (TC-D108,
MI-D48, MI-D49, MI-D65 (3), TC-D150).

For each `design.md` it finds the superseded and replaced decisions whose text is still there, writes each one under a `## <id>`
entry of the `archive.md` next to it (in id order), checks that the entry equals the text it removes, and only then
replaces the decision with its first line's tag and the stub text. A second run finds nothing to move and writes
nothing. It edits no other text and no other kind of item; `build` never calls it.
"""
import glob
import os
import re

from . import tag_grammar
from .grammar import ARCHIVE_FILE, STUB_TEXT
from .model.docs import parse_archive_lines, split_title


ARCHIVED_WORDS = ("superseded", "replaced")  # TC-D150 (1), MI-D65 (3): the decisions whose body `archive` moves


class ArchiveError(Exception):
    """A file that cannot be archived safely (CRLF line ends, an entry that is not identical after writing)."""


def _read(path):
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8")
    if "\r" in raw:
        raise ArchiveError("%s has CRLF line endings; convert it to LF first" % path)
    lines = raw.split("\n")
    return lines[:-1] if lines and lines[-1] == "" else lines


def _write(path, lines):
    with open(path, "wb") as f:
        f.write(("\n".join(lines) + "\n").encode("utf-8"))


def _blocks(lines, grammar):
    """[(id, word, start, end)] of every decision bullet of a design.md: its lines are lines[start:end], with the blank
    lines after it left out. The block ends where `parse_decisions` ends it."""
    out = []
    for i, line in enumerate(lines):
        m = grammar.guard_item_re.match(line)
        if not m:
            continue
        j = i + 1
        while j < len(lines):
            nxt = lines[j]
            if grammar.def_re.match(nxt) or nxt.startswith("#") or (nxt.strip() and not nxt.startswith((" ", "\t"))):
                break
            j += 1
        end = j
        while end > i + 1 and not lines[end - 1].strip():
            end -= 1
        t = grammar.guard_tag(" ".join(m.group(2).split()))
        out.append((m.group(1), t[0] if t else None, i, end))
    return out


def _stub(line, ident):
    """The first line of a decision with its tag as it was and the stub text in place of the rest."""
    head = re.match(r"^\s*-\s+\*\*%s\*\*\s*" % re.escape(ident), line)
    span = tag_grammar.find_tag(line, head.end()) if head else None
    if span is None:
        raise ArchiveError("%s: the first line has no tag that can be kept" % ident)
    title, _rest = split_title(line[span.end:].lstrip())  # MI-D54 (3): the stub keeps the title
    return "%s %s%s" % (line[:span.end], title and "**%s** " % title or "", STUB_TEXT)


def _number(ident):
    return int(re.search(r"(\d+)$", ident).group(1))


def design_files(grammar):
    """The design.md files under the docs folder, history excluded."""
    hist = "/%s/" % grammar.cfg.history_dir
    found = glob.glob(os.path.join(grammar.docs, "**", grammar.cfg.design_file), recursive=True)
    return sorted(p for p in found if hist not in "/" + grammar.rel(p))


def unarchived_words(design_path, grammar):
    """[(id, line number, status word)] of the superseded and replaced decisions of one design.md whose text is still
    there (TC-D150 (1): the two words are handled alike)."""
    lines = _read(design_path)
    return [(b[0], b[2] + 1, b[1]) for b in _blocks(lines, grammar)
            if b[1] in ARCHIVED_WORDS and " ".join(lines[b[2]].split()).find(STUB_TEXT) < 0]


def unarchived(design_path, grammar):
    """[(id, line number)] of the superseded and replaced decisions of one design.md whose text is still there."""
    return [(i, n) for i, n, _word in unarchived_words(design_path, grammar)]


def archive_file(design_path, grammar, skip=()):
    """Moves the superseded and replaced decisions of one design.md, except the ids in `skip`. Returns the ids moved
    (empty: nothing was written)."""
    lines = _read(design_path)
    todo = [b for b in _blocks(lines, grammar)
            if b[1] in ARCHIVED_WORDS and b[0] not in skip and " ".join(lines[b[2]].split()).find(STUB_TEXT) < 0]
    if not todo:
        return []
    apath = os.path.join(os.path.dirname(design_path), ARCHIVE_FILE)
    alines = _read(apath) if os.path.isfile(apath) else []
    existing = parse_archive_lines(alines, grammar)
    have = {e["id"] for e in existing}
    clash = [b[0] for b in todo if b[0] in have]
    if clash:
        raise ArchiveError("%s already has an entry for %s; resolve it by hand" % (grammar.rel(apath), ", ".join(clash)))
    entries = {e["id"]: list(e["lines"]) for e in existing}
    moved = {}
    for ident, _word, start, end in todo:
        moved[ident] = lines[start:end]
        entries[ident] = list(lines[start:end])
    first = next((i for i, l in enumerate(alines) if l.startswith("## ")), len(alines))
    out = list(alines[:first])
    if out and out[-1].strip():
        out.append("")
    for n, ident in enumerate(sorted(entries, key=_number)):
        if n:
            out.append("")
        out.append("## %s" % ident)
        out.append("")
        out.extend(entries[ident])
    _write(apath, out)
    # The identity check (TC-D108 (1)): read the archive back and compare every moved entry with the removed text.
    back = {e["id"]: e["lines"] for e in parse_archive_lines(_read(apath), grammar)}
    for ident, body in moved.items():
        if back.get(ident) != body:
            _write(apath, alines) if alines else os.remove(apath)
            raise ArchiveError("%s: the entry written to %s is not identical to the decision; nothing was changed"
                               % (ident, grammar.rel(apath)))
    new = list(lines)
    for ident, _word, start, end in reversed(todo):
        new[start:end] = [_stub(lines[start], ident)]
    _write(design_path, new)
    return [b[0] for b in todo]


def run(grammar):
    """`dq-design archive`: prints one line per moved decision and a total. Returns the exit code (0, or 2 on an error)."""
    total = 0
    for path in design_files(grammar):
        try:
            ids = archive_file(path, grammar)
        except ArchiveError as e:
            print("error: %s" % e)
            return 2
        for ident in ids:
            print("archived %s (%s)" % (ident, grammar.rel(path)))
        total += len(ids)
    print("%d decision%s archived" % (total, "" if total == 1 else "s"))
    return 0
