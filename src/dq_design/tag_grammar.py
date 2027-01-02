"""The grammar of the first line of a decision, a question and a research topic (MI-D36 to MI-D39, P-C86).

    - **XX-Dn** *(<status>[; <clause>]*)* <text>

This module is pure: it imports nothing of the model, so the migration (TC-D89), the checks (CX-D30) and the guard can all use it. It reads one line and returns one of

- `None`: the line is not a design record item at all (so that CX-I25 can tell it from a line that tries to be one);
- an `ItemTag`: the line is a design record item, with its status, its clauses and the ids they name;
- a `Malformed`: the line is, or tries to be, a design record item and breaks the grammar; it carries every reason, each naming the
  rule and the fix, and the id when one can be read (CX-D30 (3)).

It does not know whether an id exists, or which prefixes the project has; the checks keep those (MI-D36 (4)).
The words and the closed detail of each clause live here and in `config.py` (TAG_WORDS and the tables beside it), and
nowhere else.

An old spelling is rejected with the new spelling named (TC-D91 (3)). The rewrite that `dq-design init` makes in its
Migration Step `tag-spellings` (TC-D89 (2), TC-D147) and the approval guard uses (CX-D31) stays at the end of this module; nothing reads through it.
"""
import re
from dataclasses import dataclass, field

from . import config
from .refs import (ANY, DEC, ID, NUMBERS, QUE, RES, SEP, BadRefs, Ref, format_refs, merge_refs,  # noqa: F401
                   read_any_refs, read_decision_refs)

DATE = r"\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"


def _list(one):
    return rf"{one}(?:{SEP}{one})*"


_KIND_NAME = {"D": "decision", "Q": "question", "R": "research"}
_WORDS = sorted({w for words in config.TAG_WORDS.values() for w in words}, key=lambda w: (-len(w), w))

# MI-D60 (6), MI-D62 (1): the text of one clause, with a point group `(2, 3)` allowed in it, is defined here and nowhere
# else. A clause holds no `;` and no parenthesis outside a group, so a tag ends at the first `)*` outside a group.
_CLAUSE_TEXT = r"(?:[^;()]|\([^()]*\))+"
# The whole tag, as `read_tag` reads it without its line, and as a line holds it.
_TAG_BODY = rf"(?P<status>{'|'.join(_WORDS)})(?P<clauses>(?:;[ ]{_CLAUSE_TEXT})*)"
_TAG = re.compile(rf"\*\({_TAG_BODY}\)\*\Z")
# Whatever a tag holds between `*(` and `)*`, a bad one too: it tells a bad tag from a bad shape. A tag ends at the
# first `)*` outside a point group (MI-D60 (6)); this is the one place that says where a tag is (MI-D62 (1)).
_INNER = r"(?:[^()]|\([^()]*\)|\()*"
_TAG_ANY = rf"\*\({_INNER}\)\*"
_FIND = re.compile(rf"\*\((?P<inner>{_INNER})\)\*")


@dataclass(frozen=True)
class TagSpan:
    """Where a tag stands in a text (`find_tag`): `text` is the tag with its `*(` and `)*`, `inner` what lies between."""
    inner: str
    start: int
    end: int

    @property
    def text(self):
        return "*(%s)*" % self.inner


def find_tag(text, pos=0, search=False):
    """The `TagSpan` of the tag that starts at `pos` of `text` (with `search`, the first one at or after `pos`), or None.
    The tag is found whatever it holds, a bad one too; `read_tag` judges it (MI-D62 (1))."""
    m = _FIND.search(text, pos) if search else _FIND.match(text, pos)
    return TagSpan(m.group("inner"), m.start(), m.end()) if m else None


def clause_parts(inner):
    """The text between `*(` and `)*` as (status text, [(name, detail)]), read as far as it goes and not judged: a clause is
    split at `; `, and one with no known name has the name None and the whole segment as its detail. `render_inner` is its
    inverse, byte for byte (MI-D62 (3))."""
    segs = inner.split("; ")
    out = []
    for seg in segs[1:]:
        m = CLAUSE.match(seg)
        out.append((m.group("name"), m.group("detail")) if m else (None, seg))
    return segs[0], out


def render_inner(status, clauses):
    """The text between `*(` and `)*` of a status and a list of (name, detail) pairs, as `clause_parts` reads it."""
    out = [status]
    for name, detail in clauses:
        out.append(detail if name is None else name if detail is None else "%s %s" % (name, detail))
    return "; ".join(out)


def edit_line_tag(line, edit):
    """The line of a design record item with its tag changed by `edit(status, clauses)`, which returns the new status and
    list of (name, detail) pairs, or None for no change; the rest of the line stays as it was (MI-D62 (3)). Returns the
    line, or None when it has no design record item head and tag. `edit` may look at the model of the tag only."""
    h = _HEAD.match(line)
    span = find_tag(line, h.end()) if h else None
    if span is None:
        return None
    status, clauses = clause_parts(span.inner)
    changed = edit(status, clauses)
    if changed is None:
        return line
    return line[:span.start] + "*(%s)*" % render_inner(*changed) + line[span.end:]


def modification_refs(inner, names=("modifies", "modified by")):
    """{name: [Ref]} for the list clauses `names` of the tag text `inner` (with or without its status), as far as it can be
    read: a clause that is not a list of references gives the decision ids it holds, each bare (the tag guard reads a
    tag that `check` reports as malformed too)."""
    out = {name: [] for name in names}
    for name, detail in clause_parts(inner)[1]:
        if name not in out or not detail:
            continue
        read = _REF_READERS[name](detail)
        out[name].extend(read if not isinstance(read, BadRefs) else [Ref(i) for i in re.findall(DEC, detail)])
    return out

# MI-D36 (4): the one pattern for the line. The `clauses` group is read, in full, by CLAUSE below.
ITEM = re.compile(rf"""
^(?P<indent>[ ]*)-[ ]\*\*(?P<id>(?P<prefix>[A-Z]{{2,3}})-(?P<kind>[DQR])(?P<num>[1-9]\d*))\*\*
[ ]\*\({_TAG_BODY}\)\*
[ ](?P<text>\S.*)$
""", re.X)

# What a line that shows the id and a tag looks like, whatever the tag holds: it tells a bad tag from a bad shape.
_ENVELOPE = re.compile(rf"^(?P<indent>[ ]*)-[ ]\*\*(?P<id>[A-Z]{{2,3}}-[DQR][1-9]\d*)\*\*[ ]\*\((?P<inner>{_INNER})\)\*(?P<rest>.*)$")
# The head of a design record item line, up to where its tag starts (for `edit_line_tag`).
_HEAD = re.compile(r"^[ ]*-[ ]\*\*[A-Z]{2,3}-[DQR]\d+\*\*\s*")
# A line that tries to be a design record item: a bullet, the id in any case, bold or not, with or without a colon.
_ALMOST = re.compile(r"^[ ]*[-*+][ ]+(?:\*\*|__)?(?P<id>[A-Za-z]{2,3}-[DdQqRr]\d+)(?:[ :*_]|$)")
_SECOND_TAG = re.compile(r"^\s*\*?\(")

# The closed detail of each clause (MI-D38). Each is matched in full against the text after the clause name and a space.
_DETAIL = {
    "by:done": (_list(rf"(?:{DEC}|{RES})"), "one or more decision or research topic ids, separated by `, ` or ` and `"),
    "by:superseded:D": (DEC, "one decision id"),
    "by:superseded:Q": (QUE, "one question id"),
    "by:replaced": (DEC, "one decision id"),  # MI-D64 (1): each replaced decision has one successor
    "by:blocked": (_list(ANY), "one or more ids, separated by `, ` or ` and `"),
    "proposed by": (_list(DEC), "one or more decision ids, separated by `, ` or ` and `"),
    "findings": (r"research/[^\s;)/]+\.md", "a path of the form `research/<file>.md`"),
    "until": (_list(rf"(?:{DEC}|{QUE}|{RES}|P-C\d+)"),
              "one or more ids of a decision, a question, a research topic or a change, separated by `, ` or ` and `"),
    "settles": (rf"(?:{_list(QUE)}|P-C\d+(?:[ ]questions?[ ]{NUMBERS})?)",
                "one or more question ids, `P-Cnn`, or `P-Cnn question[s] <numbers>` (`1, 4 and 7`, no ranges)"),
    "supersedes": (_list(DEC), "one or more decision ids, separated by `, ` or ` and `, each once"),  # MI-D51 (1)
    "replaces": (_list(DEC), "one or more decision ids, separated by `, ` or ` and `, each once"),  # MI-D64 (1)
    "part of": (DEC, "one decision id"),  # MI-D67 (2): the head of the consolidation the decision is a part of
    "revised": (DATE, "a date `YYYY-MM-DD`"),
}
_DETAIL = {k: (re.compile(p + r"\Z"), d) for k, (p, d) in _DETAIL.items()}
# The clauses whose detail is a list of references that may carry points (MI-D60 (2)), each read by `refs.py`.
_REF_READERS = {
    "modifies": lambda detail: read_decision_refs(detail),
    "modified by": lambda detail: read_decision_refs(detail, on=True),
    "see": lambda detail: read_any_refs(detail),
}

# The clause words, longest first, so `modified by` is not read as `by`. Old words are named here only to be rejected.
_CLAUSE_NAMES = ("modified by", "proposed by", "modifies", "supersedes", "replaces", "part of", "settles", "findings", "revised", "rationale", "see", "until", "by")
_LIST_CLAUSES = ("proposed by", "until", "supersedes", "replaces")  # with the three of `_REF_READERS`: the clauses that take a list
CLAUSE = re.compile(r"^(?P<name>%s)(?:[ ](?P<detail>.*))?$" % "|".join(_CLAUSE_NAMES))

# The old spellings and what replaces them (TC-D89 (2)): shown in the reason of a rejected old tag.
_OLD_CLAUSE = {
    "extends": "modifies", "adds to": "modifies",
}
_OLD_STATUS = (
    ("open proposed by", "question", "todo; proposed by <decision ids>"),
    ("settled by", "question", "done; by <ids>"),
    ("folded into", "question", "superseded; by <question id>"),
    ("superseded by", None, "superseded; by <id>"),
    ("deferred until", None, "blocked; by <ids>` (to wait) or `deferred; until <ids>` (to put off"),
    ("blocked by", None, "blocked; by <ids>"),
    ("open", "question", "todo"),
)


@dataclass(frozen=True)
class ItemTag:
    """A well formed design record item line. `clauses` maps a clause name to its detail text; `refs` maps it to the
    references that the detail names, each an id and a tuple of points (MI-D62 (1)), for every clause that names ids;
    `ids` lists every id the clauses name."""
    indent: str
    id: str
    prefix: str
    kind: str  # the letter: D, Q or R
    num: str
    status: str
    clauses: dict
    ids: tuple
    text: str
    refs: dict = field(default_factory=dict)

    @property
    def kind_name(self):
        return _KIND_NAME[self.kind]


@dataclass(frozen=True)
class Tag:
    """A well formed tag read without its line (`read_tag`): the same status, clauses, references and ids as an ItemTag."""
    status: str
    clauses: dict
    refs: dict
    ids: tuple


@dataclass(frozen=True)
class Malformed:
    """A line that is, or tries to be, a design record item and breaks the grammar.

    `rule` is `tag-malformed` (the shape is right, the tag is not: the id stays registered) or `design-record-malformed`
    (the line is not read as a design record item). `id` is the id read from the line, upper-cased when only its case was wrong,
    or None when no id can be read.
    """
    rule: str
    id: str
    reasons: list = field(default_factory=list)


def read_item_line(line):
    """Read one line. None when it is not a design record item at all, else an ItemTag or a Malformed. An old spelling is rejected,
    with the new spelling named (TC-D91 (3))."""
    line = line.rstrip("\r\n")
    m = ITEM.match(line)
    if m is not None:
        if _SECOND_TAG.match(m.group("text")):
            return _malformed("tag-malformed", m.group("id"), [
                "a second tag follows the tag: a `(` or a `*(` directly after the tag is read as one (MI-D36 (2)); "
                "start the text with something else"])
        return _check_tag(m)
    e = _ENVELOPE.match(line)
    if e is not None:
        return _diagnose(e)
    a = _ALMOST.match(line)
    if a is not None:
        return _malformed("design-record-malformed", a.group("id").upper(), _shape_reasons(line))
    return None


def read_tag(tag, kind):
    """Read a tag found without the whole line (MI-D62 (1)): `*(approved; modifies MI-D1 (2))*`, or the text between
    `*(` and `)*`. `kind` is `decision`, `question` or `research` (or the letter D, Q or R). Returns a `Tag` or a
    `Malformed` with no id. The tag is read as `read_item_line` reads the tag of a line."""
    kind = _KIND_NAME.get(kind, kind)
    letter = next((k for k, v in _KIND_NAME.items() if v == kind), None)
    if letter is None:
        raise ValueError("kind must be decision, question or research, not %r" % (kind,))
    text = tag if tag.startswith("*(") else "*(%s)*" % tag
    m = _TAG.match(text)
    if m is None:
        return _malformed("tag-malformed", None, [
            "`%s` is not a tag: `*(<status>[; <clause>]*)*`, the status a word of the kind and each clause separated by `; ` "
            "and holding no `;` or parenthesis outside a point group (MI-D36 (2))" % tag])
    clauses, refs, ids, reasons = _read_body(m, kind, letter)
    if reasons:
        return _malformed("tag-malformed", None, reasons)
    return Tag(status=m.group("status"), clauses=clauses, refs=refs, ids=tuple(ids))


def _malformed(rule, ident, reasons):
    return Malformed(rule=rule, id=ident, reasons=list(reasons))


def _shape_reasons(line):
    """Why a line that tries to be a design record item is not one: the shape of MI-D36 (1)."""
    reasons = []
    if not re.match(r"^[ ]*-[ ]", line):
        reasons.append("the line must start with a dash and one space (`- **XX-Dn** *(tag)* text`, MI-D36 (1))")
    body = re.sub(r"^[ ]*[-*+][ ]+", "", line)
    if not re.match(r"^\*\*[A-Z]{2,3}-[DQR][1-9]\d*\*\*", body):
        reasons.append("the id must be in bold and in capitals, with no colon and no leading zero (`**XX-Dn**`, MI-D36 (1))")
    after = re.sub(r"^(?:\*\*|__)?[A-Za-z]{2,3}-[DdQqRr]\d+(?:\*\*|__)?:?", "", body)
    if not re.match(r"^[ ]\*\(", after):
        reasons.append("the id must be followed by exactly one space and then the tag in italics inside parentheses "
                       "(`*(status)*`, MI-D36 (1))")
    elif re.match(r"^[ ]%s\s*$" % _TAG_ANY, after):
        reasons.append("the line has no text after the tag (MI-D36 (1))")
    elif not re.match(r"^[ ]%s[ ]\S" % _TAG_ANY, after):
        reasons.append("the tag must be followed by exactly one space and a text that is not empty (MI-D36 (1))")
    return reasons or ["the line does not have the shape `- **XX-Dn** *(status)* text` (MI-D36 (1))"]


def _split_clauses(clauses):
    return clauses.split("; ")[1:] if clauses else []


def _check_tag(m):
    """The kind-dependent rules of MI-D37 and MI-D38 for a line that matched ITEM."""
    letter = m.group("kind")
    clauses, refs, ids, reasons = _read_body(m, _KIND_NAME[letter], letter)
    if reasons:
        return _malformed("tag-malformed", m.group("id"), reasons)
    return ItemTag(indent=m.group("indent"), id=m.group("id"), prefix=m.group("prefix"), kind=letter,
                   num=m.group("num"), status=m.group("status"), clauses=clauses, ids=tuple(ids), text=m.group("text"),
                   refs=refs)


def _read_body(m, kind, letter):
    """The status and the clauses of a tag that matched `_TAG_BODY`: (clauses, refs, ids, reasons). The one place a tag
    is read (MI-D62 (1)); `read_item_line` and `read_tag` both call it."""
    status = m.group("status")
    reasons = []
    if status not in config.TAG_WORDS[kind]:
        reasons.append("`%s` is not a status word of a %s; the words are %s (MI-D37)"
                       % (status, kind, ", ".join("`%s`" % w for w in config.TAG_WORDS[kind])))
    clauses = {}
    refs = {}
    ids = []
    repeats = {}
    for seg in _split_clauses(m.group("clauses")):
        cm = CLAUSE.match(seg)
        if cm is None:
            reasons.append(_unknown_clause(seg))
            continue
        name, detail = cm.group("name"), cm.group("detail")
        if name in clauses:
            repeats.setdefault(name, []).append(detail or "")
            continue
        reasons.extend(_check_clause(kind, letter, status, name, detail, clauses, ids, refs))
    for name, more in repeats.items():
        reasons.append(_twice(name, status, clauses[name], more))
    reasons.extend(_missing_clause(kind, status, clauses))
    return clauses, refs, ids, reasons


def _twice(name, status, first, more):
    """The reason for a clause written more than once (MI-D38 (3), MI-D62 (4)): a clause that takes a list says to merge the
    repeats and shows the merged text, one that takes a single value says to remove one."""
    details = [first] + more
    if name in _REF_READERS:
        read = [_REF_READERS[name](d) for d in details]
        merged = None if any(isinstance(r, BadRefs) for r in read) else \
            format_refs(merge_refs(*read), on=(name == "modified by"))
    elif name in _LIST_CLAUSES or (name == "by" and status in ("done", "blocked")) \
            or (name == "settles" and all(re.fullmatch(_list(QUE), d) for d in details)):
        named = []
        for d in details:
            named.extend(i for i in re.findall(ANY, d) if i not in named)
        merged = ", ".join(named)
    else:
        return ("the clause `%s` appears twice, and it takes one value; remove all but one (MI-D38 (3), MI-D62 (4))"
                % name)
    if merged is None:
        return ("the clause `%s` appears twice; merge the repeats into one clause, with its ids and points in one "
                "list (MI-D38 (3), MI-D62 (4))" % name)
    return ("the clause `%s` appears twice; merge the repeats into one clause: `%s %s` (MI-D38 (3), MI-D62 (4))"
            % (name, name, merged))


def _unknown_clause(seg):
    word = seg.split(" ")[0]
    for old, new in _OLD_CLAUSE.items():
        if seg == old or seg.startswith(old + " "):
            return "`%s` is no longer a clause; write `%s` (MI-D38 (4))" % (old, new)
    if re.match(r"^\d{4}-\d\d-\d\d", seg):
        return "a date after a word is not allowed here (MI-D39); `approved` takes no date"
    return "`%s` is not a clause; the clauses are %s (MI-D38)" % (
        word, ", ".join("`%s`" % n for n in _CLAUSE_NAMES))


def _check_clause(kind, letter, status, name, detail, clauses, ids, refs):
    reasons = []
    own = config.TAG_ITEM_CLAUSES.get(name)
    status_clause = _status_clause_ok(kind, status, name)
    if own is not None and kind not in own:
        reasons.append("the clause `%s` is for a decision only, not for a %s (MI-D38 (2))" % (name, kind))
        return reasons
    if own is None and not status_clause:
        reasons.append("the clause `%s` does not follow `%s` on a %s (MI-D38 (1))" % (name, status, kind))
        return reasons
    if name in config.TAG_APPROVED_ONLY and status != "approved":
        reasons.append("the clause `%s` follows `approved` only, not `%s` (MI-D38 (2))" % (name, status))
        return reasons
    if name in config.TAG_BARE_CLAUSES:  # MI-D52 (2): `rationale` stands alone
        if detail:
            reasons.append("the clause `%s` takes no detail; write `%s` alone (MI-D52 (2))" % (name, name))
            return reasons
        clauses[name] = ""
        return reasons
    if detail is None or detail == "":
        reasons.append("the clause `%s` has no detail; write `%s <detail>` (MI-D38)" % (name, name))
        return reasons
    if name in _REF_READERS:  # MI-D60 (2): the clauses whose references may carry points
        read = _REF_READERS[name](detail)
        if isinstance(read, BadRefs):
            reasons.append("the detail of `%s` is not a list of references: %s (MI-D38)" % (name, "; ".join(read.reasons)))
            return reasons
        clauses[name] = detail
        refs[name] = tuple(read)
        ids.extend(r.id for r in read)
        return reasons
    key = name
    if name == "by":
        key = "by:superseded:" + letter if status == "superseded" else "by:" + status
    pattern, what = _DETAIL[key]
    if name == "replaces" and "(" in detail:  # MI-D65 (2): the whole decision is replaced, never a point of it
        reasons.append("the clause `replaces` names whole decisions, so it takes no points; write `replaces XX-Dn` (MI-D65 (2))")
        return reasons
    if not pattern.match(detail):
        reasons.append("the detail of `%s` must be %s, not `%s` (MI-D38)" % (name, what, detail))
        if re.search(r"\([^()]*\)", detail):
            reasons.append("a point group is allowed in `modifies`, `modified by` and `see` only; the clause `%s` names "
                           "whole records (MI-D60 (2))" % name)
        return reasons
    if name in ("supersedes", "replaces"):  # MI-D51 (1), MI-D64 (1): each old decision has one successor, so an id is named once
        named = re.findall(DEC, detail)
        repeated = sorted({i for i in named if named.count(i) > 1})
        if repeated:
            reasons.append("the clause `%s` names %s more than once; give each id once (MI-D51 (1), MI-D64 (1))"
                           % (name, ", ".join(repeated)))
            return reasons
        other = clauses.get("replaces" if name == "supersedes" else "supersedes")
        both = sorted(set(named) & set(re.findall(DEC, other or "")))
        if both:  # MI-D64 (1): one tag may carry both clauses when they name different ids
            reasons.append("`supersedes` and `replaces` both name %s; one tag carries both clauses only for different "
                           "ids (MI-D64 (1))" % ", ".join(both))
            return reasons
    if (name == "part of" and "supersedes" in clauses) or (name == "supersedes" and "part of" in clauses):
        reasons.append("`part of` and `supersedes` are not in one tag: the head supersedes, a part says `part of <head>` "
                       "(MI-D67 (2))")
        return reasons
    clauses[name] = detail
    named = re.findall(ID + r"|P-[CG]\d+", detail)
    ids.extend(named)
    if named:
        refs[name] = tuple(Ref(i) for i in named)
    return reasons


def _status_clause_ok(kind, status, name):
    return (config.TAG_REQUIRED_CLAUSE.get((kind, status)) == name
            or config.TAG_OPTIONAL_CLAUSE.get((kind, status)) == name)


def _missing_clause(kind, status, clauses):
    need = config.TAG_REQUIRED_CLAUSE.get((kind, status))
    if need is not None and need not in clauses:
        return ["`%s` on a %s needs the clause `%s <detail>`: write `*(%s; %s ...)*` (MI-D38 (1))"
                % (status, kind, need, status, need)]
    return []


def _diagnose(e):
    """A line with the shape of a design record item whose tag did not match ITEM: say why, naming the new spelling of an old one."""
    inner = e.group("inner")
    rest = e.group("rest")
    kind = _KIND_NAME[e.group("id").split("-")[1][0]]
    reasons = []
    if re.fullmatch(r"(?:%s)(?:; %s)*" % ("|".join(_WORDS), _CLAUSE_TEXT), inner):
        # the tag itself has the grammar: check it for its kind, then say what is wrong after it
        checked = _check_tag(ITEM.match("%s- **%s** *(%s)* x" % (e.group("indent"), e.group("id"), inner)))
        if isinstance(checked, Malformed):
            reasons.extend(checked.reasons)
        if _SECOND_TAG.match(rest):
            reasons.append("a second tag follows the tag: a `(` or a `*(` after the tag is read as one (MI-D36 (2))")
            return _malformed("tag-malformed", e.group("id"), reasons)
        if rest.strip() == "":
            reasons.append("the line has no text after the tag (MI-D36 (1))")
        else:
            reasons.append("the tag must be followed by exactly one space and a text that is not empty (MI-D36 (1))")
        return _malformed("design-record-malformed", e.group("id"), reasons)
    for old, only, new in _OLD_STATUS:
        if inner == old or inner.startswith(old + " ") or inner.startswith(old + ";"):
            if only is None or only == kind:
                reasons.append("`%s` is an old spelling; write `%s` (MI-D37 (2))" % (old, new))
                break
    if not reasons and re.match(r"^approved \d", inner):
        reasons.append("`approved` takes no date; write `approved` (MI-D39)")
    if not reasons and re.match(r"^done: ", inner):
        reasons.append("`done: <path>` is an old spelling; write `done; findings <path>` (MI-D38 (1))")
    if not reasons:
        word = re.match(r"^[^;\s)]*", inner).group(0) or inner
        after = inner[len(word):]
        if word not in _WORDS and not word.startswith(tuple(_WORDS)):
            reasons.append("`%s` is not a status word; the words are %s (MI-D37)"
                           % (word, ", ".join("`%s`" % w for w in _WORDS)))
        elif word not in _WORDS:
            reasons.append("a status word is a bare word, followed by `)` or `; `, so `%s` is not one (MI-D36 (3))" % word)
        elif after and not after.startswith("; "):
            reasons.append("a status word is a bare word, followed by `)` or `; `, not by `%s` (MI-D36 (3)); "
                           "whatever it names is a clause" % after[:12])
        else:
            reasons.append("the clauses are separated by `; ` (a semicolon and one space) and hold no `;` or `)` "
                           "inside a detail (MI-D36 (2))")
    if not rest.startswith(" ") or rest.strip() == "" or rest.startswith("  "):
        if _SECOND_TAG.match(rest):
            reasons.append("a second tag follows the tag (MI-D36 (2))")
        else:
            reasons.extend(r for r in _shape_reasons(e.group(0)) if "text" in r)
    return _malformed("tag-malformed", e.group("id"), reasons)


# ---- The rewrite of an old tag to the new one (TC-D89 (2)), used by the migration and the approval guard. ----

@dataclass(frozen=True)
class Rewrite:
    """The result of rewriting one line: the new line and the decisions that must gain `modified by <this id>`."""
    line: str
    modified_ids: tuple


_REWRITE_LINE = re.compile(
    rf"^(?P<head>[ ]*-[ ]\*\*(?P<id>[A-Z]{{2,3}}-(?P<k>[DQR])\d+)\*\*)\s*\*\((?P<inner>{_INNER})\)\*(?P<rest>.*)$")
_IDS_OLD = _list(DEC)


def rewrite_tag(inner, kind):
    """Rewrite the text between `*(` and `)*` of an old tag to the new one.

    `kind` is `decision`, `question`, `research` or `change-question` (the numbered question of a change, MI-D40).
    Returns (new text, decisions named by an `extends` or `adds to`), or None when nothing is mechanical to change.
    """
    parts = inner.split("; ")
    out = []
    modified = []
    first = parts[0]
    if kind in ("decision", "question", "research"):
        # MI-D35 (2): `deferred until <ids>` is `blocked; by <ids>`; `deferred` and `deferred; until <ids>` stay (MI-D56 (5)).
        m = re.fullmatch(r"deferred until (%s)" % _list(ANY), first)
        if m:
            parts = ["blocked", "by " + m.group(1)] + parts[1:]
            first = "blocked"
    if kind in ("decision", "question"):
        m = re.fullmatch(r"approved \d{4}-\d\d-\d\d", first)
        if m and kind == "decision":
            out.append("approved")
        else:
            out.extend(_rewrite_status(first, kind))
    elif kind == "research":
        m = re.fullmatch(r"done: (research/\S+)", first)
        out.extend(["done", "findings " + m.group(1)] if m else [first])
    elif kind == "change-question":
        m = re.fullmatch(r"settled by (.+)", first)
        out.extend(["done", "by " + m.group(1)] if m else [first])
    for seg in parts[1:]:
        m = re.fullmatch(r"(?:extends|adds to) (%s), which supersedes (%s)" % (_IDS_OLD, DEC), seg)
        if m:
            out.extend(["modifies " + m.group(1), "supersedes " + m.group(2)])
            modified.extend(re.findall(DEC, m.group(1)))
            continue
        m = re.fullmatch(r"(?:extends|adds to) (%s)" % _IDS_OLD, seg)
        if m:
            out.append("modifies " + m.group(1))
            modified.extend(re.findall(DEC, m.group(1)))
            continue
        m = re.fullmatch(r"settles (P-C\d+ questions?) (\d+(?:(?:, | and )\d+|(?: to \d+))*)", seg)
        if m and " to " in m.group(2):
            out.append("settles %s %s" % (m.group(1), _expand_numbers(m.group(2))))
            continue
        out.append(seg)
    new = "; ".join(out)
    if new == inner:
        return None
    return new, tuple(modified)


_SUMMARY_LOOSE = {
    "change": re.compile(r"^Summary:\s*(?P<id>\S+)\s+Status:\s*(?P<status>.*?)\s+Scope:\s*(?P<scope>\S+)\s+Desc:\s*(?P<desc>\S.*?)\s*$"),
    "goal": re.compile(r"^Summary:\s*(?P<id>\S+)\s+Status:\s*(?P<status>.*?)\s+Desc:\s*(?P<desc>\S.*?)\s*$"),
}
_STATUS_OLD = (
    (re.compile(r"^(?:deferred until|blocked by)\s+(?P<ids>.+)$"), "blocked; by %s", _list(ANY)),
    (re.compile(r"^folded into\s+(?P<ids>.+)$"), "superseded; by %s", r"P-C\d+"),
)


def rewrite_change_summary(line, kind="change"):
    """The Summary line of a change (or goal) in the spelling of MI-D43 (7): `Status: deferred until <ids>` and
    `Status: blocked by <ids>` as `Status: blocked; by <ids>`, `Status: folded into <id>` as `Status: superseded; by
    <id>` (a change only), and one space between the parts. None when the line is not one, the ids are not a list the
    grammar reads, or nothing changes (a person fixes what is left)."""
    m = _SUMMARY_LOOSE[kind].match(line.rstrip())
    if m is None:
        return None
    status = "; ".join(p.strip() for p in m.group("status").split(";"))
    if kind == "change":
        for pat, new, ids in _STATUS_OLD:
            old = pat.match(status)
            if old:
                if re.fullmatch(ids, old.group("ids")) is None:
                    return None
                status = new % old.group("ids")
                break
    parts = ["Summary: %s" % m.group("id"), "Status: %s" % status]
    if kind == "change":
        parts.append("Scope: %s" % m.group("scope"))
    parts.append("Desc: %s" % m.group("desc"))
    out = " ".join(parts)
    return None if out == line else out


def guard_rewrite(inner):
    """The tag the approval guard accepts in place of the tag `inner` of an approved decision at HEAD (CX-D31 (2), MI-D42).

    It is the rewrite of the Migration Step `tag-spellings` (the date dropped, `extends` and `adds to` as `modifies`, `which supersedes` as
    `; supersedes`, the ranges of `settles` expanded) and, for the guard only, a bare change id (`; P-C66`) as
    `settles P-C66`, which the migration lists and leaves for a person (TC-D89 (3)). Returns `inner` unchanged when
    there is nothing to rewrite.
    """
    parts = inner.split("; ")
    bare = parts[:1] + ["settles " + p if re.fullmatch(r"P-C\d+", p) else p for p in parts[1:]]
    pre = "; ".join(bare)
    r = rewrite_tag(pre, "decision")
    return r[0] if r else pre


def _expand_numbers(text):
    """MI-D42: `1 to 4 and 7` becomes `1, 2, 3, 4 and 7` (the ranges of `settles` are gone, MI-D41 (2))."""
    numbers = []
    for part in re.split(r", | and ", text):
        m = re.fullmatch(r"(\d+) to (\d+)", part)
        numbers.extend(range(int(m.group(1)), int(m.group(2)) + 1) if m else [int(part)])
    words = [str(n) for n in numbers]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def _rewrite_status(first, kind):
    if kind == "decision":
        m = re.fullmatch(r"superseded by (%s)" % _IDS_OLD, first)
        return ["superseded", "by " + m.group(1)] if m else [first]
    for pattern, words in (
            (r"open proposed by (.+)", ("todo", "proposed by {}")),
            (r"settled by (.+)", ("done", "by {}")),
            (r"folded into (.+)", ("superseded", "by {}")),
            (r"superseded by (.+)", ("superseded", "by {}"))):
        m = re.fullmatch(pattern, first)
        if m:
            return [words[0], words[1].format(m.group(1))]
    if first == "open":
        return ["todo"]
    return [first]


def add_modified_by(line, ident, points=()):
    """The line of an approved decision with `modified by <ident>` in its tag (TC-D89 (2)), or None when it cannot take
    one (not a decision line, not approved: `modified by` follows `approved` only, MI-D38 (2)); a line that needs no
    change comes back as it was.
    `points` are those of the `modifies` entry on the other side: the entry is written `<ident> on (points)`
    (TC-D139 (1)). A line that already names `ident` in its `modified by` is left alone, whether its points are equal
    or not (`modifies-mismatch` reports a difference); one that has a `modified by` gets the entry at the end of its
    list, else the clause is added at the end of the tag."""
    m = _REWRITE_LINE.match(line)
    if m is None or m.group("k") != "D":
        return None
    if clause_parts(m.group("inner"))[0] != "approved":
        return None

    entry = format_refs([Ref(ident, tuple(points))], on=True)

    def add(status, clauses):
        for i, (name, detail) in enumerate(clauses):
            if name == "modified by":
                if ident in (r.id for r in modification_refs("; modified by %s" % detail)["modified by"]):
                    return None
                clauses[i] = (name, "%s, %s" % (detail, entry))
                return status, clauses
        return status, clauses + [("modified by", entry)]
    return edit_line_tag(line, add)


def rewrite_line(line):
    """Rewrite one design record item line to the new grammar, or None when it needs no mechanical change or is not a design record item line.

    The spacing between the id and the tag becomes exactly one space; the tag goes through `rewrite_tag`.
    """
    m = _REWRITE_LINE.match(line)
    if m is None:
        return None
    kind = _KIND_NAME[m.group("k")]
    inner = m.group("inner")
    new_inner, modified = inner, ()
    r = rewrite_tag(inner, kind)
    if r is not None:
        new_inner, modified = r
    new = "%s *(%s)*%s" % (m.group("head"), new_inner, m.group("rest"))
    if new == line:
        return None
    return Rewrite(line=new, modified_ids=modified)
