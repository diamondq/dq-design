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
"""Parsing implementation.md files: sections, item fields, Summary lines, Coverage tables and Known gaps."""
import re
from collections import OrderedDict

FIELD_RE = re.compile(r"^- \*([A-Za-z ]+):\*\s*(.*)$")
GAP_TRACK_RE = re.compile(r"\[(tracked|accepted):\s*([^\]]*)\]", re.I)

STATUS_FIELD = {
    "done": "i_done",
    "in progress": "i_active",
    "todo": "i_todo",
    "blocked": "i_blocked",
    "dropped": "i_dropped",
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


def item_fields(body):
    """The '- *Name:* text' bullets of an item (name lower-cased), continuation lines joined."""
    f, cur = OrderedDict(), None
    for line in body:
        m = FIELD_RE.match(line)
        if m:
            cur = m.group(1).lower()
            f[cur] = (f[cur] + " " if cur in f else "") + m.group(2)
        elif cur and line.strip():
            f[cur] += " " + line.strip()
        else:
            cur = None
    return f


def known_gaps(body):
    """The bullets of an item's 'Known gaps' field as (text, [(marker, text)]): the field's own text counts as one bullet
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
    """Counts the Summary lines of one implementation.md; every blocked one is appended to `blocked`."""
    for line in read_text_lines(path):
        if not line.startswith("Summary:"):
            continue
        m = grammar.summary_re.match(line)
        if not m:
            warn("%s: unreadable Summary line: %s" % (grammar.rel(path), line[:80]))
            continue
        ident = "%s-%s%s" % (m.group(1), grammar.ki, m.group(2))
        if ident in seen:
            warn("%s is defined twice (%s and %s)" % (ident, seen[ident], grammar.rel(path)))
            continue
        seen[ident] = grammar.rel(path)
        c = counts.get(m.group(1))
        if c is None:
            warn("%s in %s: prefix %s- is in no README table" % (ident, grammar.rel(path), m.group(1)))
            continue
        status = m.group(3)
        blocked_by = m.group(4)
        impl_status[ident] = status
        if status == "blocked" and not blocked_by:
            warn("%s is blocked but names nothing in Blocked By" % ident)
        if status != "blocked" and blocked_by:
            warn("%s has Blocked By (%s) but status %s" % (ident, blocked_by, status))
        if status == "blocked":
            blocked.append({"id": ident, "prefix": m.group(1), "file": grammar.rel(path), "desc": m.group(5),
                            "blocked_by": [b.strip() for b in blocked_by.split(",") if b.strip()]})
        c[STATUS_FIELD[status]] += 1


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
    # Items: from each '### XX-In' heading to the next heading of level 2 or 3.
    cur = None
    for n, line in enumerate(lines, 1):
        h = grammar.item_head_re.match(line)
        if h or line.startswith("## "):
            cur = None
        if h:
            title = line[h.end():].strip()
            cur = {"id": h.group(1), "title": title, "line": n, "body": []}
            out["items"].append(cur)
        elif cur is not None:
            cur["body"].append(line)
    for it in out["items"]:
        body = it["body"]
        sums = [l for l in body if l.startswith("Summary:")]
        first = next((l for l in body if l.strip()), "")
        it["n_summary"], it["summary_first"] = len(sums), first.startswith("Summary:")
        # File line of the first Summary line (TC-D88); the heading's own line when there is none.
        it["summary_line"] = it["line"] + 1 + body.index(sums[0]) if sums else it["line"]
        m = grammar.summary_re.match(sums[0]) if sums else None
        it["status"] = m.group(3) if m else None
        it["blocked_by"] = [b.strip() for b in m.group(4).split(",") if b.strip()] if m else []
        it["summary_id"] = "%s-%s%s" % (m.group(1), grammar.ki, m.group(2)) if m else None
        it["desc"] = m.group(5).strip() if m else ""
        f = item_fields(body)
        it["covers_raw"] = f.get("covers")
        it["covers"] = [i for i in grammar.expand(f.get("covers", "")) if grammar.md in i]
        it["depends"] = [i for i in grammar.expand(f.get("implementation item dependencies", "")) if grammar.mi in i]
        it["depends_raw"] = f.get("implementation item dependencies")
        it["builds_on"] = grammar.expand(f.get("builds on", ""))  # any kind of id; blocks nothing (MI-D34)
        it["evidence"] = re.sub(r"[\s`.*_]", "", f.get("evidence", ""))
        mm = re.search(r"\*?Manual:\*?\s*(.*)", "\n".join(body))
        it["manual"] = mm.group(1).strip().replace("`", "") if mm else None
    return out
