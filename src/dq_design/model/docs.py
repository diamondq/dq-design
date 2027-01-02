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
"""Parsing README.md, design.md (decisions, questions, research) and changes/*.md."""
import glob
import os
import re
from collections import OrderedDict

from .. import change_grammar, tag_grammar
from ..grammar import STUB_TEXT
from .impl import read_text_lines

LAYER_RE = re.compile(r"^##\s+([A-Z]):\s+(.*?)\s*$")
# The mermaid layer diagram in the README of the docs folder.
SUB_RE = re.compile(r'^\s*subgraph\s+(\w+)\["(.*)"\]\s*$')
NODE_RE = re.compile(r'^(\s*)(\w+)\["(.*)"\]\s*$')
EDGE_RE = re.compile(r'^\s*(\w+)\s+(-\.\s+"([^"]*)"\s+\.->|-\.->|<-->)\s+(\w+)\s*$')

# A nested list item, which ends the text of the bullet above it (OV-D17).
LIST_ITEM_RE = re.compile(r"([-*+]|\d+[.)])\s")
# CX-D30 (3): the id of a line that looks like a design record item, once its case is fixed; with a leading zero no id can be read.
CANONICAL_ID_RE = re.compile(r"^([A-Z]{2,3})-[DQR][1-9]\d*$")
# OV-D17: a sentence ends at . ? or ! (with any closing marks after it) followed by a space and a word that starts with
# a capital, a backtick, a digit, * ( [ or a quote, or by the end of the text; never inside a code span, nor after one
# of these abbreviations. With no end within FIRST_SENTENCE_MAX characters, the text is cut at a space, with an ellipsis.
SENTENCE_CLOSERS = ")\"'*_’”"
SENTENCE_STARTS = re.compile(r"[A-Z0-9`*(\[\"'‘“]")
ABBREVIATIONS = ("e.g", "i.e", "cf", "vs", "etc")
FIRST_SENTENCE_MAX = 300

# The words of a finished id (MI-D37): a question `done`, `dropped` or `superseded`, a decision `approved` or
# `superseded`, an implementation item or research topic `done`; (a change is `done`, `rejected` or `superseded`).
FINISHED = {"done", "dropped", "approved", "superseded", "replaced"}  # MI-D64 (2): a replaced decision is finished
ITEM_RETIRED = ("dropped", "superseded")  # CX-D65 (1): an implementation item out of coverage; `superseded` is read as `dropped`
DEFERRED_FIELDS ={"c_deferred", "q_deferred", "r_deferred", "d_deferred"}
BLOCKED_FIELDS = {"q_blocked", "r_blocked", "d_blocked"}  # MI-D35: `c_blocked` is a change's, kept in parse_change


def parse_readme(grammar):
    """Returns an ordered list of layers: {letter, name, subsystems: [{prefix, name, folder}]}."""
    layers = []
    for line in read_text_lines(os.path.join(grammar.docs, grammar.cfg.readme)):
        m = LAYER_RE.match(line)
        if m:
            layers.append({"letter": m.group(1), "name": m.group(2), "subsystems": []})
            continue
        m = grammar.row_re.match(line)
        if m and layers:
            folder = m.group(3).rstrip("/")
            if not folder.startswith(grammar.cfg.docs + "/"):
                folder = grammar.cfg.docs + "/" + folder
            layers[-1]["subsystems"].append(
                {"prefix": m.group(1), "name": m.group(2), "folder": folder}
            )
    return layers


def parse_diagram(grammar):
    """The README's mermaid diagram: {raw lines, groups (nested boxes), edges (the dotted and two-way ones)}."""
    raw, inside = [], False
    for line in read_text_lines(os.path.join(grammar.docs, grammar.cfg.readme)):
        if line.strip() == "```mermaid":
            inside, raw = True, []
        elif inside and line.strip() == "```":
            break
        elif inside:
            raw.append(line)
    top, stack, edges = [], [], []
    for line in raw:
        m = SUB_RE.match(line)
        if m:
            g = {"id": m.group(1), "label": m.group(2), "children": []}
            (stack[-1]["children"] if stack else top).append(g)
            stack.append(g)
        elif line.strip() == "end":
            if stack:
                stack.pop()
        elif NODE_RE.match(line):
            m = NODE_RE.match(line)
            if stack:
                stack[-1]["children"].append({"id": m.group(2), "label": m.group(3)})
        else:
            m = EDGE_RE.match(line)
            if m:
                edges.append({"from": m.group(1), "to": m.group(4), "label": m.group(3) or "",
                              "mutual": m.group(2).startswith("<")})
    return {"raw": raw, "groups": top, "edges": edges}


def item_text(first, line, lines, lineno):
    """The whole text of a bullet (OV-D17): `first`, the rest of its line after the status tag, joined by single spaces
    with the lines that continue it, those indented deeper than its `-` up to a blank line, a less indented line or a
    nested list item. `lineno` counts from 1, so `lines[lineno]` is the line after it."""
    indent = len(line) - len(line.lstrip())
    parts = [first.strip()]
    for nxt in lines[lineno:]:
        body = nxt.strip()
        if not body or len(nxt) - len(nxt.lstrip()) <= indent or LIST_ITEM_RE.match(body):
            break
        parts.append(body)
    return " ".join(p for p in parts if p)


def first_sentence(text):
    """The first sentence of a design record item's text (OV-D17)."""
    code = False
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "`":
            code = not code
        elif not code and ch in ".?!":
            end = i + 1
            while end < n and text[end] in SENTENCE_CLOSERS:
                end += 1
            if end == n:
                return text
            if text[end] == " ":
                word = text[:i].rsplit(" ", 1)[-1].lstrip("(").lower()
                after = text[end:].lstrip(" ")
                if (ch != "." or word not in ABBREVIATIONS) and after and SENTENCE_STARTS.match(after):
                    if end <= FIRST_SENTENCE_MAX:
                        return text[:end]
                    break
        if i >= FIRST_SENTENCE_MAX:
            break
        i += 1
    if n <= FIRST_SENTENCE_MAX:
        return text
    cut = text.rfind(" ", 0, FIRST_SENTENCE_MAX)
    return text[:cut if cut > 0 else FIRST_SENTENCE_MAX].rstrip() + "…"


def _clause_ids(read, name):
    """The decision ids that the clause `name` of the tag `read` names (MI-D31, MI-D38), from the references the reader
    found in it (MI-D62 (2)), each once, in the order written."""
    return list(OrderedDict.fromkeys(r.id for r in read.refs.get(name, ())))


def _clause_points(read, name):
    """{id: points} of the references of the clause `name` of the tag `read` (TC-D139 (1))."""
    return {r.id: tuple(r.points) for r in read.refs.get(name, ())}


def classify_items(path, counts, seen, waiting, files, history, grammar, tags, warn, deferred=None, blocked_tags=None,
                   malformed=None):
    """Counts the design record items (decisions, questions, research) of one markdown file. `waiting[prefix]` collects
    {ident, path, line, field, text} of every design record item that waits on a person: an open question, a proposed
    decision, an undone research topic; `deferred[prefix]` the same, with `refs` (what reopens it), of every deferred
    one; `blocked_tags[prefix]` the same, with `blockers` (what it waits on, MI-D35), of every blocked one;
    `files[prefix]` the files that hold a subsystem's design record items.
    A file under history/ is a preserved, superseded document: its ids are registered, so that live
    text can still cite them, but it is not counted and its design record items need no tag.
    `malformed` collects {rule, ident, where, reasons, line} of every line that breaks the grammar (CX-D30): the checks
    report them as `tag-malformed` and `design-record-malformed`. A bullet that only looks like a design record item (lower case, not
    bold, a `*` bullet, a colon) is looked for in a design file only, and only with a prefix of the README."""
    lines = read_text_lines(path)
    is_design = os.path.basename(path) == grammar.cfg.design_file
    for lineno, line in enumerate(lines, 1):
        m = grammar.item_re.match(line)
        read = None
        if m:
            prefix, kind, num = m.group(1), m.group(2), m.group(3)
            ident = "%s-%s%s" % (prefix, kind, num)
            if ident in seen:
                warn("%s is defined twice (%s and %s)" % (ident, seen[ident], grammar.rel(path)))
                continue
            if num.startswith("0"):  # no id can be read (MI-D36 (1)): reported, nothing registered
                if malformed is not None and not history and prefix in counts:
                    read = read_tag_line(line)
                    malformed.append({"rule": "design-record-malformed", "ident": ident, "line": line.strip(),
                                      "where": "%s:%d" % (grammar.rel(path), lineno),
                                      "reasons": read.reasons if read else
                                      ["the id has a leading zero (`**XX-Dn**`, no zero before the number)"]})
                continue
        else:
            if not is_design or malformed is None or history or line.lstrip()[:1] not in ("-", "*", "+"):
                continue
            read = read_tag_line(line)
            if not isinstance(read, tag_grammar.Malformed) or read.rule != "design-record-malformed" \
                    or read.id.split("-")[0] not in counts:
                continue
            ident, prefix = read.id, read.id.split("-")[0]
            # CX-D30 (3): the id is registered only when it can be read with its case or bolding changed.
            if CANONICAL_ID_RE.match(ident) and ident not in seen:
                seen[ident] = grammar.rel(path)
                files.setdefault(prefix, set()).add(grammar.rel(path))
            malformed.append({"rule": read.rule, "ident": ident, "where": "%s:%d" % (grammar.rel(path), lineno),
                              "reasons": read.reasons, "line": line.strip()})
            continue
        seen[ident] = grammar.rel(path)
        if history:
            continue
        files.setdefault(prefix, set()).add(grammar.rel(path))
        c = counts.get(prefix)
        if c is None:
            warn("%s in %s: prefix %s- is in no README table" % (ident, grammar.rel(path), prefix))
            continue
        read = read_tag_line(line)
        if not isinstance(read, tag_grammar.ItemTag):
            # MI-D36: a line that breaks the grammar is not counted; its id stays registered (CX-D30 (3)). The checks
            # report it (`tag-malformed`, `design-record-malformed`, CX-D30 (1) and (2)).
            if malformed is not None:
                rule = read.rule if read else "design-record-malformed"
                reasons = read.reasons if read else ["the line does not have the shape `- **XX-Dn** *(status)* text` "
                                                     "(MI-D36 (1)); check the indent and the spaces"]
                malformed.append({"rule": rule, "ident": ident, "where": "%s:%d" % (grammar.rel(path), lineno),
                                  "reasons": reasons, "line": line.strip()})
            continue
        word = read.status if read.status in grammar.tags_map[kind] else None  # one of the words of this kind (TC-D81)
        if word is None:
            warn("%s (%s:%d) is a %s but has the tag *(%s)*, which is not one of %s"
                 % (ident, grammar.rel(path), lineno, grammar.kind_name[kind], read.status,
                    ", ".join(grammar.status_words[kind])))
            continue
        field = grammar.tags_map[kind][word]
        c[field] += 1
        detail = clause_text(read)
        title, body = split_title(read.text) if kind in (grammar.kd, grammar.kq, grammar.kr) else (None, read.text)
        tags[ident] = {"word": word, "detail": detail, "refs": grammar.expand_refs(detail),
                       "title": title,  # MI-D54 (2): the bold lead-in with its full stop, or None
                       "body": body,
                       # MI-D48 (2): the first line is a stub when its text is only the pointer to archive.md; `archived`
                       # is set by the build when an entry of the same folder's archive.md is attached to it.
                       "stub": kind == grammar.kd and body.strip() == STUB_TEXT, "archived": False,
                       "where": "%s:%d" % (grammar.rel(path), lineno),
                       "by": [] if word == "blocked" else grammar.expand(read.clauses.get("by", "")),
                       # MI-D35: what a `blocked; by` tag waits on, of any kind (a change too).
                       "blocked_by": blockers(grammar, read.clauses.get("by", "")) if word == "blocked" else [],
                       # MI-D56: what a `deferred; until` tag waits for (a decision, question, research topic or change)
                       "until": blockers(grammar, read.clauses.get("until", "")) if word == "deferred" else [],
                       "proposed_by": grammar.expand(read.clauses.get("proposed by", "")),
                       "findings": read.clauses.get("findings", ""),
                       "rationale": "rationale" in read.clauses,  # MI-D52 (2)
                       "settles": [i for i in grammar.id_any.findall(read.clauses.get("settles", "")) if grammar.mq in i],
                       "modifies": _clause_ids(read, "modifies"),
                       "modified_by": _clause_ids(read, "modified by"),
                       # TC-D139 (1): the points of each entry, {id: points}, to compare the two sides
                       "modifies_points": _clause_points(read, "modifies"),
                       "modified_by_points": _clause_points(read, "modified by"),
                       "see_points": _clause_points(read, "see"),  # CX-D58 (2): a point named by a `see` entry must exist
                       # MI-D51 (1): the decisions a consolidating decision supersedes, in the order written.
                       "supersedes": _clause_ids(read, "supersedes"),
                       # MI-D64 (1): the decisions a new decision replaces, in the order written.
                       "replaces": _clause_ids(read, "replaces"),
                       # MI-D67 (2): the head of the consolidation this decision is a part of, or "" (one id)
                       "part_of": (_clause_ids(read, "part of") or [""])[0]}
        # TC-D121 (1): `ready` summarises a record by its title, or by its first sentence when it has none
        summary = title or first_sentence(item_text(read.text, line, lines, lineno))
        if field in ("d_proposed", "q_todo", "r_todo"):
            waiting.setdefault(prefix, []).append(
                {"ident": ident, "path": grammar.rel(path), "line": lineno, "field": field,
                 "text": summary})
        elif field in BLOCKED_FIELDS and blocked_tags is not None:
            blocked_tags.setdefault(prefix, []).append(
                {"ident": ident, "path": grammar.rel(path), "line": lineno, "field": field,
                 "text": summary,
                 "blockers": tags[ident]["blocked_by"]})
        elif field in DEFERRED_FIELDS and deferred is not None:
            deferred.setdefault(prefix, []).append(
                {"ident": ident, "path": grammar.rel(path), "line": lineno, "field": field,
                 "text": summary,
                 "refs": list(tags[ident]["until"]),  # OV-D68 (1): what the clause `until` names; none without it
                 "until": tags[ident]["until"], "revisitable": False})  # MI-D56: set by the build once every record is read


TITLE_RE = re.compile(r"^\*\*([^*]*\.)\*\*(?:\s+(.*)|)$", re.DOTALL)


def split_title(text):
    """MI-D54 (1): (title, rest) of the text after a tag. The title is the text between `**` and `**` at the start,
    which must end with a full stop inside the bold (kept in the title) and be followed by a space or the end of the
    line. Any other leading bold span is part of the text: (None, text)."""
    m = TITLE_RE.match(text)
    if not m or not m.group(1).strip(". "):
        return None, text
    return m.group(1), m.group(2) or ""


def blockers(grammar, text):
    """The ids a blocker list names, of any kind (an implementation item, a decision, a question, a research topic, a change), in order
    and without repeats (MI-D35 (1))."""
    return list(OrderedDict.fromkeys(grammar.expand(text) + grammar.change_re.findall(text)))


def read_tag_line(line):
    """The grammar module's reading of one design record item line (MI-D36): an ItemTag, a Malformed or None."""
    return tag_grammar.read_item_line(line)


def clause_text(read):
    """The tag of an ItemTag after its status word, as written: `; by XX-Dn; modifies XX-Dm`, or empty."""
    return "".join("; %s %s" % (name, detail) if detail else "; " + name for name, detail in read.clauses.items())


def check_references(all_ids, tags, warn):
    """Every id a tag names must exist, and a decision that settles a question must be named by it (`done; by` or, for
    a question that is only proposed, `todo; proposed by`)."""
    for ident, t in tags.items():
        for ref in t["refs"]:
            if ref not in all_ids:
                warn("%s (%s) names %s, which does not exist" % (ident, t["where"], ref))
        for q in t["settles"]:
            qt = tags.get(q)
            if qt is None:
                warn("%s (%s) says it settles %s, which does not exist" % (ident, t["where"], q))
            elif qt["word"] not in ("done", "todo") or ident not in qt["by"] + qt["proposed_by"]:
                warn("%s (%s) says it settles %s, but %s is tagged *(%s%s)*; name %s in its tag"
                     % (ident, t["where"], q, q, qt["word"], qt["detail"], ident))


def parse_decisions(lines, grammar):
    """{id: {word, detail, text, lines}} of every decision bullet: the status word and detail of its tag, its text (the
    bullet and its indented continuation, whitespace collapsed, without the tag) and the lines as written."""
    out = {}
    for i, line in enumerate(lines):
        m = grammar.guard_item_re.match(line)
        if not m:
            continue
        block, j = [m.group(2)], i + 1
        while j < len(lines):
            nxt = lines[j]
            if grammar.def_re.match(nxt) or nxt.startswith("#") or (nxt.strip() and not nxt.startswith((" ", "\t"))):
                break
            block.append(nxt)
            j += 1
        text = " ".join(" ".join(block).split())
        t = grammar.guard_tag(text)
        out[m.group(1)] = {"word": t[0] if t else None, "detail": t[1] if t else "",
                           "text": text[t[2]:] if t else text, "lines": lines[i:j]}
    return out


def parse_archive(path, grammar):
    """The entries of one archive.md (MI-D48 (1)): [{id, line (of its `## <id>` heading, from 1), body_line, end_line, lines}] in
    file order, `lines` being the original text of the decision as written (the blank lines around it left out). An entry
    defines no id: the build attaches it to the stub of the same id. Text before the first heading, and a `##` heading
    that is not a decision id, belong to no entry."""
    return parse_archive_lines(read_text_lines(path, errors="replace"), grammar)


def parse_archive_lines(lines, grammar):
    """`parse_archive` on the lines of an archive.md already read (the approval guard reads the copy at HEAD)."""
    heading = re.compile(r"^##\s+(%s)\s*$" % grammar.decision_id_re.pattern)
    entries, cur = [], None
    for n, line in enumerate(lines, 1):
        if line.startswith("## "):
            m = heading.match(line)
            cur = {"id": m.group(1), "line": n, "lines": []} if m else None
            if cur:
                entries.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    for e in entries:
        body = e["lines"]
        skipped = 0
        while body and not body[0].strip():
            body.pop(0)
            skipped += 1
        while body and not body[-1].strip():
            body.pop()
        e["body_line"] = e["line"] + 1 + skipped  # where the text of the decision starts
        e["end_line"] = e["body_line"] + max(len(body), 1) - 1
    return entries


def changes_folder(grammar):
    """The absolute path of the [changes] folder of the docs."""
    return os.path.join(grammar.docs, *grammar.cfg.changes_folder.split("/"))


def change_files(grammar):
    """The change files: every .md under the [changes] folder of the docs, at any depth, except a README.md."""
    folder = changes_folder(grammar)
    return sorted(p for p in glob.glob(os.path.join(folder, "**", "*.md"), recursive=True)
                  if os.path.basename(p).lower() != "readme.md")


def _read(kind, lines, grammar):
    """A change or goal file read by the grammar module (MI-D43): the record of the fields every kind shares."""
    cf = change_grammar.read_file(kind, lines, grammar.cfg.project_prefix)
    s = cf.summary
    out = {"id": cf.id, "title": cf.title, "line": cf.heading_line or 1,
           "n_summary": len(cf.summaries), "summary_first": cf.summary_first,
           "summary_id": s.id if s else None, "status": s.status if s else None, "desc": s.desc if s else "",
           "unreadable": [lines[n - 1] for n, x in cf.summaries if isinstance(x, change_grammar.Malformed)],
           "problems": [{"line": p.line, "id": p.id, "reasons": list(p.reasons)} for p in cf.problems]}
    f = cf.fields
    out["created"] = f["Created"].text if "Created" in f else ""
    out["outcome"] = f["Outcome"].text if "Outcome" in f else ""
    return cf, out


def parse_change(path, grammar):
    """One change file (MI-D43): {id, title, file, line, n_summary, summary_first, summary_id, unreadable (Summary lines
    that do not parse), problems (every way the file breaks the grammar: {line, id, reasons}), status (the word, or
    None), detail (the ids of its `by` clause, as text), by (those ids), scope, desc, created (the Created: text),
    source (the Source: text), rel (the path under the changes folder), spawned (ids), outcome, questions (see
    change_questions)}. The id is the one in the '# P-C12 Title' heading; None when there is no such heading."""
    lines = read_text_lines(path, errors="replace")
    cf, out = _read("change", lines, grammar)
    out["file"] = grammar.rel(path)
    out["rel"] = os.path.relpath(path, changes_folder(grammar)).replace("\\", "/")
    s, f = cf.summary, cf.fields
    out["by"] = list(s.by) if s else []
    out["detail"] = ", ".join(out["by"])
    out["until"] = list(s.until) if s else []  # MI-D56: the ids of `Status: deferred; until <ids>`
    out["revisitable"] = False  # MI-D56: set by the build once every record is read
    out["scope"] = s.scope if s else ""
    out["source"] = f["Source"].text if "Source" in f else ""
    out["spawned"] = list(f["Spawned"].ids) if "Spawned" in f else []
    body = lines[cf.heading_line:] if cf.heading_line else lines
    out["questions"] = change_questions(body, grammar)
    return out


QUESTIONS_HEAD_RE = re.compile(r"^##\s+Questions to settle when accepted\s*$", re.IGNORECASE)
QUESTION_RE = re.compile(r"^\s{0,3}(\d+)[.)]\s+(.*)$")
# MI-D40: the tag of an answered question of a change is `*(done; by <ids>)*`; the old `*(settled by <ids>)*` is no
# longer read (TC-D91 (3)).
QUESTION_TAG_HEAD = "done; by "  # the tag is found by `tag_grammar.find_tag` (MI-D62 (1))


def change_questions(body, grammar):
    """The questions of a change (MI-D19): None when the file has no '## Questions to settle when accepted' section,
    else the list of its numbered questions, each {n, line (1-based within the body), text (the question without its
    tag), tagged (a settled-by tag is present), settled (the ids in the tag)}. A section that says 'None.' (or holds no
    numbered list) has no questions. The section ends at the next '## ' heading."""
    start = next((i for i, l in enumerate(body) if QUESTIONS_HEAD_RE.match(l)), None)
    if start is None:
        return None
    questions, fence = [], None
    for i in range(start + 1, len(body)):
        line = body[i]
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            fence = None if fence == m.group(1)[0] else (fence or m.group(1)[0])
            continue
        if fence:
            continue
        if line.startswith("## "):
            break
        q = QUESTION_RE.match(line)
        if q:
            questions.append({"n": int(q.group(1)), "line": i + 1, "parts": [q.group(2)]})
        elif questions and line.strip():
            questions[-1]["parts"].append(line.strip())
    out = []
    for q in questions:
        text = " ".join(q.pop("parts")).strip()
        t = tag_grammar.find_tag(text)
        t = t if t is not None and t.inner.startswith(QUESTION_TAG_HEAD) else None
        ids = []
        if t:
            detail = t.inner[len(QUESTION_TAG_HEAD):]
            ids = list(OrderedDict.fromkeys(grammar.expand(detail) + grammar.change_re.findall(detail)))
            text = text[t.end:].lstrip()
        out.append({"n": q["n"], "line": q["line"], "text": text, "tagged": bool(t), "settled": ids})
    return out


def parse_changes(grammar):
    return [parse_change(p, grammar) for p in change_files(grammar)]


def goal_files(grammar):
    """The goal files: every .md directly in the [goals] folder of the docs, except a README.md (MI-D22)."""
    folder = os.path.join(grammar.docs, *grammar.cfg.goals_folder.split("/"))
    return sorted(p for p in glob.glob(os.path.join(folder, "*.md")) if os.path.basename(p).lower() != "readme.md")


def parse_goal(path, grammar, lines=None):
    """One goal file (MI-D22, MI-D43), read from `path` unless its `lines` are given (a copy at git HEAD): {id, title,
    file, line, n_summary, summary_first, summary_id, unreadable (Summary lines that do not parse), problems, status
    (the word, or None), desc, created, needs (ids), excludes (ids), done_when, outcome}. The id is the one in the
    '# P-G1 Title' heading; None when there is no such heading."""
    if lines is None:
        lines = read_text_lines(path, errors="replace")
    cf, out = _read("goal", lines, grammar)
    out["file"] = grammar.rel(path)
    f = cf.fields
    out["needs"] = list(f["Needs"].ids) if "Needs" in f else []
    out["excludes"] = list(f["Excludes"].ids) if "Excludes" in f else []
    out["done_when"] = f["Done when"].text if "Done when" in f else ""
    return out


def parse_goals(grammar):
    return [parse_goal(p, grammar) for p in goal_files(grammar)]
