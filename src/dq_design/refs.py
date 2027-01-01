"""Lists of references to design records, with points (MI-D60, MI-D62, P-C139).

A reference is an id and a tuple of points of its one numbered list (`Ref`). A bare decision id has no points and means
the whole decision; only a decision can have points (MI-D60 (3)). Three functions read and write a list, and this
module is the only place that does (MI-D62 (2)):

- `read_decision_refs(text, on=False)` reads `XX-Dn [(points)]` entries, as `modifies` and `Covers:` write them; with
  `on=True` it reads the form of `modified by`, `XX-Dn [on (points)]`, where the points are those of the decision that
  carries the tag and not of the id beside them (MI-D60 (2));
- `read_any_refs(text)` reads entries of any id kind, a decision's with points, as `see` and `Builds On:` write them;
- `format_refs(refs, on=False)` writes a list back.

A reader returns the list of `Ref`, or a `BadRefs` with the reasons that the text is not a list (as `Malformed` of
`tag_grammar` does for a line), each reason naming the rule. It does not know whether an id or a point exists; the
checks keep that (CX-D58). The module is pure: it imports nothing of the model, so the grammars and the checks can use it.
"""
import re
from dataclasses import dataclass

ID = r"[A-Z]{2,3}-[DQRI]\d+"
DEC = r"[A-Z]{2,3}-D\d+"
QUE = r"[A-Z]{2,3}-Q\d+"
RES = r"[A-Z]{2,3}-R\d+"
ANY = r"(?:[A-Z]{2,3}-[DQRI]\d+|P-[CG]\d+)"
SEP = r"(?:,[ ]|[ ]and[ ])"
NUMBERS = rf"\d+(?:{SEP}\d+)*"  # MI-D41 (2): single numbers, no ranges

_POINTS = re.compile(rf"[1-9]\d*(?:{SEP}[1-9]\d*)*\Z")
_SEP = re.compile(SEP)
_GROUP = re.compile(r"[ ]\(([^()]*)\)")
_ON_GROUP = re.compile(r"[ ]on[ ]\(([^()]*)\)")
_ID_ANY = re.compile(ANY)
_ID_DEC = re.compile(DEC)
_IS_DECISION = re.compile(DEC + r"\Z")


@dataclass(frozen=True)
class Ref:
    """One reference: an id and the points of it that are meant (empty: the whole decision)."""
    id: str
    points: tuple = ()


@dataclass(frozen=True)
class BadRefs:
    """The text is not a list of references; `reasons` says why, each naming the rule and the fix."""
    reasons: tuple


def _points(group, ident):
    """The numbers of one point group, or the reason that it is not one (MI-D60 (1))."""
    if group.strip() == "":
        return None, "the point group after `%s` is empty; name the points or leave the id bare (MI-D60 (1))" % ident
    if _POINTS.match(group):
        return tuple(int(n) for n in re.split(SEP, group)), None
    if re.search(r"\d\s*(?:-|–|to)\s*\d", group):
        return None, ("the points of `%s` are single numbers, not a range: write `(2, 3 and 4)`, not `(%s)` (MI-D60 (1))"
                      % (ident, group))
    if re.search(r"(?:^|[ ,])0\d*", group):
        return None, "a point of `%s` is a number with no leading zero and at least 1, not `(%s)` (MI-D60 (1))" % (ident, group)
    return None, ("the points of `%s` are numbers separated by `, ` or ` and ` (`(2, 3 and 4)`), not `(%s)` (MI-D60 (1))"
                  % (ident, group))


def _read(text, id_re, on, what):
    refs = []
    reasons = []
    pos = 0
    if text is None or text.strip() == "":
        return BadRefs(("the list is empty; write %s (MI-D60 (5))" % what,))
    while True:
        m = id_re.match(text, pos)
        if m is None:
            reasons.append("`%s` is not %s (MI-D60 (5))" % (text[pos:], what))
            break
        ident = m.group(0)
        pos = m.end()
        points = ()
        if on:
            gm = _ON_GROUP.match(text, pos)
            if gm is None and _GROUP.match(text, pos):
                reasons.append("in `modified by` the points follow `on`: write `%s on (%s)`, because `%s (%s)` reads as points of "
                               "`%s` (MI-D60 (2))" % (ident, _GROUP.match(text, pos).group(1), ident,
                                                      _GROUP.match(text, pos).group(1), ident))
                break
        else:
            gm = _GROUP.match(text, pos)
            if gm is None and _ON_GROUP.match(text, pos):
                reasons.append("`on` belongs to `modified by` only; here the points follow the id: write `%s (%s)` (MI-D60 (2))"
                               % (ident, _ON_GROUP.match(text, pos).group(1)))
                break
        if gm is not None:
            pos = gm.end()
            if _IS_DECISION.match(ident) is None:
                reasons.append("`%s` is not a decision, so it takes no points; only a decision has a numbered list (MI-D60 (3))"
                               % ident)
            else:
                points, why = _points(gm.group(1), ident)
                if why:
                    reasons.append(why)
                    points = ()
        refs.append(Ref(ident, points))
        if pos >= len(text):
            break
        sm = _SEP.match(text, pos)
        if sm is None:
            reasons.append("after `%s` comes `%s`, not `, ` or ` and ` and the next id (MI-D60 (5))" % (ident, text[pos:]))
            break
        pos = sm.end()
    named = [r.id for r in refs]
    repeated = sorted({i for i in named if named.count(i) > 1})
    if repeated:
        reasons.append("%s named more than once; name each id once, with its points in one group (MI-D60 (5))"
                       % ", ".join("`%s`" % i for i in repeated))
    return BadRefs(tuple(reasons)) if reasons else refs


def read_decision_refs(text, on=False):
    """A list of decision references (`XX-Dn`, `XX-Dn (2, 3)`), or with `on=True` the list of `modified by`
    (`XX-Dn`, `XX-Dn on (2, 3)`). Returns the `Ref` list or a `BadRefs`."""
    form = "one or more decision ids, each optionally followed by `on (points)`" if on else \
        "one or more decision ids, each optionally followed by `(points)`"
    return _read(text, _ID_DEC, on, form + ", separated by `, ` or ` and `")


def read_any_refs(text):
    """A list of references of any kind of id (`see`, `Builds On:`); only a decision's may have points. Returns the `Ref`
    list or a `BadRefs`."""
    return _read(text, _ID_ANY, False,
                 "one or more ids, a decision's optionally followed by `(points)`, separated by `, ` or ` and `")


def format_refs(refs, on=False):
    """The text of a list of references, entries joined by `, `; with `on` the points of an entry follow `on`."""
    out = []
    for r in refs:
        if r.points:
            out.append("%s%s (%s)" % (r.id, " on" if on else "", ", ".join(str(p) for p in r.points)))
        else:
            out.append(r.id)
    return ", ".join(out)


def merge_refs(*lists):
    """The references of several lists as one, an id named in more than one with the points joined (sorted, each once).
    A bare entry joined with an entry that has points stays bare: the whole decision includes its points."""
    order = []
    found = {}
    for refs in lists:
        for r in refs:
            if r.id not in found:
                order.append(r.id)
                found[r.id] = r.points
            elif not found[r.id] or not r.points:
                found[r.id] = ()
            else:
                found[r.id] = tuple(sorted(set(found[r.id]) | set(r.points)))
    return [Ref(i, found[i]) for i in order]
