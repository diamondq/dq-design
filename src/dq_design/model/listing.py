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
"""One compact line per record, for `dq-design list` (TC-D119, TC-D121): the id, the status and the title (MI-D54), or
the first sentence of the text when there is none, of each decision, question, research topic, implementation item,
change and goal, read through the model."""
import json
import os
import re

from ..tag_grammar import ItemTag
from .docs import first_sentence, item_text, read_tag_line
from .impl import parse_impl, read_text_lines

KINDS = ("decision", "question", "research", "implementation", "change", "goal")
ALIASES = {"item": "implementation"}  # TC-D136 (1): the old value of `--kind`, still accepted, never shown
PLURAL = {"decision": "decisions", "question": "questions", "research": "research", "implementation": "implementation items",
          "change": "changes", "goal": "goals"}
SINGULAR = {"implementation": "implementation item"}  # how one record of a kind is counted
CUT = 100  # TC-D119 (2): fixed, no setting
HIDDEN = ("superseded", "replaced", "dropped")  # left out unless `--history` (TC-D119 (1), MI-D64 (2))
PROJECT = "project"  # the subsystem of a goal, and of a change whose scope is the whole project
ID_RE = re.compile(r"^(.+)-([A-Z])(\d+)$")
LETTER_KIND = {"D": "decision", "Q": "question", "R": "research", "I": "implementation", "C": "change", "G": "goal"}


def kind_arg(value):
    """The `type` of `--kind` in `list` and `search`: the old value `item` means `implementation` (TC-D136 (1))."""
    return ALIASES.get(value, value)


def sort_key(ident):
    """The id by prefix, kind letter and number, so that decision 9 comes before decision 10."""
    m = ID_RE.match(ident)
    return (m.group(1), m.group(2), int(m.group(3))) if m else (ident, "", 0)


def summarize(text):
    """The first sentence of `text`, cut at 100 characters with `...` (TC-D119 (2))."""
    text = " ".join((text or "").split())
    sentence = first_sentence(text)
    cut = sentence.endswith("…")  # first_sentence marks its own cut with an ellipsis; one cut mark only
    sentence = sentence.rstrip("…").rstrip()
    if cut or len(sentence) > CUT:
        sentence = sentence[:CUT].rstrip() + "..."
    return sentence


def _status(word, by):
    return "%s by %s" % (word, ", ".join(by)) if word in ("superseded", "replaced") and by else (word or "")


def _record(ident, kind, subsystem, word, by, text, title=None):
    """`title` (MI-D54) is printed as it is, with its full stop; without one the cut first sentence stays (TC-D121 (1))."""
    return {"id": ident, "kind": kind, "subsystem": subsystem, "word": word or "", "status": _status(word, by),
            "summary": title.strip() if title and title.strip() else summarize(text)}


def _design_records(model, grammar):
    by_file = {}
    for ident, t in model["tags"].items():
        file, _, line = t["where"].rpartition(":")
        by_file.setdefault(file, []).append((int(line), ident, t))
    out = []
    for file, entries in by_file.items():
        lines = read_text_lines(os.path.join(grammar.repo, *file.split("/")), errors="replace")
        for lineno, ident, t in entries:
            m = ID_RE.match(ident)
            read = read_tag_line(lines[lineno - 1])
            text = item_text(read.text, lines[lineno - 1], lines, lineno) if isinstance(read, ItemTag) else ""
            out.append(_record(ident, LETTER_KIND[m.group(2)], m.group(1), t["word"], t["by"], text, t.get("title")))
    return out


def _item_records(model, grammar):
    out = []
    for layer in model["layers"]:
        for s in layer["subsystems"]:
            if not s["impl"]:
                continue
            for it in parse_impl(os.path.join(grammar.repo, *s["impl"].split("/")), grammar)["items"]:
                if it["id"]:
                    out.append(_record(it["id"], "implementation", s["prefix"], it["status"], (), it["title"]))
    return out


def _whole_file_records(model):
    out = [_record(c["id"], "change", c["scope"] or PROJECT, c["status"], c["by"], c["title"])
           for c in model["changes"] if c["id"]]
    out += [_record(g["id"], "goal", PROJECT, g["status"], (), g["title"]) for g in model["goals"] if g["id"]]
    return out


def records(model, grammar, kind=None, subsystem=None, status=None, history=False):
    """The records that match the filters, sorted by id: [{id, kind, subsystem, word, status, summary}]. A superseded
    or dropped record is left out unless `history` is set, or `status` asks for that word."""
    status = status.lower() if status else None
    history = history or status in HIDDEN
    out = _design_records(model, grammar) + _item_records(model, grammar) + _whole_file_records(model)
    out = [r for r in out
           if (kind is None or r["kind"] == kind) and (subsystem is None or r["subsystem"] == subsystem)
           and (status is None or r["word"] == status) and (history or r["word"] not in HIDDEN)]
    out.sort(key=lambda r: sort_key(r["id"]))
    return out


def known_subsystems(model):
    """The names `--subsystem` accepts: every prefix and layer letter of the README, and `project`."""
    names = {PROJECT}
    for layer in model["layers"]:
        names.add(layer["letter"])
        names.update(s["prefix"] for s in layer["subsystems"])
    return names


def render_lines(recs):
    return "".join("%s (%s) %s\n" % (r["id"], r["status"], r["summary"]) if r["status"]
                   else "%s %s\n" % (r["id"], r["summary"]) for r in recs)


def render_counts(recs):
    """The count of records per subsystem and kind, and the hint (TC-D119 (3))."""
    counts = {}
    for r in recs:
        row = counts.setdefault(r["subsystem"], {})
        row[r["kind"]] = row.get(r["kind"], 0) + 1
    lines = ["%s: %s" % (sub, ", ".join("%d %s" % (row[k], SINGULAR.get(k, k) if row[k] == 1 else PLURAL[k]) for k in KINDS if k in row))
             for sub, row in sorted(counts.items())]
    lines += ["", "%d records. Narrow it with --subsystem XX, --kind %s or --status WORD; --all prints every record; "
              "--history adds the superseded, replaced and dropped ones." % (len(recs), "|".join(KINDS))]
    return "\n".join(lines) + "\n"


def render_json(recs):
    return json.dumps([{k: r[k] for k in ("id", "kind", "subsystem", "status", "summary")} for r in recs],
                      indent=2) + "\n"
