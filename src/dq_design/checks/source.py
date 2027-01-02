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
"""Source traceability, manual-page checks and evidence/deliverable path checks."""
import os
import re

from .. import git, languages
from ..model.impl import read_text_lines

# A sentence that talks about replacement may cite a superseded decision (or a dropped or folded question).
# Deliberately narrow: common words such as "was" or "old" would excuse most stale citations.
HISTORY_WORDS = re.compile(
    r"supersed|replac|formerly|previously|no longer|instead of|used to|renamed|obsolete|dropped|folded|history", re.I)
# Sentence boundary inside one line: end punctuation or a semicolon followed by a space. A `by` clause of a tag
# (`superseded; by XX-Dn`, MI-D38) stays with the word before it: its id is the replacement, not a citation.
SENTENCE_END = re.compile(r"(?<=[.!?])\s+|(?<=;)\s+(?!by\s)")


def sentence_at(line, pos):
    """The sentence of `line` that holds offset `pos`."""
    start = 0
    for b in SENTENCE_END.finditer(line):
        if b.end() > pos:
            return line[start:b.start()]
        start = b.end()
    return line[start:]


def scan_source(grammar):
    """Reads the sources under the [source] roots once, with the language adapters of the languages package. Returns
      tests:        names of the functions that are tests (what the adapter says: a Rust fn under a `test` attribute, a
                    Java method under @Test, a Python def matching [source] python_tests);
      refs:         (path, line, id, text, offset) of every decision/question/research/implementation item id written anywhere in them;
      decision_fns: (path, line, name, marker_tests, is_test) of every function named after a decision (`pc_d5_...`);
      ignored:      (path, line, name, adapter) of every test skipped with no reason (#[ignore], @Disabled);
      files:        (path, lines) of every source file read."""
    cfg, repo = grammar.cfg, grammar.repo
    languages.ADAPTERS["python"].test_patterns = tuple(cfg.python_tests)  # CS-D7
    out = {"tests": set(), "refs": [], "decision_fns": [], "ignored": [], "files": []}
    adapters = languages.by_extension(cfg.languages)
    for top in cfg.source_roots:
        for root, dirs, files in os.walk(os.path.join(repo, top)):
            dirs[:] = [d for d in dirs if d not in cfg.skip_dirs]
            for f in files:
                lang = adapters.get(os.path.splitext(f)[1])
                if lang is None:
                    continue
                full = os.path.join(root, f)
                try:
                    lines = read_text_lines(full, errors="replace")
                except OSError:
                    continue
                path = grammar.rel(full)
                out["files"].append((path, lines))  # CS-D10: read again for other projects' ids
                for n, line in enumerate(lines, 1):
                    for m in grammar.id_re.finditer(line):
                        out["refs"].append((path, n, "%s-%s%s" % m.groups(), line, m.start()))
                for n, name, is_test, ignored in lang.functions(lines):
                    if is_test:
                        out["tests"].add(name)
                    if ignored:
                        out["ignored"].append((path, n, name, lang))
                    if grammar.decision_fn_re.match(name):
                        out["decision_fns"].append((path, n, name, lang.marker_tests, is_test))
    return out


def check_source(src, grammar, prefixes, items, seen, tags):
    """Reverse traceability: every id the code names must exist and not be superseded; test functions named after
    decisions must be real tests; bare ignored tests need a reason."""
    out = []
    reported = set()
    for path, n, ident, line, pos in src["refs"]:
        m = grammar.id_re.match(ident)
        if m.group(1) not in prefixes:
            continue
        known = ident in items if m.group(2) == grammar.ki else ident in seen
        if not known:
            if ("unknown", ident, path) not in reported:
                reported.add(("unknown", ident, path))
                out.append(("source-unknown-ref", "%s:%d names %s, which %s" % (
                    path, n, ident, "is only in history/" if ident in seen else "does not exist")))
        elif m.group(2) == grammar.kd and ident in tags and tags[ident]["word"] == "superseded" \
                and not HISTORY_WORDS.search(sentence_at(line, pos)) and ("sup", ident, path) not in reported:
            reported.add(("sup", ident, path))
            out.append(("source-superseded-ref", "%s:%d cites %s, which is superseded" % (path, n, ident)))
    for path, n, name, rust, is_test in src["decision_fns"]:
        m = grammar.decision_fn_re.match(name)
        ident = "%s-%s%s" % (m.group("prefix").upper(), grammar.kd, m.group("number"))
        if m.group("prefix").upper() not in prefixes:
            continue
        if ident not in seen:
            out.append(("source-unknown-ref", "%s:%d: the function %s names %s, which does not exist" % (path, n, name, ident)))
        elif ident in tags and tags[ident]["word"] == "superseded":
            out.append(("source-superseded-ref", "%s:%d: the function %s names %s, which is superseded" % (path, n, name, ident)))
        if rust and not is_test:
            out.append(("test-not-a-test", "%s:%d: %s is named after %s but has no test attribute, so it counts for nothing"
                        % (path, n, name, ident)))
    for path, n, name, lang in src["ignored"]:
        out.append(("test-ignored", "%s:%d: the test %s is %s with no reason; give one (%s) or run it"
                    % (path, n, name, lang.ignored_text, lang.ignore_fix)))
    return out


_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*$")


def _strip_markdown_code(text):
    """Strip Markdown fenced code blocks (backtick/tilde fences of 3+ chars) and inline code spans (CX-D14)."""
    kept = []
    fence_char = None
    fence_len = 0
    for line in text.split("\n"):
        if fence_char is None:
            m = _FENCE_OPEN_RE.match(line)
            if m:
                marker, info = m.group(1), m.group(2)
                if marker[0] == "~" or "`" not in info:
                    fence_char, fence_len = marker[0], len(marker)
                    continue
            kept.append(line)
        else:
            m = _FENCE_CLOSE_RE.match(line)
            if m and m.group(1)[0] == fence_char and len(m.group(1)) >= fence_len:
                fence_char, fence_len = None, 0
    plain = "\n".join(kept)

    out = []
    i, n = 0, len(plain)
    while i < n:
        if plain[i] == "`":
            j = i
            while j < n and plain[j] == "`":
                j += 1
            ticks = j - i
            k = j
            closed = -1
            while k < n:
                if plain[k] == "`":
                    k2 = k
                    while k2 < n and plain[k2] == "`":
                        k2 += 1
                    if k2 - k == ticks:
                        closed = k2
                        break
                    k = k2
                else:
                    k += 1
            if closed != -1:
                out.append(" ")
                i = closed
            else:
                out.append(plain[i:j])
                i = j
        else:
            nxt = plain.find("`", i)
            if nxt == -1:
                out.append(plain[i:])
                break
            out.append(plain[i:nxt])
            i = nxt
    return "".join(out)


def manual_checks(items, grammar, prefixes=None):
    """The manual pages (the [manual] folder) and the implementation items that name them. A page starts with <!-- covers: ID, ID -->
    (the keyword is [manual] covers_keyword); a page that is a stub carries the [manual] stub_marker. Markers inside
    Markdown fenced code blocks or inline code spans are ignored, and ids whose prefix is not in `prefixes` are skipped
    (CX-D14). Returns (kind, message) pairs."""
    out, pages = [], {}
    cfg, repo = grammar.cfg, grammar.repo
    keyword = cfg.covers_keyword
    for dp, dirs, files in os.walk(os.path.join(repo, *cfg.manual_folder.split("/"))):
        for f in files:
            if f.endswith(".md") and f not in cfg.manual_ignore_files:
                path = os.path.join(dp, f)
                text = _strip_markdown_code("\n".join(read_text_lines(path, errors="replace")))
                m = grammar.manual_covers_re.search(text)
                pages[grammar.rel(path)] = (
                    set(grammar.manual_id_re.findall(m.group(1))) if m else None, cfg.stub_marker in text)
    for page, (covers, stub) in sorted(pages.items()):
        if covers is None:
            out.append(("manual-no-covers", "%s has no <!-- %s: ... --> block" % (page, keyword)))
            continue
        for c in sorted(covers):
            if prefixes is not None:
                pm = grammar.id_re.match(c)
                if pm and pm.group(1) not in prefixes:
                    continue
            if grammar.mi in c and c not in items:
                out.append(("manual-covers-unknown", "%s covers %s, which does not exist" % (page, c)))
            elif grammar.mi in c and items[c]["status"] in ("dropped", "superseded"):  # CX-D65 (1)
                out.append(("manual-covers-unknown", "%s covers %s, which is %s" % (page, c, items[c]["status"])))
            elif grammar.mi in c and items[c]["status"] != "done":
                out.append(("manual-early", "%s covers %s, which is %s (a warning)" % (page, c, items[c]["status"])))
    for it in items.values():
        if it["status"] != "done" or not it["manual"] or re.match(r"(generated|none)\b", it["manual"], re.I):
            continue
        for page in grammar.manual_path_re.findall(it["manual"]):
            page = page.rstrip(".")
            if page not in pages:
                continue  # implementation-manual already reports a missing page
            covers, stub = pages[page]
            if stub:
                out.append(("manual-stub", "%s is done but %s is a stub" % (it["id"], page)))
            if covers is not None and it["id"] not in covers:
                out.append(("manual-covers-missing", "%s is done but the %s block of %s does not list it" % (it["id"], keyword, page)))
    return out


# ------------------------------------------------------------------------------------- paths of done implementation items

def repo_files(repo, skip_dirs=()):
    """Every file and folder of the repository that a doc can point at (tracked, or untracked and not ignored), as paths
    relative to the repo with '/'. When `git ls-files` fails (`None`), falls back to walking the repository filesystem
    (skipping `.git` and `skip_dirs`) instead of treating the repository as empty (CS-D9)."""
    listed = git.run_git(repo, "ls-files", "--cached", "--others", "--exclude-standard")
    out = set()
    if listed is not None:
        for f in listed.split("\n"):
            if not f.strip() or not os.path.exists(os.path.join(repo, f)):
                continue
            parts = f.split("/")
            out.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))  # the file and every folder above it
        return out
    skip = {".git"} | set(skip_dirs)
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in skip]
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), repo).replace("\\", "/")
            parts = rel.split("/")
            out.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))
    return out


def expand_braces(tok):
    """'src/{a,b}.rs' -> ['src/a.rs', 'src/b.rs'] (nested braces too)."""
    m = re.search(r"\{([^{}]*)\}", tok)
    if not m:
        return [tok]
    return [x for alt in m.group(1).split(",") for x in expand_braces(tok[:m.start()] + alt + tok[m.end():])]


def path_tokens(text, grammar):
    """The file paths a text names in backticks: a token with a '/' or a source extension; not a pattern, a type path, a
    command or a flag. 'src/{a,b}.rs' stands for both files."""
    out = []
    for m in re.finditer(r"`([^`]+)`", text):
        tok = m.group(1).strip().rstrip(".,")
        tok = tok.replace("{", "\0").replace("}", "\1")  # keep braces out of the NOT_A_PATH test below
        probe = tok.replace("\0", "").replace("\1", "")
        if grammar.not_a_path.search(probe) or not ("/" in probe or probe.endswith(grammar.source_ext)):
            continue
        if re.fullmatch(r"[\w.-]+/", probe):
            continue  # a bare folder name ('cache/') is as likely a folder of the installed system as one of the repository
        for p in expand_braces(tok.replace("\0", "{").replace("\1", "}")):
            p = p.lstrip("./") if p.startswith("./") else p
            if p and p not in out:
                out.append(p)
    return out


def path_exists(tok, files, by_tail, roots):
    tok = tok.rstrip("/")
    if "/" in tok and tok.split("/")[0] in roots:
        return tok in files  # starts at a top-level entry of the repository: it must be exactly there
    return tok in by_tail  # a bare or partial path matches the tail of some file ('rh_i1.rs', 'process_runner/tree.rs')


def tail_index(files):
    """Every tail of every path: 'a/b/c.rs' -> {'c.rs', 'b/c.rs', 'a/b/c.rs'}."""
    out = set()
    for f in files:
        parts = f.split("/")
        for i in range(len(parts)):
            out.add("/".join(parts[i:]))
    return out
