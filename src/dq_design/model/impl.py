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
"""Parsing implementation.md files: sections, implementation item fields, Summary lines, Coverage tables and Known gaps."""
import re
from collections import OrderedDict

from .. import item_grammar

GAP_TRACK_RE = re.compile(r"\[(tracked|accepted):\s*([^\]]*)\]", re.I)

STATUS_FIELD = {
    "done": "i_done",
    "in progress": "i_active",
    "todo": "i_todo",
    "blocked": "i_blocked",
    "dropped": "i_dropped",
    "superseded": "i_dropped",  # MI-D68: counted with dropped until CX-D65 (2)
}


def read_text_lines(path, errors=None):
    kw = {"encoding": "utf-8"}
    if errors is not None:
        kw["errors"] = errors
    with open(path, **kw) as fh:
        return fh.read().replace("\r\n", "\n").split("\n")


def sections(lines):
    """Level-2 sections: name -> (first line number, lines). The text before the first one is 'header'."""
    out, name, start, cur = OrderedDict(), "header", 1, []
    for n, line in enumerate(lines, 1):
        if line.startswith("## "):
            out[name] = (start, cur)
            name, start, cur = line[3:].strip(), n, []
        else:
            cur.append(line)
    out[name] = (start, cur)
    return out


def header_field(lines, label):
    """The text of a header line such as '*Build after:* PS, PD' with its continuation lines, or None."""
    for i, line in enumerate(lines):
        if line.startswith("*%s:*" % label):
            text, j = line[len(label) + 3:], i + 1
            while j < len(lines) and lines[j].strip() and lines[j][0] not in "*#":
                text += " " + lines[j]
                j += 1
            return text.strip()
    return None


def item_fields(body, prefix="[A-Z]{2,3}", project="P"):
    """The '- *Name:* text' bullets of an implementation item (name lower-cased), continuation lines joined; the grammar module reads
    them (MI-D44 (3)), and what it rejects is reported by the checks, not read here."""
    fields, _ = item_grammar.read_fields(body, prefix, project)
    return OrderedDict((name.lower(), f.text) for name, f in fields.items())


def known_gaps(body):
    """The bullets of an implementation item's 'Known gaps' field as (text, [(marker, text)]): the field's own text counts as one bullet
    when it has any, and every nested '  - ' line starts another. A bullet's continuation lines are joined to it."""
    gaps, cur, in_field = [], None, False
    for line in body:
        if re.match(r"^- \*Known gaps:\*", line):
            in_field, cur = True, None
            rest = line.split(":*", 1)[1].strip()
            if rest:
                cur = [rest]
                gaps.append(cur)
        elif in_field and re.match(r"^\s+- ", line):
            cur = [line.strip()[2:]]
            gaps.append(cur)
        elif in_field and line.strip() and (line.startswith(" ") or line.startswith("\t")) and cur is not None:
            cur.append(line.strip())
        else:
            in_field = in_field and bool(line.strip()) and line.startswith(" ")
            if not in_field:
                cur = None
    out = []
    for parts in gaps:
        text = " ".join(parts)
        out.append((text, GAP_TRACK_RE.findall(text)))
    return out


def classify_impl(path, counts, seen, blocked, grammar, impl_status, warn):
    """Counts the Summary line of each implementation item of one implementation.md; every blocked one is appended to `blocked`. A Summary
    line the grammar does not read (MI-D44) leaves its implementation item uncounted; `implementation-malformed` reports it (CX-D34)."""
    read = item_grammar.read_file(read_text_lines(path), grammar.cfg.prefix, grammar.cfg.project_prefix)
    for it in read.items:
        s = it.summary
        if s is None:
            continue
        ident = s.id
        prefix = ident.rsplit("-", 1)[0]
        if ident in seen:
            warn("%s is defined twice (%s and %s)" % (ident, seen[ident], grammar.rel(path)))
            continue
        seen[ident] = grammar.rel(path)
        c = counts.get(prefix)
        if c is None:
            warn("%s in %s: prefix %s- is in no README table" % (ident, grammar.rel(path), prefix))
            continue
        impl_status[ident] = s.status
        if s.status == "blocked":
            blocked.append({"id": ident, "prefix": prefix, "file": grammar.rel(path), "desc": s.desc,
                            "blocked_by": list(s.blocked_by)})
        c[STATUS_FIELD[s.status]] += 1


def parse_impl(path, grammar):
    """{header: {...}, items: [...], coverage: [...], reading_list: line, old_depends: [lines]} of one implementation.md.

    The Reading list is not read (MI-D30); `reading_list` is the line of its heading, or 0, for reading-list-unsupported.
    The field `Depends on items` is not read either (MI-D32); `old_depends` holds the lines of its bullets, for
    depends-on-items-renamed (CX-D27).
    """
    lines = read_text_lines(path, errors="replace")
    secs = sections(lines)
    head = secs["header"][1]
    out = {"status": header_field(head, "Status") or "", "items": [], "coverage": [], "has_coverage": False,
           "reading_list": secs.get("Reading list", (0, []))[0], "deviations": [], "old_depends": [], "path": path}
    for n, line in enumerate(lines, 1):
        if re.match(r"^#+\s+.*deviations", line, re.I):
            out["deviations"].append(n)
        if re.match(r"^\s*-\s+\*Depends on items:\*", line, re.I):
            out["old_depends"].append(n)
    if "Coverage" in secs:
        out["has_coverage"] = True
        start, body = secs["Coverage"]
        for k, line in enumerate(body):
            m = grammar.cov_row_re.match(line)
            if m:
                out["coverage"].append({"id": m.group(1), "items": m.group(2), "tests": m.group(3), "line": start + k + 1})
    # Implementation items: from each '### XX-In' heading to the next heading of level 2 or the next implementation item, read by the grammar module
    # (MI-D44); a Summary line outside every implementation item is in `strays`, a malformed line of an implementation item in its `problems`.
    read = item_grammar.read_file(lines, grammar.cfg.prefix, grammar.cfg.project_prefix)
    out["strays"] = [{"line": p.line, "id": p.id, "reasons": list(p.reasons)} for p in read.strays]
    for g in read.items:
        body = g.body
        first = g.summaries[0][1] if g.summaries else None
        s = g.summary
        it = {"id": g.id, "title": g.title, "line": g.heading_line, "body": body,
              "n_summary": len(g.summaries), "summary_first": g.summary_first,
              # File line of the first Summary line (TC-D88); the heading's own line when there is none.
              "summary_line": g.summaries[0][0] if g.summaries else g.heading_line,
              "status": s.status if s else None,
              "blocked_by": list(s.blocked_by) if s else [],
              "summary_id": s.id if s else (first.id or None if first is not None else None),
              "desc": s.desc if s else "",
              "problems": [{"line": p.line, "id": p.id, "reasons": list(p.reasons)} for p in g.problems]}
        out["items"].append(it)
        f = g.fields

        def text(name):
            return f[name].text if name in f else None

        def ids(name):
            return list(f[name].ids) if name in f else []

        def refs(name):
            return list(f[name].refs) if name in f else []

        it["covers_raw"] = text("Covers")
        it["covers_refs"] = refs("Covers")  # MI-D60: the decisions with their points; `covers` stays the ids (a repeat too)
        it["covers"] = [i for i in ids("Covers") if grammar.md in i]
        it["depends"] = [i for i in ids("Implementation Item Dependencies") if grammar.mi in i]
        it["depends_raw"] = text("Implementation Item Dependencies")
        it["builds_on"] = ids("Builds On")  # any kind of id; blocks nothing (MI-D34)
        it["builds_on_refs"] = refs("Builds On")  # MI-D60: a decision's with its points
        it["superseded_by"] = (ids("Superseded By") or [None])[0]  # MI-D68 (2): the replacement; CX-D65 checks it
        it["evidence"] = re.sub(r"[\s`.*_]", "", text("Evidence") or "")
        it["fields"] = OrderedDict((name.lower(), x.text) for name, x in f.items())
        mm = re.search(r"\*?Manual:\*?\s*(.*)", "\n".join(body))
        it["manual"] = mm.group(1).strip().replace("`", "") if mm else None
    return out
