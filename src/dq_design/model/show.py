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
"""The definition of one id, for `dq-design show` (TC-D77): from its heading or tagged line to the start of the next
sibling, with the ids it points at followed forward (the decisions an implementation item covers, the decisions that replace or
change a decision)."""
import os
import re

from .. import tag_grammar
from ..tag_grammar import ItemTag
from .docs import blockers, clause_text, first_sentence, read_tag_line, split_title
from .impl import parse_impl, read_text_lines

KIND_RE = re.compile(r"-([A-Z])\d+$")


def _trim(lines):
    """The lines without the blank ones at the end."""
    lines = list(lines)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _bullet_end(lines, start, grammar):
    """The index after the last line of the bullet that starts at `start`: its indented continuation, up to the next
    bullet that defines an id, the next heading or the next line that is not indented (as `parse_decisions` reads it)."""
    j = start + 1
    while j < len(lines):
        nxt = lines[j]
        if grammar.def_re.match(nxt) or nxt.startswith("#") or (nxt.strip() and not nxt.startswith((" ", "\t"))):
            break
        j += 1
    return j


def _record(ident, kind, status, file, line, lines, history=False, blocked_by=()):
    lines = _trim(lines)
    return {"id": ident, "kind": kind, "status": status, "blocked_by": list(blocked_by), "file": file, "line": line,
            "end_line": line + len(lines) - 1, "history": history, "why": None, "lines": lines}


def _design_record(ident, model, grammar, history=False):
    rel = model["seen"][ident]
    path = os.path.join(grammar.repo, *rel.split("/"))
    lines = read_text_lines(path, errors="replace")
    letter = KIND_RE.search(ident).group(1)
    for i, line in enumerate(lines):
        m = grammar.item_re.match(line)
        if m and "%s-%s%s" % (m.group(1), m.group(2), m.group(3)) == ident:
            break
    else:
        return None
    block = lines[i:_bullet_end(lines, i, grammar)]
    t = model["tags"].get(ident)
    entry = model.get("archive", {}).get(ident)
    if t and entry and history:  # MI-D48 (4), TC-D107 (3): the full text is the entry in archive.md
        rec = _record(ident, grammar.kind_name[letter], (t["word"] + t["detail"]).strip(), entry["file"],
                      entry["body_line"], entry["lines"], blocked_by=t["blocked_by"])
        rec["archived"] = True
        rec["title"] = t["title"]  # MI-D54 (2)
        return rec
    history = t is None
    read = None
    if t:
        status = (t["word"] + t["detail"]).strip()
        title = t["title"]
    else:
        read = read_tag_line(lines[i])  # a file under history/ is registered, not counted
        status = (read.status + clause_text(read)).strip() if isinstance(read, ItemTag) else None
        title = split_title(read.text)[0] if isinstance(read, ItemTag) else None
    rec = _record(ident, grammar.kind_name[letter], status, rel, i + 1, block, history=history,
                  blocked_by=t["blocked_by"] if t else ())  # MI-D35
    rec["title"] = title  # MI-D54 (2)
    return rec


def _impl_record(ident, model, grammar):
    rel = model["defined"][ident]
    parsed = parse_impl(os.path.join(grammar.repo, *rel.split("/")), grammar)
    for it in parsed["items"]:
        if it["id"] == ident:
            lines = read_text_lines(os.path.join(grammar.repo, *rel.split("/")), errors="replace")
            block = lines[it["line"] - 1:it["line"] + len(it["body"])]
            rec = _record(ident, "implementation", it["status"], rel, it["line"], block, blocked_by=it["blocked_by"])
            # TC-D77 (4): the Coverage rows of the decisions the implementation item covers, as written, after the implementation item.
            rows = [lines[c["line"] - 1] for c in parsed["coverage"] if c["id"] in it["covers"]]
            if rows:
                rec["lines"] += ["", "Coverage rows:"] + rows
            return rec, it
    return None, None


def _whole_file_record(ident, kind, rec, grammar):
    path = os.path.join(grammar.repo, *rec["file"].split("/"))
    lines = read_text_lines(path, errors="replace")
    status = rec["status"]
    detail = (rec.get("detail") or "").strip()
    if status and detail:
        status = "%s; by %s" % (status, detail)  # MI-D43: `blocked; by <ids>`, `superseded; by <id>`
    waits = blockers(grammar, detail) if kind == "change" and rec["status"] == "blocked" else ()  # MI-D35
    return _record(ident, kind, status, rec["file"], rec["line"], lines[rec["line"] - 1:], blocked_by=waits)


def locate(ident, model, grammar, history=False):
    """The record of one id, or None when no file defines it. {id, kind, status, blocked_by, file, line, end_line,
    history, why, lines}, plus `covers` for an implementation item."""
    if ident in model["seen"]:
        return _design_record(ident, model, grammar, history)
    if ident in model["defined"]:
        if grammar.whole_file_id_re.fullmatch(ident):  # CX-D47: a change or a goal, told apart by the id's letter
            kind = "change" if grammar.change_id_re.fullmatch(ident) else "goal"
            for rec in model["changes"] if kind == "change" else model["goals"]:
                if rec["id"] == ident:
                    return _whole_file_record(ident, kind, rec, grammar)
            return None
        rec, it = _impl_record(ident, model, grammar)
        if rec is not None:
            rec["covers"] = list(it["covers"])
        return rec
    return None


def _successors(rec, model):
    """What a decision points to, as (id, why): forward to the decisions that replace it or change it, and back to the
    ones it modifies."""
    t = model["tags"].get(rec["id"])
    if not t:
        return []
    out = []
    if t["word"] == "superseded":
        out += [(r, "supersedes %s" % rec["id"]) for r in t["by"]]
    if t["word"] == "replaced":  # MI-D64 (2)
        out += [(r, "replaces %s" % rec["id"]) for r in t["by"]]
    out += [(r, "modifies %s" % rec["id"]) for r in t["modified_by"]]
    # TC-D82 (1), (2): and back to the decisions it modifies, whose unchanged parts it depends on.
    out += [(r, "modified by %s" % rec["id"]) for r in t["modifies"]]
    return out


def _hidden(rec):
    """A superseded or replaced decision, which prints as its first line only unless `--history` is given (TC-D107 (2),
    MI-D64 (2))."""
    return rec["kind"] == "decision" and bool(rec["status"]) and rec["status"].startswith(("superseded", "replaced"))


def _attach_rationale(rec, model, grammar, with_text):
    """TC-D117: a decision whose tag says `rationale` and whose file exists gets `rationale`, the path relative to the
    root, and with `with_text` also `rationale_text`, the file's text."""
    path = model.get("rationale", {}).get(rec["id"]) if rec["kind"] == "decision" else None
    if not path:
        return
    rec["rationale"] = path
    if with_text:
        text = "\n".join(read_text_lines(os.path.join(grammar.repo, *path.split("/")), errors="replace"))
        rec["rationale_text"] = text.rstrip("\n")


def show(idents, model, grammar, follow=True, history=False, rationale=False):
    """({records in the order to print}, [ids that no file defines]). A followed record has `why`, the reason it is
    there; each id appears once (a cycle stops where it comes back). A superseded decision prints as its first line
    (the stub, when it is archived) and its successors are still followed (TC-D109); with `history` its whole text
    prints, read from archive.md when it is archived (TC-D107). A decision with a rationale file carries its path, and
    with `rationale` the file's text (TC-D117)."""
    out, missing, seen = [], [], set()

    def add(ident, why=None):
        if ident in seen:
            return
        seen.add(ident)
        rec = locate(ident, model, grammar, history)
        if rec is None:
            if why is None:
                missing.append(ident)
            return
        if _hidden(rec) and not history:
            # TC-D107 (2), TC-D109: one line however it was reached, and its successors are still followed
            rec["lines"] = rec["lines"][:1]
            rec["end_line"] = rec["line"]
        else:
            _attach_rationale(rec, model, grammar, rationale)
        rec["why"] = why
        out.append(rec)
        if not follow:
            return
        if rec["kind"] == "implementation":
            for d in rec.get("covers", ()):
                add(d, "covered by %s" % ident)
        elif rec["kind"] == "decision":
            for nxt, reason in _successors(rec, model):
                add(nxt, reason)

    for ident in idents:
        add(ident)
    return out, missing


def brief(rec):
    """The lines of a brief record: the heading (or the first line of a bullet) and the first paragraph after it."""
    lines = rec["lines"]
    if rec.get("title"):
        return [rec["title"]]  # TC-D121 (1): the title is the brief form of a titled record
    if rec["kind"] in ("decision", "question", "research item"):
        text = " ".join(l.strip() for l in lines)
        return [first_sentence(re.sub(r"^-\s+", "", text))]
    out = lines[:1]
    para = []
    for line in lines[1:]:
        if line.strip():
            para.append(line)
        elif para:
            break
    return out + ([""] + para if para else [])


def header(rec):
    """The one line above a record: id, kind, status, blockers, where it is, and why it is there when it was followed."""
    parts = ["%s (%s%s)" % (rec["id"], rec["kind"], ", " + rec["status"] if rec["status"] else "")]
    if rec.get("title"):
        parts[0] += " " + rec["title"]  # TC-D121 (1): the title of a decision, question or research topic
    if rec["blocked_by"]:
        parts.append("blocked by %s" % ", ".join(rec["blocked_by"]))
    parts.append("%s:%d-%d" % (rec["file"], rec["line"], rec["end_line"]))
    if rec["history"]:
        parts.append("history, not counted")
    if rec["why"]:
        parts.append(rec["why"])
    return "== " + "; ".join(parts) + " =="


TITLED_HEAD_RE = re.compile(r"^\s*-\s+\*\*[A-Z]+-[A-Z]\d+\*\*\s+")


def split_titled_line(line):
    """(the line up to the end of its title, the text after the title or None) of a first line that holds a tag and a
    title, else None. The tag is found by the one reader of a tag (MI-D62 (1))."""
    head = TITLED_HEAD_RE.match(line)
    span = tag_grammar.find_tag(line, head.end()) if head else None
    if span is None:
        return None
    title = re.match(r"\s+\*\*[^*]*\.\*\*", line[span.end:])
    if title is None:
        return None
    end = span.end + title.end()
    rest = line[end:]
    if rest and not (rest[0].isspace() and rest.strip()):
        return None
    return line[:end], rest.strip() and rest.lstrip() or None


def text_after_title(rec):
    """TC-D122 (1): the lines of a titled record with the title alone on the first line and the rest of the text on the
    next line, indented two spaces, also for a record written with the text on the title's line. Other records, and a
    superseded decision printed as its first line, are as written."""
    lines = list(rec["lines"])
    if not rec.get("title") or rec["kind"] not in ("decision", "question", "research item") or _hidden(rec):
        return lines
    m = split_titled_line(lines[0]) if lines else None
    if not m or not m[1]:
        return lines
    return [m[0], "  " + m[1]] + lines[1:]


def render_text(records, brief_form=False):
    blocks = []
    for rec in records:
        body = brief(rec) if brief_form else text_after_title(rec)
        if rec.get("rationale") and not brief_form:  # TC-D117: the pointer line, then the file only with --rationale
            body.append("Rationale: %s" % rec["rationale"])
            if "rationale_text" in rec:
                body += ["", rec["rationale_text"]]
        blocks.append("\n".join([header(rec)] + body))
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def render_json(records, missing, brief_form=False):
    import json
    items = []
    for rec in records:
        item = {k: v for k, v in rec.items() if k not in ("lines", "covers")}
        item["text"] = "\n".join(brief(rec) if brief_form else rec["lines"])
        items.append(item)
    return json.dumps({"items": items, "missing": missing}, indent=2) + "\n"
