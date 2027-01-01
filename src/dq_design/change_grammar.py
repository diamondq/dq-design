"""The grammar of the Summary line, the fields and the heading of a change and a goal (MI-D43, P-C90).

A change is

    # P-C12 Title

    Summary: P-C12 Status: <word>[; <clause>]* Scope: <scope> Desc: <text>

    - *Created:* 2026-12-17
    - *Spawned:* MI-D43, CX-D33

and a goal is the same with `Summary: P-G1 Status: <word> Desc: <text>` and its own field names.

This module is pure: it imports nothing of the model, so the Migration Step `tag-spellings` (TC-I92) and the checks (CX-I28) can use it. It
reads one line (`read_summary`, `read_heading`), the fields of a file (`read_fields`) or a whole file (`read_file`), and
each returns what it read, a `Malformed` (the line is, or tries to be, one of these and breaks the grammar; it carries
every reason, each naming the rule and the fix), or `None` (the line is not one at all).

It does not know whether an id exists or which scopes the project has; the checks keep those (MI-D43 (8)). The words
and the closed detail of each clause live here and nowhere else (an old spelling is named only to be rejected).
"""
import datetime
import re
from collections import OrderedDict
from dataclasses import dataclass, field

CHANGE_WORDS = ("open", "accepted", "deferred", "done", "rejected", "blocked", "superseded")
GOAL_WORDS = ("planned", "active", "done", "dropped")
FIELD_NAMES = {
    "change": ("Created", "Source", "Spawned", "Outcome"),
    "goal": ("Created", "Needs", "Excludes", "Done when", "Outcome"),
}
ID_FIELDS = ("Spawned", "Needs", "Excludes")  # MI-D43 (3): ids only
OUTCOME_REQUIRED = {"change": ("done", "rejected", "superseded"), "goal": ("done", "dropped")}  # MI-D43 (4)
# The old spellings and what replaces them (MI-D43 (2)).
_OLD_STATUS = (
    (re.compile(r"^deferred until\b"), "`Status: deferred until <ids>` is old; write `Status: deferred; until <ids>` (to put it off) or `Status: blocked; by <ids>` (to wait)"),
    (re.compile(r"^blocked by\b"), "`Status: blocked by <ids>` is old; write `Status: blocked; by <ids>`"),
    (re.compile(r"^folded into\b"), "`Status: folded into <id>` is old; write `Status: superseded; by <id>`"),
)

_ANY = r"(?:[A-Z]{2,3}-[DQRI]\d+|%s-[CG]\d+)"
_SEP = r"(?:,[ ]|[ ]and[ ])"
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SOURCE = re.compile(r"^(?:none|[a-z][a-z0-9]*:\S+)$")
_SCOPE = re.compile(r"^(?:project|[A-Z]{1,3})$")
_FIELD = re.compile(r"^- \*(?P<name>[A-Za-z][A-Za-z ]*):\*(?:[ ](?P<text>\S.*?))?[ \t]*$")
# A bullet that looks like a field (a name between emphasis marks with a colon beside them) and is not one.
_LOOKS = re.compile(r"^[-*+]\s+(?P<m>\*|_)\s*(?P<name>[A-Za-z][A-Za-z ]*?)\s*(?P<c1>:)?\s*(?P=m)\s*(?P<c2>:)?")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


@dataclass(frozen=True)
class Summary:
    """A Summary line that is read: `clauses` is a tuple of (name, detail) and `by` the ids of the `by` clause."""
    kind: str
    id: str
    status: str
    clauses: tuple
    by: tuple
    scope: str  # "" for a goal
    desc: str
    until: tuple = ()  # the ids of `deferred; until <ids>` (MI-D56)


@dataclass(frozen=True)
class Heading:
    id: str
    title: str


@dataclass(frozen=True)
class Malformed:
    """A line that is, or tries to be, a Summary line, a heading or a field and breaks the grammar."""
    id: str  # the id when one can be read, else ""
    reasons: tuple
    line: int = 0  # the 1-based line in the file, set by read_file and read_fields


@dataclass(frozen=True)
class Field:
    name: str
    text: str
    line: int
    ids: tuple = ()


@dataclass
class File:
    """One file read: the heading, every Summary line, the fields and every problem."""
    kind: str
    id: str = None
    title: str = ""
    heading_line: int = 0
    heading: object = None  # a Heading, a Malformed or None
    summaries: list = field(default_factory=list)  # (line number, Summary or Malformed), in file order
    summary: object = None  # the first Summary that is read
    summary_first: bool = False  # the first non-blank line after the heading is a `Summary:` line
    fields: OrderedDict = field(default_factory=OrderedDict)  # name -> Field
    problems: list = field(default_factory=list)  # Malformed, with the line


def _rule(n, text):
    return "MI-D43 (%d): %s" % (n, text)


def _ids(text, project):
    """(the ids of a list written as `a, b and c`, plain or in backticks; whether the whole text is such a list)."""
    own = _ANY % re.escape(project)
    # An id of another project (`<project>-<id>`) is an id: the list is well formed, the id is not returned, and the check of
    # MI-D27 (`project-id-misplaced`) reports it.
    one = re.compile(r"^`?((?:[a-z][a-z0-9_.-]*?-)?%s)`?$" % own)
    text = text.strip()
    if not text:
        return (), True
    out, ok = [], True
    for part in re.split(_SEP, text):
        m = one.match(part)
        if m is None:
            ok = False
        elif re.fullmatch(own, m.group(1)):
            out.append(m.group(1))
    return tuple(out), ok


def _status_reasons(kind, seg, project):
    """(word, clauses, by, reasons) for the text between `Status:` and the next part."""
    reasons = []
    words = CHANGE_WORDS if kind == "change" else GOAL_WORDS
    for pat, why in _OLD_STATUS:
        if pat.match(seg):
            return None, (), (), [_rule(2, why)]
    m = re.match(r"^[A-Za-z]*", seg)
    word = m.group(0)
    rest = seg[len(word):]
    if word not in words:
        if word.lower() in words:
            reasons.append(_rule(2, "the status word `%s` is lower case; write `%s`" % (word, word.lower())))
        elif kind == "goal" and word == "blocked":
            reasons.append(_rule(2, "a goal is never `blocked`; its `Needs:` says what it waits on"))
        else:
            reasons.append(_rule(2, "`%s` is not a status word of a %s; the words are %s" % (
                word or "nothing", kind, ", ".join("`%s`" % w for w in words))))
        word = None
    clauses, by = [], ()
    if rest and not rest.startswith(";"):
        reasons.append(_rule(1, "the status word must be followed by `;` or the next part, not by `%s`; "
                                "write nothing after it, or `; <clause>`" % rest.strip()[:20]))
        return word, (), (), reasons
    if rest:
        for piece in rest.split(";")[1:]:
            if not re.match(r"^ \S", piece) or piece != piece.rstrip():
                reasons.append(_rule(1, "write one space after each `;` and none before it (`; by <ids>`)"))
            name, _, detail = piece.strip().partition(" ")
            clauses.append((name, detail.strip()))
    if word is None:
        return word, tuple(clauses), by, reasons
    if kind == "change" and word == "deferred" and clauses:  # MI-D56 (1): the optional clause `until <ids>`
        fix = "write `Status: deferred` or `Status: deferred; until <ids>`"
        if len(clauses) != 1 or clauses[0][0] != "until":
            reasons.append(_rule(2, "`deferred` takes only the clause `until <ids>`; %s" % fix))
            return word, tuple(clauses), by, reasons
        ids, ok = _ids(clauses[0][1], project)
        kinds = r"(?:[A-Z]{2,3}-[DQR]\d+|%s-C\d+)" % re.escape(project)
        if not ids or not ok or not all(re.fullmatch(kinds, i) for i in ids):
            reasons.append(_rule(2, "`deferred; until` takes one or more ids of a decision, a question, a research topic or "
                                    "a change, separated by `, ` or ` and `; %s" % fix))
        return word, tuple(clauses), by, reasons
    if kind == "goal" or word not in ("blocked", "superseded"):
        if clauses:
            reasons.append(_rule(2, "`%s` takes no clause; write `Status: %s`" % (word, word)))
        return word, tuple(clauses), by, reasons
    need = "by <ids>" if word == "blocked" else "by <change id>"
    if len(clauses) != 1 or clauses[0][0] != "by":
        reasons.append(_rule(2, "`%s` needs exactly the clause `; %s`; write `Status: %s; %s`" % (word, need, word, need)))
        return word, tuple(clauses), by, reasons
    detail = clauses[0][1]
    if word == "blocked":
        ids, ok = _ids(detail, project)
        if not ids or not ok:
            reasons.append(_rule(2, "`blocked; by` takes one or more ids, separated by `, ` or ` and `; write `Status: blocked; by <ids>`"))
        by = ids
    else:
        if not re.fullmatch(r"%s-C\d+" % re.escape(project), detail):
            reasons.append(_rule(2, "`superseded; by` takes exactly one change id; write `Status: superseded; by <change id>`"))
        else:
            by = (detail,)
    return word, tuple(clauses), by, reasons


def read_summary(kind, line, project="P"):
    """The Summary line of a change or a goal: a `Summary`, a `Malformed`, or None when the line is not one."""
    letter = "C" if kind == "change" else "G"
    if not re.match(r"^summary\s*:", line, re.I):
        return None
    line = line.rstrip()
    if not line.startswith("Summary:"):
        return Malformed("", (_rule(6, "the line starts `%s`; write `Summary:`" % line.split(":")[0]),))
    shape = ("Summary: <id> Status: <word>[; <clause>]* Scope: <scope> Desc: <text>" if kind == "change"
             else "Summary: <id> Status: <word> Desc: <text>")
    tail = r"\s+Scope:\s*(?P<scope>.*?)" if kind == "change" else ""
    m = re.match(r"^Summary:\s*(?P<id>\S*)\s*Status:\s*(?P<status>.*?)%s\s+Desc:\s*(?P<desc>.*)$" % tail, line)
    ident = re.match(r"^Summary:\s*(\S+)", line)
    ident = ident.group(1) if ident and re.fullmatch(r"%s-%s\d+" % (re.escape(project), letter), ident.group(1)) else ""
    if m is None:
        return Malformed(ident, (_rule(1, "the line is not `%s`: the parts are missing or in another order; write it in "
                                          "that order" % shape),))
    reasons = []
    if not re.fullmatch(r"%s-%s\d+" % (re.escape(project), letter), m.group("id")):
        reasons.append(_rule(1, "`%s` is not the id of a %s (`%s-%s<n>`)" % (m.group("id"), kind, project, letter)))
    word, clauses, by, more = _status_reasons(kind, m.group("status").strip(), project)
    reasons += more
    scope = m.group("scope").strip() if kind == "change" else ""
    if kind == "change" and not _SCOPE.match(scope):
        reasons.append(_rule(1, "the scope must be `project`, a layer letter or a subsystem prefix and never empty; "
                                "write `Scope: <scope>`"))
    desc = m.group("desc").strip()
    if not desc:
        reasons.append(_rule(1, "`Desc:` is empty; write a short text after it"))
    if kind == "change":
        rebuilt = "Summary: %s Status: %s Scope: %s Desc: %s" % (m.group("id"), m.group("status").strip(), scope, desc)
    else:
        rebuilt = "Summary: %s Status: %s Desc: %s" % (m.group("id"), m.group("status").strip(), desc)
    if (desc and (scope or kind == "goal") and line != rebuilt
            and not any("one space" in r for r in reasons)):
        reasons.append(_rule(1, "write one space between the parts (`%s`)" % shape))
    if reasons:
        return Malformed(ident, tuple(reasons))
    until = _ids(clauses[0][1], project)[0] if word == "deferred" and clauses else ()  # MI-D56 (1)
    return Summary(kind, m.group("id"), word, clauses, by, scope, desc, until)


def read_heading(kind, line, project="P"):
    """The `# <id> <title>` heading: a `Heading`, a `Malformed`, or None when the line is not a heading naming an id."""
    letter = "C" if kind == "change" else "G"
    pid = r"%s-%s\d+" % (re.escape(project), letter)
    loose = re.match(r"^#(?!#)\s*(%s)\b(.*)$" % pid, line)
    if not loose:
        return None
    m = re.match(r"^# (%s) (\S.*)$" % pid, line.rstrip())
    if m and not m.group(2).startswith(" "):
        return Heading(m.group(1), m.group(2).strip())
    why = ("the heading has no title" if not loose.group(2).strip()
           else "write one space each side of the id")
    return Malformed(loose.group(1), (_rule(5, "%s; write `# %s-%s<n> <title>`" % (why, project, letter)),))


def _looks_like_field(line):
    m = _LOOKS.match(line)
    return bool(m and (m.group("c1") or m.group("c2")))


def read_fields(kind, lines, project="P", first_line=1):
    """The fields of the header of a file (the lines before its first `## ` heading): (OrderedDict of name -> Field,
    the problems as Malformed with their line)."""
    names = FIELD_NAMES[kind]
    fields, problems, cur, fence = OrderedDict(), [], None, None
    for n, line in enumerate(lines, first_line):
        f = _FENCE.match(line)
        if f:
            fence = None if fence == f.group(1)[0] else (fence or f.group(1)[0])
            cur = None
            continue
        if fence:
            continue
        if line.startswith("## "):
            break
        m = _FIELD.match(line)
        if m:
            name = m.group("name")
            cur = None
            if name not in names:
                near = [x for x in names if x.lower() == name.lower()]
                fix = "write `%s`" % near[0] if near else "the names of a %s are %s" % (
                    kind, ", ".join("`%s`" % x for x in names))
                problems.append(Malformed("", (_rule(3, "`%s` is not a field of a %s; %s" % (name, kind, fix)),), n))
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
        reasons = []
        if name in ID_FIELDS:
            ids, ok = _ids(f.text, project)
            fields[name] = Field(name, f.text, f.line, ids)
            if not ok:
                reasons.append("`%s` holds ids only, separated by `, ` or ` and `, plain or in backticks (no range, no "
                               "prose); write `- *%s:* <id>, <id>`" % (name, name))
        elif name == "Created":
            try:
                datetime.date.fromisoformat(f.text)
                if not _DATE.match(f.text):
                    raise ValueError
            except ValueError:
                reasons.append("`Created` is a date `YYYY-MM-DD`; write the day it was raised")
        elif name == "Source" and not _SOURCE.match(f.text):
            reasons.append("`Source` is `<tracker>:<key>` or `none`; write one of them")
        if reasons:
            problems.append(Malformed("", tuple(_rule(3, r) for r in reasons), f.line))
    problems.sort(key=lambda p: p.line)
    return fields, problems


def read_file(kind, lines, project="P", first_line=1):
    """A whole file of the kind `change` or `goal`: its heading, its Summary lines, its fields and every problem."""
    out = File(kind)
    start = 0
    for i, line in enumerate(lines):
        h = read_heading(kind, line, project)
        if h is not None:
            out.heading, out.heading_line, start = h, first_line + i, i + 1
            out.id = h.id
            out.title = getattr(h, "title", "")
            if isinstance(h, Malformed):
                out.problems.append(Malformed(h.id, h.reasons, out.heading_line))
            break
    body = lines[start:]
    base = first_line + start
    for i, line in enumerate(body):
        s = read_summary(kind, line, project)
        if s is None:
            continue
        out.summaries.append((base + i, s))
        if isinstance(s, Malformed):
            out.problems.append(Malformed(s.id, s.reasons, base + i))
        elif out.summary is None:
            out.summary = s
    first = next((l for l in body if l.strip()), "")
    out.summary_first = first.startswith("Summary:")
    if out.heading is not None and out.summaries and not out.summary_first:
        out.problems.append(Malformed(out.id or "", (_rule(6, "the heading is not directly followed by the Summary line; "
                                                              "put it right under the heading"),), out.heading_line))
    out.fields, fp = read_fields(kind, body, project, base)
    out.problems += fp
    s = out.summary
    if s is not None and s.status in OUTCOME_REQUIRED[kind]:
        text = out.fields["Outcome"].text if "Outcome" in out.fields else ""
        if not re.sub(r"[\s`.*_]", "", text):
            out.problems.append(Malformed(out.id or "", (_rule(4, "a %s that is `%s` needs an `Outcome`; write what came "
                                                                  "of it" % (kind, s.status)),),
                                          out.fields["Outcome"].line if "Outcome" in out.fields else out.heading_line))
    out.problems.sort(key=lambda p: p.line)
    return out
