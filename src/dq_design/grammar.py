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
"""Compiled regexes, status tables and paths built from a project's Config (TR-D17).

Replaces the module-level mutable globals previously configured separately in build_overview.py and impl_checks.py.
Every parser, check and renderer takes a Grammar instance instead of reading module globals.
"""
import os
import re
from collections import OrderedDict

from . import config, tag_grammar

TEST_LEAD = "test_"  # what the default test-name rule allows before the id (CS-D8)
# MI-D48 (1), (2): the archive file of a subsystem, next to its design.md, and the text that follows the tag on the stub of an
# archived decision. Fixed, like the status words (TC-D81): not a setting.
ARCHIVE_FILE = "archive.md"
RATIONALE_DIR = "rationale"  # MI-D52: `<subsystem folder>/rationale/<decision id>.md`, a fixed name (TC-D81)
STUB_TEXT = "Archived: see archive.md."


class Grammar:
    """Project root, effective Config, compiled doc/check regexes and canonical status maps."""

    def __init__(self, cfg=None, repo=None):
        cfg = cfg or config.default_config()
        self.cfg = cfg
        if repo is not None:
            self.repo = os.path.abspath(repo)
            self.docs = os.path.join(self.repo, *cfg.docs.split("/"))
            self.name = cfg.name or os.path.basename(self.repo) or self.repo
        else:
            self.repo = None
            self.docs = None
            self.name = cfg.name

        kd, kq, kr, ki = (cfg.letter(k) for k in config.KINDS)
        self.kd, self.kq, self.kr, self.ki = kd, kq, kr, ki
        self.md, self.mq, self.mi = "-" + kd, "-" + kq, "-" + ki  # "example-PC-D5" has "-D"

        p = cfg.prefix
        every = kd + kq + kr + ki

        # MI-D20: `<project>-<id>` names an id of a listed project (MC-D7). It is not one of this project's ids, so
        # every regex that reads an id starts with a lookbehind that refuses the project name and its hyphen.
        names = sorted(cfg.projects, key=lambda n: (-len(n), n))
        nf = "".join("(?<!%s-)" % re.escape(n) for n in names)
        self.foreign_re = re.compile(
            r"\b(%s)-((?:%s)-[%s]\d+|%s-[%s%s]\d+)\b" % (
                "|".join(re.escape(n) for n in names), p, every, re.escape(cfg.project_prefix), cfg.letter("change"),
                cfg.letter("goal"))
        ) if names else None

        # Files directly in docs/ not read as items: configured ones, README, and generated Markdown output.
        top = set(cfg.top_level_ignore) | {cfg.readme}
        if self.docs:
            md = os.path.relpath(os.path.join(self.repo, *cfg.markdown.split("/")), self.docs).replace("\\", "/")
            if not md.startswith(".."):
                top.add(md)
        self.top_level = top

        # Overview / design doc grammar
        self.row_re = re.compile(r"^\|\s*`(%s)-`\s*\|\s*(.*?)\s*\|\s*`([^`]+)`\s*\|" % p)
        self.item_re = re.compile(r"^\s*-\s+\*\*(%s)-([%s%s%s])(\d+)\*\*\s*(.*)$" % (p, kd, kq, kr))
        # The Summary line, the fields and the heading of an implementation item are read by item_grammar (MI-D44).
        self.id_any = re.compile(r"%s%s-[%s%s%s]\d+" % (nf, p, kd, kq, kr))
        self.copy_def_re = re.compile(r"^\*\*(%s)\*\*" % self.id_any.pattern)
        self.copy_item_head_re = re.compile(r"^((?:%s)-%s\d+)\b" % (p, ki))
        self.change_id_pat = r"%s%s-%s\d+" % (nf, re.escape(cfg.project_prefix), cfg.letter("change"))
        self.change_id_re = re.compile(self.change_id_pat)
        # CX-D47: a change and a goal are each one whole file, so a link to either has no `#<id>` anchor.
        self.whole_file_id_pat = r"%s%s-[%s%s]\d+" % (nf, re.escape(cfg.project_prefix), cfg.letter("change"), cfg.letter("goal"))
        self.whole_file_id_re = re.compile(self.whole_file_id_pat)
        self.goal_id_pat = r"%s%s-%s\d+" % (nf, re.escape(cfg.project_prefix), cfg.letter("goal"))  # MI-D21
        self.goal_re = re.compile(r"\b%s\b" % self.goal_id_pat)
        # OV-D22: an id is a link, but not the id at the start of a file name (<id>-<slug>.md). An id followed
        # by a hyphen and a word is only the prefix of a longer hyphenated name, so it stays text.
        self.id_link_re = re.compile(
            r"\b(?:%s(?:%s)-[%s%s%s%s]\d+|%s)(?![\w-])" % (nf, p, kd, kq, kr, ki, self.whole_file_id_pat))
        # MI-D31: `modifies XX-Dn[, XX-Dm]` and `modified by XX-Dn[, XX-Dm]` in a decision's tag.
        dec = r"%s-%s\d+" % (p, kd)
        # MI-D38: the ids are separated by `, ` or ` and `; the comma form of earlier releases is read too.
        sep = r"(?:\s*,\s*|\s+and\s+)"
        self.modifies_re = re.compile(r"\bmodifies\s+(%s(?:%s%s)*)" % (dec, sep, dec))
        self.modified_by_re = re.compile(r"\bmodified by\s+(%s(?:%s%s)*)" % (dec, sep, dec))
        self.supersedes_re = re.compile(r"\bsupersedes\s+(%s(?:%s%s)*)" % (dec, sep, dec))  # MI-D51 (1)
        self.decision_id_re = re.compile(dec)

        # Per kind letter: the counter of each status word and the words (TC-D81: fixed, so nothing is translated).
        self.tags_map, self.status_words = {}, {}
        for kind, letter in (("decision", kd), ("question", kq), ("research", kr)):
            self.tags_map[letter] = {word: config.COUNTERS[kind][role]
                                     for word, role in config.STATUS_DEFAULTS[kind].items()}
            self.status_words[letter] = cfg.status_words(kind)
        self.kind_name = {kd: "decision", kq: "question", kr: "research item"}

        # Cross-file, implementation, change, manual, source and approval-guard regexes
        self.id_re = re.compile(r"\b%s(%s)-([%s])(\d+)\b" % (nf, p, every))
        self.range_re = re.compile(
            r"\b%s(%s)-([%s])(\d+)\W{0,3}(?:\bto\b|\.\.)\W{0,3}(?:(%s)-([%s]))?(\d+)\b" % (nf, p, every, p, every))
        self.cov_row_re = re.compile(r"^\|\s*`(%s-%s\d+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|?\s*$" % (p, kd))
        self.def_re = re.compile(r"^\s*-\s+\*\*(%s-[%s%s%s]\d+)\*\*" % (p, kd, kq, kr))
        self.decision_fn_re = re.compile(
            cfg.test_name or r"^(?:%s)?(?P<prefix>%s)_%s(?P<number>\d+)_" % (TEST_LEAD, config.lower_regex(p), kd.lower()))
        self.test_prefix_re = re.compile(r"`?(\w+)\*")
        self.guard_item_re = re.compile(r"^\s*-\s+\*\*(%s-%s\d+)\*\*\s*(.*)$" % (p, kd))
        self._guard_word_re = re.compile(config.alt(cfg.status_words("decision")))
        self.item_head_re = re.compile(r"^### (%s-%s\d+)\b" % (p, ki))
        self.manual_id_re = re.compile(r"%s%s-[%s%s]\d+" % (nf, p, kd, ki))
        self.manual_path_re = re.compile(re.escape(cfg.manual_folder) + r"/[^\s),;]+")
        self.manual_covers_re = re.compile(r"<!--\s*%s:\s*(.*?)-->" % re.escape(cfg.covers_keyword), re.S)
        self.prefix_re = re.compile(r"\b%s\b" % p)

        self.change_re = re.compile(r"\b%s\b" % self.change_id_pat)
        # The Summary line, the fields and the heading of a change and a goal are read by change_grammar (MI-D43).

        self.source_ext = tuple(cfg.evidence_ext)
        ignored = "".join("|(^|/)%s/" % re.escape(d) for d in cfg.evidence_ignore_dirs)
        self.not_a_path = re.compile(r"[*<>()=:;$@|\[\]\\]|^-|^/|^\.\w+$|://|\s" + ignored)

        # Ratchet / baseline subjects
        pl, dl = config.lower_regex(p), kd.lower()
        self.subject_re = re.compile(
            r"\b%s%s-[%s%s%s%s]\d*\b" % (nf, p, kd, kq, kr, ki) +
            r"|\b%s-[%s%s]\d*\b" % (re.escape(cfg.project_prefix), cfg.letter("change"), cfg.letter("goal")) +
            r"|\b%s_%s\d+_\w+" % (pl, dl) +
            r"|[\w.{},/\\-]*[\w}]\.(?:md|rs|py|wit|txt|json|toml|yml|yaml)\b")
        self.location_re = re.compile(
            r"\s*\([\w./\-]+\.\w+:\d+\)" + "".join(r"|(?<=%s):\d+" % re.escape(e) for e in cfg.evidence_ext))
        self.subject_extra = {
            "layer-direction": re.compile(r"\b%s\b" % p),
            "prefix-layer": re.compile(r"\b%s\b" % p),  # CX-D10
        }

    def guard_tag(self, text):
        """(status word, the clauses after it as written, offset after the tag and the spaces that follow it) of the tag at
        the start of `text` (a decision's first line without its id), or None when it holds none or starts with no status
        word of a decision (MI-D62 (1): the tag is found by `tag_grammar.find_tag`)."""
        span = tag_grammar.find_tag(text)
        word = self._guard_word_re.match(span.inner) if span else None
        if word is None:
            return None
        return word.group(0), span.inner[word.end():], len(text) - len(text[span.end:].lstrip())

    def foreign_refs(self, text):
        """The ids of other projects a text names, as (project, id) pairs in order: `healthly-PS-D21` (MI-D20)."""
        return [(m.group(1), m.group(2)) for m in self.foreign_re.finditer(text)] if self.foreign_re else []

    def rel(self, path):
        return os.path.relpath(path, self.repo).replace("\\", "/")

    def rel_on_drive(self, path):
        """`rel` for a path the user chose, such as the --config file: None when it is on another Windows drive than
        the repository, where there is no relative path."""
        try:
            return self.rel(path)
        except ValueError:
            return None

    def expand(self, text):
        """The ids a text names, in order and without repeats; a range ('example-PC-I9 to example-PC-I17') stands for every id in it."""
        ids = []

        def rng(m):
            if m.group(4) and (m.group(4), m.group(5)) != (m.group(1), m.group(2)):
                return m.group(0)
            lo, hi = int(m.group(3)), int(m.group(6))
            if not lo <= hi < lo + 300:
                return m.group(0)
            ids.extend("%s-%s%d" % (m.group(1), m.group(2), n) for n in range(lo, hi + 1))
            return " "

        rest = self.range_re.sub(rng, text)
        ids.extend("%s-%s%s" % m.groups() for m in self.id_re.finditer(rest))
        return list(OrderedDict.fromkeys(ids))

    def expand_refs(self, text):
        """The ids a tag names; 'example-KC-D26 to example-KC-D33' stands for every decision from the first to the last."""
        refs = []
        m = re.search(r"(%s)-%s(\d+) to \1-%s(\d+)" % (self.cfg.prefix, self.kd, self.kd), text)
        if m:
            refs += ["%s-%s%d" % (m.group(1), self.kd, n) for n in range(int(m.group(2)), int(m.group(3)) + 1)]
            text = text.replace(m.group(0), "")
        return refs + self.id_any.findall(text)


_DEFAULT_GRAMMAR = None


def default_grammar():
    """A cached Grammar built from the default Config, for callers without a project root."""
    global _DEFAULT_GRAMMAR
    if _DEFAULT_GRAMMAR is None:
        _DEFAULT_GRAMMAR = Grammar(config.default_config())
    return _DEFAULT_GRAMMAR
