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

from .. import git
from ..model.docs import parse_decisions
from ..model.impl import read_text_lines

# Findings that depend on the working tree against HEAD (or on today's date), never on the docs alone. They are not
# written to the baseline: a baseline entry would tolerate them for good.
EPHEMERAL = {
    "status-stale",
    "changes-stale",
    "approved-text-changed",
    "approved-removed",
    "approved-reopened",
    "approved-date-invalid",
    "approved-undated-new",
}
DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


def approval_guard(grammar, seen):
    """The approved decisions against HEAD. Returns (findings, notices), both lists of (kind, message).
    Findings: approved-text-changed (the text of an approved decision was edited: add a decision that supersedes it, or
    set the [approval] bypass_env variable to 1 when you mean to edit it), approved-removed, approved-reopened (approved
    back to proposed or untagged), approved-undated-new (a decision became approved with no date), approved-date-invalid
    (not a date, or in the future). Notices: newly-approved (proposed or new, now approved with a date), so that the
    person who commits sees every approval the change makes. Only files that differ from HEAD are compared."""
    findings, notices = [], []
    today = datetime.date.today()
    repo, docs, cfg = grammar.repo, grammar.docs, grammar.cfg

    def live(path):
        r = os.path.relpath(path, docs).replace("\\", "/")
        return r.endswith(".md") and r not in grammar.top_level and "/%s/" % cfg.history_dir not in "/" + r

    # Dates, in every live file.
    now_all = {}
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        if not live(path):
            continue
        for ident, d in parse_decisions(read_text_lines(path, errors="replace"), grammar).items():
            now_all[ident] = (grammar.rel(path), d)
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
    changed = git.run_git(repo, "diff", "HEAD", "--name-only", "--no-renames", "--", cfg.docs)
    if changed is None:
        return findings, notices
    new_files = git.run_git(repo, "ls-files", "--others", "--exclude-standard", "--", cfg.docs) or ""
    paths = sorted({p for p in (changed + "\n" + new_files).split("\n") if p.strip()})
    head, now = {}, {}
    for p in paths:
        full = os.path.join(repo, p)
        if not live(full):
            continue
        blob = git.run_git(repo, "show", "HEAD:" + p)
        if blob is not None:
            head.update(parse_decisions(blob.replace("\r\n", "\n").split("\n"), grammar))
        if os.path.exists(full):
            now.update(parse_decisions(read_text_lines(full, errors="replace"), grammar))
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
