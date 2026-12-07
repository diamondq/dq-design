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
"""Consistency checks between design.md, implementation.md and the rest of the docs.

Used by build_overview.py (every run; see its --baseline ratchet). Each check returns findings as (kind, message)
pairs. Every kind needs a case in tests/test_checks.py (its test_every_kind_has_a_test fails otherwise). The checks are
the ones docs/conventions.md describes plus a few cross-checks between
files that state the same fact twice (the reading lists, the settled questions). The build order of the subsystems
is not checked: build_order() below derives it from the items' "Depends on items".

Kinds, grouped:
  coverage          coverage-missing, coverage-unknown, coverage-unknown-item, coverage-row, coverage-mismatch,
                    coverage-tests, covers-unknown, covers-superseded, done-covers-proposed
  no-code reason    coverage-none-reason (off by default, switch [checks] no_code_reason: a 'none' row of the Coverage
                    table must say "no code: <reason>")
  items             item-summary, item-evidence, evidence-missing-path, deliverable-missing-path (a done item's
                    Evidence and Deliverables name only files that exist), item-deviations, item-manual, depends-unknown,
                    depends-unfinished, depends-cycle, blocked-by-finished, blocked-by-unknown, header-status
  references        dangling-ref, cites-superseded, cites-closed, reading-unknown, reading-superseded, reading-missing,
                    settled-superseded, settled-unapproved, settled-wrong-kind, settled-no-settler, open-proposed-stale
  manual            manual-no-covers, manual-covers-missing, manual-covers-unknown, manual-stub, manual-early
  source (code to design)  source-unknown-ref, source-superseded-ref, test-not-a-test, test-ignored (every id a
                    comment, doc comment or test name in core/ and tools/ names must exist and not be superseded; a
                    function named after a decision must carry a test attribute; a bare #[ignore] needs a reason)
  approval guard    approved-text-changed, approved-removed, approved-reopened, approved-undated-new,
                    approved-date-invalid; notice newly-approved (approval_guard(): the working tree against HEAD, never
                    baselined; [approval] bypass_env, set to 1, turns the findings into notices)
  layout            folder-unlisted, id-gap, line-endings, status-stale
  more              done-open-question, layer-direction
  known gaps        gap-untracked, gap-target-unknown, gap-target-finished, gap-target-self (every Known gaps bullet ends
                    in [tracked: ID, ...] or [accepted: reason])
  changes           change-summary, change-scope, change-unfinished, change-nothing-spawned, change-outcome,
                    change-deferred-finished, change-folded (the change files of the [changes] folder; a change id that
                    does not exist is a dangling-ref, and a gap in their numbers an id-gap)
"""
import glob
import os
import re
from collections import OrderedDict, defaultdict

from . import config, languages

FIELD_RE = re.compile(r"^- \*([A-Za-z ]+):\*\s*(.*)$")
# What a 'none' row of the Coverage table must say in its last column: "no code: <reason>", where a qualifier may sit
# between 'no code' and the colon ("no code in KD: ...", "no code here: ...").
NO_CODE_RE = re.compile(r"^no code\b[^:]*:\s*\S", re.I)
# A sentence that talks about replacement may cite a superseded decision (or a dropped or folded question).
# Deliberately narrow: common words such as "was" or "old" would excuse most stale citations.
HISTORY_WORDS = re.compile(
    r"supersed|replac|formerly|previously|no longer|instead of|used to|renamed|obsolete|dropped|folded|history", re.I)
# Sentence boundary inside one line: end punctuation or a semicolon followed by a space.
SENTENCE_END = re.compile(r"(?<=[.;!?])\s+")


def sentence_at(line, pos):
    """The sentence of `line` that holds offset `pos`."""
    start = 0
    for b in SENTENCE_END.finditer(line):
        if b.end() > pos:
            return line[start:b.start()]
        start = b.end()
    return line[start:]
LIVE_DECISION = ("approved", "proposed")
FINISHED = {"done", "settled by", "folded into", "dropped", "approved", "superseded by"}


TEST_LEAD = "test_"  # what the default test-name rule allows before the id (CS-D8)


def configure(cfg):
    """Builds the grammar of the ids and the status words from the settings. The statuses the checks work with are the
    default words of each role ("approved", "superseded by", "in progress"); a project's own word is translated when read."""
    global CFG, KD, KQ, KR, KI, MD, MQ, MI, ID_RE, RANGE_RE, ROW_RE, DEF_RE, TEST_PREFIX_RE, DECISION_FN_RE
    global MANUAL_PATH_RE, MANUAL_COVERS_RE
    global GUARD_ITEM_RE, GUARD_TAG_RE, ITEM_HEAD_RE, MANUAL_ID_RE, PREFIX_RE, ITEM_CANON, DECISION_CANON
    CFG = cfg
    KD, KQ, KR, KI = (cfg.letter(k) for k in config.KINDS)
    MD, MQ, MI = "-" + KD, "-" + KQ, "-" + KI  # what an id of a kind contains: "PC-D5" has "-D"
    P, every = cfg.prefix, KD + KQ + KR + KI
    ID_RE = re.compile(r"\b(%s)-([%s])(\d+)\b" % (P, every))
    # "PC-I9 to PC-I17", "`PC-D1` to `PC-D8`", "PC-D1..PC-D7" and "PC-D1 to 8"
    RANGE_RE = re.compile(r"\b(%s)-([%s])(\d+)\W{0,3}(?:\bto\b|\.\.)\W{0,3}(?:(%s)-([%s]))?(\d+)\b"
                          % (P, every, P, every))
    ROW_RE = re.compile(r"^\|\s*`(%s-%s\d+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|?\s*$" % (P, KD))
    DEF_RE = re.compile(r"^\s*-\s+\*\*(%s-[%s%s%s]\d+)\*\*" % (P, KD, KQ, KR))
    # Test names carry the lower-cased prefix and decision letter, optionally after `test_`: pc_d5_..., test_pc_d5_...
    # (CS-D8). [source] test_name overrides it; the regex has the named groups `prefix` and `number`.
    DECISION_FN_RE = re.compile(cfg.test_name or r"^(?:%s)?(?P<prefix>%s)_%s(?P<number>\d+)_"
                                % (TEST_LEAD, config.lower_regex(P), KD.lower()))
    languages.ADAPTERS["python"].test_patterns = tuple(cfg.python_tests)  # CS-D7
    # A Coverage cell names tests as a prefix and a star (`pc_d5_*`); a word before a star counts when it is a test name.
    TEST_PREFIX_RE = re.compile(r"`?(\w+)\*")
    GUARD_ITEM_RE = re.compile(r"^\s*-\s+\*\*(%s-%s\d+)\*\*\s*(.*)$" % (P, KD))
    GUARD_TAG_RE = re.compile(r"^\*\((%s)([^)]*)\)\*\s*" % config.alt(cfg.status_words("decision")))
    ITEM_HEAD_RE = re.compile(r"^### (%s-%s\d+)\b" % (P, KI))
    MANUAL_ID_RE = re.compile(r"%s-[%s%s]\d+" % (P, KD, KI))
    MANUAL_PATH_RE = re.compile(re.escape(cfg.manual_folder) + r"/[^\s),;]+")
    MANUAL_COVERS_RE = re.compile(r"<!--\s*%s:\s*(.*?)-->" % re.escape(cfg.covers_keyword), re.S)
    PREFIX_RE = re.compile(r"\b%s\b" % P)
    ITEM_CANON = cfg.status_canon("implementation")
    DECISION_CANON = cfg.status_canon("decision")
    # Changes: one file each in the [changes] folder, numbered for the whole project (P-C12).
    global CHANGE_ID, CHANGE_RE, CHANGE_HEAD_RE, CHANGE_SUMMARY_RE, CHANGE_CANON
    CHANGE_ID = r"%s-%s\d+" % (re.escape(cfg.project_prefix), cfg.letter("change"))
    CHANGE_RE = re.compile(r"\b%s\b" % CHANGE_ID)
    CHANGE_HEAD_RE = re.compile(r"^#\s+(%s)\b\s*(.*)$" % CHANGE_ID)
    CHANGE_SUMMARY_RE = re.compile(r"^Summary:\s+(%s)\s+Status:\s+(%s)\b(.*?)\s+Scope:\s*(\S*)\s+Desc:\s*(.*)$"
                                   % (CHANGE_ID, config.alt(cfg.status_words("change"))))
    CHANGE_CANON = cfg.status_canon("change")
    global SOURCE_EXT, NOT_A_PATH
    SOURCE_EXT = tuple(cfg.evidence_ext)
    ignored = "".join("|(^|/)%s/" % re.escape(d) for d in cfg.evidence_ignore_dirs)
    NOT_A_PATH = re.compile(r"[*<>()=:;$@|\[\]\\]|^-|^/|^\.\w+$|://|\s" + ignored)


def expand(text):
    """The ids a text names, in order and without repeats; a range ('PC-I9 to PC-I17') stands for every id in it."""
    ids = []

    def rng(m):
        if m.group(4) and (m.group(4), m.group(5)) != (m.group(1), m.group(2)):
            return m.group(0)
        lo, hi = int(m.group(3)), int(m.group(6))
        if not lo <= hi < lo + 300:
            return m.group(0)
        ids.extend("%s-%s%d" % (m.group(1), m.group(2), n) for n in range(lo, hi + 1))
        return " "

    rest = RANGE_RE.sub(rng, text)
    ids.extend("%s-%s%s" % m.groups() for m in ID_RE.finditer(rest))
    return list(OrderedDict.fromkeys(ids))


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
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


GAP_TRACK_RE = re.compile(r"\[(tracked|accepted):\s*([^\]]*)\]", re.I)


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


def parse_impl(path, summary_re):
    """{header: {...}, items: [...], coverage: [...], reading: text} of one implementation.md."""
    lines = read(path)
    secs = sections(lines)
    head = secs["header"][1]
    out = {"status": header_field(head, "Status") or "", "items": [], "coverage": [], "has_coverage": False,
           "reading": " ".join(secs.get("Reading list", (0, []))[1]), "deviations": [], "path": path}
    for n, line in enumerate(lines, 1):
        if re.match(r"^#+\s+.*deviations", line, re.I):
            out["deviations"].append(n)
    if "Coverage" in secs:
        out["has_coverage"] = True
        start, body = secs["Coverage"]
        for k, line in enumerate(body):
            m = ROW_RE.match(line)
            if m:
                out["coverage"].append({"id": m.group(1), "items": m.group(2), "tests": m.group(3), "line": start + k + 1})
    # Items: from each '### XX-In' heading to the next heading of level 2 or 3.
    cur = None
    for n, line in enumerate(lines, 1):
        h = ITEM_HEAD_RE.match(line)
        if h or line.startswith("## "):
            cur = None
        if h:
            cur = {"id": h.group(1), "line": n, "body": []}
            out["items"].append(cur)
        elif cur is not None:
            cur["body"].append(line)
    for it in out["items"]:
        body = it["body"]
        sums = [l for l in body if l.startswith("Summary:")]
        first = next((l for l in body if l.strip()), "")
        it["n_summary"], it["summary_first"] = len(sums), first.startswith("Summary:")
        m = summary_re.match(sums[0]) if sums else None
        it["status"] = ITEM_CANON[m.group(3)] if m else None
        it["blocked_by"] = [b.strip() for b in m.group(4).split(",") if b.strip()] if m else []
        it["summary_id"] = "%s-%s%s" % (m.group(1), KI, m.group(2)) if m else None
        f = item_fields(body)
        it["covers"] = [i for i in expand(f.get("covers", "")) if MD in i]
        it["depends"] = [i for i in expand(f.get("depends on items", "")) if MI in i]
        it["evidence"] = re.sub(r"[\s`.*_]", "", f.get("evidence", ""))
        mm = re.search(r"\*?Manual:\*?\s*(.*)", "\n".join(body))
        it["manual"] = mm.group(1).strip().replace("`", "") if mm else None
    return out


def change_files(docs):
    """The change files: every .md directly in the [changes] folder of the docs, except a README.md."""
    folder = os.path.join(docs, *CFG.changes_folder.split("/"))
    return sorted(p for p in glob.glob(os.path.join(folder, "*.md")) if os.path.basename(p).lower() != "readme.md")


def parse_change(path, repo):
    """One change file: {id, title, file, line, n_summary, summary_first, summary_id, unreadable (Summary lines that do
    not parse), status (the default word of its role, or None), detail (the tag text after the word), scope, desc,
    spawned (ids), outcome}. The id is the one in the '# P-C12 Title' heading; None when there is no such heading."""
    lines = read(path)
    out = {"id": None, "title": "", "file": os.path.relpath(path, repo).replace("\\", "/"), "line": 1,
           "n_summary": 0, "summary_first": False, "summary_id": None, "unreadable": [], "status": None,
           "detail": "", "scope": "", "desc": "", "spawned": [], "outcome": ""}
    start = 0
    for n, line in enumerate(lines, 1):
        h = CHANGE_HEAD_RE.match(line)
        if h:
            out["id"], out["title"], out["line"], start = h.group(1), h.group(2).strip(), n, n
            break
    body = lines[start:]
    sums = [l for l in body if l.startswith("Summary:")]
    first = next((l for l in body if l.strip()), "")
    out["n_summary"], out["summary_first"] = len(sums), first.startswith("Summary:")
    for s in sums:
        m = CHANGE_SUMMARY_RE.match(s)
        if not m:
            out["unreadable"].append(s)
        elif out["summary_id"] is None:
            out["summary_id"], out["status"] = m.group(1), CHANGE_CANON[m.group(2)]
            out["detail"], out["scope"], out["desc"] = m.group(3).strip(), m.group(4), m.group(5).strip()
    f = item_fields(body)
    spawned = f.get("spawned", "")
    out["spawned"] = list(OrderedDict.fromkeys(expand(spawned) + CHANGE_RE.findall(spawned)))
    out["outcome"] = f.get("outcome", "").strip()
    return out


def parse_changes(docs, repo):
    return [parse_change(p, repo) for p in change_files(docs)]


def scan_source(repo):
    """Reads the sources under the [source] roots once, with the language adapters of the languages package. Returns
      tests:        names of the functions that are tests (what the adapter says: a Rust fn under a `test` attribute, a
                    Java method under @Test, a Python def matching [source] python_tests);
      refs:         (path, line, id, text, offset) of every decision/question/research/item id written anywhere in them;
      decision_fns: (path, line, name, marker_tests, is_test) of every function named after a decision (`pc_d5_...`);
      ignored:      (path, line, name, adapter) of every test skipped with no reason (#[ignore], @Disabled)."""
    out = {"tests": set(), "refs": [], "decision_fns": [], "ignored": []}
    adapters = languages.by_extension(CFG.languages)
    for top in CFG.source_roots:
        for root, dirs, files in os.walk(os.path.join(repo, top)):
            dirs[:] = [d for d in dirs if d not in CFG.skip_dirs]
            for f in files:
                lang = adapters.get(os.path.splitext(f)[1])
                if lang is None:
                    continue
                full = os.path.join(root, f)
                try:
                    lines = read(full)
                except OSError:
                    continue
                path = os.path.relpath(full, repo).replace("\\", "/")
                for n, line in enumerate(lines, 1):
                    for m in ID_RE.finditer(line):
                        out["refs"].append((path, n, "%s-%s%s" % m.groups(), line, m.start()))
                for n, name, is_test, ignored in lang.functions(lines):
                    if is_test:
                        out["tests"].add(name)
                    if ignored:
                        out["ignored"].append((path, n, name, lang))
                    if DECISION_FN_RE.match(name):
                        out["decision_fns"].append((path, n, name, lang.marker_tests, is_test))
    return out


def build_order(layers, summary_re, repo):
    """The build order of the subsystems, derived from the items' 'Depends on items' (nothing is written by hand).

    Returns a list of steps, lowest first. A step is {"members": [prefixes], "needs": {prefix: [prefixes it builds on]},
    "done": n, "total": n}. Subsystems that depend on each other (a cycle) share a step and are built together behind
    their seams; a step comes after every step its members depend on. Only subsystems with an implementation.md count."""
    subs = OrderedDict((s["prefix"], s) for l in layers for s in l["subsystems"])
    edges, counts = {}, {}
    for p, s in subs.items():
        if not s["impl"]:
            continue
        items = parse_impl(os.path.join(repo, s["impl"]), summary_re)["items"]
        counts[p] = (sum(1 for i in items if i["status"] == "done"), len(items))
        edges[p] = {d.split("-")[0] for i in items for d in i["depends"]}
    for p in edges:
        edges[p] = {q for q in edges[p] if q != p and q in edges}
    # Tarjan's strongly connected components.
    index, low, stack, on, comps, n = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = n[0]
        n[0] += 1
        stack.append(v)
        on.add(v)
        for w in sorted(edges[v]):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in edges:
        if v not in index:
            visit(v)
    where = {m: k for k, c in enumerate(comps) for m in c}
    level = {}

    def depth(k):
        if k not in level:
            below = {where[w] for m in comps[k] for w in edges[m]} - {k}
            level[k] = 1 + max((depth(j) for j in below), default=-1)
        return level[k]

    steps = {}
    for k in range(len(comps)):
        steps.setdefault(depth(k), []).extend(comps[k:k + 1])
    out = []
    for lv in sorted(steps):
        for comp in sorted(steps[lv]):
            needs = {m: sorted(w for w in edges[m] if w not in comp) for m in comp}
            out.append({"level": lv + 1, "members": comp, "needs": needs,
                        "done": sum(counts[m][0] for m in comp), "total": sum(counts[m][1] for m in comp)})
    return out


def decision_text_ids(ident, tags, repo):
    """The -Q ids cited in the text of one decision (its bullet and the lines under it), read from its file."""
    path, _, line = tags[ident]["where"].rpartition(":")
    try:
        lines = read(os.path.join(repo, path))
    except OSError:
        return []
    out, start = [], int(line) - 1
    for k in range(start, len(lines)):
        if k > start and (DEF_RE.match(lines[k]) or lines[k].startswith("#")):
            break
        out.extend(i for i in expand(lines[k]) if MQ in i and i != ident)
    return list(OrderedDict.fromkeys(out))


def manual_checks(items, repo):
    """The manual pages (the [manual] folder) and the items that name them. A page starts with <!-- covers: ID, ID -->
    (the keyword is [manual] covers_keyword); a page that is a stub carries the [manual] stub_marker. Returns (kind,
    message) pairs."""
    out, pages = [], {}
    keyword = CFG.covers_keyword
    for dp, dirs, files in os.walk(os.path.join(repo, *CFG.manual_folder.split("/"))):
        for f in files:
            if f.endswith(".md") and f not in CFG.manual_ignore_files:
                path = os.path.join(dp, f)
                text = "\n".join(read(path))
                m = MANUAL_COVERS_RE.search(text)
                pages[os.path.relpath(path, repo).replace("\\", "/")] = (
                    set(MANUAL_ID_RE.findall(m.group(1))) if m else None, CFG.stub_marker in text)
    for page, (covers, stub) in sorted(pages.items()):
        if covers is None:
            out.append(("manual-no-covers", "%s has no <!-- %s: ... --> block" % (page, keyword)))
            continue
        for c in sorted(covers):
            if MI in c and c not in items:
                out.append(("manual-covers-unknown", "%s covers %s, which does not exist" % (page, c)))
            elif MI in c and items[c]["status"] == "dropped":
                out.append(("manual-covers-unknown", "%s covers %s, which is dropped" % (page, c)))
            elif MI in c and items[c]["status"] != "done":
                out.append(("manual-early", "%s covers %s, which is %s (a warning)" % (page, c, items[c]["status"])))
    for it in items.values():
        if it["status"] != "done" or not it["manual"] or re.match(r"(generated|none)\b", it["manual"], re.I):
            continue
        for page in MANUAL_PATH_RE.findall(it["manual"]):
            page = page.rstrip(".")
            if page not in pages:
                continue  # item-manual already reports a missing page
            covers, stub = pages[page]
            if stub:
                out.append(("manual-stub", "%s is done but %s is a stub" % (it["id"], page)))
            if covers is not None and it["id"] not in covers:
                out.append(("manual-covers-missing", "%s is done but the %s block of %s does not list it" % (it["id"], keyword, page)))
    return out


# ------------------------------------------------------------------------------------- paths of done items

# SOURCE_EXT (the extensions that make a bare token a path) and NOT_A_PATH are built by configure() from [evidence].
# NOT_A_PATH matches what is not a repository path: a pattern, a type path, a command, a flag, a URL; an OS path
# (/proc/...); a bare extension (.wit); an ignored folder such as build output (target/ is ignored by git, so it is not
# there to check).


def repo_files(repo):
    """Every file and folder of the repository that a doc can point at (tracked, or untracked and not ignored), as paths
    relative to the repo with '/'."""
    listed = git_out(repo, "ls-files", "--cached", "--others", "--exclude-standard")
    out = set()
    for f in (listed or "").split("\n"):
        if not f.strip() or not os.path.exists(os.path.join(repo, f)):
            continue
        parts = f.split("/")
        out.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))  # the file and every folder above it
    return out


def expand_braces(tok):
    """'src/{a,b}.rs' -> ['src/a.rs', 'src/b.rs'] (nested braces too)."""
    m = re.search(r"\{([^{}]*)\}", tok)
    if not m:
        return [tok]
    return [x for alt in m.group(1).split(",") for x in expand_braces(tok[:m.start()] + alt + tok[m.end():])]


def path_tokens(text):
    """The file paths a text names in backticks: a token with a '/' or a source extension; not a pattern, a type path, a
    command or a flag. 'src/{a,b}.rs' stands for both files."""
    out = []
    for m in re.finditer(r"`([^`]+)`", text):
        tok = m.group(1).strip().rstrip(".,")
        tok = tok.replace("{", "\0").replace("}", "\1")  # keep braces out of the NOT_A_PATH test below
        probe = tok.replace("\0", "").replace("\1", "")
        if NOT_A_PATH.search(probe) or not ("/" in probe or probe.endswith(SOURCE_EXT)):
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


# ------------------------------------------------------------------------------------- approval guard

# Findings that depend on the working tree against HEAD (or on today's date), never on the docs alone. They are not
# written to the baseline: a baseline entry would tolerate them for good.
EPHEMERAL = {"status-stale", "approved-text-changed", "approved-removed", "approved-reopened", "approved-date-invalid",
             "approved-undated-new"}
DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


def parse_decisions(lines):
    """{id: {word, detail, text}} of every decision bullet: the status word and detail of its tag, and its text (the
    bullet and its indented continuation, whitespace collapsed, without the tag)."""
    out = {}
    for i, line in enumerate(lines):
        m = GUARD_ITEM_RE.match(line)
        if not m:
            continue
        block, j = [m.group(2)], i + 1
        while j < len(lines):
            nxt = lines[j]
            if DEF_RE.match(nxt) or nxt.startswith("#") or (nxt.strip() and not nxt.startswith((" ", "\t"))):
                break
            block.append(nxt)
            j += 1
        text = " ".join(" ".join(block).split())
        t = GUARD_TAG_RE.match(text)
        out[m.group(1)] = {"word": DECISION_CANON[t.group(1)] if t else None, "detail": t.group(2) if t else "",
                           "text": text[t.end():] if t else text}
    return out


def git_out(repo, *args):
    import subprocess
    try:
        r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def approval_guard(repo, docs, top_level, tags, seen):
    """The approved decisions against HEAD. Returns (findings, notices), both lists of (kind, message).
    Findings: approved-text-changed (the text of an approved decision was edited: add a decision that supersedes it, or
    set the [approval] bypass_env variable to 1 when you mean to edit it), approved-removed, approved-reopened (approved back to
    proposed or untagged), approved-undated-new (a decision became approved with no date), approved-date-invalid (not a
    date, or in the future). Notices: newly-approved (proposed or new, now approved with a date), so that the person who
    commits sees every approval the change makes. Only files that differ from HEAD are compared."""
    import datetime
    findings, notices = [], []
    today = datetime.date.today()

    def live(path):
        r = os.path.relpath(path, docs).replace("\\", "/")
        return r.endswith(".md") and r not in top_level and "/%s/" % CFG.history_dir not in "/" + r

    # Dates, in every live file.
    now_all = {}
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        if not live(path):
            continue
        for ident, d in parse_decisions(read(path)).items():
            now_all[ident] = (os.path.relpath(path, repo).replace("\\", "/"), d)
            if d["word"] == "approved" and d["detail"].strip().strip(";").strip():
                m = DATE_RE.search(d["detail"])
                try:
                    ok = m and datetime.date.fromisoformat(m.group(1)) <= today
                except ValueError:
                    ok = False
                if not ok:
                    findings.append(("approved-date-invalid", "%s (%s) is approved with %s, which is not a date up to today"
                                     % (ident, now_all[ident][0], d["detail"].strip() or "no date")))
    # The changed files, against HEAD.
    changed = git_out(repo, "diff", "HEAD", "--name-only", "--no-renames", "--", CFG.docs)
    if changed is None:
        return findings, notices
    new_files = git_out(repo, "ls-files", "--others", "--exclude-standard", "--", CFG.docs) or ""
    paths = sorted({p for p in (changed + "\n" + new_files).split("\n") if p.strip()})
    head, now = {}, {}
    for p in paths:
        full = os.path.join(repo, p)
        if not live(full):
            continue
        blob = git_out(repo, "show", "HEAD:" + p)
        if blob is not None:
            head.update(parse_decisions(blob.replace("\r\n", "\n").split("\n")))
        if os.path.exists(full):
            now.update(parse_decisions(read(full)))
    for ident, h in sorted(head.items()):
        if h["word"] != "approved":
            continue
        n = now.get(ident)
        if n is None:
            if ident not in now_all and ident not in seen:
                findings.append(("approved-removed", "%s was approved and is gone; supersede it instead of deleting it" % ident))
        elif n["word"] in ("proposed", None):
            findings.append(("approved-reopened", "%s was approved and is now %s" % (ident, n["word"] or "untagged")))
        elif n["word"] == "approved" and n["text"] != h["text"]:
            findings.append(("approved-text-changed", "%s is approved and its text was edited (%s); an approved decision "
                             "changes only by a new decision that supersedes it" % (ident, now_all.get(ident, ("",))[0])))
    for ident, n in sorted(now.items()):
        h = head.get(ident)
        if n["word"] != "approved" or (h and h["word"] == "approved"):
            continue
        date = DATE_RE.search(n["detail"])
        where = now_all.get(ident, ("?",))[0]
        if not date:
            findings.append(("approved-undated-new", "%s (%s) became approved with no date; the person who approves it "
                             "writes *(approved YYYY-MM-DD)*" % (ident, where)))
        else:
            notices.append(("newly-approved", "%s (%s) is now approved %s (was %s)" % (
                ident, where, date.group(1), h["word"] if h else "not in HEAD")))
    return findings, notices


def run(ctx):
    """ctx: layers (from parse_readme, with design/impl paths), tags, seen (every registered id, history too),
    summary_re, docs, repo, top_level (file names to skip). Returns a list of (kind, message)."""
    out = []

    def adv(kind, msg):
        out.append((kind, msg))

    layers, tags, seen = ctx["layers"], ctx["tags"], ctx["seen"]
    docs, repo = ctx["docs"], ctx["repo"]
    subs = OrderedDict((s["prefix"], s) for l in layers for s in l["subsystems"])
    prefixes = set(subs)
    rel = lambda p: os.path.relpath(p, repo).replace("\\", "/")

    impls, items = OrderedDict(), OrderedDict()
    for p, s in subs.items():
        if s["impl"]:
            impls[p] = parse_impl(os.path.join(repo, s["impl"]), ctx["summary_re"])
            for it in impls[p]["items"]:
                it["file"] = s["impl"]
                items[it["id"]] = it

    changes = OrderedDict()  # change id -> parsed change file (the first file wins; a duplicate is a problem)
    for c in ctx.get("changes", []):
        if c["id"] and c["id"] not in changes:
            changes[c["id"]] = c

    def state(ident):
        """'done'/'finished' words for any id: an item's or a change's status or a tag word; None when unknown."""
        if ident in items:
            return items[ident]["status"]
        if ident in changes:
            return changes[ident]["status"]
        return tags[ident]["word"] if ident in tags else None

    def finished(ident):
        return state(ident) in FINISHED or state(ident) in ("done", "dropped", "rejected")

    # ------------------------------------------------------------------ changes
    scopes = {"project"} | {l["letter"] for l in layers} | prefixes
    for c in ctx.get("changes", []):
        ident = c["id"] or "the change"
        where = "%s:%d" % (c["file"], c["line"])
        if c["id"] is None:
            adv("change-summary", "%s has no '# %s-%s<n> Title' heading" % (c["file"], CFG.project_prefix,
                                                                         CFG.letter("change")))
            continue
        if c["n_summary"] != 1:
            adv("change-summary", "%s (%s) has %d Summary lines, not one" % (ident, where, c["n_summary"]))
        elif not c["summary_first"]:
            adv("change-summary", "%s (%s): the Summary line is not directly under the heading" % (ident, where))
        elif c["summary_id"] and c["summary_id"] != c["id"]:
            adv("change-summary", "%s (%s): the Summary line names %s" % (ident, where, c["summary_id"]))
        if c["status"] is None:
            continue  # an unreadable Summary line is a problem of the overview
        if c["scope"] not in scopes:
            adv("change-scope", "%s (%s) has the scope %r; it must be 'project', a layer letter or a subsystem prefix"
                % (ident, where, c["scope"]))
        refs = list(OrderedDict.fromkeys(expand(c["detail"]) + CHANGE_RE.findall(c["detail"])))
        known = [r for r in c["spawned"] if state(r) is not None]
        if c["status"] == "done":
            for r in known:
                if not finished(r):
                    adv("change-unfinished", "%s (%s) is done but %s, which it spawned, is %s" % (ident, where, r, state(r)))
        if c["status"] == "accepted" and not c["spawned"]:
            adv("change-nothing-spawned", "%s (%s) is accepted but its Spawned line names nothing" % (ident, where))
        if c["status"] in ("done", "rejected") and not re.sub(r"[\s`.*_]", "", c["outcome"]):
            adv("change-outcome", "%s (%s) is %s with an empty Outcome line" % (ident, where, c["status"]))
        if c["status"] == "deferred" and refs:
            if all(state(r) is not None and finished(r) for r in refs):
                adv("change-deferred-finished", "%s (%s) is deferred until %s, which is finished; decide it now"
                    % (ident, where, ", ".join(refs)))
        if c["status"] == "folded into":
            into = CHANGE_RE.findall(c["detail"])
            if len(into) != 1 or into[0] == c["id"] or len(refs) != 1:
                adv("change-folded", "%s (%s) is folded into %s; name one other change" % (
                    ident, where, c["detail"] or "nothing"))

    # ------------------------------------------------------------------ items
    tails = exact = None
    for p, im in impls.items():
        f = subs[p]["impl"]
        for n in im["deviations"]:
            adv("item-deviations", "%s:%d has a Deviations heading (an implementation file has no such section)" % (f, n))
        statuses = [it["status"] for it in im["items"] if it["status"]]
        st = im["status"].lower()
        if statuses:
            if st.startswith("done") and any(s not in ("done", "dropped") for s in statuses):
                adv("header-status", "%s says the subsystem is done but some items are not" % f)
            elif st.startswith("not started") and any(s in ("done", "in progress") for s in statuses):
                adv("header-status", "%s says not started but an item is under way or done" % f)
            elif st.startswith("in progress") and all(s in ("done", "dropped") for s in statuses):
                adv("header-status", "%s says in progress but every item is done or dropped" % f)
        for it in im["items"]:
            where = "%s:%d" % (f, it["line"])
            if it["n_summary"] != 1:
                adv("item-summary", "%s (%s) has %d Summary lines, not one" % (it["id"], where, it["n_summary"]))
            elif not it["summary_first"]:
                adv("item-summary", "%s (%s): the Summary line is not directly under the heading" % (it["id"], where))
            elif it["summary_id"] != it["id"]:
                adv("item-summary", "%s (%s): the Summary line names %s" % (it["id"], where, it["summary_id"]))
            if it["status"] in ("done", "dropped") and not it["evidence"]:
                adv("item-evidence", "%s (%s) is %s with an empty Evidence line" % (it["id"], where, it["status"]))
            if it["status"] != "dropped":
                m = it["manual"]
                if m is None:
                    adv("item-manual", "%s (%s) has no Manual deliverable (a page, 'generated' or 'none: why')" % (it["id"], where))
                elif not re.match(r"(generated|none)\b", m, re.I):
                    path = MANUAL_PATH_RE.search(m)
                    if not path:
                        adv("item-manual", "%s (%s): Manual names no %s/ page, 'generated' or 'none: why': %s"
                            % (it["id"], where, CFG.manual_folder, m[:60]))
                    elif it["status"] == "done" and not os.path.exists(os.path.join(repo, path.group(0).rstrip("."))):
                        adv("item-manual", "%s (%s) is done but the page %s does not exist" % (it["id"], where, path.group(0)))
            # Known gaps must each end in [tracked: ID, ...] or [accepted: reason] (docs/conventions.md, "Known gaps").
            for text, marks in known_gaps(it["body"]):
                head = text[:70] + ("..." if len(text) > 70 else "")
                if not marks:
                    adv("gap-untracked", "%s (%s): a Known gaps bullet has no [tracked: ID] or [accepted: reason]: %s"
                        % (it["id"], where, head))
                    continue
                targets = []
                for kind_, val in marks:
                    if kind_.lower() == "accepted":
                        if len(val.strip()) < 8:
                            adv("gap-untracked", "%s (%s): [accepted:] needs a reason: %s" % (it["id"], where, head))
                        targets = None
                        break
                    ids = expand(val)
                    if not ids:
                        adv("gap-untracked", "%s (%s): [tracked:] names no id: %s" % (it["id"], where, head))
                    targets.extend(ids)
                if not targets:
                    continue
                for t in targets:
                    if t not in items and t not in tags:
                        adv("gap-target-unknown", "%s (%s): the gap is tracked by %s, which does not exist" % (it["id"], where, t))
                known = [t for t in targets if t in items or t in tags]
                if known and all(
                        state(t) in ("done", "dropped", "settled by", "folded into", "superseded by")
                        for t in known):
                    adv("gap-target-finished", "%s (%s): every target of this gap (%s) is already finished; close the gap or "
                        "track what is left: %s" % (it["id"], where, ", ".join(known), head))
                if known and all(t == it["id"] for t in known):
                    adv("gap-target-self", "%s (%s): the gap is tracked by its own item: %s" % (it["id"], where, head))
            # A done item's Evidence and Deliverables name files; each must exist (a bare name matches the tail of a file).
            if it["status"] == "done":
                fields = item_fields(it["body"])
                if tails is None:
                    exact = repo_files(repo)
                    tails = tail_index(exact)
                    roots = {f for f in exact if "/" not in f}
                for field, kind_ in (("evidence", "evidence-missing-path"), ("deliverables", "deliverable-missing-path")):
                    text = fields.get(field, "")
                    if field == "deliverables":
                        text = re.sub(r"Manual:.*", "", text)  # a manual page is item-manual's business
                    paths = path_tokens(text)
                    for tok in paths:
                        if not path_exists(tok, exact, tails, roots):
                            adv(kind_, "%s (%s) is done but its %s names %s, which is not in the repository" % (
                                it["id"], where, field.capitalize(), tok))
            for b in it["blocked_by"]:
                if b in prefixes:
                    continue
                if b not in items and b not in tags:
                    adv("blocked-by-unknown", "%s (%s) is blocked by %s, which does not exist" % (it["id"], where, b))
                elif state(b) in FINISHED or state(b) in ("done", "dropped"):
                    adv("blocked-by-finished", "%s (%s) is blocked by %s, which is already %s" % (it["id"], where, b, state(b)))
            for d in it["depends"]:
                if d not in items:
                    adv("depends-unknown", "%s (%s) depends on %s, which does not exist" % (it["id"], where, d))
                elif it["status"] in ("todo", "in progress", "done") and items[d]["status"] not in ("done", "dropped") \
                        and d not in it["blocked_by"]:
                    adv("depends-unfinished", "%s (%s) is %s but depends on %s, which is %s and not in Blocked By"
                        % (it["id"], where, it["status"], d, items[d]["status"]))

    # Cycles among the items' dependencies.
    color, reported = {}, set()

    def visit(n, stack):
        color[n] = 1
        for d in items[n]["depends"]:
            if d not in items:
                continue
            if color.get(d) == 1:
                cyc = stack[stack.index(d):] + [d]
                key = frozenset(cyc)
                if key not in reported:
                    reported.add(key)
                    adv("depends-cycle", "items depend on each other in a circle: " + " -> ".join(cyc))
            elif d not in color:
                visit(d, stack + [d])
        color[n] = 2

    for n in items:
        if n not in color:
            visit(n, [n])

    # ------------------------------------------------------------------ coverage
    covered_by = defaultdict(set)  # decision -> items whose Covers names it
    for it in items.values():
        for d in it["covers"]:
            where = "%s:%d" % (it["file"], it["line"])
            if d not in tags:
                adv("covers-unknown", "%s (%s) covers %s, which %s" % (
                    it["id"], where, d, "is only in history/" if d in seen else "does not exist"))
                continue
            word = tags[d]["word"]
            if word == "superseded by":
                adv("covers-superseded", "%s (%s) covers %s, which is superseded" % (it["id"], where, d))
            if word == "proposed" and it["status"] == "done":
                adv("done-covers-proposed", "%s (%s) is done but covers %s, which is still proposed" % (it["id"], where, d))
            covered_by[d].add(it["id"])
            if it["status"] == "done":
                for q in decision_text_ids(d, tags, repo):
                    if q in tags and tags[q]["word"] in ("open", "open proposed by"):
                        adv("done-open-question", "%s (%s) is done but %s depends on %s, which is still open"
                            % (it["id"], where, d, q))
    src = scan_source(repo)
    names = src["tests"]
    lead = "" if CFG.test_name else TEST_LEAD  # under the default rule, `pc_d5_*` also finds test_pc_d5_... (CS-D8)
    for p, im in impls.items():
        f = subs[p]["impl"]
        live = sorted((d for d, t in tags.items() if d.startswith(p + MD) and t["word"] in LIVE_DECISION),
                      key=lambda d: int(d.split(KD)[-1]))
        rows = defaultdict(list)
        for r in im["coverage"]:
            rows[r["id"]].append(r)
        if live and not im["has_coverage"]:
            adv("coverage-missing", "%s has no Coverage section, for %d decisions" % (f, len(live)))
        for d in live:
            if im["has_coverage"] and d not in rows:
                adv("coverage-missing", "%s is not in the Coverage table of %s" % (d, f))
        for d, rs in rows.items():
            if d not in tags:
                adv("coverage-unknown", "%s:%d lists %s, which %s" % (f, rs[0]["line"], d,
                                                                       "is only in history/" if d in seen else "does not exist"))
        for d, rs in rows.items():  # a row for another subsystem's decision is allowed (PD-I4 implements PM-D6)
            listed = set()
            for r in rs:
                ids = [i for i in expand(r["items"]) if MI in i]
                if not ids and not re.search(r"\bnone\b", r["items"], re.I):
                    adv("coverage-row", "%s:%d: the row of %s names no item and not 'none'" % (f, r["line"], d))
                elif not ids and not NO_CODE_RE.match(r["tests"]):
                    adv("coverage-none-reason", "%s:%d: the row of %s says 'none' without 'no code: <reason>'"
                        % (f, r["line"], d))
                for i in ids:
                    listed.add(i)
                    if i not in items:
                        adv("coverage-unknown-item", "%s:%d: the row of %s names %s, which does not exist" % (f, r["line"], d, i))
                    elif d not in items[i]["covers"]:
                        adv("coverage-mismatch", "%s:%d: the table says %s implements %s, but its Covers does not name it"
                            % (f, r["line"], i, d))
                known = [i for i in ids if i in items]
                if known and all(items[i]["status"] == "done" for i in known) and names:
                    for tp in TEST_PREFIX_RE.findall(r["tests"]):
                        if DECISION_FN_RE.match(tp) and not any(
                                n.startswith(tp) or (lead and n.startswith(lead + tp)) for n in names):
                            adv("coverage-tests", "%s:%d: no test named %s* exists, though %s is done"
                                % (f, r["line"], tp, ", ".join(known)))
            # An item of this subsystem covering the decision must be listed; another subsystem's item need not be.
            for i in sorted(x for x in covered_by.get(d, set()) - listed if x.startswith(p + "-")):
                adv("coverage-mismatch", "%s covers %s, but the Coverage table of %s does not list it" % (i, d, f))
        # An item of another subsystem may cover this one's decision: handled above through covered_by.

    # ------------------------------------------------------------------ references
    for p, im in impls.items():
        f = subs[p]["impl"]
        all_reading = expand(im["reading"])
        reading = [i for i in all_reading if MD in i]
        for d in all_reading:
            if MI in d:
                if d not in items:
                    adv("reading-unknown", "%s: the reading list names %s, which does not exist" % (f, d))
            elif d not in tags:
                adv("reading-unknown", "%s: the reading list names %s, which %s" % (f, d, "is only in history/" if d in seen else "does not exist"))
            elif tags[d]["word"] == "superseded by":
                adv("reading-superseded", "%s: the reading list names %s, which is superseded" % (f, d))
        own = sorted({d for it in im["items"] for d in it["covers"] if d.startswith(p + "-")} - set(reading))
        if reading and own:
            adv("reading-missing", "%s: decisions covered by its items but not in its reading list: %s" % (f, ", ".join(own)))
    for q, t in tags.items():
        if t["word"] != "settled by":
            continue
        # A question is settled by a decision or a research topic, never by another question or an item. The
        # parsed refs hold no item ids, so the ids are read again from the tag itself.
        wpath, wline = t["where"].rsplit(":", 1)
        tag_text = re.match(r"^.*?\*\(settled by([^)]*)\)\*", read(os.path.join(repo, wpath))[int(wline) - 1])
        named = expand(tag_text.group(1)) if tag_text else list(t["refs"])
        if not named:
            adv("settled-no-settler", "%s (%s) is settled by nothing; name the decision that settles it" % (q, t["where"]))
        for d in named:
            if MQ in d or MI in d:
                adv("settled-wrong-kind", "%s (%s) is settled by %s, which is not a decision or research topic" % (q, t["where"], d))
        for d in t["refs"]:
            if d in tags and tags[d]["word"] == "superseded by":
                adv("settled-superseded", "%s (%s) is settled by %s, which is superseded; point it at the replacement" % (q, t["where"], d))
            elif d in tags and tags[d]["word"] == "proposed":
                adv("settled-unapproved", "%s (%s) is settled by %s, which is still proposed" % (q, t["where"], d))

    for q, t in tags.items():
        if t["word"] != "open proposed by":
            continue
        if not t["refs"]:
            adv("open-proposed-stale", "%s (%s) is open proposed by nothing; name the proposed decision" % (q, t["where"]))
        for d in t["refs"]:
            if d in tags and tags[d]["word"] != "proposed":
                adv("open-proposed-stale", "%s (%s) is open proposed by %s, which is %s; it should be %s" % (
                    q, t["where"], d, tags[d]["word"],
                    "settled by it" if tags[d]["word"] == "approved" else "open or pointed at a live decision"))

    nonexistent_seen = set()
    # A change file records what a change led to, so it may name an item that was superseded or closed since.
    change_paths = {os.path.normcase(os.path.abspath(p)) for p in change_files(docs)}
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        r = os.path.relpath(path, docs).replace("\\", "/")
        if r in ctx["top_level"] or "/%s/" % CFG.history_dir in "/" + r:
            continue
        in_change = os.path.normcase(os.path.abspath(path)) in change_paths
        for n, line in enumerate(read(path), 1):
            dm = DEF_RE.match(line)
            defined = dm.group(1) if dm else None
            for m in ID_RE.finditer(line):
                ident = "%s-%s%s" % m.groups()
                if m.group(1) not in prefixes or ident == defined:
                    continue
                where = "%s:%d" % (rel(path), n)
                known = ident in items if m.group(2) == KI else ident in seen
                if not known:
                    if (ident, rel(path)) not in nonexistent_seen:
                        nonexistent_seen.add((ident, rel(path)))
                        adv("dangling-ref", "%s names %s, which does not exist" % (where, ident))
                elif ident in tags and tags[ident]["word"] in ("superseded by", "folded into", "dropped"):
                    if in_change or HISTORY_WORDS.search(sentence_at(line, m.start())):
                        continue
                    if tags[ident]["word"] == "superseded by":
                        adv("cites-superseded", "%s cites %s, which is superseded" % (where, ident))
                    else:
                        adv("cites-closed", "%s cites %s, which is %s; cite what replaced it" % (
                            where, ident, tags[ident]["word"]))
            for m in CHANGE_RE.finditer(line):
                if m.group(0) not in changes and (m.group(0), rel(path)) not in nonexistent_seen:
                    nonexistent_seen.add((m.group(0), rel(path)))
                    adv("dangling-ref", "%s:%d names %s, which does not exist" % (rel(path), n, m.group(0)))

    out.extend(manual_checks(items, repo))

    # ------------------------------------------------------------------ source -> design (reverse traceability)
    # Every id the code names (a comment, a doc comment, a test name) must exist and must not be superseded.
    reported = set()
    for path, n, ident, line, pos in src["refs"]:
        m = ID_RE.match(ident)
        if m.group(1) not in prefixes:
            continue
        known = ident in items if m.group(2) == KI else ident in seen
        if not known:
            if ("unknown", ident, path) not in reported:
                reported.add(("unknown", ident, path))
                adv("source-unknown-ref", "%s:%d names %s, which %s" % (
                    path, n, ident, "is only in history/" if ident in seen else "does not exist"))
        elif m.group(2) == KD and ident in tags and tags[ident]["word"] == "superseded by" \
                and not HISTORY_WORDS.search(sentence_at(line, pos)) and ("sup", ident, path) not in reported:
            reported.add(("sup", ident, path))
            adv("source-superseded-ref", "%s:%d cites %s, which is superseded" % (path, n, ident))
    for path, n, name, rust, is_test in src["decision_fns"]:
        m = DECISION_FN_RE.match(name)
        ident = "%s-%s%s" % (m.group("prefix").upper(), KD, m.group("number"))
        if m.group("prefix").upper() not in prefixes:
            continue
        if ident not in seen:
            adv("source-unknown-ref", "%s:%d: the function %s names %s, which does not exist" % (path, n, name, ident))
        elif ident in tags and tags[ident]["word"] == "superseded by":
            adv("source-superseded-ref", "%s:%d: the function %s names %s, which is superseded" % (path, n, name, ident))
        if rust and not is_test:
            adv("test-not-a-test", "%s:%d: %s is named after %s but has no test attribute, so it counts for nothing"
                % (path, n, name, ident))
    for path, n, name, lang in src["ignored"]:
        adv("test-ignored", "%s:%d: the test %s is %s with no reason; give one (%s) or run it"
            % (path, n, name, lang.ignored_text, lang.ignore_fix))

    # A design that depends on a higher layer needs a dotted or two-way edge in the README diagram.
    diagram = ctx.get("diagram")
    deps = {}
    for p, s in subs.items():
        if s["design"]:
            m = re.search(r"\*Depends on:\*(.*?)\*Used by:\*", "\n".join(read(os.path.join(repo, s["design"]))), re.S)
            if m:
                deps[p] = {t for t in PREFIX_RE.findall(m.group(1)) if t in prefixes and t != p}
    if diagram:
        order = {l["letter"]: n for n, l in enumerate(layers)}
        layer_of = {x["prefix"]: l["letter"] for l in layers for x in l["subsystems"]}

        aliases = CFG.diagram_aliases  # [layout] diagram_aliases: a subsystem that may use another box of the diagram

        def nodes(x):
            return {x, layer_of[x]} | ({aliases[x]} if x in aliases else set())

        edges = {(e["from"], e["to"]) for e in diagram["edges"]} | {(e["to"], e["from"]) for e in diagram["edges"] if e["mutual"]}
        for a, ds in sorted(deps.items()):
            for b in sorted(ds):
                if a in layer_of and b in layer_of and order[layer_of[b]] > order[layer_of[a]] \
                        and not any((x, y) in edges for x in nodes(a) for y in nodes(b)):
                    adv("layer-direction", "%s depends on %s, which is in a layer above it, and the README diagram has no edge for it"
                        % (a, b))

    # ------------------------------------------------------------------ layout
    listed = {os.path.join(repo, s["folder"]) for s in subs.values()}
    for path in glob.glob(os.path.join(docs, "**", CFG.design_file), recursive=True):
        d = os.path.dirname(path)
        r = os.path.relpath(d, docs).replace("\\", "/")
        if os.path.normpath(d) not in {os.path.normpath(x) for x in listed} and CFG.history_dir not in r.split("/") \
                and not any(r == u or r.startswith(u + "/") for u in CFG.unlisted_dirs):
            adv("folder-unlisted", "%s/%s/%s is in no table of %s/%s" % (CFG.docs, r, CFG.design_file, CFG.docs, CFG.readme))
    nums = defaultdict(set)
    for ident in list(seen) + list(items):
        m = ID_RE.match(ident)
        nums[(m.group(1), m.group(2))].add(int(m.group(3)))
    for ident in changes:
        nums[(CFG.project_prefix, CFG.letter("change"))].add(int(ident.rsplit(CFG.letter("change"), 1)[1]))
    for (p, k), ns in sorted(nums.items()):
        missing = [n for n in range(1, max(ns) + 1) if n not in ns]
        if missing:
            adv("id-gap", "%s-%s: numbers %s are not used (ids are never renumbered; was one deleted?)" % (
                p, k, ", ".join(map(str, missing[:12])) + (" ..." if len(missing) > 12 else "")))
    for path in sorted(glob.glob(os.path.join(docs, "**", "*"), recursive=True)):
        if not os.path.isfile(path) or "__pycache__" in path or "/target/" in path.replace("\\", "/") or path.endswith((".pyc", ".png", ".svg")):
            continue
        with open(path, "rb") as fh:
            data = fh.read()
            if b"\0" not in data and b"\r\n" in data:
                adv("line-endings", "%s has CRLF line endings (the repository uses LF)" % rel(path))
    return out


configure(config.default_config())  # the default grammar, until the project's is built


def normalise_status(text):
    """STATUS.md without what changes every day: the generation date, and any date or age in its text. Since OV-D18 the
    file holds nothing taken from git, so this matters only for the generation line and for an older STATUS.md."""
    text = re.sub(r"Generated by.*", "", text)
    text = re.sub(r"\d{4}-\d{2}-\d{2}", "D", text)
    return re.sub(r"\b\d+d\b", "d", text.replace("\r\n", "\n")).strip()


def status_stale(existing_path, fresh_text):
    """True when docs/STATUS.md differs from what the script would write now, apart from dates and ages."""
    if not os.path.exists(existing_path):
        return True
    with open(existing_path, encoding="utf-8") as fh:
        return normalise_status(fh.read()) != normalise_status(fresh_text)
