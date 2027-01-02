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
alone the tags (but for the `see`, `modifies` and `modified by` clauses, TC-D111, TC-D113), the text of `<id>` itself, the
text of a superseded decision, `archive.md`, the files under the history folder (and the change and goal files and the
research findings files and the rationale files, which record history) and a citation inside a history sentence (the sentences the
`cites-superseded` check also excuses). Each decision that the `modifies` clause of `<id>` names gains `modified by <id>`
when it lacks it (TC-D113 (2)). A citation that carries a clause number or may name a clause (`TC-D33 (2)`, `(2) of TC-D33`) is held: left as
written and listed after the report, since no rule maps an old clause to a new one (TC-D130). An approved decision whose citation or tag changed gains `; revised <today>` in its tag,
which the approval guard accepts as a revision (CX-D24). A second run finds nothing to change.
"""
import datetime
import glob
import os
import re

from . import git, languages
from .archive_move import _blocks, design_files
from .checks.approval import find_tag
from .checks.source import HISTORY_WORDS, SENTENCE_END, sentence_at
from .grammar import ARCHIVE_FILE, RATIONALE_DIR
from .model.docs import change_files, goal_files, parse_archive_lines, read_tag_line
from . import tag_grammar
from .item_grammar import _numbers_only
from .refs import BadRefs, Ref, format_refs, merge_refs, read_any_refs, read_decision_refs
from .tag_grammar import ItemTag

RESEARCH_DIR = "research"
RELATION_CLAUSES = ("see", "modifies", "modified by")  # the clauses of a tag that `consolidate` repoints (TC-D111, TC-D113)
SEPARATOR = re.compile(r"\s*,\s*|\s+and\s+")
# a clause number right after a citation, with at most a closing backtick and one space between: `(2)`, `(1), (2)`,
# `(2) to (6)` (TC-D115 (1))
CLAUSE_NUMBER = re.compile(r"`?[ ]?\(\d+(?:(?:, | and )\d+)*\)(?:(?:, | to | and )\(\d+(?:(?:, | and )\d+)*\))*")


class ConsolidateError(Exception):
    """A decision that cannot be consolidated (unknown, not approved, no `supersedes` clause)."""


def _named(read, clause):
    """The decision ids that the clause of a tag read by `read_tag_line` names, each once, in the order written."""
    return list(dict.fromkeys(r.id for r in read.refs.get(clause, ()))) if isinstance(read, ItemTag) else []


def superseded_by(grammar, ident, words=("approved",)):
    """The decisions that the `supersedes` clause of the decision `ident` names, in the order written. `ident` must be
    approved, or have one of the status `words` (`--check-map` takes a `proposed` one too, TC-D152 (2))."""
    if not grammar.decision_id_re.fullmatch(ident):
        raise ConsolidateError("%s is not a decision id" % ident)
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for found, word, start, _end in _blocks(lines, grammar):
            if found != ident:
                continue
            if word not in words:
                raise ConsolidateError("%s is %s, not %s; only %s decision is %s"
                                       % (ident, word or "untagged", " or ".join(words),
                                          "an approved" if words == ("approved",) else "a " + " or ".join(words),
                                          "consolidated" if words == ("approved",) else "checked"))
            read = read_tag_line(lines[start])
            old = _named(read, "supersedes")
            if not old:
                raise ConsolidateError("%s has no `supersedes` clause in its tag; there is nothing to repoint" % ident)
            return old
    raise ConsolidateError("%s is not a decision of this project" % ident)


def modified_by(grammar, ident):
    """The decisions that the `modifies` clause of the decision `ident` names, in the order written (TC-D113 (2))."""
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for found, _word, start, _end in _blocks(lines, grammar):
            if found == ident:
                read = read_tag_line(lines[start])
                return _named(read, "modifies")
    return []


def modifies_points(grammar, ident):
    """{id: points} of the `modifies` clause of the decision `ident`, in the order written (TC-D139 (1))."""
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for found, _word, start, _end in _blocks(lines, grammar):
            if found == ident:
                read = read_tag_line(lines[start])
                refs = read.refs.get("modifies", ()) if isinstance(read, ItemTag) else ()
                return {r.id: tuple(r.points) for r in refs}
    return {}


def modifies_map(grammar):
    """{decision id: [ids of its `modifies` clause]} for every decision of the design files (TC-D114)."""
    out = {}
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for ident, _word, start, _end in _blocks(lines, grammar):
            read = read_tag_line(lines[start])
            out.setdefault(ident, _named(read, "modifies"))
    return out


def add_reverse_links(grammar, new, ids):
    """Adds `modified by <id>` to the tag of the approved decision `new` for each of `ids` it does not list yet (TC-D114),
    none twice. An entry of `ids` is an id or an (id, points) pair: the entry gains `on (points)` (TC-D139 (1)). Returns
    [(path, line number, old tag, new tag)]; writes only when it changed."""
    done = []
    for path in design_files(grammar):
        text = _read(path)
        if text is None:
            continue
        lines = text.split("\n")
        for ident, word, start, _end in _blocks([l.rstrip("\r") for l in lines], grammar):
            if ident != new or word != "approved":
                continue
            was, now = lines[start], lines[start]
            for other in ids:
                other, points = (other, ()) if isinstance(other, str) else other
                added = tag_grammar.add_modified_by(now.rstrip("\r"), other, points)
                if added is not None:
                    now = added + ("\r" if now.endswith("\r") else "")
            if now != was:
                lines[start] = now
                done.append((path, start + 1, find_tag(was).text, find_tag(now).text))
        if done and done[-1][0] == path:
            _write(path, "\n".join(lines))
    return done


def repoint_clauses(inner, old, new, cmap=None):
    """(new tag text, [old ids replaced]) for the text between `*(` and `)*` of a tag (or the `; `-joined clauses of
    one). In a `see`, `modifies` or `modified by` clause an old id becomes `new`, a run of them and an id then named
    twice being kept once (TC-D111 (1), TC-D113 (1)); the other clauses (`supersedes`, `superseded by`, `settles`) stay.
    An entry with points is held as written (TC-D139 (2)) unless the clause map `cmap` gives a new point for each of its
    points, and then it becomes the entries of the new decisions, the points of one decision joined (TC-D155 (1), (2)); a
    bare old id becomes every new decision that takes a point of it, else `new`."""
    status, clauses = tag_grammar.clause_parts(inner)
    replaced = []
    for i, (name, detail) in enumerate(clauses):
        if name not in RELATION_CLAUSES or not detail:
            continue
        read = _relation_reader(name)(detail)
        if isinstance(read, BadRefs):
            continue  # not a list of references
        refs, done = [], []
        for r in read:
            if r.id in old:
                if not r.points:
                    if cmap and cmap.whole_dropped(r.id):
                        refs.append(r)  # TC-D158 (5): a wholly dropped decision is not rewritten, and is listed
                        continue
                    done.append(r.id)
                    refs.extend([Ref(n) for n in (cmap.news_of(r.id) if cmap else []) or [new]])
                    continue
                got = cmap.targets(r.id, list(r.points)) if cmap else None
                if got is not None:  # TC-D155 (2): the points of the entry become the points of the map
                    done.append(r.id)
                    refs.extend(Ref(tid, pts) for tid, pts in got)
                    continue
            refs.append(r)
        if not done:
            continue  # nothing to repoint
        replaced.extend(done)
        kept = merge_refs(*[[r] for r in refs])
        entries = [format_refs([r], on=name == "modified by") for r in kept]
        clauses[i] = (name, entries[0] if len(entries) == 1 else ", ".join(entries[:-1]) + " and " + entries[-1])
    return tag_grammar.render_inner(status, clauses), replaced


def held_tag_entries(line, grammar, old):
    """[(old id, [points])] for the entries of the `see`, `modifies` and `modified by` clauses of the definition tag of
    `line` that name an old id with points: `consolidate` holds them as written (TC-D139 (2)) and reports them as a
    block (TC-D131)."""
    if not grammar.def_re.match(line):
        return []
    tag = find_tag(line)
    if tag is None:
        return []
    out = []
    for name, detail in tag_grammar.clause_parts(tag.inner)[1]:
        if name not in RELATION_CLAUSES or not detail:
            continue
        read = _relation_reader(name)(detail)
        if not isinstance(read, BadRefs):
            out.extend((r.id, list(r.points)) for r in read if r.id in old and r.points)
    return out


def dropped_bare(line, grammar, old, cmap):
    """[old id] for the bare citations of `line` (in its text, and in the `see`, `modifies` and `modified by` clauses of the
    tag of a definition) of a decision whose row of the clause map is `OLD -> dropped: <reason>`: `consolidate` does not
    rewrite them and lists each as a block with the reason (TC-D158 (5))."""
    if not cmap:
        return []
    out = [ident for _m, ident in _eligible(line, grammar, old)[0] if cmap.whole_dropped(ident)]
    if grammar.def_re.match(line):
        tag = find_tag(line)
        for name, detail in tag_grammar.clause_parts(tag.inner)[1] if tag else ():
            if name not in RELATION_CLAUSES or not detail:
                continue
            read = _relation_reader(name)(detail)
            if not isinstance(read, BadRefs):
                out.extend(r.id for r in read if r.id in old and not r.points and cmap.whole_dropped(r.id))
    return out


def _relation_reader(name):
    """The reader of the list of references of a relation clause (MI-D62 (2))."""
    return {"see": read_any_refs, "modifies": read_decision_refs,
            "modified by": lambda text: read_decision_refs(text, on=True)}[name]


CLAUSE_NOUNS = r"(?:clause|part|step|rule|point|instruction|condition|item|section)s?"
_NUMBER = r"(?:\(\d+\)|\d+)"
# the numbers before an id: `(2) of`, `rule 4 of`, `(1) and (2) in`, `points 1 to 3 of` (TC-D130 (2)); a backtick may
# stand before the id
NUMBER_BEFORE = re.compile(r"(?:\b%s\s+)?%s(?:(?:,\s*|\s+to\s+|\s+and\s+)%s)*\s+(?:of|in)\s+`?$" % (CLAUSE_NOUNS, _NUMBER, _NUMBER),
                           re.I)
NUMBER_AFTER = re.compile(r"`?[ ]?\(\d+(?:(?:, | and )\d+)*\)")
# the parts of the numbers before an id, for the rewrite by the clause map (TC-D155 (1))
NUMBER_BEFORE_PARTS = re.compile(r"(?P<noun>\b%s\s+)?(?P<nums>%s(?:(?:,\s*|\s+to\s+|\s+and\s+)%s)*)(?P<tail>\s+(?:of|in)\s+`?)$"
                                 % (CLAUSE_NOUNS, _NUMBER, _NUMBER), re.I)
# a word that may name a clause, within 40 characters of the id in the same sentence (TC-D130 (3))
WEAK_SIGNAL = re.compile(r"\b%s\b|§|\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|last|final)\b"
                         % CLAUSE_NOUNS, re.I)
RUN_SEPARATOR = re.compile(r"`?(?:\s*,\s*|\s+and\s+)`?")
SIGNAL_DISTANCE = 40


def _run_start(line, m, grammar):
    """The offset of the first id of the run of ids that the id matched by `m` belongs to."""
    spans = [x.span() for x in grammar.id_re.finditer(line)]
    first = next(i for i, s in enumerate(spans) if s[0] == m.start())
    while first > 0 and RUN_SEPARATOR.fullmatch(line[spans[first - 1][1]:spans[first][0]]):
        first -= 1
    return spans[first][0]


def numbers_in(text):
    """The clause numbers that `text` names, in order: `(1), (2)` is 1 and 2, `(1) to (3)` and `1 to 3` are 1, 2, 3."""
    out, range_from = [], None
    for tok in re.findall(r"\d+|\bto\b", text):
        if tok == "to":
            range_from = out[-1] if out else None
            continue
        n = int(tok)
        if range_from is not None and range_from < n <= range_from + 50:
            out.extend(range(range_from + 1, n))
        range_from = None
        out.append(n)
    return out


def held_numbers(line, m, grammar):
    """The clause numbers of the held citation matched by `m`: those right after the id, else those before it (or its
    run of ids); empty for a citation held only as a possible clause reference (TC-D130 (3))."""
    after = CLAUSE_NUMBER.match(line, m.end())
    if after:
        return numbers_in(after.group(0))
    before = NUMBER_BEFORE.search(line[:_run_start(line, m, grammar)])
    return numbers_in(before.group(0)) if before else []


def held_citation(line, m, grammar):
    """True when the citation matched by `m` in `line` carries a clause number or may name a clause, so `consolidate`
    leaves it as written (TC-D130): a number right after the id; one or more numbers and `of` or `in` before the id or
    the run of ids it belongs to (every id of the run is held); or a clause word, `§` or an ordinal word within 40
    characters of the id in the same sentence. A heuristic: a phrasing it does not recognise is not held."""
    if NUMBER_AFTER.match(line, m.end()):
        return True
    if NUMBER_BEFORE.search(line[:_run_start(line, m, grammar)]):
        return True
    start, end = sentence_bounds(line, m.start())
    near = line[max(start, m.start() - SIGNAL_DISTANCE):m.start()] + " " + line[m.end():min(end, m.end() + SIGNAL_DISTANCE)]
    return bool(WEAK_SIGNAL.search(near))


def sentence_bounds(line, pos):
    """(start, end) of the sentence of `line` that holds offset `pos` (as `sentence_at`)."""
    start = 0
    for b in SENTENCE_END.finditer(line):
        if b.end() > pos:
            return start, b.start()
        start = b.end()
    return start, len(line)


def _eligible(line, grammar, old):
    """([(match, old id)] of the citations of `line` that are repointed in its text, the tag of a definition or None,
    [(match, old id)] of the citations that are held, TC-D130)."""
    defined = grammar.def_re.match(line)
    tag = find_tag(line) if defined else None
    eligible, held = [], []
    for m in grammar.id_re.finditer(line):
        ident = "%s-%s%s" % m.groups()
        if ident not in old or (defined and m.start() == defined.start(1)):
            continue
        if tag and tag.start <= m.start() < tag.end:
            continue  # the clauses of the tag are handled below
        if HISTORY_WORDS.search(sentence_at(line, m.start())):
            continue
        (held if held_citation(line, m, grammar) else eligible).append((m, ident))
    return eligible, tag, held


def held_citations(line, grammar, old):
    """[(old id, [clause numbers])] for the citations of `line` that `consolidate` holds back (TC-D130); the numbers are
    empty for a possible clause reference."""
    return [(ident, held_numbers(line, m, grammar)) for m, ident in _eligible(line, grammar, old)[2]]


CUT = 160


def cut(text):
    """`text` with its spaces collapsed, cut at about 160 characters with `...` showing the cut (TC-D131 (1))."""
    text = " ".join(text.split())
    return text if len(text) <= CUT else text[:CUT].rstrip() + "..."


def clause_points(lines, grammar):
    """{number: text} of the numbered points of the decision whose lines are `lines` (TC-D131 (2)): an indented `1.`
    list, else the markers `(1)`, `(2)` in sequence in the text (a number right after an id is a citation, not a
    point). Empty when there are none."""
    points, expect = {}, 1
    for line in lines[1:]:
        m = re.match(r"^\s+(\d+)\.\s+(.*)$", line)
        if m and int(m.group(1)) == expect:
            points[expect] = m.group(2)
            expect += 1
        elif points and line.strip():
            points[expect - 1] += " " + line.strip()
    if points:
        return {n: cut(t) for n, t in points.items()}
    text = " ".join(l.strip() for l in lines)
    marks = []
    for m in re.finditer(r"\((\d+)\)", text):
        if int(m.group(1)) != len(marks) + 1:
            continue
        last = None
        for last in grammar.id_re.finditer(text[:m.start()]):
            pass
        if last and re.fullmatch(r"`?[ ]?", text[last.end():m.start()]):
            continue
        marks.append(m)
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        points[i + 1] = cut(text[m.end():end])
    return points


def decision_lines(grammar, ident):
    """The lines of the decision `ident`: its entry in an `archive.md`, else its block in a `design.md`; None when
    neither holds it."""
    for path in design_files(grammar):
        apath = os.path.join(os.path.dirname(path), ARCHIVE_FILE)
        text = _read(apath) if os.path.isfile(apath) else None
        for e in parse_archive_lines(text.replace("\r\n", "\n").split("\n"), grammar) if text else []:
            if e["id"] == ident:
                return e["lines"]
    for path in design_files(grammar):
        text = _read(path)
        lines = text.replace("\r\n", "\n").split("\n") if text else []
        for found, _word, start, end in _blocks(lines, grammar):
            if found == ident:
                return lines[start:end]
    return None


def held_groups(held, grammar, new, cmap=None):
    """One group per old id and clause number of the held citations `held` [(path, line number, id, numbers, line text)],
    and one per old id for a possible clause reference (TC-D131), sorted by id and number: [list of the lines of the
    block]. The old clause is read from the archived decision, or from `design.md` (TC-D131 (2)). A block shows at most 10
    places and says how many more (TC-D133 (4))."""
    numbered, weak = {}, {}
    for rel, n, ident, nums, text in held:
        groups = [(numbered, (ident, k)) for k in dict.fromkeys(nums)] or [(weak, ident)]
        for table, key in groups:
            places = table.setdefault(key, [])
            if (rel, n) not in [p[:2] for p in places]:
                places.append((rel, n, text))
    shown = list(cmap.group) if cmap else [new]
    new_points = {}
    for one in shown:
        new_lines = decision_lines(grammar, one)
        new_points[one] = clause_points(new_lines, grammar) if new_lines else {}
    old_points = {}

    def points_of(ident):
        if ident not in old_points:
            lines = decision_lines(grammar, ident)
            old_points[ident] = clause_points(lines, grammar) if lines else {}
        return old_points[ident]

    def show_new():
        out = []
        for one in shown:
            if new_points[one]:
                out += ["  %s points:" % one] + ["    (%d) %s" % (k, text) for k, text in new_points[one].items()]
            else:
                out.append("  %s has no numbered points." % one)
        return out

    def show_places(places):
        places = sorted(places, key=lambda p: (p[0], p[1]))
        more = len(places) - MAX_PLACES
        out = ["  Cited at:"] + ["    %s:%d: %s" % (rel, n, cut(text)) for rel, n, text in places[:MAX_PLACES]]
        if more > 0:
            out.append("    ... and %d more place%s" % (more, "" if more == 1 else "s"))
        return out

    blocks = []
    for (ident, k) in sorted(numbered, key=lambda key: (key[0], key[1] or 0)):
        if k is None:  # TC-D158 (5): a bare citation of a wholly dropped decision
            out = [ident, "  Clause map: %s" % cmap.describe(ident, None),
                   "  DROPPED: the decision was dropped, so the citation is not rewritten. Fix it, or put it to the user "
                   "(TC-D156)."]
            blocks.append(out + show_new() + show_places(numbered[(ident, k)]))
            continue
        old = points_of(ident).get(k)
        out = ["%s (%d)" % (ident, k)]
        row = cmap.describe(ident, k) if cmap else None
        if row:  # TC-D155 (3), (4): the row of the map, a drop with its reason
            dropped = cmap.drop_reason(ident, k) is not None
            out.append("  Clause map: %s" % row)
            if dropped:
                out.append("  DROPPED: the point was dropped, so the citation is not rewritten. Fix it, or put it to the "
                           "user (TC-D156).")
        if old is not None and any(new_points.values()):
            out.append("  Old clause: %s" % old)
        else:
            why = ("it has no numbered point (%d)" % k if old is None else "%s has no numbered points" % new)
            out.append("  CODE CANNOT EXTRACT THE CLAUSE (%s). THIS IS NO SIGN THAT THE CITATION IS CORRECT." % why)
            out.append("  Read `dq-design show %s --history` and `dq-design show %s`, find the point that carries the "
                       "meaning and correct the number, or cite %s alone when it has no points." % (ident, new, new))
            if old is not None:
                out.append("  Old clause: %s" % old)
        blocks.append(out + show_new() + show_places(numbered[(ident, k)]))
    for ident in sorted(weak):
        out = ["%s: possible clause reference" % ident,
               "  Correct the number if the comment relies on part of %s, otherwise replace the id with %s." % (ident, new)]
        blocks.append(out + show_new() + show_places(weak[ident]))
    return blocks


def _join_ids(ids, ticks):
    """The ids joined as prose (`A, B and C`); with `ticks` each sits between backticks, the outer two being the line's."""
    glue = ("`, `", "` and `") if ticks else (", ", " and ")
    return ids[0] if len(ids) == 1 else glue[0].join(ids[:-1]) + glue[1] + ids[-1]


def _numbered_rewrite(line, m, ident, grammar, cmap):
    """(start, end, text) that rewrites the held citation of `ident` matched by `m` by the clause map, or None when it cannot
    be: it carries no number, a number has no row or is dropped, or the numbers stand before an id of a run of ids
    (TC-D155 (1), (3), (4)). `A (2)` becomes `D (1), E (2)` (the points of one decision joined, `D (1, 3)`); `(2) of A`
    becomes `(1) of D, (2) of E`."""
    after = CLAUSE_NUMBER.match(line, m.end())
    if after:
        got = cmap.targets(ident, numbers_in(after.group(0)))
        if got is None:
            return None
        sep = after.group(0)[:after.group(0).index("(")]  # what stands between the id and the points: a backtick, a space
        ticks = sep.startswith("`")
        parts = []
        for i, (tid, pts) in enumerate(got):
            lead = "`" if ticks and i else ""
            parts.append(lead + tid + sep + "(%s)" % ", ".join(str(p) for p in pts) if pts else lead + tid + ("`" if ticks else ""))
        return m.start(), after.end(), ", ".join(parts)
    if _run_start(line, m, grammar) != m.start():
        return None
    following = grammar.id_re.search(line, m.end())
    if following and RUN_SEPARATOR.fullmatch(line[m.end():following.start()]):
        return None  # the numbers belong to every id of a run
    before = NUMBER_BEFORE_PARTS.search(line[:m.start()])
    if not before:
        return None
    got = cmap.targets(ident, numbers_in(before.group("nums")))
    if got is None:
        return None
    paren = before.group("nums").lstrip().startswith("(")
    noun, tail = before.group("noun") or "", before.group("tail")
    tick = tail.endswith("`")
    parts = []
    for i, (tid, pts) in enumerate(got):
        nums = ", ".join(("(%d)" if paren else "%d") % p for p in pts)
        part = noun + nums + tail + tid if pts else ("`" if tick else "") + tid
        parts.append(part + ("`" if tick and i < len(got) - 1 else ""))
    return before.start(), m.end(), ", ".join(parts)


def repoint_line(line, grammar, old, new, cmap=None):
    """(new line, [old ids replaced]) for one line. A run of old ids separated by `, ` or ` and ` becomes one `new`, or,
    with the clause map `cmap`, the new decisions that take a point of them; a held citation with numbers is rewritten to the
    points of its map rows (TC-D155)."""
    eligible, tag, held = _eligible(line, grammar, old)
    if cmap:  # TC-D158 (5): a bare citation of a wholly dropped decision is not rewritten
        eligible = [e for e in eligible if not cmap.whole_dropped(e[1])]
    runs =[[eligible[0]]] if eligible else []
    for item in eligible[1:]:
        prev = runs[-1][-1][0]
        if SEPARATOR.fullmatch(line[prev.end():item[0].start()]):
            runs[-1].append(item)
        else:
            runs.append([item])
    edits, replaced = [], []
    for run in runs:
        start, end = run[0][0].start(), run[-1][0].end()
        if cmap:
            ids = list(dict.fromkeys(n for _m, ident in run for n in (cmap.news_of(ident) or [new])))
        else:
            ids = [new]
        edits.append((start, end, _join_ids(ids, line[start - 1:start] == "`")))
        replaced.extend(ident for _m, ident in run)
    for m, ident in held if cmap else ():
        edit = _numbered_rewrite(line, m, ident, grammar, cmap)
        if edit:
            edits.append(edit)
            replaced.append(ident)
    out, limit = line, len(line) + 1
    for start, end, text in sorted(edits, key=lambda e: e[0], reverse=True):
        if end <= limit:  # an edit that overlaps the one after it is skipped
            out = out[:start] + text + out[end:]
            limit = start
    if tag:  # the tag lies before the text, so the edits of the text did not move it
        inner, in_tag = repoint_clauses(tag.inner, old, new, cmap)
        out = out[:tag.start + 2] + inner + out[tag.end - 2:]
        replaced = in_tag + replaced
    return out, replaced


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
        if RATIONALE_DIR in rel.split("/")[:-1]:  # a rationale file records why a rule was chosen then (CX-D51)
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
    """The first line of an approved decision with `; revised <today>` added to its tag, or, when the tag has the clause
    already, with its date replaced by today's (CX-D44)."""
    if not re.match(r"^\s*-\s+\*\*%s\*\*" % re.escape(ident), line):
        return line

    def mark(status, clauses):  # the tag is rendered from its parts, the rest of the line stays (MI-D62 (3))
        date = today.isoformat()
        for i, (name, detail) in enumerate(clauses):
            if name == "revised" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", detail or ""):
                if detail == date:
                    return None  # marked already today
                clauses[i] = (name, date)
                return status, clauses
        return status, clauses + [("revised", date)]
    return tag_grammar.edit_line_tag(line, mark) or line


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
    """The coverage rows of a design file that hold `new` more than once: [(line number, text)] (TC-D140 (3): a `Covers:`
    field is merged by the command, so it is no longer listed)."""
    text = _read(path)
    if text is None:
        return []
    rows = []
    for n, line in enumerate(text.split("\n"), 1):
        row = grammar.cov_row_re.match(line.rstrip("\r"))
        if row and row.group(1) == new:
            rows.append((n, line.strip()))
    return rows if len(rows) > 1 else []


FIELD_LINE = re.compile(r"^(\s*-\s+\*(?:Covers|Builds On):\*\s+)(.*?)(\s*)$")
_ENTRY = re.compile(r"(`?)([\w-]+?-[A-Z]\d+)\1")
_SEPARATOR = re.compile(r", | and ")


def _paren_groups(text, pos):
    """([contents of each ` (...)` group that starts at `pos`], end offset), a nested parenthesis kept inside its group;
    None when a group is not closed."""
    groups, n = [], len(text)
    while text.startswith(" (", pos):
        depth, j = 0, pos + 1
        while j < n:
            if text[j] == "(":
                depth += 1
            elif text[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if j >= n:
            return None
        groups.append(text[pos + 2:j])
        pos = j + 1
    return groups, pos


def merge_field(line, new):
    """The `Covers:` or `Builds On:` field line with the entries of `new` merged into one at the place of the first, or None
    when the line is no such field, names `new` at most once or is not a list that can be read (TC-D140 (1)). The points are
    joined, each number once and in order; a bare entry absorbs the entries with points; the notes of the entries become one
    note; the text around the entries stays."""
    m = FIELD_LINE.match(line.rstrip("\r"))
    if not m:
        return None
    lead, body = m.group(1), m.group(2)
    entries, pos, prev_sep = [], 0, ""  # (separator before, entry text, id, ticks, point groups, note groups)
    while True:
        em = _ENTRY.match(body, pos)
        if em is None:
            return None
        got = _paren_groups(body, em.end())
        if got is None:
            return None
        groups, end = got
        points = [g for g in groups if _numbers_only(g)]
        entries.append([prev_sep, body[em.start():end], em.group(2), em.group(1), points,
                        [g for g in groups if not _numbers_only(g)]])
        if end == len(body):
            break
        sm = _SEPARATOR.match(body, end)
        if sm is None or sm.end() == len(body):
            return None
        prev_sep, pos = sm.group(0), sm.end()
    same = [e for e in entries if e[2] == new]
    if len(same) < 2:
        return None
    lists = []
    for e in same:
        if len(e[4]) > 1:
            return None
        read = read_decision_refs(new + (" (%s)" % e[4][0] if e[4] else ""))
        if isinstance(read, BadRefs):
            return None
        lists.append(read)
    merged = merge_refs(*lists)[0]
    notes = []
    for e in same:
        notes.extend(g for g in e[5] if g not in notes)
    first = same[0]
    text = first[3] + new + first[3] + (" (%s)" % ", ".join(str(p) for p in merged.points) if merged.points else "")
    if notes:
        text += " (%s)" % "; ".join(notes)
    out = ""
    for e in entries:
        if any(e is s for s in same[1:]):
            continue
        out += e[0] + (text if e is first else e[1])
    return lead + out + m.group(3) + line[len(line.rstrip("\r")):]


COVERS_LINE = re.compile(r"^\s*-\s+\*Covers:\*")
HOLD = "⁠"  # a word joiner put inside an id so that the rewrite does not see it


def hold_bare(line, dropped):
    """`line` with the bare citations of the decisions in `dropped` masked (TC-D156 (1): a `Covers:` that names a decision with a
    dropped point whole is left as written and listed); `unhold` takes the mask off again."""
    for ident in dropped:
        prefix, rest = ident.split("-", 1)
        line = re.sub(r"(?<![\w-])%s-%s(?![\w-])(?!`?[ ]?\(\d)" % (re.escape(prefix), re.escape(rest)),
                      prefix + "-" + HOLD + rest, line)
    return line


def unhold(line):
    return line.replace(HOLD, "")


def consolidate_file(path, grammar, old, new, today, is_design, pattern=None, collided=None, is_source=False,
                     targets=(), cmap=None, dropped=()):
    """Repoints one file. Returns ([(line number, old, new)], [approved decisions revised], [(line number, name)]
    collisions, [(line number, old id with its clause numbers)] to review, TC-D115); writes only when it changed. A test name carrying an old spelling is renamed (TC-D110); in a source
    file a name whose new spelling already exists in the same file is left and reported; a design file renames a name
    outside the decisions (the approval guard accepts only an id as the edit of an approved one)."""
    text = _read(path)
    if text is None:
        return [], [], [], [], []
    lines = text.split("\n")
    blocks = _blocks([l.rstrip("\r") for l in lines], grammar) if is_design else []
    protected = set()
    for ident, word, start, end in blocks:
        # MI-D64 (3): a replaced body is history, as a superseded one; a decision of the set goes away with it, so its
        # `modifies` and `modified by` entries are not rewritten (TC-D158 (1))
        if ident == new or ident in (cmap.group if cmap else ()) or ident in old or word in ("superseded", "replaced"):
            protected.update(range(start, end))
    in_block = {n for _i, _w, start, end in blocks for n in range(start, end)}
    taken = set(re.findall(r"\w+", text)) if is_source and pattern else set()
    skip = set() if is_source else set(collided or ())
    if pattern:
        for m in pattern.finditer(text):
            was = m.group(0)
            if m.group(3) and is_source and m.group(1) + spelling(new) + m.group(3) in taken:
                skip.add(was)
    changes, touched, clashes, numbered, merges = [], set(), [], [], []
    for n, line in enumerate(lines):
        if n in protected:
            continue
        if dropped and not is_source:
            row = grammar.cov_row_re.match(line.rstrip("\r"))
            if row and row.group(1) in dropped:
                continue  # TC-D156 (2): the row of a decision with a dropped point is listed, not rewritten
        held_bare = bool(dropped) and not is_source and COVERS_LINE.match(line) is not None
        fixed, replaced = repoint_line(hold_bare(line, dropped) if held_bare else line, grammar, old, new, cmap)
        if held_bare:
            fixed = unhold(fixed)
        left = fixed if cmap else line  # with a map, what is still held is what the rewrite left (TC-D155 (3), (4))
        numbered.extend((n + 1, ident, nums, left) for ident, nums in held_citations(left, grammar, old))
        numbered.extend((n + 1, ident, nums, left) for ident, nums in held_tag_entries(left, grammar, old))
        if not held_bare:  # a `Covers:` entry is listed with the items of a dropped point (TC-D156 (1))
            numbered.extend((n + 1, ident, [None], left) for ident in dict.fromkeys(dropped_bare(left, grammar, old, cmap)))
        if replaced:
            changes.extend((n + 1, ident, new) for ident in replaced)
            touched.add(n)
            for target in (cmap.group if cmap else [new]):
                merged = merge_field(fixed, target)  # TC-D140 (1): a field that now names the new decision twice
                if merged is not None:
                    merges.append((n + 1, line.strip(), merged.strip()))
                    fixed = merged
        if pattern and n not in in_block:
            fixed, names, left = rename_names(fixed, pattern, new, skip)
            changes.extend((n + 1, was, now) for was, now in names)
            clashes.extend((n + 1, was) for was in left)
        if fixed != line:
            lines[n] = fixed
    if collided is not None:
        collided.update(skip)
    for ident, word, start, _end in blocks:  # TC-D113 (2): a decision that `new` modifies says `modified by new`
        if word == "approved" and ident in targets and ident != new:
            points = targets.get(ident, ()) if isinstance(targets, dict) else ()
            added = tag_grammar.add_modified_by(lines[start], new, points)
            if added is not None and added != lines[start]:
                lines[start] = added
                touched.add(start)
                changes.append((start + 1, "modified by (none)", "modified by " + new))
    revised = []
    for ident, word, start, end in blocks:
        if word == "approved" and ident != new and any(start <= n < end for n in touched):
            lines[start] = _mark_revised(lines[start], ident, today)
            revised.append(ident)
    if changes:
        _write(path, "\n".join(lines))
    return changes, revised, clashes, numbered, merges


MAX_PLACES = 10  # the lines listed for one file (TC-D132 (5))
MAX_BYTES = 1024 * 1024  # a larger file is skipped (TC-D132 (1))


def glob_regex(pattern):
    """The regex of a glob pattern of `[consolidate] ignore`: `*` and `?` stay inside a folder, `**` crosses folders."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out))


def ignored(rel, patterns):
    """True when `rel` (with `/`) or a folder above it matches one of the `ignore` patterns."""
    parts = rel.split("/")
    return any(rx.fullmatch("/".join(parts[:k])) for rx in patterns for k in range(1, len(parts) + 1))


def git_files(grammar):
    """The files that git lists, tracked or untracked and not ignored, as paths relative to the project root with `/`,
    sorted as plain strings (TC-D132 (1)); empty when git cannot say."""
    out = git.run_git(grammar.repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return sorted({p for p in (out or "").split("\0") if p})


def other_files(grammar, old, scanned):
    """[(path with `/`, [(line number, text)], number of lines beyond the first 10)] for the text files that name an old id
    in `old` and that the source scan and the design scan did not read (TC-D132), by path. A file with a NUL byte or over
    1 MB, the Markdown files and the history, findings and rationale folders of the design folder, the generated outputs, a citation inside a history sentence, the
    `ignore` paths and the `history_files` (TC-D135) are skipped."""
    cfg = grammar.cfg
    patterns = [glob_regex(p) for p in cfg.consolidate_ignore + cfg.consolidate_history_files]  # TC-D132, TC-D135
    docs = grammar.rel(grammar.docs) if grammar.docs else None
    outputs = {cfg.markdown, cfg.json, cfg.html, cfg.baseline, cfg.icon}
    read = {grammar.rel(p) for p in scanned}
    found = []
    for rel in git_files(grammar):
        # in the design folder the Markdown files are the design scan's (what it rewrites is not listed, and the history,
        # change, goal, findings, rationale and archive files are left alone, TC-D111 (2)), and the history, findings and
        # rationale folders are left alone whatever their files are; any other file there is searched (TC-D132 (3))
        parts = rel.split("/")[:-1]
        in_docs = docs is not None and rel.startswith(docs + "/") and (
            rel.endswith(".md") or cfg.history_dir in parts or RESEARCH_DIR in parts or RATIONALE_DIR in parts)
        if rel in read or rel in outputs or ignored(rel, patterns) or in_docs:
            continue
        path = os.path.join(grammar.repo, *rel.split("/"))
        try:
            if os.path.getsize(path) > MAX_BYTES:
                continue
            with open(path, "rb") as fh:
                raw = fh.read()
        except OSError:
            continue
        if b"\0" in raw:
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("latin-1")
        places = []
        for n, line in enumerate(text.split("\n"), 1):
            if any("%s-%s%s" % m.groups() in old and not HISTORY_WORDS.search(sentence_at(line, m.start()))
                   for m in grammar.id_re.finditer(line)):
                places.append((n, line.strip()))
        if places:
            found.append((rel, places[:MAX_PLACES], max(0, len(places) - MAX_PLACES)))
    return found


def impl_files(grammar):
    """The implementation files of the design tree, history excluded, sorted by path."""
    hist = "/%s/" % grammar.cfg.history_dir
    found = glob.glob(os.path.join(grammar.docs, "**", grammar.cfg.implementation_file), recursive=True)
    return sorted((p for p in found if hist not in "/" + grammar.rel(p)), key=grammar.rel)


def dropped_work(grammar, dropped, sources, history=()):
    """(items, rows, tests): what rests on a dropped point of the old decisions `dropped` {id: {points; None is the whole
    decision}}, read from the repository and not from the edits of the run (TC-D156). `items` are the implementation items
    whose `Covers:` names a dropped point, or the decision whole, and that are not `dropped` or `superseded`; `rows` the
    Coverage rows of those decisions; `tests` the test names with their old prefix, which are not renamed (TC-D110). Each is
    [(path, line number, id or name, text)] sorted as plain strings."""
    from .model.impl import parse_impl
    items, rows, tests = [], [], []
    for path in impl_files(grammar):
        rel = grammar.rel(path)
        if ignored(rel, history):
            continue
        parsed = parse_impl(path, grammar)
        for it in parsed["items"]:
            if it["status"] in ("dropped", "superseded"):
                continue
            named = []
            for ref in it["covers_refs"]:
                points = dropped.get(ref.id)
                if points is None:
                    continue
                if not ref.points:
                    named.append("%s whole, which has a dropped point (%s)" % (ref.id, ", ".join(
                        str(n) for n in sorted(p for p in points if p is not None)) or "the decision"))
                else:
                    gone = [n for n in ref.points if n in points]
                    if gone:
                        named.append("%s (%s), dropped" % (ref.id, ", ".join(str(n) for n in gone)))
            if named:
                items.append((rel, it["line"], it["id"], "%s (%s) names %s; correct its `Covers:`, or set it `dropped` or "
                              "`superseded`" % (it["id"], it["status"], "; ".join(named))))
        for row in parsed["coverage"]:
            if row["id"] in dropped:
                rows.append((rel, row["line"], row["id"], "%s has a dropped point; items %s; tests %s" % (
                    row["id"], row["items"] or "none", row["tests"] or "none")))
    pattern = name_pattern(sorted(dropped)) if dropped else None
    for path in sources:
        text = _read(path)
        rel = grammar.rel(path)
        if text is None or pattern is None:
            continue
        for n, line in enumerate(text.split("\n"), 1):
            for m in pattern.finditer(line):
                tests.append((rel, n, m.group(0), "%s is not renamed" % m.group(0)))
    return [sorted(set(x)) for x in (items, rows, tests)]


def sections(held, others, repeated, clashes, grammar, ident, old, pattern, cmap=None, dropped=()):
    """The outstanding work, computed from the state of the repository (TC-D133 (1)): [(name, heading, [item])] in the
    order of the decision, each item a list of lines, each list sorted by path, line and id as plain strings (TC-D133
    (2))."""
    held_items = held_groups(sorted(held, key=lambda h: (h[0], h[1], h[2])), grammar, ident, cmap)
    file_items = []
    for rel, places, more in sorted(others, key=lambda o: o[0]):
        lines = ["  %s" % rel] + ["    %d: %s" % (n, cut(text)) for n, text in places]
        if more:
            lines.append("    ... and %d more line%s" % (more, "" if more == 1 else "s"))
        file_items.append(lines)
    row_items = ["  %s:%d: %s" % r for r in sorted(repeated)]
    name_items = ["  %s:%d: %s (%s)" % (rel, n, name,
                                        pattern.sub(lambda m: m.group(1) + spelling(ident) + m.group(3), name))
                  for rel, n, name in sorted(set(clashes))]
    dropped_items, dropped_rows, dropped_tests = dropped if dropped else ([], [], [])
    return [
        ("held citations", "Held citations (left as written; correct each by hand, `source-superseded-ref` and "
                           "`cites-superseded` report them until then):", held_items),
        ("other files", "Other files that name %s (not edited; correct each by hand, or add its path to "
                        "`[consolidate] ignore`):" % ", ".join(old), file_items),
        ("rows and fields", "Rows that now hold %s more than once (merge them by hand; `check` reports them as "
                            "`coverage-repeated`, CX-D41):" % ident, [[x] for x in row_items]),
        ("test names", "Not renamed, because the new name already exists in the same file:", [[x] for x in name_items]),
        ("items on a dropped point", "Implementation items that rest on a dropped point (not edited; correct the `Covers:`, or "
                                     "set the implementation item `dropped` or `superseded`, TC-D156):",
         [["  %s:%d: %s" % (rel, n, text)] for rel, n, _i, text in dropped_items]),
        ("rows of a dropped point", "Coverage rows of a decision with a dropped point (not edited; correct or remove each "
                                    "row, TC-D156):", [["  %s:%d: %s" % (rel, n, text)] for rel, n, _i, text in dropped_rows]),
        ("tests of a dropped point", "Tests with the old prefix of a decision with a dropped point (not renamed; rename or "
                                     "delete each, TC-D110, TC-D156):",
         [["  %s:%d: %s" % (rel, n, text)] for rel, n, _i, text in dropped_tests]),
    ]


GUIDE_LINE = ("Only the user starts a consolidation, which collapses a base decision and the decisions that modify it; "
              "the procedure is in `dq-design skill --consolidate` (TC-D134, TC-D148).")


def read_decisions(grammar):
    """{id: (status word, `part of` head or "", names a `supersedes` clause)} of every decision of the design files."""
    out = {}
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for ident, word, start, _end in _blocks(lines, grammar):
            read = read_tag_line(lines[start])
            head = (_named(read, "part of") or [""])[0]
            out.setdefault(ident, (word or "", head, bool(_named(read, "supersedes"))))
    return out


def resolve_group(grammar, ids):
    """The group (`[head, part, ...]`, the head first, the parts in the order named) of the new decisions `ids` that
    `--check-map` and `--finalize` take (TC-D152 (2), (3), MI-D67 (4)). Raises `ConsolidateError` for an id that is no
    decision, for more or fewer than one head, for a part whose head is not named, and for a group that lacks a part."""
    ids = list(dict.fromkeys(ids))
    known = read_decisions(grammar)
    for ident in ids:
        if not grammar.decision_id_re.fullmatch(ident):
            raise ConsolidateError("%s is not a decision id" % ident)
        if ident not in known:
            raise ConsolidateError("%s is not a decision of this project" % ident)
    tops = list(dict.fromkeys(known[i][1] or i for i in ids))
    if len(tops) > 1:  # TC-D158 (6): one call takes one group
        raise ConsolidateError("%s are the ids of %d groups (%s); one call takes one group (TC-D152 (3)): run the call "
                               "for each group apart" % (", ".join(ids), len(tops), ", ".join(tops)))
    heads = [i for i in ids if not known[i][1]]
    if len(heads) != 1:
        raise ConsolidateError("name the head of one consolidation and every part of it (a part says `part of <head>`); "
                               "%s name%s %d heads" % (", ".join(ids), "" if len(ids) == 1 else "d", len(heads)))
    head = heads[0]
    for ident in ids:
        if known[ident][1] and known[ident][1] != head:
            raise ConsolidateError("%s is a part of %s, not of %s; one call takes one group" % (ident, known[ident][1], head))
    lacking = sorted(i for i, (_w, h, _s) in known.items() if h == head and i not in ids)
    if lacking:
        raise ConsolidateError("%s is the head of a group that has more parts: name %s as well (MI-D67 (4))"
                               % (head, ", ".join(lacking)))
    return [head] + [i for i in ids if i != head]


def _group_old(grammar, group, words):
    """The old decisions named by the `supersedes` clause of the head of `group`, after the status of every member is
    checked against `words`. Raises `ConsolidateError`."""
    known = read_decisions(grammar)
    for member in group[1:]:
        if known[member][0] not in words:
            raise ConsolidateError("%s is %s, not %s; a group has one status (MI-D67 (3))"
                                   % (member, known[member][0] or "untagged", " or ".join(words)))
    return superseded_by(grammar, group[0], words)


def check_map(grammar, ids):
    """`dq-design consolidate --check-map <new id>...` (TC-D152 (2), TC-D154): checks the clause map of the group of `ids`
    on a `proposed` or `approved` decision and edits nothing. Exit 0 when the map is complete, 1 when not, 2 on an error."""
    from .consolidate_map import check_group, MISSING
    try:
        group = resolve_group(grammar, ids)
        old = _group_old(grammar, group, ("proposed", "approved"))
    except ConsolidateError as e:
        print("error: %s" % e)
        return 2
    names = " ".join(group)
    print(GUIDE_LINE)
    problems = check_group(grammar, group, old)
    if not problems:
        print("The clause map of %s is complete for %s. Next: the user reviews the decisions and the map and approves them; "
              "then tag the old decisions and run `dq-design archive`, and run `dq-design consolidate --finalize %s`."
              % (names, ", ".join(old), names))
        return 0
    for message in problems:
        print(message)
    missing = [m[:-len(MISSING)] for m in problems if m.endswith(MISSING)]
    if missing:
        print("Write in `## Clause map` of `rationale/<id>.md` of the new decision that takes the point, one row each "
              "(the file of a part lists only the rows for its own points):")
        for name in missing:
            print("- %s -> <new id> (<m>)    or    - %s -> dropped: <reason>" % (name, name))
    print("%d problem%s in the clause map of %s. Correct the map, then run `dq-design consolidate --check-map %s` again."
          % (len(problems), "" if len(problems) == 1 else "s", names, names))
    return 1


def lacking_from_set(grammar, group, old):
    """[(decision, old id)] for each decision outside the set that is linked by `modifies` or `modified by` to a decision
    the `supersedes` clause names, in the order of the design files (TC-D158 (2)). The set is the old decisions, the new
    decisions of `group` and a decision that is already `superseded` (TC-D153 (1))."""
    lacking = []
    for path in design_files(grammar):
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
        for ident, word, start, _end in _blocks(lines, grammar):
            if ident in old or ident in group or word == "superseded":
                continue
            read = read_tag_line(lines[start])
            for clause in ("modifies", "modified by"):
                lacking.extend((ident, o) for o in _named(read, clause) if o in old)
    return sorted(set(lacking))


def finalize(grammar, ids, today=None, limit=None, show_all=False):
    """`dq-design consolidate --finalize <new id>...` (TC-D152 (3)): refuses a decision that is not approved, a head with no
    `supersedes` clause, a map that fails `--check-map` and a group that lacks a part; else repoints the citations of the
    group (`run`). Exit code as `run`: 0, 1 or 2."""
    from .consolidate_map import check_group
    try:
        group = resolve_group(grammar, ids)
        old = _group_old(grammar, group, ("approved",))
    except ConsolidateError as e:
        print("error: %s" % e)
        return 2
    every = list(old)  # a part names the old decisions it takes from too
    for member in group[1:]:
        try:
            every.extend(o for o in superseded_by(grammar, member) if o not in every)
        except ConsolidateError:
            pass
    lacking = lacking_from_set(grammar, group, every)
    if lacking:  # TC-D158 (2): the set is never narrowed
        print("error: the `supersedes` clause of %s lacks %s; nothing was changed"
              % (group[0], ", ".join(sorted({d for d, _o in lacking}))))
        for d, o in lacking:
            print("  %s is linked by `modifies` or `modified by` to %s, which the clause names." % (d, o))
        print("The set is never narrowed, only added to (TC-D158 (2)): run `dq-design consolidate --plan %s %s` for the whole "
              "set, and write the new decision with a `supersedes` clause that names every decision of it and a map row "
              "for every point." % (" ".join(every), " ".join(sorted({d for d, _o in lacking}))))
        return 2
    problems = check_group(grammar, group, old)
    if problems:
        print("error: the clause map of %s fails `--check-map`; nothing was changed" % " ".join(group))
        for message in problems:
            print(message)
        print("Correct the map, then run `dq-design consolidate --check-map %s` until it exits 0." % " ".join(group))
        return 2
    return run(grammar, group[0], today=today, limit=limit, show_all=show_all, group=group)


def run(grammar, ident, today=None, limit=None, show_all=False, group=None):
    """`dq-design consolidate <id>` (TC-D110, TC-D133): repoints the citations and prints each change as file, line, old id
    and new id, then the outstanding work, which is computed from the repository and so is the same on every run, as a
    batch of `limit` items (`[consolidate] batch` by default, every item with `show_all`). Exit code 0 when nothing is
    outstanding, 1 when items remain, 2 on an error."""
    today = today or datetime.date.today()
    from .consolidate_map import load_map  # it imports this module
    try:
        members = list(dict.fromkeys([ident] + list(group or ())))
        old = superseded_by(grammar, ident)
        for member in members[1:]:  # a part names the old decisions it takes from too; the refusals are the caller's
            try:
                old.extend(o for o in superseded_by(grammar, member) if o not in old)
            except ConsolidateError:
                pass
    except ConsolidateError as e:
        print("error: %s" % e)
        return 2
    cmap = load_map(grammar, members) or None  # TC-D155: with no row at all, a numbered citation stays held (TC-D130)
    limit = limit or grammar.cfg.consolidate_batch
    designs = {os.path.normcase(os.path.abspath(p)) for p in design_files(grammar)}
    targets = modifies_points(grammar, ident)
    before = modifies_map(grammar)
    dropped = cmap.dropped() if cmap else {}  # TC-D156: the old decisions that have a dropped point
    kept = [o for o in old if o not in dropped]  # their tests are not renamed (TC-D156 (3))
    pattern, collided = (name_pattern(kept) if kept else None), set()
    history = [glob_regex(p) for p in grammar.cfg.consolidate_history_files]  # TC-D135: neither edited nor listed
    docs = [p for p in _doc_files(grammar) if not ignored(grammar.rel(p), history)]
    sources = sorted((p for p in _source_files(grammar) if not ignored(grammar.rel(p), history)), key=grammar.rel)
    total, files, clashes, numbered, edits = 0, 0, [], [], []
    # the sources first: the names that collide there stay in the design tree too
    for path in sources + docs:
        is_design = os.path.normcase(os.path.abspath(path)) in designs
        changes, revised, left, nums, merges = consolidate_file(path, grammar, old, ident, today, is_design, pattern,
                                                                collided, path in sources, targets, cmap, dropped)
        rel = grammar.rel(path)
        edits.extend((rel, n, was, "%s:%d: merged the repeated entries of %s: %s -> %s\n  reread the `Done when` and "
                      "`Deliverables` of this implementation item, which may describe the old split (TC-D140 (4))"
                      % (rel, n, ident, was, now)) for n, was, now in merges)
        numbered.extend((rel, n, held, numbers, text) for n, held, numbers, text in nums)
        edits.extend((rel, n, was, "%s:%d: %s -> %s" % (rel, n, was, now)) for n, was, now in changes)
        edits.extend((rel, 0, r, "%s: %s is approved; its tag gains `revised %s`" % (rel, r, today.isoformat()))
                     for r in revised)
        clashes.extend((rel, n, name) for n, name in left)
        total += len(changes)
        files += bool(changes)
    # TC-D114: a decision whose `modifies` clause was repointed to `ident` is listed in the `modified by` of `ident`
    moved = [(d, modifies_points(grammar, d).get(ident, ())) for d, ids in modifies_map(grammar).items()
             if d != ident and ident in ids and ident not in before.get(d, [])]
    for path, n, was, now in add_reverse_links(grammar, ident, moved):
        rel = grammar.rel(path)
        edits.append((rel, n, was, "%s:%d: %s -> %s" % (rel, n, was, now)))
        total += 1
        files += 1
    print(GUIDE_LINE)  # TC-D134 (2): the first line
    for edit in sorted(edits, key=lambda e: e[:3]):  # TC-D133 (2): by path, line and id
        print(edit[3])
    print("%d citation%s repointed to %s in %d file%s" % (total, "" if total == 1 else "s", ident, files,
                                                          "" if files == 1 else "s"))
    repeated = [(grammar.rel(p), n, text) for p in docs for n, text in repeated_rows(p, grammar, ident)]
    others = other_files(grammar, old, sources + docs)  # TC-D132: files that no scan reads; never edited
    rests = dropped_work(grammar, dropped, sources, history) if dropped else None  # TC-D156
    parts = sections(numbered, others, repeated, clashes, grammar, ident, old, pattern, cmap, rests)
    count = sum(len(items) for _n, _h, items in parts)
    if not count:
        print("The edits were applied; nothing needs review. Next: run `dq-design build --strict`, and leave the diff "
              "for the user. %s" % GUIDE_LINE)
        return 0
    shown = count if show_all else min(limit, count)
    detail = ", ".join("%d %s" % (len(items), name) for name, _h, items in parts if items)
    summary = "SHOWING %d OF %d OUTSTANDING ITEMS; %d NOT SHOWN (%s)" % (shown, count, count - shown, detail)
    print(summary)
    left = shown
    for _name, heading, items in parts:
        if not items or left <= 0:
            continue
        print(heading)
        for item in items[:left]:
            print("\n".join(item))
        left -= min(left, len(items))
    print("%s. The edits were applied; %d item%s need%s review before `build --strict` passes. Correct the shown items, "
          "then run `dq-design consolidate --finalize %s` again. %s"
          % (summary, count, "" if count == 1 else "s", "s" if count == 1 else "", " ".join(members), GUIDE_LINE))
    return 1
