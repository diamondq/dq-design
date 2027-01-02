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
"""The grammar of the heading, the Summary line and the fields of an implementation item (MI-D44, P-C93).

An implementation item of an `implementation.md` is

    ### MI-I24 Title

    Summary: MI-I24 Status: blocked Blocked By: MI-Q3, MI-D9 Desc: <text>

    - *Covers:* `MI-D44` (2, 3)
    - *Implementation Item Dependencies:* MI-I23

This module is pure: it imports nothing of the model, so the Migration Step `tag-spellings` (MI-I25) and the checks can use it. It reads one
line (`read_summary`, `read_heading`), the fields of an implementation item (`read_fields`) or a whole file (`read_file`), and each
returns what it read, a `Malformed` (the line is, or tries to be, one of these and breaks the grammar; it carries every
reason, each naming the rule and the fix), or `None` (the line is not one at all). The shape is that of `change_grammar`
(MI-D43) and `tag_grammar` (MI-D36 to MI-D38), with one deliberate difference: `Blocked By` keeps its column instead of
taking the clause form of the other kinds (MI-D44 (1)).

It does not know whether an id exists, what a finding is called or which files exist; the checks keep those (MI-D44 (6)).
The words and the names of the fields live here and nowhere else (TC-D81 fixes the words).
"""
import re
from collections import OrderedDict
from dataclasses import dataclass, field

WORDS = ("todo", "blocked", "in progress", "done", "dropped", "superseded")  # MI-D68 (1): `superseded` is bare
FIELD_NAMES = ("Covers", "Deliverables", "Done when", "Implementation Item Dependencies", "Builds On", "Evidence",
               "Known gaps", "Manual", "Superseded By")  # MI-D68 (2): `Superseded By` holds one implementation item id
ID_FIELDS = ("Covers", "Implementation Item Dependencies", "Builds On")  # MI-D44 (3): ids only (Covers: with points)

_SEP = r"(?:,[ ]|[ ]and[ ])"
_FIELD = re.compile(r"^- \*(?P<name>[A-Za-z][A-Za-z ]*):\*(?:[ ](?P<text>\S.*?))?[ \t]*$")
# A bullet that looks like a field (a name between emphasis marks with a colon beside them) and is not one.
_LOOKS = re.compile(r"^[-*+]\s+(?P<m>\*|_)\s*(?P<name>[A-Za-z][A-Za-z ]*?)\s*(?P<c1>:)?\s*(?P=m)\s*(?P<c2>:)?")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


@dataclass(frozen=True)
class Summary:
    """A Summary line that is read: `blocked_by` is the ids (or bare prefixes) of its `Blocked By:` list."""
    id: str
    status: str
    blocked_by: tuple
    desc: str


@dataclass(frozen=True)
class Heading:
    id: str
    title: str


@dataclass(frozen=True)
class Malformed:
    """A line that is, or tries to be, a Summary line, a heading or a field and breaks the grammar."""
    id: str  # the id when one can be read, else ""
    reasons: tuple
    line: int = 0  # the 1-based line in the file, set by read_item, read_fields and read_file


@dataclass(frozen=True)
class Field:
    name: str
    text: str
    line: int
    ids: tuple = ()
    refs: tuple = ()  # `Ref` of `Covers` and `Builds On` (decisions with points, MI-D60); empty when the list is not read


@dataclass
class Item:
    """One implementation item read: the heading, every Summary line, the fields and every problem."""
    id: str
    title: str = ""
    heading_line: int = 0
    heading: object = None  # a Heading or a Malformed
    summaries: list = field(default_factory=list)  # (line number, Summary or Malformed), in file order
    summary: object = None  # the first Summary line, when it is read
    summary_first: bool = False  # the first non-blank line under the heading is a `Summary:` line
    fields: OrderedDict = field(default_factory=OrderedDict)  # name -> Field
    problems: list = field(default_factory=list)  # Malformed, with the line
    body: list = field(default_factory=list)  # the lines under the heading


@dataclass
class File:
    """One implementation file read: its implementation items and the Summary lines that belong to none."""
    items: list = field(default_factory=list)
    strays: list = field(default_factory=list)  # Malformed, with the line (MI-D44 (4))


def _rule(n, text):
    return "MI-D44 (%d): %s" % (n, text)


def _id_pats(prefix, project):
    own = r"(?:%s)-[DQRI]\d+|%s-[CG]\d+" % (prefix, re.escape(project))
    # An id of another project (`<project>-<id>`) is an id: the list is well formed, the id is not returned, and the check of
    # MI-D27 (`project-id-misplaced`) reports it.
    foreign = r"(?:[a-z][a-z0-9_.-]*?-)?"
    return own, foreign


def covers_none(text):
    """MI-D47 (1): `none (<reason>)`, the `Covers:` of an implementation item that covers no decision on purpose: the word `none`, one
    space, and one balanced parenthetical with a reason in it, and nothing before or after."""
    text = (text or "").strip()
    if not text.startswith("none (") or not text.endswith(")"):
        return False
    depth = 0
    for k in range(5, len(text)):
        if text[k] == "(":
            depth += 1
        elif text[k] == ")":
            depth -= 1
            if depth == 0 and k != len(text) - 1:
                return False  # the first parenthesis closes early: text follows it
            if depth < 0:
                return False
    return depth == 0 and bool(text[6:-1].strip())


def _list(text, prefix, project, bare=False):
    """(the ids of a list written as `a, b and c`, plain or in backticks; whether the whole text is such a list). With
    `bare`, a subsystem prefix on its own is an entry (`Blocked By`). `Covers` and `Builds On` are read by `_refs`."""
    own, foreign = _id_pats(prefix, project)
    one = re.compile(r"`?(?P<id>%s(?:%s))`?" % (foreign, own))
    bare_re = re.compile(r"`?(?P<id>(?:%s))`?" % prefix) if bare else None
    text = text.strip()
    if not text:
        return (), True
    out, i, n = [], 0, len(text)
    while True:
        m = one.match(text, i)
        if m is None and bare_re is not None:
            m = bare_re.match(text, i)
        if m is None:
            return tuple(out), False
        found = m.group("id")
        if bare or re.fullmatch(own, found):  # `Blocked By` keeps another project's id, which `project-id-misplaced` reports
            out.append(found)
        i = m.end()
        if i == n:
            return tuple(out), True
        s = re.compile(_SEP).match(text, i)
        if s is None or s.end() == n:
            return tuple(out), False
        i = s.end()


def _numbers_only(group):
    """MI-D61 (1): a parenthetical of numbers only (with the separators `, ` and ` and `, and the range signs the reader then
    refuses) is the points; any other is the note."""
    rest = re.sub(r"\band\b|\bto\b", " ", group)
    return bool(re.fullmatch(r"[\d\s,\-–]+", rest)) and any(c.isdigit() for c in rest)


def _repeat_reason(field, kept, repeated, wire, back, refs_mod):
    """CX-D59 (2): the reason for an id named more than once in `Covers:` or `Builds On:`: name it once, the merged text with
    the points joined, and reread `Done when` and `Deliverables`, which may describe the old split."""
    lists = []
    for ident, pts in kept:
        read = refs_mod.read_any_refs(wire(ident) + (" (%s)" % pts if pts is not None else ""))
        if isinstance(read, refs_mod.BadRefs):
            lists = None
            break
        lists.append(read)
    names = ", ".join("`%s`" % i for i in repeated)
    head = "%s named more than once in `%s:`; name each decision once in the field" % (names, field)
    tail = ("; reread the `Done when` and `Deliverables` of the implementation item, which may describe the old split "
            "(CX-D59)")
    if lists is None:
        return head + ", with its points in one group" + tail
    merged = refs_mod.merge_refs(*lists)
    text = ", ".join("`%s`%s" % (back.get(r.id, r.id), " (%s)" % ", ".join(str(p) for p in r.points) if r.points else "")
                     for r in merged)
    return head + ", with its points joined: `- *%s:* %s` (keep anything else written after an id)%s" % (field, text, tail)


def _refs(text, prefix, project, decisions):
    """MI-D60, MI-D61: the `Covers` (`decisions`) or `Builds On` list as (ids, refs, reasons). An entry is an id (plain or in
    backticks, a foreign project's dropped), then the points (a parenthetical of numbers only) and then the note (any other
    parenthetical), each at most once and in that order; the shared readers of `refs` read the rest. `ids` is every id in
    the list, a repeat included; `refs` is empty when the list is not read; `reasons` is empty when it is."""
    from . import refs as refs_mod
    own, foreign = _id_pats(prefix, project)
    proj = re.escape(project)
    text = text.strip()
    if not text:
        return (), (), ()
    if decisions and covers_none(text):
        return (), (), ()  # MI-D47: an implementation item that covers no decision on purpose
    one = re.compile(r"`?(?P<id>%s(?:%s))`?" % (foreign, own))
    field = "Covers" if decisions else "Builds On"
    what = ("`Covers:` holds decision ids" if decisions else "`Builds On:` holds ids only") + (
        ", each optionally followed by its points (a parenthetical of numbers only),"
        " separated by `, ` or ` and `, with nothing else and no final period (an empty list is empty); write `- *%s:* <id> "
        "(2, 3), <id>`" % field)
    entries, reasons, i, n = [], [], 0, len(text)
    while True:
        m = one.match(text, i)
        if m is None:
            reasons.append(what)
            break
        ident = m.group("id")
        i = m.end()
        groups = []
        while text.startswith(" (", i):
            depth, j = 0, i + 1
            while j < n:
                if text[j] == "(":
                    depth += 1
                elif text[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            if j >= n:
                break
            groups.append(text[i + 2:j])
            i = j + 1
        if text.startswith(" (", i):
            reasons.append(what + " (a parenthesis is not closed)")
            break
        kinds = [_numbers_only(g) for g in groups]
        if kinds.count(True) > 1:
            reasons.append("`%s` has two groups of points; write the points once, in one group (MI-D61 (1))" % ident)
        if kinds.count(False) > 1:
            reasons.append("`%s` has two notes; remove one (MI-D61 (1))" % ident)
        if False in kinds and True in kinds and kinds.index(False) < kinds.index(True):
            reasons.append("the text in parentheses of `%s` comes before its points; write the points first, directly after the id (MI-D61 (1))"
                           % ident)
        points = next((g for g, k in zip(groups, kinds) if k), None)
        entries.append((ident, points))
        if i == n:
            break
        sm = re.compile(_SEP).match(text, i)
        if sm is None or sm.end() == n:
            reasons.append(what)
            break
        i = sm.end()
    # another project's id is not returned; `project-id-misplaced` reports it
    kept = [(ident, pts) for ident, pts in entries if re.fullmatch(own, ident)]
    if decisions:
        only = [(ident, pts) for ident, pts in kept if re.fullmatch(r"(?:%s)-D\d+" % prefix, ident)]
        if len(only) != len(kept):
            reasons.append("`Covers:` holds decision ids only (MI-D44 (3))")
        kept = only
    ids = tuple(ident for ident, _ in kept)
    if reasons:
        return ids, (), tuple(reasons)
    if not kept:
        return ids, (), ()

    def wire(ident):  # the shared readers know the project's change and goal ids as `P-`
        return re.sub(r"^%s-" % proj, "P-", ident) if re.fullmatch(r"%s-[CG]\d+" % proj, ident) else ident

    back = {wire(ident): ident for ident in ids}
    wtext = ", ".join(wire(ident) + (" (%s)" % pts if pts is not None else "") for ident, pts in kept)
    got = refs_mod.read_decision_refs(wtext) if decisions else refs_mod.read_any_refs(wtext)
    if isinstance(got, refs_mod.BadRefs):
        reasons = list(got.reasons)
        repeated = sorted({i for i in ids if ids.count(i) > 1})
        if repeated:  # CX-D59: the repeat says to name the decision once, with the merged text
            reasons = [r for r in reasons if "named more than once" not in r]
            reasons.append(_repeat_reason(field, kept, repeated, wire, back, refs_mod))
        return ids, (), tuple(reasons)
    return ids, tuple(refs_mod.Ref(back.get(r.id, r.id), r.points) for r in got), ()


def read_summary(line, prefix, project="P"):
    """The Summary line of an implementation item: a `Summary`, a `Malformed`, or None when the line is not one."""
    if not re.match(r"^summary\s*:", line, re.I):
        return None
    line = line.rstrip()
    if not line.startswith("Summary:"):
        return Malformed("", (_rule(4, "the line starts `%s`; write `Summary:`" % line.split(":")[0]),))
    shape = "Summary: <id> Status: <word> Blocked By: <ids> Desc: <text>"
    m = re.match(r"^Summary:\s*(?P<id>\S*)\s*Status:\s*(?P<status>.*?)\s*Blocked By:\s*(?P<by>.*?)\s*Desc:\s*(?P<desc>.*)$",
                 line)
    ident = re.match(r"^Summary:\s*(\S+)", line)
    ident = ident.group(1) if ident and re.fullmatch(r"(?:%s)-I\d+" % prefix, ident.group(1)) else ""
    if m is None:
        return Malformed(ident, (_rule(1, "the line is not `%s`: the parts are missing or in another order; write it in "
                                          "that order" % shape),))
    reasons = []
    if not re.fullmatch(r"(?:%s)-I\d+" % prefix, m.group("id")):
        reasons.append(_rule(1, "`%s` is not the id of an implementation item (`<prefix>-I<n>`)" % m.group("id")))
    word = m.group("status")
    if word not in WORDS:
        if word.lower() in WORDS:
            reasons.append(_rule(1, "the status word `%s` is lower case; write `%s`" % (word, word.lower())))
        else:
            reasons.append(_rule(1, "`%s` is not a status word of an implementation item; the words are %s, and a word "
                                    "takes nothing after it" % (word, ", ".join("`%s`" % w for w in WORDS))))
        word = None
    by, ok = _list(m.group("by"), prefix, project, bare=True)
    if not ok:
        reasons.append(_rule(1, "`Blocked By:` is empty or a list of ids separated by `, ` or ` and `, plain or in "
                                "backticks (or bare subsystem prefixes), with no other text and no final period; write "
                                "`Blocked By: <id>, <id>`"))
    elif word == "blocked" and not by:
        reasons.append(_rule(1, "a `blocked` implementation item names nothing in `Blocked By:`; write the ids it waits on, or the "
                                "status it really has"))
    elif word is not None and word != "blocked" and by:
        reasons.append(_rule(1, "`Blocked By:` is empty unless the status is `blocked`; empty it, or write `Status: "
                                "blocked`"))
    desc = m.group("desc").strip()
    if not desc:
        reasons.append(_rule(1, "`Desc:` is empty; write a short text after it"))
    rebuilt = " ".join(["Summary:", m.group("id"), "Status:", m.group("status"), "Blocked By:"]
                       + ([m.group("by")] if m.group("by") else []) + ["Desc:", desc])
    if desc and line != rebuilt and not any("one space" in r for r in reasons):
        reasons.append(_rule(1, "write one space between the parts (`%s`)" % shape))
    if reasons:
        return Malformed(ident, tuple(reasons))
    return Summary(m.group("id"), word, by, desc)


def _mechanical_list(text):
    """MI-D44 (5): an ids list without its final period, and `nothing` or `none` as the empty list."""
    text = text.strip()
    if text.endswith("."):
        text = text[:-1].rstrip()
    return "" if text.lower() in ("nothing", "none") else text


def rewrite_summary(line, prefix, project="P"):
    """The Summary line as the Migration Step `tag-spellings` writes it (MI-D44 (5)): a final period or `nothing`/`none` of `Blocked By:` taken
    off, and one space between the parts. None when the line is not a Summary line or nothing changes (a person fixes what
    is left)."""
    m = re.match(r"^Summary:\s*(?P<id>\S+)\s*Status:\s*(?P<status>.*?)\s*Blocked By:\s*(?P<by>.*?)\s*Desc:\s*(?P<desc>.*?)\s*$",
                 line)
    if m is None:
        return None
    by = _mechanical_list(m.group("by"))
    out = " ".join(["Summary:", m.group("id"), "Status:", m.group("status"), "Blocked By:"] + ([by] if by else [])
                   + ["Desc:", m.group("desc")])
    return None if out == line else out


def rewrite_field(line, prefix, project="P"):
    """A field line of ids as the Migration Step `tag-spellings` writes it (MI-D44 (5)): no final period, and `nothing`/`none` as the empty
    list. None when the line is not one of those fields, the result is not a list the grammar reads, or nothing changes."""
    m = _FIELD.match(line)
    if m is None or m.group("name") not in ID_FIELDS:
        return None
    name = m.group("name")
    text = _mechanical_list(m.group("text") or "")
    if name == "Covers" and (m.group("text") or "").strip().rstrip(".").strip().lower() in ("nothing", "none"):
        return None  # MI-D47 (4): a bare `none` or `nothing` needs a reason, which a person writes
    if name in ("Covers", "Builds On"):
        if _refs(text, prefix, project, name == "Covers")[2]:
            return None
    elif not _list(text, prefix, project)[1]:
        return None
    out = "- *%s:*%s" % (name, " " + text if text else "")
    return None if out == line else out


def read_heading(line, prefix):
    """The `### <id> <title>` heading: a `Heading`, a `Malformed`, or None when the line is not a heading naming an id."""
    pid = r"(?:%s)-I\d+" % prefix
    loose = re.match(r"^###(?!#)\s*(%s)\b(.*)$" % pid, line)
    if not loose:
        return None
    m = re.match(r"^### (%s) (\S.*)$" % pid, line.rstrip())
    if m:
        return Heading(m.group(1), m.group(2).strip())
    why = ("the heading has no title" if not loose.group(2).strip()
           else "write one space each side of the id")
    return Malformed(loose.group(1), (_rule(2, "%s; write `### <id> <title>`" % why),))


def _looks_like_field(line):
    m = _LOOKS.match(line)
    return bool(m and (m.group("c1") or m.group("c2")))


def read_fields(lines, prefix, project="P", first_line=1):
    """The fields of the body of an implementation item: (OrderedDict of name -> Field, the problems as Malformed with their line). A field
    line is `- *Name:* text`; a nested bullet or a continuation line is part of the field above it."""
    fields, problems, cur, fence = OrderedDict(), [], None, None
    for n, line in enumerate(lines, first_line):
        f = _FENCE.match(line)
        if f:
            fence = None if fence == f.group(1)[0] else (fence or f.group(1)[0])
            if cur:
                old = fields[cur]
                fields[cur] = Field(old.name, (old.text + " " + line.strip()).strip(), old.line)
            continue
        if fence:
            if cur:
                old = fields[cur]
                fields[cur] = Field(old.name, (old.text + " " + line.strip()).strip(), old.line)
            continue
        m = _FIELD.match(line)
        if m:
            name = m.group("name")
            cur = None
            if name not in FIELD_NAMES:
                near = [x for x in FIELD_NAMES if x.lower() == name.lower()]
                fix = "write `%s`" % near[0] if near else "the names of an implementation item's fields are %s" % (
                    ", ".join("`%s`" % x for x in FIELD_NAMES))
                problems.append(Malformed("", (_rule(3, "`%s` is not a field of an implementation item; %s" % (name, fix)),), n))
            elif name in fields:
                problems.append(Malformed("", (_rule(3, "the field `%s` is written twice (line %d); keep one"
                                                      % (name, fields[name].line)),), n))
            else:
                fields[name] = Field(name, (m.group("text") or "").strip(), n)
                cur = name
            continue
        if _looks_like_field(line):
            problems.append(Malformed("", (_rule(3, "the line looks like a field and is not; write `- *Name:* text` with "
                                                  "one space after the colon"),), n))
            cur = None
        elif cur and line.strip():
            old = fields[cur]
            fields[cur] = Field(old.name, (old.text + " " + line.strip()).strip(), old.line)
        else:
            cur = None
    for name, f in list(fields.items()):
        if name == "Superseded By":  # MI-D68 (2): one implementation item id, plain or in backticks, and nothing else
            ids, ok = _list(f.text, prefix, project)
            ids = tuple(i for i in ids if re.fullmatch(r"(?:%s)-I\d+" % prefix, i))
            fields[name] = Field(name, f.text, f.line, ids)
            if not ok or len(ids) != 1 or not re.fullmatch(r"`?(?:%s)-I\d+`?" % prefix, f.text.strip()):
                problems.append(Malformed("", (_rule(3, "`Superseded By:` holds one implementation item id of this project, plain or "
                                                        "in backticks, with no other text and no final period; write "
                                                        "`- *Superseded By:* <id>` (MI-D68 (2))"),), f.line))
            continue
        if name not in ID_FIELDS:
            continue
        if name in ("Covers", "Builds On"):
            ids, refs, reasons = _refs(f.text, prefix, project, name == "Covers")
            fields[name] = Field(name, f.text, f.line, ids, refs)
            if reasons:
                problems.append(Malformed("", tuple(_rule(3, r) for r in reasons), f.line))
            continue
        ids, ok = _list(f.text, prefix, project)
        fields[name] = Field(name, f.text, f.line, ids)
        if not ok:
            why = ("`%s:` holds ids only, separated by `, ` or ` and `, plain or in backticks, with no range, no "
                   "prose, no word such as `none` and no final period (an empty list is empty); write `- *%s:* "
                   "<id>, <id>`" % (name, name))
            problems.append(Malformed("", (_rule(3, why),), f.line))
    problems.sort(key=lambda p: p.line)
    return fields, problems


def read_item(heading, lines, prefix, project="P", first_line=1):
    """One implementation item: `heading` is the (line number, line) of its `### ` line and `lines` are the lines under it, the first of
    which is on file line `first_line`."""
    hline, htext = heading
    h = read_heading(htext, prefix)
    item = Item(h.id, getattr(h, "title", ""), hline, h, body=lines)
    if isinstance(h, Malformed):
        item.problems.append(Malformed(h.id, h.reasons, hline))
    fence = None
    for i, line in enumerate(lines):
        f = _FENCE.match(line)
        if f:
            fence = None if fence == f.group(1)[0] else (fence or f.group(1)[0])
            continue
        if fence:
            continue
        s = read_summary(line, prefix, project)
        if s is None:
            continue
        item.summaries.append((first_line + i, s))
        if isinstance(s, Malformed):
            item.problems.append(Malformed(s.id or item.id, s.reasons, first_line + i))
        elif len(item.summaries) == 1:
            item.summary = s  # the first Summary line counts, whether or not a later one is read
    first = next((l for l in lines if l.strip()), "")
    item.summary_first = first.startswith("Summary:")
    if item.summaries and not item.summary_first:
        item.problems.append(Malformed(item.id, (_rule(4, "the heading is not directly followed by the Summary line; put "
                                                          "it right under the heading"),), hline))
    item.fields, fp = read_fields(lines, prefix, project, first_line)
    item.problems += fp
    item.problems.sort(key=lambda p: p.line)
    return item


def read_file(lines, prefix, project="P", first_line=1):
    """A whole `implementation.md`: its implementation items (from each `### <id>` heading to the next `## ` or implementation item heading) and the
    Summary lines outside every implementation item, which are reported with the rule instead of being read (MI-D44 (4))."""
    out = File()
    cur, fence = None, None  # cur: [heading (line, text), first body line number, body lines]

    def close():
        if cur is not None:
            out.items.append(read_item(cur[0], cur[2], prefix, project, cur[1]))

    for n, line in enumerate(lines, first_line):
        f = _FENCE.match(line)
        if f:
            fence = None if fence == f.group(1)[0] else (fence or f.group(1)[0])
        if not fence and not f and (read_heading(line, prefix) is not None or line.startswith("## ")):
            close()
            cur = None
            if line.startswith("###"):
                cur = [(n, line), n + 1, []]
            continue
        if cur is not None:
            cur[2].append(line)
        elif not fence and not f and re.match(r"^summary\s*:", line, re.I):
            s = read_summary(line, prefix, project)
            out.strays.append(Malformed(getattr(s, "id", ""), (_rule(4, "a Summary line belongs under the `### <id>` "
                                                                        "heading of its implementation item; this one is outside every "
                                                                        "implementation item"),) + (tuple(s.reasons)
                                                                                      if isinstance(s, Malformed) else ()), n))
    close()
    return out
