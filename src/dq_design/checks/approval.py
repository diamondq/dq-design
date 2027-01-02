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
"""Approval guard: compares approved decisions in the working tree against git HEAD."""
import datetime
import glob
import os
import re

from .. import config, git, tag_grammar
from ..grammar import ARCHIVE_FILE, Grammar
from ..model.docs import parse_archive_lines, parse_decisions
from ..model.impl import read_text_lines
from .source import HISTORY_WORDS, sentence_at

# Findings that depend on the working tree against HEAD (or on today's date), never on the docs alone. They are not
# written to the baseline: a baseline entry would tolerate them for good.
EPHEMERAL = {
    "status-stale",
    "changes-stale",
    "approved-text-changed",
    "approved-removed",
    "approved-reopened",
    "approval-git-error",
    "goal-done-unfinished",  # reported only for a goal not yet done at HEAD (CX-D23)
}


class HeadDependent(str):
    """The message of one finding that depends on HEAD, of a kind that otherwise does not (CX-D23)."""


def is_ephemeral(kind, msg):
    """True for a finding that is never written to the baseline, nor matched against it."""
    return kind in EPHEMERAL or isinstance(msg, HeadDependent)


REVISED_RE = re.compile(r"\brevised (\d{4}-\d{2}-\d{2})\b")
REVISED_CLAUSE_RE = re.compile(r";\s*revised \d{4}-\d{2}-\d{2}")


def _revised_date(h, n, today, equal_ok=False):
    """The date of the one `revised` clause of the tag `n`, when the edit from `h` (at HEAD) to `n` gains it or replaces
    its date by a later one that is not in the future (CX-D24, CX-D44), or, with `equal_ok`, keeps it (the correction of
    a held citation, CX-D56 (3)); None for any other change of the clause. A tag with two `revised` clauses is
    `tag-malformed` and is no revision."""
    before, after = REVISED_RE.findall(h["detail"]), REVISED_RE.findall(n["detail"])
    if len(after) != 1 or len(before) > 1:
        return None
    try:
        date = datetime.date.fromisoformat(after[0])
        if date > today or (before and date < datetime.date.fromisoformat(before[0])) or (
                before and not equal_ok and date == datetime.date.fromisoformat(before[0])):
            return None
    except ValueError:
        return None
    return date


def _cites_a_superseded(ident, lines, superseded, grammar):
    """True when the decision `ident`, as written in `lines`, cites a superseded decision the way `cites-superseded`
    reports it: outside a sentence about replacement (CX-D24)."""
    for line in lines:
        for m in grammar.id_re.finditer(line):
            cited = "%s-%s%s" % m.groups()
            if cited != ident and cited in superseded and not HISTORY_WORDS.search(sentence_at(line, m.start())):
                return True
    return False


def _tag_inner(d):
    """The text between `*(` and `)*` of the tag of a decision as `parse_decisions` read it."""
    return (d["word"] + d["detail"]).strip()


def _without_modifications(inner):
    """The clauses of a tag other than `modifies`, `modified by` and `rationale` (MI-D53: adding or removing `rationale`
    is a tag-only edit, as is adding `modified by`)."""
    return [s for s in inner.split("; ") if not s.startswith(("modifies ", "modified by ")) and s.strip() != "rationale"]


def _tag_edit_ok(h, n, head_g, grammar):
    """True when the tag of `n` is the tag of `h` (at HEAD) or the tag `tag_grammar.guard_rewrite` makes of it, with
    `modifies` and `modified by` ids added and none dropped (CX-D31 (2), CX-D26). Any other edit is not."""
    old, new = _tag_inner(h), _tag_inner(n)
    if old == new:
        return True
    have = _mod_ids(new, grammar)
    for base in (old, tag_grammar.guard_rewrite(old)):
        if _without_modifications(base) != _without_modifications(new):
            continue
        want = _mod_ids(base, head_g)
        if all(i in have[w] for w in want for i in want[w]):
            # TC-D139 (3): an entry at HEAD keeps its points; any other edit of points is refused
            kept, was = _mod_points(new, grammar), _mod_points(base, head_g)
            if all(kept[w].get(i) == was[w][i] for w in was for i in was[w]):
                return True
    return False


class _Consolidated(dict):
    """{old id: [new ids]} that also holds, once read, the clause maps of the new decisions (TC-D155): the guard accepts the
    rewrite that `consolidate --finalize` makes of a numbered citation, which it computes with the same map."""
    clause_map = None


def _clause_map(consolidated, grammar):
    """The `ClauseMap` of the new decisions of `consolidated`, read once; None when there is none or no row."""
    if not isinstance(consolidated, _Consolidated):
        return None
    if consolidated.clause_map is None:
        from ..consolidate_map import load_map
        news = sorted({n for ns in consolidated.values() for n in ns})
        consolidated.clause_map = load_map(grammar, news) or False
    return consolidated.clause_map or None


def _consolidated(now_all, grammar):
    """{old id: [ids of the live approved decisions that name it in their `supersedes` clause]} (CX-D39 (1))."""
    out = _Consolidated()
    for new, (_, d) in sorted(now_all.items()):
        if d["word"] != "approved":
            continue
        for clause in d["detail"].split("; "):
            if clause.startswith("supersedes "):
                for old in grammar.decision_id_re.findall(clause):
                    out.setdefault(old, []).append(new)
    return out


def _cites_consolidated(ident, text, consolidated, grammar):
    """True when `text` of the decision `ident` cites a decision in `consolidated`, outside a sentence about replacement."""
    for m in grammar.id_re.finditer(text):
        cited = "%s-%s%s" % m.groups()
        if cited != ident and cited in consolidated and not HISTORY_WORDS.search(sentence_at(text, m.start())):
            return True
    return False


def _repointed(ident, text, consolidated, grammar):
    """`text` (the text of a decision at HEAD, tag excluded, whitespace collapsed) with each citation of a decision that a
    live approved decision supersedes replaced by that decision, a run of such ids collapsing to one, as `consolidate`
    writes it (TC-D110, CX-D39 (1))."""
    from ..consolidate import repoint_line  # the same rewrite, so the guard accepts what the command writes
    cmap = _clause_map(consolidated, grammar)
    for new in sorted({n for news in consolidated.values() for n in news}):
        old = {o for o, news in consolidated.items() if news[0] == new and o != ident}
        text = repoint_line(text, grammar, old, new, cmap)[0]
    return text


def _repointed_tag(ident, detail, consolidated, grammar):
    """`detail` (the clauses of a tag, as `parse_decisions` reads it) with each id that a live approved decision supersedes
    replaced by that decision in the `see`, `modifies` and `modified by` clauses, as `consolidate` writes it (TC-D111 (1),
    TC-D113 (1)); the other clauses stay."""
    from ..consolidate import repoint_clauses  # the same rewrite, so the guard accepts what the command writes
    cmap = _clause_map(consolidated, grammar)
    for new in sorted({n for news in consolidated.values() for n in news}):
        old = {o for o, news in consolidated.items() if news[0] == new and o != ident}
        detail = repoint_clauses(detail, old, new, cmap)[0]
    return detail


def _consolidation_tag_edit(ident, h, n, consolidated, now_all, head_g, grammar, today):
    """True when the tag-only edit of the approved decision `ident` from `h` (at HEAD) to `n` is what `consolidate` writes
    (TC-D113 (3)): the ids of the `see`, `modifies` and `modified by` clauses that a consolidation names replaced by it,
    and `modified by <id>` added for a decision that `<id>` modifies, with `revised <date>` (up to today) gained and
    nothing else changed."""
    if not consolidated or _revised_date(h, n, today) is None:
        return False
    strip = lambda d: dict(d, detail=REVISED_CLAUSE_RE.sub("", d["detail"]))
    bare_n = strip(n)
    if _tag_inner(strip(h)) == _tag_inner(bare_n):
        return False  # a `revised` with no change to account for
    consolidators = {x for news in consolidated.values() for x in news}
    for base in _revision_bases(ident, h, consolidated, grammar):
        bare = strip(base)
        if not _tag_edit_ok(bare, bare_n, head_g, grammar):
            continue
        if base is not h and _repointed(ident, h["text"], consolidated, grammar) != h["text"]:
            continue  # the text still cites an old id: a repointed tag with it is not what `consolidate` writes
        extra = _added_modifications(bare, bare_n, head_g, grammar)
        if any(w != "modified by" or i not in consolidators for w, i in extra):
            continue
        if not _unbacked_modification(ident, extra, now_all, grammar):
            return True
    return False


def _revision_bases(ident, h, consolidated, grammar):
    """The tags at HEAD that a revision may start from: the tag as it was, and, when it has a `see` clause citing a
    consolidated decision, the tag with that citation repointed (TC-D111 (1))."""
    bases = [h]
    if consolidated:
        moved = _repointed_tag(ident, h["detail"], consolidated, grammar)
        if moved != h["detail"]:
            bases.append(dict(h, detail=moved))
    return bases


HELD_MASK = "\x00held\x00"


JOINED = re.compile(r"(?:, | and |, and )(?:\(\d+(?:(?:, | and )\d+)*\)\s+(?:of|in)\s+)?`?")


def _citation_spans(text, ids, ident, grammar, joined=()):
    """[(start, end, cited id)] of the citations in `text` of an id in `ids` other than `ident`, each with the clause
    number after it or before it (`TC-D110 (3)`, `(2) of TC-D33`), in order (CX-D56 (2)). Citations of the ids in
    `joined` (the new decisions) that follow one another, joined by a comma or `and`, are one span: `consolidate` writes
    `A (2)` as `D (1), E (2)` when the point went to two new decisions, so that is one citation (TC-D155 (1))."""
    from ..consolidate import CLAUSE_NUMBER, NUMBER_BEFORE
    out = []
    for m in grammar.id_re.finditer(text):
        cited = "%s-%s%s" % m.groups()
        if cited == ident or cited not in ids:
            continue
        start, end = m.start(), m.end()
        after = CLAUSE_NUMBER.match(text, end)
        if after:
            end = after.end()
        before = NUMBER_BEFORE.search(text[:start])
        if before:
            start = before.start()
        if (out and cited in joined and out[-1][2] in joined
                and JOINED.fullmatch(text[out[-1][1]:m.start()])):
            out[-1] = (out[-1][0], end, out[-1][2], out[-1][3])
            continue
        out.append((start, end, cited, m))
    return out


def _held_fix(ident, h, n, consolidated, grammar):
    """True when the text of `n` is the text of `h` (at HEAD, repointed as `consolidate` writes it) but for its held
    citations (CX-D56): each citation of an old id that `consolidate` holds back, and, in the new text, the citation at the
    same place, old id or new, with or without a number, is one placeholder; the text must then be word for word the
    same, with at least one held citation at HEAD and a text that is not the repointed text itself."""
    from ..consolidate import held_citation
    if not consolidated:
        return False
    repointed = _repointed(ident, h["text"], consolidated, grammar)
    if n["text"] == repointed:
        return False
    ids = set(consolidated) | {x for news in consolidated.values() for x in news}
    news = {x for ns in consolidated.values() for x in ns} - set(consolidated)
    was = _citation_spans(repointed, ids, ident, grammar, news)
    now = _citation_spans(n["text"], ids, ident, grammar, news)
    cmap = _clause_map(consolidated, grammar)  # a bare citation of a wholly dropped decision is held too (TC-D158 (5))
    held = [i for i, (_, _, cited, m) in enumerate(was) if cited in consolidated
            and (held_citation(repointed, m, grammar) or (cmap and cmap.whole_dropped(cited)))
            and not HISTORY_WORDS.search(sentence_at(repointed, m.start()))]
    if not held or len(was) != len(now):
        return False

    def mask(text, spans):
        for i in reversed(held):
            text = text[:spans[i][0]] + HELD_MASK + text[spans[i][1]:]
        return text
    return mask(repointed, was) == mask(n["text"], now)


def _is_revision(ident, h, n, superseded, head_g, grammar, today, consolidated=None):
    """True when the edit of an approved decision from `h` (at HEAD) to `n` is a revision (CX-D24): at HEAD it cited a
    superseded decision, and its tag is otherwise as at HEAD (or as the grammar rewrites it, CX-D60) and gains a
    `revised <date>` up to today. When it cites a decision that a live approved decision supersedes, the text may change
    only by the id that decision replaces (CX-D39), and by the correction of a held citation (CX-D56), for which the
    `revised` date may equal the one at HEAD."""
    fix = _held_fix(ident, h, n, consolidated, grammar)
    if consolidated and _cites_consolidated(ident, h["text"], consolidated, head_g):
        if n["text"] != _repointed(ident, h["text"], consolidated, grammar) and not fix:
            return False
    if _revised_date(h, n, today, equal_ok=fix) is None:
        return False
    bare_n = dict(n, detail=REVISED_CLAUSE_RE.sub("", n["detail"]))
    ok = [_tag_edit_ok(dict(b, detail=REVISED_CLAUSE_RE.sub("", b["detail"])), bare_n, head_g, grammar)
          for b in _revision_bases(ident, h, consolidated, grammar)]
    if not any(ok):
        return False
    if not ok[0]:  # TC-D111 (1): a tag edit that repoints an id comes with no other change of the text
        return n["text"] == _repointed(ident, h["text"], consolidated, grammar)
    return _cites_a_superseded(ident, h["lines"], superseded, head_g)


def _mod_ids(detail, g):
    """{'modifies': [ids], 'modified by': [ids]} that the tag detail names (MI-D31)."""
    return {word: [r.id for r in refs] for word, refs in tag_grammar.modification_refs(detail).items()}


def _mod_points(detail, g):
    """{'modifies': {id: points}, 'modified by': {id: points}} that the tag detail names (TC-D139 (3))."""
    return {word: {r.id: tuple(r.points) for r in refs} for word, refs in tag_grammar.modification_refs(detail).items()}


def _added_modifications(h, n, head_g, grammar):
    """[(word, id)] that the tag of `n` names and the tag of `h` (at HEAD) did not (CX-D26)."""
    before, after = _mod_ids(h["detail"], head_g), _mod_ids(n["detail"], grammar)
    return [(w, i) for w in ("modifies", "modified by") for i in dict.fromkeys(after[w]) if i not in before[w]]


def _unbacked_modification(ident, added, now_all, grammar):
    """Why the tag-only edit that adds `added` is not allowed, or '' when it is (CX-D26): each id added names an
    existing approved decision that names `ident` back."""
    for word, other in added:
        entry = now_all.get(other)
        if entry is None:
            return "%s does not exist" % other
        if entry[1]["word"] != "approved":
            return "%s is %s, not approved" % (other, entry[1]["word"] or "untagged")
        back_word = "modified by" if word == "modifies" else "modifies"
        back = _mod_ids(entry[1]["detail"], grammar)[back_word]
        if ident not in back:
            return "%s does not say '%s %s' in its tag" % (other, back_word, ident)
        # TC-D139 (3): the points are those of the entry on the other side
        mine = _mod_points(now_all[ident][1]["detail"], grammar)[word].get(other, ()) if ident in now_all else ()
        theirs = _mod_points(entry[1]["detail"], grammar)[back_word].get(ident, ())
        if mine != theirs:
            return "the points of %s in the tag of %s (%s) are not those of %s in the tag of %s (%s)" % (
                other, ident, ", ".join(map(str, mine)) or "none", ident, other, ", ".join(map(str, theirs)) or "none")
    return ""


def _unbacked_replacement(ident, n, now_all):
    """CX-D61 (4): why the approved decision `ident`, now tagged `replaced; by NEW`, may not be so tagged; None when the
    tag of `NEW` names `ident` in its `replaces` clause."""
    successors = re.findall(tag_grammar.DEC, " ".join(
        v for k, v in tag_grammar.clause_parts(_tag_inner(n))[1] if k == "by"))
    if not successors:
        return "it names no decision in `by`"
    for new in successors:
        entry = now_all.get(new)
        if entry is None:
            return "%s does not exist" % new
        named = [v for k, v in tag_grammar.clause_parts(_tag_inner(entry[1]))[1] if k == "replaces"]
        if ident not in re.findall(tag_grammar.DEC, " ".join(named)):
            return "%s does not say 'replaces %s' in its tag" % (new, ident)
    return None


def _taken_in(ident, h, n, consolidated):
    """MI-D66 (4): True when the decision `ident`, `replaced` at HEAD (`h`), is now `superseded; by NEW` (`n`, its stub or
    its tag) and a live approved decision `NEW` names it in its `supersedes` clause."""
    if h["word"] != "replaced" or n["word"] != "superseded":
        return False
    successors = re.findall(tag_grammar.DEC, " ".join(
        v for k, v in tag_grammar.clause_parts(_tag_inner(n))[1] if k == "by"))
    return bool(successors) and all(s in consolidated.get(ident, ()) for s in successors)


def find_tag(line):
    """The `tag_grammar.TagSpan` of the first tag in `line`, or None (MI-D62 (1))."""
    return tag_grammar.find_tag(line, search=True)


def blank_tag(line):
    """`line` with its first tag replaced by `*()*`, so that two lines compare by all but their tags."""
    span = find_tag(line)
    return line if span is None else line[:span.start] + "*()*" + line[span.end:]


def _is_archive(path):
    """True for an archive.md (MI-D48): its entries are read as archive entries, never as definitions."""
    return os.path.basename(path) == ARCHIVE_FILE


def _absorb(decisions, archive, path, lines, grammar):
    """Reads one live file into `decisions` ({id: parsed decision}), or, for an archive.md, into `archive` ({id: entry})."""
    if _is_archive(path):
        for e in parse_archive_lines(lines, grammar):
            archive.setdefault(e["id"], e)
    else:
        decisions.update(parse_decisions(lines, grammar))


def _trimmed(lines):
    """`lines` without the blank lines at either end."""
    lines = list(lines)
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _same_entry(now, was):
    """True when the entry `now` is the entry `was` at HEAD, or `was` with the tag of its first line rewritten the way
    the Migration Step `tag-spellings` of `dq-design init` does (`tag_grammar.guard_rewrite`)."""
    now, was = _trimmed(now), _trimmed(was)
    if now == was:
        return True
    if not now or not was:
        return False
    mine, theirs = find_tag(now[0]), find_tag(was[0])
    if not mine or not theirs:
        return False
    rewritten = "*(%s)*" % tag_grammar.guard_rewrite(theirs.inner)
    return mine.text == rewritten and now[1:] == was[1:] and now[0].replace(
        mine.text, theirs.text, 1) == was[0]


def _entry_is_identical(entry, h, stub):
    """CX-D35 (1): the text of the entry in archive.md is the text the decision had at HEAD, character for character.
    Only the tag of its first line may differ, and then it is the tag the decision had at HEAD or the tag of the stub
    (a `superseded; by` tag that the same working tree adds)."""
    lines, was = _trimmed(entry["lines"]), _trimmed(h["lines"])
    if not lines or not was:
        return lines == was
    mine, theirs = find_tag(lines[0]), find_tag(was[0])
    if not mine or not theirs:
        return lines == was
    allowed = {theirs.text, "*(%s)*" % _tag_inner(stub)}
    return mine.text in allowed and [blank_tag(lines[0])] + lines[1:] == [blank_tag(was[0])] + was[1:]


def _archive_findings(head, now, now_all, head_arch, now_arch, seen, consolidated=None):
    """The approval guard for the archive of `MI-D48` (CX-D35 (1), CX-D36): a body moves into archive.md only as an
    identical copy, and an archived decision never leaves, changes or loses its stub. Returns [(kind, message)]."""
    findings = []
    for ident, e in sorted(head_arch.items()):
        n = now_arch.get(ident)
        if n is None:
            findings.append(("approved-text-changed", "%s was archived and its entry is gone from archive.md; an archived "
                             "decision is not moved out of the archive" % ident))
        elif not _same_entry(n["lines"], e["lines"]):
            findings.append(("approved-text-changed", "%s is archived and its entry in archive.md was edited; an entry is "
                             "the text of the decision at the time it was archived" % ident))
        if ident not in now_all and ident not in seen:
            findings.append(("approved-removed", "%s was archived and its stub is gone from design.md" % ident))
        elif ident in head and ident in now and _tag_inner(now[ident]) not in (
                _tag_inner(head[ident]), tag_grammar.guard_rewrite(_tag_inner(head[ident]))) and not _taken_in(
                ident, head[ident], now[ident], consolidated or {}):
            findings.append(("approved-text-changed", "%s is archived and the tag of its stub was edited, from *(%s)* to "
                             "*(%s)*" % (ident, _tag_inner(head[ident]), _tag_inner(now[ident]))))
    for ident, n in sorted(now_arch.items()):
        h = head.get(ident)
        stub = now.get(ident) or (now_all.get(ident) or (None, None))[1]
        if ident in head_arch or h is None or stub is None or h["word"] not in ("approved", "superseded", "replaced"):
            continue
        if not _entry_is_identical(n, h, stub):
            findings.append(("approved-text-changed", "%s moved into archive.md and its entry is not identical to the text "
                             "it had at HEAD; an archive entry is a copy of the decision, to the character" % ident))
        elif h["word"] in ("superseded", "replaced") and _tag_inner(h) != _tag_inner(stub) and not _taken_in(
                ident, h, stub, consolidated or {}):
            findings.append(("approved-text-changed", "%s moved into archive.md and the tag of its stub was edited, from "
                             "*(%s)* to *(%s)*" % (ident, _tag_inner(h), _tag_inner(stub))))
    return findings


def _in_docs(repo_rel, docs_rel):
    """Relative path under `docs_rel` for a repo-relative POSIX path, or None if outside."""
    docs_clean = docs_rel.strip("/")
    if docs_clean in ("", "."):
        return repo_rel
    prefix = docs_clean + "/"
    return repo_rel[len(prefix):] if repo_rel.startswith(prefix) else None


def _is_live(rel_to_docs, grammar):
    return (
        rel_to_docs is not None
        and rel_to_docs.endswith(".md")
        and not rel_to_docs.startswith("..")
        and rel_to_docs not in grammar.top_level
        and "/%s/" % grammar.cfg.history_dir not in "/" + rel_to_docs
    )


def _head_grammar(grammar, config_path):
    """Grammar built from HEAD's config file (CX-D12): defaults if absent, current config if unreadable."""
    if config_path:
        rel_cfg = grammar.rel_on_drive(os.path.abspath(config_path))
        if rel_cfg is None or rel_cfg.startswith(".."):  # outside the repository, so HEAD has no copy
            return grammar
    else:
        rel_cfg = config.CONFIG_NAME
    blob = git.run_git(grammar.repo, "show", "HEAD:" + rel_cfg)
    if blob is None:
        default_docs = config.DEFAULTS["project"]["docs"]
        if grammar.cfg.docs.strip("/") != default_docs and git.run_git(
            grammar.repo, "ls-tree", "--name-only", "HEAD", "--", default_docs
        ):
            return Grammar(config.default_config(), grammar.repo)
        return grammar
    try:
        head_cfg = config.load_text(blob, "HEAD:" + rel_cfg)
    except config.ConfigError:
        return grammar
    return Grammar(head_cfg, grammar.repo)


def _renamed_from_outside(repo, grammar, head_g, known_paths):
    """HEAD paths of files renamed (-M) from outside [project] docs into a live path under [project] docs (CX-D12)."""
    out = git.run_git(repo, "diff", "HEAD", "-z", "--name-status", "-M")
    if not out:
        return []
    tokens = out.split("\0")
    i, sources = 0, []
    hist_seg = "/%s/" % grammar.cfg.history_dir
    head_hist_seg = "/%s/" % head_g.cfg.history_dir
    while i < len(tokens):
        status = tokens[i]
        if not status:
            i += 1
            continue
        if status[0] in ("R", "C"):
            if i + 2 >= len(tokens):
                break
            old_p, new_p = tokens[i + 1], tokens[i + 2]
            i += 3
            if (
                status[0] == "R"
                and old_p not in known_paths
                and _is_live(_in_docs(new_p, grammar.cfg.docs), grammar)
                and hist_seg not in "/" + old_p
                and head_hist_seg not in "/" + old_p
            ):
                sources.append(old_p)
        else:
            i += 2
    return sources


def _is_unborn_repo(repo):
    """True when `repo` is a valid git repository with no commits yet (an unborn HEAD)."""
    git_dir, _ = git.run_git_result(repo, "rev-parse", "--git-dir")
    if git_dir is None:
        return False
    sym, _ = git.run_git_result(repo, "symbolic-ref", "-q", "HEAD")
    if not sym or not sym.strip():
        return False
    head_rev, _ = git.run_git_result(repo, "rev-parse", "--verify", "-q", "HEAD")
    return head_rev is None


def _git_error_finding(grammar, cmd_desc, err):
    """Returns an approval-git-error finding when `repo` has `.git` and is not an unborn repo (CX-D13)."""
    repo = grammar.repo
    if not os.path.exists(os.path.join(repo, ".git")) or _is_unborn_repo(repo):
        return None
    detail = err or "git failed"
    where = grammar.rel(os.path.join(grammar.docs, grammar.cfg.readme))
    return ("approval-git-error", "%s: approval guard could not run %s (%s)" % (where, cmd_desc, detail))


def approval_guard(grammar, seen, config_path=None):
    """The approved decisions against HEAD. Returns (findings, notices), both lists of (kind, message).
    Findings: approved-text-changed (the text of an approved decision was edited: add a decision that supersedes it, or
    set the [approval] bypass_env variable to 1 when you mean to edit it), approved-removed, approved-reopened (approved
    back to proposed or untagged); the tag of an approved decision may change only as `dq-design init` rewrites it, or
    by adding modifies / modified by (CX-D31). No date is read. Notices: newly-approved (proposed or new, now
    approved), so that the person who commits sees every approval the change makes, and newly-revised (the text of an
    approved decision that cited a superseded one was edited and its tag gained 'revised <date>', CX-D24). Compares moved/renamed files against their HEAD copies
    (CX-D12), including when [project] docs moves in the same commit."""
    findings, notices = [], []
    today = datetime.date.today()
    repo, docs, cfg = grammar.repo, grammar.docs, grammar.cfg

    def live(path):
        r = os.path.relpath(path, docs).replace("\\", "/")
        return _is_live(r, grammar)

    # Dates, in every live file.
    now_all, now_arch = {}, {}
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        if not live(path):
            continue
        if _is_archive(path):
            _absorb({}, now_arch, path, read_text_lines(path, errors="replace"), grammar)
            continue
        for ident, d in parse_decisions(read_text_lines(path, errors="replace"), grammar).items():
            now_all[ident] = (grammar.rel(path), d)
    # The changed files, against HEAD (CX-D12).
    head_g = _head_grammar(grammar, config_path)
    head, now, head_arch = {}, {}, {}
    if head_g.cfg.docs.strip("/") != cfg.docs.strip("/"):
        # [project] docs moved: compare every live file in HEAD's docs folder against the working tree's live files.
        listed, err = git.run_git_result(repo, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", head_g.cfg.docs)
        if listed is None:
            finding = _git_error_finding(grammar, "git ls-tree against HEAD", err)
            if finding:
                findings.append(finding)
            return findings, notices
        for p in sorted(x for x in listed.split("\0") if x):
            if not _is_live(_in_docs(p, head_g.cfg.docs), head_g):
                continue
            blob = git.run_git(repo, "show", "HEAD:" + p)
            if blob is not None:
                _absorb(head, head_arch, p, blob.replace("\r\n", "\n").split("\n"), head_g)
        now = {ident: d for ident, (_, d) in now_all.items()}
    else:
        changed, err = git.run_git_result(repo, "diff", "HEAD", "-z", "--name-only", "--no-renames", "--", cfg.docs)
        if changed is None:
            finding = _git_error_finding(grammar, "git diff against HEAD", err)
            if finding:
                findings.append(finding)
            return findings, notices
        new_files, err = git.run_git_result(repo, "ls-files", "-z", "--others", "--exclude-standard", "--", cfg.docs)
        if new_files is None:
            finding = _git_error_finding(grammar, "git ls-files", err)
            if finding:
                findings.append(finding)
            return findings, notices
        # The archives at HEAD, changed or not: a stub removed from an unchanged archive's decision is still a violation.
        listed, _ = git.run_git_result(repo, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", head_g.cfg.docs)
        for p in sorted(x for x in (listed or "").split("\0") if x):
            if _is_archive(p) and _is_live(_in_docs(p, head_g.cfg.docs), head_g):
                blob = git.run_git(repo, "show", "HEAD:" + p)
                if blob is not None:
                    _absorb(head, head_arch, p, blob.replace("\r\n", "\n").split("\n"), head_g)
        paths = sorted({p for p in changed.split("\0") + new_files.split("\0") if p})
        known_paths = set(paths)
        has_added_live = False
        for p in paths:
            full = os.path.join(repo, *p.split("/"))
            head_ok = _is_live(_in_docs(p, head_g.cfg.docs), head_g)
            now_ok = _is_live(_in_docs(p, cfg.docs), grammar)
            if not head_ok and not now_ok:
                continue
            blob = git.run_git(repo, "show", "HEAD:" + p) if head_ok else None
            if blob is not None:
                _absorb(head, head_arch, p, blob.replace("\r\n", "\n").split("\n"), head_g)
            if now_ok and os.path.exists(full):
                if blob is None:
                    has_added_live = True
                if not _is_archive(p):
                    now.update(parse_decisions(read_text_lines(full, errors="replace"), grammar))
        if has_added_live:
            for old_p in _renamed_from_outside(repo, grammar, head_g, known_paths):
                blob = git.run_git(repo, "show", "HEAD:" + old_p)
                if blob is not None:
                    _absorb(head, head_arch, old_p, blob.replace("\r\n", "\n").split("\n"), head_g)
    superseded = {ident for ident, (_, d) in now_all.items() if d["word"] == "superseded"}
    consolidated = _consolidated(now_all, grammar)
    for ident, h in sorted(head.items()):
        if h["word"] == "replaced":
            # MI-D66 (4): a replaced decision may become `superseded; by NEW` when NEW's `supersedes` clause names it
            n = now.get(ident)
            if n is not None and n["word"] == "superseded" and not _taken_in(ident, h, n, consolidated):
                findings.append(("approved-text-changed", "%s was replaced and its tag was edited (%s) from *(%s)* to *(%s)*, "
                                 "which is not allowed: no approved decision names it in a `supersedes` clause as its "
                                 "successor" % (ident, now_all.get(ident, ("",))[0], _tag_inner(h), _tag_inner(n))))
            continue
        if h["word"] != "approved":
            continue
        n = now.get(ident)
        if n is None:
            if ident not in now_all and ident not in seen:
                findings.append(("approved-removed", "%s was approved and is gone; supersede it instead of deleting it" % ident))
        elif n["word"] in ("proposed", None):
            findings.append(("approved-reopened", "%s was approved and is now %s" % (ident, n["word"] or "untagged")))
        elif n["word"] == "replaced":
            # CX-D61 (4), CX-D62 (3): as `superseded; by`, the edit is accepted when the successor names it in `replaces`
            bad = _unbacked_replacement(ident, n, now_all)
            if bad:
                findings.append(("approved-text-changed", "%s is approved and its tag was edited (%s) to *(%s)*, which is "
                                 "not allowed: %s" % (ident, now_all.get(ident, ("",))[0], _tag_inner(n), bad)))
        elif n["word"] == "approved" and n["text"] != h["text"]:
            where = now_all.get(ident, ("",))[0]
            if _is_revision(ident, h, n, superseded, head_g, grammar, today, consolidated):
                notices.append(("newly-revised", "%s (%s) is approved and was revised %s; check the diff" % (
                    ident, where, REVISED_RE.findall(n["detail"])[-1])))
            else:
                findings.append(("approved-text-changed", "%s is approved and its text was edited (%s); an approved "
                                 "decision changes only by a new decision that supersedes it, or, when it cites a "
                                 "superseded one, by a revision that adds 'revised <date>' to its tag" % (ident, where)))
        elif n["word"] == "approved":
            # CX-D31 (2): a tag-only edit is the tag at HEAD, or the rewrite of the grammar (CX-D60, whatever wrote it), with `modifies` or
            # `modified by` ids that the decisions they name back (CX-D26). Any other edit of the tag is refused.
            where = now_all.get(ident, ("",))[0]
            if _consolidation_tag_edit(ident, h, n, consolidated, now_all, head_g, grammar, today):
                # TC-D111 (1), TC-D113 (3): the only change is an id of a clause that a consolidation names, or the
                # `modified by` it adds, with `revised`
                notices.append(("newly-revised", "%s (%s) is approved and was revised %s; check the diff" % (
                    ident, where, REVISED_RE.findall(n["detail"])[-1])))
                continue
            if not _tag_edit_ok(h, n, head_g, grammar):
                findings.append(("approved-text-changed", "%s is approved and its tag was edited (%s) from *(%s)* to *(%s)*; "
                                 "an approved decision's tag changes only as `dq-design init` writes it, or "
                                 "by adding modifies or modified by, or by adding or removing rationale" % (ident, where, _tag_inner(h), _tag_inner(n))))
                continue
            added = _added_modifications(h, n, head_g, grammar)
            if not added:
                continue
            bad = _unbacked_modification(ident, added, now_all, grammar)
            if bad:
                findings.append(("approved-text-changed", "%s is approved and its tag was edited (%s) to add %s, which is "
                                 "not allowed: %s" % (ident, where, ", ".join("%s %s" % a for a in added), bad)))
            else:
                notices.append(("newly-modified", "%s (%s) is approved and now says %s; check the diff" % (
                    ident, where, "; ".join("%s %s" % a for a in added))))
    for ident, n in sorted(now.items()):
        h = head.get(ident)
        if n["word"] != "approved" or (h and h["word"] == "approved"):
            continue
        where = now_all.get(ident, ("?",))[0]
        notices.append(("newly-approved", "%s (%s) is now approved (was %s)" % (
            ident, where, h["word"] if h else "not in HEAD")))
    findings.extend(_archive_findings(head, now, now_all, head_arch, now_arch, seen, consolidated))
    return findings, notices
