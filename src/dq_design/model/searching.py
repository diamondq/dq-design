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
"""The records whose text matches some terms, for `dq-design search` (TC-D120): case-insensitive substrings (or whole
words), an id as a whole token, ranked, read through the model and never written."""
import glob
import json
import os
import re

from .impl import parse_impl, read_text_lines
from .listing import records as list_records, sort_key
from .show import _bullet_end

DEFAULT_LIMIT = 20  # TC-D120 (5): fixed, no setting
CUT = 100  # TC-D120 (5)
ID_TERM_RE = re.compile(r"^[A-Za-z]+-[A-Za-z]\d+$")


def term_patterns(terms, word=False):
    """[(term, compiled regex)]: an id-shaped term is a whole token, `--word` makes the others whole words, the rest
    are plain substrings (TC-D120 (2), (3)). No regular expression is ever taken from the user."""
    out = []
    for term in terms:
        body = re.escape(term)
        if ID_TERM_RE.match(term):
            body = r"(?<![A-Za-z0-9-])" + body + r"(?![A-Za-z0-9])"
        elif word:
            body = r"(?<!\w)" + body + r"(?!\w)"
        out.append((term, re.compile(body, re.IGNORECASE)))
    return out


def _trim(lines):
    lines = list(lines)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _read(cache, grammar, rel):
    if rel not in cache:
        cache[rel] = read_text_lines(os.path.join(grammar.repo, *rel.split("/")), errors="replace")
    return cache[rel]


def _sources(model, grammar, history):
    """{id: (file, first line number, lines)} for the body of every record, as `show` prints it."""
    cache, out = {}, {}
    archive = model.get("archive", {})
    for ident, t in model["tags"].items():
        file, _, line = t["where"].rpartition(":")
        lineno = int(line)
        entry = archive.get(ident)
        if t["word"] in ("superseded", "replaced") and entry and history:  # MI-D48 (4), TC-D107 (3)
            out[ident] = (entry["file"], entry["body_line"], _trim(entry["lines"]))
            continue
        lines = _read(cache, grammar, file)
        out[ident] = (file, lineno, _trim(lines[lineno - 1:_bullet_end(lines, lineno - 1, grammar)]))
    for layer in model["layers"]:
        for s in layer["subsystems"]:
            if not s["impl"]:
                continue
            lines = _read(cache, grammar, s["impl"])
            for it in parse_impl(os.path.join(grammar.repo, *s["impl"].split("/")), grammar)["items"]:
                if it["id"]:
                    out[it["id"]] = (s["impl"], it["line"], _trim(lines[it["line"] - 1:it["line"] + len(it["body"])]))
    for rec in list(model["changes"]) + list(model["goals"]):
        if rec["id"]:
            lines = _read(cache, grammar, rec["file"])
            out[rec["id"]] = (rec["file"], rec["line"], _trim(lines[rec["line"] - 1:]))
    return out


def _extras(model, grammar, findings):
    """{id: [(file, lines)]}: the rationale file of a decision, and with `findings` the findings files of a research
    topic (`research/<id>-<slug>.md`), searched with the record (TC-D120 (4))."""
    out = {}
    for ident, rel in model.get("rationale", {}).items():
        out.setdefault(ident, []).append((rel, _trim(read_text_lines(os.path.join(grammar.repo, *rel.split("/")),
                                                                     errors="replace"))))
    if findings:
        history = "/%s/" % grammar.cfg.history_dir
        for path in sorted(glob.glob(os.path.join(grammar.docs, "**", "research", "*.md"), recursive=True)):
            rel = grammar.rel(path)
            if history in "/" + rel:
                continue
            m = re.match(r"^(.+?-R\d+)-", os.path.basename(path))
            if m:
                out.setdefault(m.group(1), []).append((rel, _trim(read_text_lines(path, errors="replace"))))
    return out


def _first_match(lines, pats):
    """(index of the first line any term matches, the terms matched anywhere in `lines`)."""
    first, hit = None, set()
    for i, line in enumerate(lines):
        for term, rx in pats:
            if rx.search(line):
                hit.add(term)
                if first is None:
                    first = i
    return first, hit


def cut_line(line, rx):
    """The line without its indent, cut at 100 characters around the first match (TC-D120 (5))."""
    text = " ".join(line.split())
    if len(text) <= CUT:
        return text
    m = rx.search(text)
    start = 0 if m is None or m.end() <= CUT else max(0, m.start() - 20)
    return ("..." if start else "") + text[start:start + CUT].strip() + ("..." if start + CUT < len(text) else "")


def search(model, grammar, terms, word=False, findings=False, kind=None, subsystem=None, status=None, history=False):
    """All hits, ranked: [{id, kind, subsystem, status, file, line, end_line, match}]. A record is one hit however many
    of its files match. Ranked by the id searched for (its defining record first), the number of terms matched, a match
    in the first line of the record, then the id (TC-D120 (3), (5))."""
    pats = term_patterns(terms, word)
    recs = list_records(model, grammar, kind=kind, subsystem=subsystem, status=status, history=history)
    sources = _sources(model, grammar, history)
    extras = _extras(model, grammar, findings)
    wanted = {t.upper() for t in terms if ID_TERM_RE.match(t)}
    hits = []
    for r in recs:
        if r["id"] not in sources:
            continue
        file, line, lines = sources[r["id"]]
        first, matched = _first_match(lines, pats)
        shown = (file, line, len(lines), lines, first)
        for xfile, xlines in extras.get(r["id"], ()):
            xfirst, xmatched = _first_match(xlines, pats)
            matched |= xmatched
            if first is None and xfirst is not None and shown[4] is None:
                shown = (xfile, 1, len(xlines), xlines, xfirst)
        if not matched:
            continue
        sfile, sline, count, slines, sfirst = shown
        text = slines[sfirst]
        rx = [rx for term, rx in pats if rx.search(text)][0]
        top = bool(lines) and any(rx.search(lines[0]) for _, rx in pats)
        hits.append(({"id": r["id"], "kind": r["kind"], "subsystem": r["subsystem"], "status": r["word"],
                      "file": sfile, "line": sline, "end_line": sline + max(count, 1) - 1,
                      "match": cut_line(text, rx)},
                     (r["id"].upper() not in wanted, -len(matched), not top, sort_key(r["id"]))))
    hits.sort(key=lambda h: h[1])
    return [h[0] for h in hits]


def render_lines(hits, total):
    out = ["%s (%s) %s:%d-%d %s\n" % (h["id"], h["status"], h["file"], h["line"], h["end_line"], h["match"])
           if h["status"] else "%s %s:%d-%d %s\n" % (h["id"], h["file"], h["line"], h["end_line"], h["match"])
           for h in hits]
    if total > len(hits):
        out.append("%d more records match; --limit N shows more, --kind, --subsystem or --status narrows it.\n"
                   % (total - len(hits)))
    if not hits:
        out.append("No record matches.\n")
    return "".join(out)


def render_json(hits):
    return json.dumps(hits, indent=2) + "\n"
