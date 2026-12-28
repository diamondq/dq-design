#!/usr/bin/env python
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
"""Self-tests of the design checks (dq_design.build_overview and dq_design.impl_checks).

Run:  python -m unittest discover -s tests   (unittest; the package needs markdown-it-py; about a minute)

A small fixture repository (a design, an implementation file, sources, a manual page and a git history) passes every
check. Each test then breaks it in one way and asserts that the check meant for that fault reports it. A second table (QUIET) holds harmless changes that must not be reported, which
pins what each check deliberately ignores. A check whose
regex or logic stops working fails here instead of going quiet. test_every_kind_has_a_test fails when impl_checks.py can
report a kind that no test breaks the fixture for, so a new check brings its test with it.
"""
import base64
import contextlib
import datetime
import hashlib
import html
import io
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import unittest
import urllib.parse
from unittest import mock
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
sys.path.insert(0, SRC)  # the fingerprint functions are tested directly, from this checkout
from dq_design import agent_hooks as agent_hooks_mod, agents as agents_mod_tests, config, initq as initq_mod, languages  # noqa: E402
from dq_design import notify as notify_mod, state as state_mod  # noqa: E402
from dq_design.checks.baseline import fingerprint, subjects  # noqa: E402
from dq_design.grammar import Grammar  # noqa: E402
from dq_design import tag_grammar as tag_grammar_mod  # noqa: E402
PY = sys.executable
# The package under test is run from this checkout, whatever is installed.
PKG_ENV = {"PYTHONPATH": SRC}
# The agent session that runs the tests must not leak into them: a subprocess that inherited its session id would write
# its `state` (for example `implement-worktrees`, set by `skill --implement --worktrees --root <this repo>`) into the
# session's own file in this repository's `design/state/`, and the run in progress would change flow. A test that needs
# a session sets the variables itself.
for _name in ("CLAUDE_CODE_SESSION_ID", "OPENCODE_SESSION_ID", "ANTIGRAVITY_CONVERSATION_ID",
              "ANTIGRAVITY_ROOT_CONVERSATION_ID", "DQ_DESIGN_SCOPE"):
    os.environ.pop(_name, None)

DES = "design/platform/example/design.md"
IMPL = "design/platform/example/implementation.md"
KX_DES = "design/kinds/example/design.md"
C1 = "design/changes/2026/P-C1-quiet-mode.md"
C2 = "design/changes/2026/P-C2-a-service-that-starts.md"
C3 = "design/changes/2026/P-C3-a-second-platform.md"

FIXTURE = {
    "design/README.md": """# Fixture docs

## K: Kinds

| Prefix | Name | Folder |
|---|---|---|
| `KX-` | Kinds example | `kinds/example/` |

## P: Platform

| Prefix | Name | Folder |
|---|---|---|
| `PX-` | Example | `platform/example/` |
| `PY-` | Other | `platform/other/` |
""",
    KX_DES: """# Kinds example

*Depends on:* nothing.
*Used by:* `PX`.

## Decisions

- **KX-D1** *(approved)* A kind exists.
""",
    "design/platform/other/design.md": """# Other

*Depends on:* `PX`.
*Used by:* nothing.

## Decisions

- **PY-D1** *(approved)* Another thing exists.
""",
    DES: """# Example

*Depends on:* `KX`.
*Used by:* `PY`.

## Decisions

- **PX-D1** *(approved)* The service starts and says so.
- **PX-D2** *(approved)* The service stops cleanly.
- **PX-D3** *(proposed)* A flag is spelled `--quiet`.

## Questions

- **PX-Q1** *(done; by PX-D2)* How does the service stop?
- **PX-Q2** *(todo)* Which port does it use?

## Research

- **PX-R1** *(done; findings research/PX-R1-ports.md)* Port survey, asked for by P-C1.
""",
    "design/platform/example/research/PX-R1-ports.md": "# PX-R1 Port survey\n",
    # Changes: one accepted for a subsystem, one done for the whole project, one open for a layer.
    C1: """# P-C1 Quiet mode

Summary: P-C1 Status: accepted Scope: PX Desc: The service can run without output.

- *Created:* 2026-12-01
- *Spawned:* `PX-D3`
- *Outcome:*

Someone asked for a quiet flag.

## Questions to settle when accepted

1. *(done; by PX-I2)* How is the service stopped?
""",
    C2: """# P-C2 A service that starts

Summary: P-C2 Status: done Scope: project Desc: There is a service at all.

- *Created:* 2026-12-01
- *Spawned:* `PX-D1`, `PX-I1`
- *Outcome:* The service starts (`PX-I1`).

## Questions to settle when accepted

None.
""",
    C3: """# P-C3 A second platform

Summary: P-C3 Status: open Scope: P Desc: The platform layer runs somewhere else too.

- *Created:* 2026-12-01
- *Spawned:*
- *Outcome:*

## Questions to settle when accepted

None.
""",
    IMPL: """# Example: implementation

*Subsystem `PX` (example). Design: `design.md`. Implementation item IDs are `PX-I<n>`.*

*Status:* in progress  (as of 2026-12-01)

## Seams

- *Needs:* nothing.
- *Offers:* `start`.

## Items

### PX-I1 Start

Summary: PX-I1 Status: done Blocked By: Desc: The service starts.

- *Covers:* `PX-D1`
- *Deliverables:*
  - Code: `core/src/start.rs`
  - Unit tests: `core/tests/px_i1.rs` (`px_d1_*`)
  - Api: rustdoc.
  - End-to-end: none, pure logic.
  - Manual: `manual/start.md`
- *Done when:*
  - It starts.
- *Implementation Item Dependencies:*
- *Evidence:* `core/src/start.rs`, `core/tests/px_i1.rs` (1 test).

### PX-I2 Stop

Summary: PX-I2 Status: todo Blocked By: Desc: The service stops.

- *Covers:* `PX-D2`
- *Deliverables:*
  - Code: `core/src/stop.rs`
  - Unit tests: `core/tests/px_i2.rs` (`px_d2_*`)
  - Api: rustdoc.
  - End-to-end: none, pure logic.
  - Manual: none: internal
- *Done when:*
  - It stops.
- *Implementation Item Dependencies:* `PX-I1`
- *Evidence:*

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `PX-D1` | `PX-I1` | `px_d1_*` |
| `PX-D2` | `PX-I2` | `px_d2_*` |
| `PX-D3` | none | no code: spelling, proposed |
""",
    "core/src/start.rs": "// PX-D1\npub fn start() {}\n",
    "core/tests/px_i1.rs": "// PX-D1\n#[test]\nfn px_d1_starts() {}\n",
    "manual/start.md": "<!-- covers: PX-I1 -->\n# Start\n",
}

D3_SUPERSEDED = (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(superseded; by PX-D1)*")
# CX-D35: PX-D3 superseded and archived, so that `decision-unarchived` has nothing to report.
D3_ARCHIVED = [D3_SUPERSEDED, (DES, "A flag is spelled `--quiet`.\n", "Archived: see archive.md.\n"),
               ("design/platform/example/archive.md", None,
                "# Archive\n\n## PX-D3\n\n- **PX-D3** *(superseded; by PX-D1)* A flag is spelled `--quiet`.\n")]


def gap(text):
    """An edit that gives PX-I2 a Known gaps line."""
    return (IMPL, "- *Implementation Item Dependencies:* `PX-I1`\n- *Evidence:*\n",
            "- *Implementation Item Dependencies:* `PX-I1`\n- *Evidence:*\n- *Known gaps:* %s\n" % text)


READING_LIST = "## Reading list\n\nThe decisions an implementer must read: `PX-D1`, `PX-D3`.\n\n## Seams"
BOTH = "The service stops cleanly."

NO_CODE_ON = ("dq-design.toml", None, "schema = 1\n\n[checks]\nno_code_reason = true\n")
MODIFICATIONS_ON = ("dq-design.toml", None, "schema = 1\n\n[checks]\nmodifications = true\n")

def goal(number, status, needs, excludes="", done_when="It works.", created="2026-12-01", name=None):
    """An edit that creates one goal file (MI-D22)."""
    ident = "P-G%d" % number
    lines = ["# %s Goal" % ident, "", "Summary: %s Status: %s Desc: An outcome." % (ident, status), "",
             "- *Created:* %s" % created, "- *Needs:* %s" % needs, "- *Excludes:* %s" % excludes,
             "- *Done when:* %s" % done_when, "- *Outcome:*" + (" It was met." if status in ("done", "dropped") else ""), ""]
    return ("design/goals/%s" % (name or "%s-goal.md" % ident), None, "\n".join(lines))


DEFERRED_Q = (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(deferred)*")

# kinds -> edits that must make them appear. An edit is (path, old, new); old must occur exactly once. ("CRLF") rewrites
# the file with CRLF line endings; old None creates the file.
# CX-D20: a second project, a copy of the fixture in the folder `other`, listed in [projects] with that path.
OTHER_PROJECT = [("dq-design.toml", None, 'schema = 1\n[projects.other]\npath = "other"\n')] + [
    ("other/" + path, None, text) for path, text in FIXTURE.items()]

CASES = {
    "coverage-missing": [(IMPL, "| `PX-D3` | none | no code: spelling, proposed |\n", "")],
    "coverage-unknown": [(IMPL, "| `PX-D3` | none |", "| `PX-D77` | none | x |\n| `PX-D3` | none |")],
    "coverage-unknown-item": [(IMPL, "| `PX-D3` | none | no code", "| `PX-D3` | `PX-I77` | no code")],
    "coverage-row": [(IMPL, "| `PX-D3` | none | no code", "| `PX-D3` | soon | no code")],
    "coverage-repeated": [(IMPL, "| `PX-D3` | none | no code", "| `PX-D3` | none | no code: a |\n| `PX-D3` | none | no code")],
    # off by default: the case switches the group on in dq-design.toml
    "coverage-none-reason": [NO_CODE_ON, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |",
                                          "| `PX-D3` | none | spelling, proposed |")],
    "coverage-none-reason#empty": [NO_CODE_ON, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |",
                                                "| `PX-D3` | none | no code: |")],
    "coverage-none-reason#bare": [NO_CODE_ON, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |",
                                               "| `PX-D3` | none |  |")],
    "modifies-mismatch": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; modifies PX-D1)*")],
    "supersedes-mismatch": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; supersedes PX-D1)*")],  # CX-D38
    "modifies-mismatch#unknown": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; modifies PX-D77)*")],
    # off by default: the case switches the group on in dq-design.toml
    "modification-untagged": [MODIFICATIONS_ON, (DES, "A flag is spelled `--quiet`.", "A flag is spelled `--quiet`. It extends PX-D1.")],
    "coverage-mismatch": [(IMPL, "| `PX-D2` | `PX-I2` |", "| `PX-D2` | `PX-I1` |")],
    "coverage-tests": [(IMPL, "| `PX-D1` | `PX-I1` | `px_d1_*` |", "| `PX-D1` | `PX-I1` | `px_d9_*` |")],
    "covers-unknown": [(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2`, `PX-D88`")],
    "covers-superseded": [D3_SUPERSEDED, (IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2`, `PX-D3`")],
    "done-covers-proposed": [(IMPL, "- *Covers:* `PX-D1`", "- *Covers:* `PX-D1`, `PX-D3`")],
    "item-summary": [(IMPL, "Summary: PX-I2 Status: todo", "Summary: PX-I9 Status: todo")],
    "item-evidence": [(IMPL, "- *Evidence:* `core/src/start.rs`, `core/tests/px_i1.rs` (1 test).", "- *Evidence:*")],
    "evidence-missing-path": [(IMPL, "- *Evidence:* `core/src/start.rs`,", "- *Evidence:* `core/src/nope.rs`,")],
    "deliverable-missing-path": [(IMPL, "  - Code: `core/src/start.rs`", "  - Code: `core/src/nope.rs`")],
    "item-deviations": [(IMPL, "## Coverage", "## Deviations\n\nNone.\n\n## Coverage")],
    "item-manual": [(IMPL, "  - Manual: none: internal\n- *Done when:*\n  - It stops.", "- *Done when:*\n  - It stops.")],
    "item-manual#page": [(IMPL, "  - Manual: `manual/start.md`", "  - Manual: `manual/missing.md`")],
    "depends-unknown": [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Implementation Item Dependencies:* `PX-I55`")],
    "depends-unfinished": [(IMPL, "Summary: PX-I1 Status: done", "Summary: PX-I1 Status: todo")],
    "depends-wrong-kind": [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Implementation Item Dependencies:* `PX-D1`")],
    "builds-on-unknown": [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`",
                           "- *Implementation Item Dependencies:* `PX-I1`\n- *Builds On:* `PX-D99`")],
    "builds-on-retired": [D3_SUPERSEDED, (IMPL, "- *Implementation Item Dependencies:* `PX-I1`",
                                          "- *Implementation Item Dependencies:* `PX-I1`\n- *Builds On:* `PX-D3`")],
    "depends-cycle": [(IMPL, "- *Implementation Item Dependencies:*\n- *Evidence:* `core/src/start.rs`",
                       "- *Implementation Item Dependencies:* `PX-I2`\n- *Evidence:* `core/src/start.rs`")],
    # CX-D34, MI-D44: each way an item breaks the grammar is one finding of `item-malformed`.
    "item-malformed": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: wip Blocked By: Desc")],
    "item-malformed#spacing": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2  Status: todo Blocked By: Desc")],
    "item-malformed#blocked": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: Desc")],
    "item-malformed#blocked by": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: todo Blocked By: PX-I1 Desc")],
    "item-malformed#field": [(IMPL, "- *Evidence:*\n\n## Coverage", "- *Evidence:*\n- *Mood:* fine\n\n## Coverage")],
    "item-malformed#twice": [(IMPL, "- *Evidence:*\n\n## Coverage", "- *Evidence:*\n- *Evidence:* `x`\n\n## Coverage")],
    "item-malformed#looks like a field": [(IMPL, "- *Evidence:*\n\n## Coverage", "- *Evidence:*\n- *Known gaps*: none\n\n## Coverage")],
    "item-malformed#none": [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Implementation Item Dependencies:* none")],
    "item-malformed#covers": [(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2` (the stop")],
    "item-malformed#heading": [(IMPL, "### PX-I2 Stop", "### PX-I2")],
    "item-malformed#stray": [(IMPL, "## Seams", "Summary: PX-I7 Status: todo Blocked By: Desc: Stray.\n\n## Seams")],
    "blocked-by-finished": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-I1 Desc")],
    "blocked-by-unknown": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-I66 Desc")],
    # CX-D29: the tag `blocked; by` of a decision, a question, a research topic and a change.
    "blocked-by-unknown#tag": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-I66)*")],
    "blocked-by-unknown#change": [(C3, "Status: open", "Status: blocked; by PX-D66")],
    "blocked-by-finished#tag": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-I1)*")],
    "blocked-by-finished#change": [(C3, "Status: open", "Status: blocked; by PX-I1")],
    "blocked-by-deferred": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(deferred)*"),
                            (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked; by PX-D3)*")],
    "blocked-by-deferred#item": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(deferred)*"),
                                 (IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-D3 Desc")],
    "blocked-by-self": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked; by PX-Q2)*")],
    "blocked-by-self#item": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-I2 Desc")],
    "blocked-by-cycle": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-Q2)*"),
                         (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked; by PX-D3)*")],
    "blocked-by-cycle#item": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-I2)*"),
                              (IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-D3 Desc")],
    "header-status": [(IMPL, "*Status:* in progress", "*Status:* done")],
    "gap-untracked": [gap("an unfinished stand-in")],
    "gap-target-unknown": [gap("an unfinished stand-in [tracked: PX-I44]")],
    "gap-target-finished": [gap("an unfinished stand-in [tracked: PX-I1]")],
    "gap-target-self": [gap("an unfinished stand-in [tracked: PX-I2]")],
    "dangling-ref": [(DES, BOTH, BOTH + " (see PX-D99).")],
    "cites-superseded": [D3_SUPERSEDED, (DES, BOTH, "The service stops cleanly, like PX-D3 says.")],
    "cites-closed": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(dropped)*"), (DES, BOTH, "The service stops cleanly, see PX-Q2.")],
    "reading-list-unsupported": [(IMPL, "## Seams", READING_LIST)],
    "depends-on-items-renamed": [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Depends on items:* `PX-I1`")],
    # CX-D30 (1): one case per fault of the tag (the probe of P-C86).
    "tag-malformed": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(open)*")],
    "tag-malformed#word of another kind": [(DES, "**PX-R1** *(done;", "**PX-R1** *(settled;")],
    "tag-malformed#detail on a bare word": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(todo asap)*")],
    "tag-malformed#glued word": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(todo-ish)*")],
    "tag-malformed#missing clause": [(DES, "**PX-Q1** *(done; by PX-D2)*", "**PX-Q1** *(done)*")],
    "tag-malformed#superseded no id": [D3_SUPERSEDED, (DES, "*(superseded; by PX-D1)*", "*(superseded)*")],
    "tag-malformed#clause on the wrong word": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; by PX-D1)*")],
    "tag-malformed#decision clause on a question": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(todo; settles PX-Q1)*")],
    "tag-malformed#clause twice": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; see PX-D1; see PX-D2)*")],
    "tag-malformed#id of the wrong kind": [D3_SUPERSEDED, (DES, "*(superseded; by PX-D1)*", "*(superseded; by PX-Q2)*")],
    "tag-malformed#question for a decision": [(DES, "(done; by PX-D2)", "(done; by PX-D2, PX-Q2)")],
    "tag-malformed#bad date": [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved; revised 2026-13-45)*")],
    "tag-malformed#range of numbers": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; settles P-C1 questions 1 to 3)*")],
    "tag-malformed#date after approved": [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved 2026-12-01)*")],
    "tag-malformed#done research no path": [(DES, "*(done; findings research/PX-R1-ports.md)*", "*(done)*")],
    "tag-malformed#old spelling settled by": [(DES, "(done; by PX-D2)", "(settled by PX-D2)")],
    "tag-malformed#old spelling deferred until": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(deferred until PX-Q1)*")],
    "tag-malformed#old clause until": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(deferred; until PX-Q1)*")],
    "tag-malformed#second tag": [(DES, "**PX-Q2** *(todo)* Which", "**PX-Q2** *(todo)* *(dropped)* Which")],
    "tag-malformed#second tag in parentheses": [(DES, "**PX-Q2** *(todo)* Which", "**PX-Q2** *(todo)* (dropped) Which")],
    # CX-D30 (2): a bullet that looks like an item and is not read as one.
    "item-line-malformed": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2**")],
    "item-line-malformed#lower case": [(DES, "**PX-Q2** *(todo)*", "**px-q2** *(todo)*")],
    "item-line-malformed#not bold": [(DES, "- **PX-Q2** *(todo)*", "- PX-Q2 *(todo)*")],
    "item-line-malformed#star bullet": [(DES, "- **PX-Q2** *(todo)*", "* **PX-Q2** *(todo)*")],
    "item-line-malformed#colon": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2:** *(todo)*")],
    "item-line-malformed#two spaces": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2**  *(todo)*")],
    "item-line-malformed#no text": [(DES, "*(todo)* Which port does it use?", "*(todo)*")],
    "settled-superseded": [D3_SUPERSEDED, (DES, "(done; by PX-D2)", "(done; by PX-D3)")],
    "settled-unapproved": [(DES, "(done; by PX-D2)", "(done; by PX-D3)")],
    "open-proposed-stale": [(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(todo; proposed by PX-D2)*")],
    "manual-no-covers": [("manual/start.md", "<!-- covers: PX-I1 -->\n", "")],
    "manual-covers-missing": [("manual/start.md", "covers: PX-I1", "covers: PX-I2")],
    "manual-early": [("manual/start.md", "covers: PX-I1", "covers: PX-I1, PX-I2")],
    "manual-stub": [("manual/start.md", "# Start", "<!-- stub -->\n# Start")],
    "manual-covers-unknown": [("manual/start.md", "covers: PX-I1", "covers: PX-I1, PX-I9")],
    "folder-unlisted": [("design/platform/ghost/design.md", None, "# Ghost\n")],
    "prefix-layer": [("design/README.md", "| `PY-` | Other | `platform/other/` |",
                      "| `PY-` | Other | `platform/other/` |\n| `ZZ-` | Mismatched | `platform/mismatched/` |"),
                     ("design/platform/mismatched/design.md", None, "# Mismatched\n")],
    # The README's structure (CX-D16).
    "readme-no-layer": [("design/README.md", "## K: Kinds", "## Kinds"), ("design/README.md", "## P: Platform", "## Platform")],
    "readme-layer-heading": [("design/README.md", "## P: Platform", "## Platform")],
    "readme-layer-duplicate": [("design/README.md", "## P: Platform", "## K: Platform")],
    "readme-row-duplicate": [("design/README.md", "| `PY-` | Other | `platform/other/` |",
                              "| `PY-` | Other | `platform/other/` |\n| `PY-` | Again | `platform/again/` |")],
    "readme-row-duplicate#folder": [("design/README.md", "| `PY-` | Other | `platform/other/` |",
                                     "| `PY-` | Other | `platform/other/` |\n| `PZ-` | Same | `platform/other/` |")],
    "readme-row-malformed": [("design/README.md", "| `PY-` | Other | `platform/other/` |",
                              "| `PY-` | Other | `platform/other/` |\n| PZ | Bad | `platform/bad/` |")],
    "readme-row-malformed#two cells": [("design/README.md", "| `PY-` | Other | `platform/other/` |",
                                        "| `PY-` | Other | `platform/other/` |\n| `PZ-` | No folder |")],
    "readme-row-before-layer": [("design/README.md", "## K: Kinds", "| `PQ-` | Early | `kinds/early/` |\n\n## K: Kinds")],
    "readme-folder-missing": [("design/README.md", "`platform/other/` |", "`platform/nowhere/` |")],
    "id-gap": [(DES, "## Research", "- **PX-D5** *(proposed)* Another flag.\n\n## Research")],
    "line-endings": [(DES, "CRLF")],
    "status-stale": [("design/STATUS.md", "# repo design status", "# repo design status\n\nstale")],
    "id-unknown-prefix": [("manual/start.md", "# Start", "# Start\nSee ZZ-D9.")],
    "project-id-unresolved": OTHER_PROJECT + [("manual/start.md", "# Start", "# Start\nSee other-PX-D77.")],
    "project-id-misplaced": [("dq-design.toml", None, "schema = 1\n[projects.acme]\n"),
                             (IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2`, `acme-PX-D88`")],
    "local-config-tracked": [("dq-design.toml", None, "schema = 1\n"), ("dq-design.local.toml", None, "schema = 1\n"),
                             ("$git", "add", "dq-design.local.toml")],
    "notify-url-committed": [("dq-design.toml", None, 'schema = 1\n[notify]\nurls = ["json://token@localhost"]\n')],
    "layer-direction": [(KX_DES, "*Depends on:* nothing.", "*Depends on:* `PX`.")],
    "id-unreserved": [("dq-design.toml", None, "schema = 1\n[ids]\nenabled = true\n"),  # TC-D116: on, no reservation
                      (DES, "- **PX-D3** *(proposed)* A flag is spelled `--quiet`.\n",
                       "- **PX-D3** *(proposed)* A flag is spelled `--quiet`.\n- **PX-D9** *(proposed)* By hand.\n")],
    # CX-D52: the fixture records are untitled, so switching the group on makes the first; the second titles one too long.
    "title-missing": [("dq-design.toml", None, "schema = 1\n[checks]\ntitles = true\n")],
    "title-too-long": [("dq-design.toml", None, "schema = 1\n[checks]\ntitles = true\n"),
                       (DES, "- **PX-D3** *(proposed)* A flag", "- **PX-D3** *(proposed)* **" + "t" * 80 + ".** A flag")],
    "done-open-question": [(DES, "The service starts and says so.","The service starts and says so, once PX-Q2 is answered.")],
    "source-unknown-ref": [("core/src/start.rs", "// PX-D1", "// PX-D1 and PX-D99")],
    "source-superseded-ref": [D3_SUPERSEDED, ("core/src/start.rs", "// PX-D1", "// PX-D1 and PX-D3")],
    "test-not-a-test": [("core/tests/px_i1.rs", "#[test]", "fn px_d1_helper() {}\n\n#[test]")],
    "test-ignored": [("core/tests/px_i1.rs", "#[test]", "#[test]\n#[ignore]\nfn px_d1_ign() {}\n\n#[test]")],
    "approved-text-changed": [(DES, "The service starts and says so.", "The service starts and maybe says so.")],
    "approved-removed": [(DES, "- **PX-D2** *(approved)* The service stops cleanly.\n", "")],
    "approved-reopened": [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(proposed)*")],
    "approval-git-error": [(".git/HEAD", None, "0000000000000000000000000000000000000000\n")],
    "change-summary": [(C1, "Summary: P-C1 Status", "Summary: P-C2 Status")],
    "change-summary#twice": [(C1, "- *Outcome:*", "Summary: P-C1 Status: open Scope: PX Desc: Again.\n- *Outcome:*")],
    "change-summary#heading": [("design/changes/2026/P-C9-no-heading.md", None, "# Not a change\n")],
    "change-scope": [(C1, "Scope: PX", "Scope: ZZ")],
    # The change file's name and folders against its record (MI-D15, MI-D16).
    "change-file-name": [("design/changes/2026/P-C4Quiet.md", None, FIXTURE[C3].replace("P-C3", "P-C4"))],
    "change-file-name#slug": [("design/changes/2026/P-C4-Quiet.md", None, FIXTURE[C3].replace("P-C3", "P-C4"))],
    "change-created": [("design/changes/2026/P-C4-quiet-mode.md", None,
                        FIXTURE[C3].replace("P-C3", "P-C4").replace("- *Created:* 2026-12-01\n", ""))],
    "change-created#year": [("design/changes/2025/P-C4-quiet-mode.md", None, FIXTURE[C3].replace("P-C3", "P-C4"))],
    "change-source": [("design/changes/2026/jira/P-C4-quiet-mode.md", None, FIXTURE[C3].replace("P-C3", "P-C4"))],
    "changes-stale": [("design/changes.md", "# repo changes", "# repo changes\n\nstale")],
    # The index shows each Created date, so a changed one is stale too (unlike STATUS.md's dates).
    "changes-stale#created": [(C1, "- *Created:* 2026-12-01", "- *Created:* 2026-12-02")],
    "change-unfinished": [(C1, "Status: accepted", "Status: done"), (C1, "- *Outcome:*\n", "- *Outcome:* Quiet.\n")],
    "change-nothing-spawned": [(C1, "- *Spawned:* `PX-D3`", "- *Spawned:*")],
    "change-nothing-spawned#done": [(C2, "- *Spawned:* `PX-D1`, `PX-I1`", "- *Spawned:*")],
    # The questions of a change (CX-D15).
    "change-questions-missing": [(C3, "\n## Questions to settle when accepted\n\nNone.\n", "")],
    "change-question-untagged": [(C1, "1. *(done; by PX-I2)* How", "1. How")],
    "change-question-untagged#done": [(C2, "None.", "1. How does it start?")],
    "change-question-ref": [(C1, "done; by PX-I2", "done; by PX-D99")],
    "change-question-ref#superseded": [D3_SUPERSEDED, (C1, "done; by PX-I2", "done; by PX-D3")],
    "change-question-ref#done-proposed": [(C2, "None.", "1. *(done; by PX-D3)* How does it start?")],
    "change-question-ref#done-item": [(C2, "None.", "1. *(done; by PX-I2)* How does it start?")],
    "change-question-ref#done-question": [(C2, "None.", "1. *(done; by PX-Q2)* How does it start?")],
    "change-question-ref#open": [(C3, "None.", "1. *(done; by PX-D99)* Which one?")],
    "change-outcome": [(C2,"- *Outcome:* The service starts (`PX-I1`).", "- *Outcome:*")],
    # CX-D33: a change or a goal that breaks the grammar of MI-D43, and a superseded change that names no other change.
    "change-malformed": [(C3, "Status: open", "Status: superseded; by P-C3")],
    "change-malformed#old": [(C3, "Status: open", "Status: deferred until PX-I2")],
    "change-malformed#by nothing": [(C3, "Status: open", "Status: superseded; by P-C99"), (C3, "- *Outcome:*", "- *Outcome:* Gone.")],
    "change-malformed#by a decision": [(C3, "Status: open", "Status: superseded; by PX-D1")],
    "change-malformed#spacing": [(C3, "Status: open Scope", "Status:  open Scope")],
    "change-malformed#field": [(C3, "- *Outcome:*", "- *Outcome:*\n- *Mood:* fine")],
    "change-malformed#twice": [(C3, "- *Outcome:*", "- *Created:* 2026-12-02\n- *Outcome:*")],
    "change-malformed#spawned": [(C3, "- *Spawned:*", "- *Spawned:* PX-I1 to PX-I2")],
    "change-malformed#looks like a field": [(C3, "- *Outcome:*", "- *Outcome*: nothing yet")],
    "change-malformed#heading": [(C3, "# P-C3 A second platform", "# P-C3")],
    "change-malformed#summary": [(C3, "Summary: P-C3", "summary: P-C3")],
    "change-malformed#superseded outcome": [(C1, "Status: accepted", "Status: superseded; by P-C3")],
    "goal-malformed": [goal(1, "planned", "`PX-I2`"), ("design/goals/P-G1-goal.md", "Status: planned", "Status: wip")],
    "goal-malformed#blocked": [goal(1, "planned", "`PX-I2`"), ("design/goals/P-G1-goal.md", "Status: planned", "Status: blocked; by P-C3")],
    "goal-malformed#field": [goal(1, "planned", "`PX-I2`"), ("design/goals/P-G1-goal.md", "- *Needs:*", "- *Spawned:* P-C3\n- *Needs:*")],
    "goal-malformed#outcome": [goal(1, "dropped", "`PX-I2`"), ("design/goals/P-G1-goal.md", "- *Outcome:* It was met.", "- *Outcome:*")],
    "goal-malformed#spacing": [goal(1, "planned", "`PX-I2`"), ("design/goals/P-G1-goal.md", "Status: planned Desc", "Status: planned  Desc")],
    # Research findings files: named and headed after the topic, and present when the topic is done.
    "research-file-missing": [(DES, "*(done; findings research/PX-R1-ports.md)*", "*(done; findings research/PX-R1-nope.md)*")],
    "research-file-name": [("design/platform/example/research/other.md", None, "# PX-R1 Port survey\n"),
                           (DES, "*(done; findings research/PX-R1-ports.md)*", "*(done; findings research/other.md)*")],
    "research-file-name#heading": [("design/platform/example/research/PX-R1-other.md", None, "# Not the id\n"),
                                   (DES, "*(done; findings research/PX-R1-ports.md)*", "*(done; findings research/PX-R1-other.md)*")],
    "dangling-ref#change": [(DES, BOTH, BOTH + " (see P-C9).")],
    "id-gap#change": [("design/changes/2026/P-C5-a-second-platform.md", None, FIXTURE[C3].replace("P-C3", "P-C5"))],
    # Goals (CX-D22).
    "goal-summary": [("design/goals/P-G1-goal.md", None, "# Not a goal\n")],
    "goal-summary#other": [goal(1, "planned", "`PX-I2`"),
                           ("design/goals/P-G1-goal.md", "Summary: P-G1", "Summary: P-G2")],
    "goal-file-name": [goal(1, "planned", "`PX-I2`", name="first.md")],
    "goal-file-name#folder": [goal(1, "planned", "`PX-I2`", name="2026/P-G1-goal.md")],
    "goal-created": [goal(1, "planned", "`PX-I2`", created="soon")],
    "goal-incomplete": [goal(1, "active", "")],
    "goal-incomplete#done when": [goal(1, "active", "`PX-I2`", done_when="")],
    "goal-cycle": [goal(1, "planned", "`P-G2`"), goal(2, "planned", "`P-G1`")],
    "goal-excluded-needed": [goal(1, "planned", "`PX-I2`", excludes="`PX-I1`")],
    "goal-needs-deferred": [DEFERRED_Q, goal(1, "active", "`PX-Q2`")],
    "goal-needs-dead": [(C3, "Status: open", "Status: rejected"), goal(1, "active", "`P-C3`")],
    "goal-done-unfinished": [goal(1, "done", "`PX-I2`")],
    "dangling-ref#goal": [goal(1, "planned", "`P-G9`")],
    "id-gap#goal": [goal(2, "planned", "`PX-I2`")],
    "goals-stale": [goal(1, "planned", "`PX-I2`")],
}

# Harmless changes that every check must let through: each case must leave the strict run clean. They pin the exemptions
# (what a check deliberately ignores), so that tightening a regex cannot start flagging them.
EVIDENCE = "- *Evidence:* `core/src/start.rs`, `core/tests/px_i1.rs` (1 test)."
QUIET = {
    # The no-code reason check: the forms healthly writes pass, and the check is silent while it is off.
    "no-code reason: a qualifier between 'no code' and the colon is fine": [
        NO_CODE_ON, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |",
                     "| `PX-D3` | none | No code in `PX`: spelling, proposed |")],
    "no-code reason: a row that names an item needs none": [
        NO_CODE_ON, (IMPL, "| `PX-D2` | `PX-I2` |", "| `PX-D2` | `PX-I2` |")],
    "no-code reason: off by default, a bare 'none' passes": [
        (IMPL, "| `PX-D3` | none | no code: spelling, proposed |", "| `PX-D3` | none | spelling, proposed |")],
    # CX-D29: false positives of the checks of `blocked by`.
    "blocked-by: an unfinished blocker of a tag and a change is no finding": [
        (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-I2)*"), (C3, "Status: open", "Status: blocked; by PX-Q2")],
    "blocked-by: a chain that is not a cycle is no finding": [
        (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-Q2)*"),
        (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked; by PX-I2)*"), (C3, "Status: open", "Status: blocked; by PX-D3")],
    # The path check: what is a file of the repository, and what is not.
    "paths: a bare name, a partial path, a brace set and a folder of the repo all exist": [
        (IMPL, EVIDENCE, "- *Evidence:* `start.rs`, `src/start.rs`, `tests/px_i1.rs`, `core/{src/start,tests/px_i1}.rs`, "
                         "`design/platform/example/`.")],
    "paths: a pattern, a type path, a command, a flag and a bare extension are not paths": [
        (IMPL, EVIDENCE, "- *Evidence:* `core/src/start.rs`; tests `px_d1_*`, `Start::go`, `cargo test --locked`, `--quiet`, "
                         "the `.rs` files.")],
    "paths: an OS path, build output and a bare runtime folder are not repository files": [
        (IMPL, EVIDENCE, "- *Evidence:* `core/src/start.rs` reads `/proc/mounts` and `/etc/machine-id`, writes `cache/` "
                         "and `target/out.zip`, and `wit/target/x.zip`.")],
    "paths: a Deliverables line may name an OS path": [
        (IMPL, "  - Code: `core/src/start.rs`", "  - Code: `core/src/start.rs`, which reads `/etc/machine-id`")],
    "paths: an Evidence that is only a test run names no file and is fine": [
        (IMPL, EVIDENCE, "- *Evidence:* `cargo test` and `cargo clippy --all-targets -- -D warnings` pass on Windows (2026-12-01).")],
    "paths: a path in the Evidence of an item that is not done is not checked": [
        (IMPL, "- *Evidence:*\n\n## Coverage", "- *Evidence:* `core/src/stop.rs` is planned.\n\n## Coverage")],
    # Exemptions of other checks.
    "a sentence about a replaced decision may cite it": [
        *D3_ARCHIVED, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |\n", ""),
        (DES, "Which port does it use?", "Which port does it use? (PX-D3 was replaced by PX-D1.)")],
    "a test ignored with a reason": [
        ("core/tests/px_i1.rs", "#[test]", "#[test]\n#[ignore = \"needs root\"]\nfn px_d1_root() {}\n\n#[test]")],
    "an async test attribute makes a test": [
        ("core/tests/px_i1.rs", "#[test]", "#[tokio::test]\nasync fn px_d1_async() {}\n\n#[test]")],
    "a proposed decision may be cited in code": [("core/src/start.rs", "// PX-D1", "// PX-D1, PX-D3")],
    "a known gap that is accepted with a reason": [gap("an unfinished stand-in [accepted: nobody will close it]")],
    "a known gap tracked by an open question": [gap("an unfinished stand-in [tracked: PX-Q2]")],
    # Goals (CX-D22).
    "a planned goal may be empty, and may need deferred work": [
        DEFERRED_Q, goal(1, "planned", "", done_when=""), goal(2, "planned", "`PX-Q2`")],
    "an active goal with Needs and Done when": [goal(1, "active", "`PX-I2`")],
    "a done goal whose work is finished": [goal(1, "done", "`PX-I1`")],
    "a goal may need another goal": [goal(1, "active", "`P-G2`"), goal(2, "planned", "`PX-I2`")],
    "an excluded choice is no finding": [goal(1, "active", "`PX-I1`, `PX-I2`", excludes="`PX-I2`")],
    "a dropped goal is not checked for what it needs": [goal(1, "dropped", "`PX-I2`", excludes="`PX-I1`")],
    "an example goal id outside a goal file is not resolved": [
        ("manual/start.md", "# Start", "# Start\nA goal is written P-G7.")],
    # Changes.
    "a change folded into another change": [(C3, "Status: open", "Status: superseded; by P-C1"),
                                            (C3, "- *Outcome:*", "- *Outcome:* Folded into P-C1.")],
    "a change deferred until an open question": [(C3, "Status: open", "Status: deferred")],
    "a rejected change with an outcome": [(C1, "Status: accepted", "Status: rejected"),
                                         (C1, "- *Outcome:*\n", "- *Outcome:* Nobody needs it.\n")],
    "a done change whose decision was superseded is finished": [
        *D3_ARCHIVED, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |\n", ""),
        (C1, "Status: accepted", "Status: done"), (C1, "- *Outcome:*\n", "- *Outcome:* Replaced by `PX-D1`.\n"),
        (C1, "done; by PX-I2", "done; by PX-I1")],
    "an open change may leave a question untagged": [(C3, "None.", "1. Which one?")],
    "an accepted change may name an item or a question in any state": [
        (C1, "1. *(done; by PX-I2)* How is the service stopped?",
         "1. *(done; by PX-I1)* How is it started?\n2. *(done; by PX-Q2, PX-D3)* Which port?")],
    "a done change may name an approved decision, a done item and a settled question": [
        (C2, "None.", "1. *(done; by `PX-D1`)* A?\n2. *(done; by PX-I1)* B?\n3. *(done; by PX-Q1)* C?")],
    "a done change with no questions says None": [(C2, "None.", "None.")],
    "a README in the changes folder is not a change": [("design/changes/README.md", None, "# Changes\n\nSee P-C1.\n")],
    "a change imported from a tracker names it in Source": [
        ("design/changes/2026/jira/P-C4-quiet-mode.md", None,
         FIXTURE[C3].replace("P-C3", "P-C4").replace("- *Created:*", "- *Source:* jira:APP-1\n- *Created:*"))],
    # CX-D30 (1), (6): a parenthesis later in the text is no second tag, and what the text says is not checked.
    "a parenthesis later in the text is no second tag": [
        (DES, "Which port does it use?", "Which port (the default) does it use? *(open)* is only text here.")],
    "a bullet that cites an id in code or text is no item line": [
        (DES, "- **PX-Q2** *(todo)* Which port does it use?\n",
         "- **PX-Q2** *(todo)* Which port does it use?\n- `PX-D1` is cited here, and so is PX-D2.\n- See PX-Q1 for more.\n")],
    # Research files: only a done topic names one.
    "a research topic that is not done has no findings file": [
        (DES, "Port survey, asked for by P-C1.\n", "Port survey, asked for by P-C1.\n- **PX-R2** *(deferred)* Load survey.\n")],
    "a research heading may say more after the id": [
        ("design/platform/example/research/PX-R1-ports.md", "# PX-R1", "# PX-R1 Port survey, revised")],
    "a done research tag may carry a see clause after the path": [
        (DES, "*(done; findings research/PX-R1-ports.md)*", "*(done; findings research/PX-R1-ports.md; see PX-D1)*")],
    "a three-letter subsystem prefix starting with its layer letter": [
        ("design/README.md", "| `PY-` | Other | `platform/other/` |",
         "| `PY-` | Other | `platform/other/` |\n| `PEX-` | Extra | `platform/extra/` |"),
        ("design/platform/extra/design.md", None, "# Extra\n")],
    # README structure: prose, other tables, fenced examples and extra cells are not rows (CX-D16).
    "a README may hold prose, a non-layer heading with another table, and a fenced example": [
        ("design/README.md", "## K: Kinds",
         "Some prose.\n\n## Notes\n\n| Term | Meaning |\n|---|---|\n| API | an interface |\n\n"
         "```text\n| PZ | not | a row |\n```\n\n### Detail\n\n## K: Kinds")],
    "a README row may have extra cells and name its folder with the docs folder": [
        ("design/README.md", "| `PY-` | Other | `platform/other/` |",
         "| `PY-` | Other | `design/platform/other` | a note |")],
}

# Mistakes that are "problems" of build_overview.py itself (not impl_checks kinds): a fragment of the message.
PROBLEMS = {
    "is defined twice": [(DES, "- **PX-Q2** *(todo)*", "- **PX-D1** *(approved)* again\n- **PX-Q2** *(todo)*")],
    "which does not exist": [(DES, "(done; by PX-D2)", "(done; by PX-D404)")],
    "says it settles PX-Q2": [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved; settles PX-Q2)*")],
    "P-C1 is defined twice": [("design/changes/2025/P-C1-quiet-mode.md", None,
                               FIXTURE[C1].replace("2026-12-01", "2025-12-01"))],
}

# Kinds impl_checks.py can report that no case above breaks the fixture for. Keep this short: a new check brings a case.
UNTESTED = {
    # The grammar of MI-D38 (1) takes only decision and research ids after `done; by` and requires the clause, so a tag
    # that would trigger these two is `tag-malformed` (CX-D30 (4)) and not read; they keep their names as a defence, and
    # `CxD30Tests` runs them on a model whose tags are changed by hand.
    "settled-wrong-kind", "settled-no-settler",
    # TC-D84 (6): only `check --claims` and `build --claims` report these, from the claims on a remote; `ClaimReadTests`
    # makes them on a bare repository in a temporary folder.
    "claim-stale", "claim-finished",
    # CX-D35: they need a commit at HEAD to compare against or an archive file; `CxD35Tests` makes them.
    "decision-unarchived", "archive-orphan",
    # CX-D37: it needs a stub in design.md; `CxD35Tests` makes it.
    "stub-without-entry",
    # CX-D48 to CX-D50: they need a rationale file or a long decision; `CxI40Tests` makes them.
    "rationale-orphan", "rationale-missing", "decision-too-long", "decision-multiple-lists",
}


IDS_CHECK_ON = False  # TC-D116: the tests of `next-id` and of the check for an unreserved id turn it on (ClaimFixture)


def write(path, text):
    """Writes a fixture file. A `dq-design.toml` that a test writes gets `[ids] enabled = false`, since the tests add ids by
    hand and the check for an id that `next-id` did not reserve (TC-D116) would report each one; it is left alone when it
    has an `[ids]` table of its own or while IDS_CHECK_ON is set."""
    if (not IDS_CHECK_ON and os.path.basename(path) == "dq-design.toml" and text.startswith("schema = 1")
            and "[ids]" not in text):
        text = text.rstrip("\n") + "\n\n[ids]\nenabled = false\n"
    # CX-D53: the fixture records have no title, so a `dq-design.toml` that does not say `titles` gets the group off; a
    # test of the titles writes `titles = true` itself.
    if os.path.basename(path) == "dq-design.toml" and text.startswith("schema = 1") and "titles" not in text:
        if "\n[checks]\n" in text:
            text = text.replace("\n[checks]\n", "\n[checks]\ntitles = false\n", 1)
        else:
            text = text.rstrip("\n") + "\n\n[checks]\ntitles = false\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def sh(cwd, *args, env=None):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=e)


def git(cwd, *args):
    r = sh(cwd, "git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", *args)
    assert r.returncode == 0, "git %s: %s" % (" ".join(args), r.stderr)


def apply(root, edits):
    for edit in edits:
        if edit[0] == "$git":  # ("$git", "add", "file"): a git command in the copy, to track or stage a file
            git(root, *edit[1:])
            continue
        path = os.path.join(root, edit[0])
        if len(edit) == 2:  # CRLF
            with open(path, encoding="utf-8", newline="") as fh:
                text = fh.read()
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text.replace("\n", "\r\n"))
        elif edit[1] is None:
            write(path, edit[2])
        else:
            with open(path, encoding="utf-8", newline="") as fh:
                text = fh.read()
            assert text.count(edit[1]) == 1, "%s: %r occurs %d times in the fixture" % (edit[0], edit[1], text.count(edit[1]))
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text.replace(edit[1], edit[2]))


IDS_OFF = "schema = 1\n[ids]\nenabled = false\n[checks]\ntitles = false\n"  # CX-D53: the fixture records are untitled


def build_base(base, ids_off=True):
    """The clean fixture repository, committed, with a current STATUS.md. Its tests add ids by hand, so the check for an
    id that `next-id` did not reserve (TC-D116) is switched off in its `dq-design.toml`, unless `ids_off` is false."""
    for path, text in FIXTURE.items():
        write(os.path.join(base, path), text)
    if "dq-design.toml" not in FIXTURE:
        write(os.path.join(base, "dq-design.toml"), IDS_OFF if ids_off else "schema = 1\n")  # `write` adds the titles line
    git(base, "init", "-q")
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "fixture")
    # STATUS.md is generated after the first commit, which no longer matters since it holds nothing from git (OV-D18).
    r = sh(base, PY, "-m", "dq_design", "build", "--root", base, "-o", os.path.join(base, "..", "status.html"), env=PKG_ENV)
    assert r.returncode == 0, r.stderr
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "status")


def run(root, *args, env=None):
    """Runs the checks in a copy of the fixture; returns (returncode, kinds, messages, problems, stderr).

    It runs the read-only `check` (TC-D2), so a stale STATUS.md or changes index is found, not repaired. The argument
    "--markdown" in `args` stands for "write the pages first": it runs `build` (TC-D60). The argument
    "--update-baseline" stands for `baseline update`."""
    out = os.path.join(root, "..", "out.json")
    if "--update-baseline" in args:
        args = tuple(a for a in args if a != "--update-baseline")
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--root", root, *args,
               env=dict(PKG_ENV, **(env or {})))
        return r.returncode, set(), [], [], r.stderr
    if "--markdown" in args:  # `build` writes the Markdown too (TC-D60)
        args = tuple(a for a in args if a != "--markdown")
        head, tail = ["build"], ["-o", os.path.join(root, "..", "out.html")]
    else:
        head, tail = ["check"], []
    r = sh(root, PY, "-m", "dq_design", *head, "--root", root, *tail, "--json", out, *args,
           env=dict(PKG_ENV, **(env or {})))
    data = {"checks": [], "problems": []}
    if os.path.exists(out):
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
        os.remove(out)
    kinds = {c["kind"] for c in data["checks"]}
    return r.returncode, kinds, [c["kind"] + ": " + c["message"] for c in data["checks"]], data["problems"], r.stderr


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="healthly-checks-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0
        cls._case_runs = None

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def copy(cls, edits=()):
        """A fresh copy of the fixture with the edits applied; returns its repository folder."""
        cls.n += 1
        top = os.path.join(cls.tmp, "case%d" % cls.n)
        shutil.copytree(os.path.join(cls.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, edits)
        return root

    def test_clean_fixture_has_no_findings(self):
        rc, kinds, messages, problems, err = run(self.base, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)

    def test_tc_d63_a_known_gap_can_be_tracked_by_a_change(self):
        # P-C3 is open in the fixture: a gap tracked by it is fine.
        root = self.copy([gap("an unfinished stand-in [tracked: P-C3]")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((set(kinds), rc), (set(), 0), (messages, err))
        # A change that does not exist is still unknown.
        root = self.copy([gap("an unfinished stand-in [tracked: P-C99]")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertIn("gap-target-unknown", kinds, messages)
        # A finished change (P-C2 is done) leaves nothing to track the gap.
        root = self.copy([gap("an unfinished stand-in [tracked: P-C2]")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertIn("gap-target-finished", kinds, messages)

    def test_project_name_defaults_to_the_root_folder_and_can_be_set(self):
        status = os.path.join(self.base, "design", "STATUS.md")
        with open(status, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("# repo design status", text)  # the fixture's root folder is named "repo"
        self.assertIn("**P: All of repo**", text)
        root = self.copy()
        rc, _, _, _, err = run(root, "--name", "Acme <1>", "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("# Acme <1> design status", text)
        self.assertIn("**P: All of Acme <1>**", text)
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("<h1>Acme &lt;1&gt; design overview</h1>", page)
        self.assertIn('<tr class="root"><td class="name">P: All of Acme &lt;1&gt;</td>', page)
        self.assertNotIn("healthly", page + text)
        self.assertNotIn("build-overview.py", page)
        self.assertRegex(page, r"by <code>dq-design[^<]*</code> on ")

    def test_ov_d51_the_questions_group_has_the_columns_done_todo_later_superseded(self):
        """OV-D51: the Questions group is done, todo, later, superseded in the HTML and the Markdown, and a superseded
        question counts in its own column."""
        root = self.copy([(DES, "- **PX-Q2** *(todo)* Which port does it use?\n",
                           "- **PX-Q2** *(todo)* Which port does it use?\n- **PX-Q5** *(superseded; by PX-Q2)* Same port?\n")])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("Q done | Q todo | Q later | Q superseded", status)
        self.assertNotIn("Q settled", status)
        self.assertNotIn("Q open", status)
        for label in ("done", "todo", "later", "superseded"):
            self.assertIn('title="Questions: %s' % label, page)
        self.assertNotIn('title="Questions: settled', page)
        self.assertNotIn('title="Questions: open', page)
        self.assertLess(page.index('title="Questions: done'), page.index('title="Questions: todo'))
        self.assertLess(page.index('title="Questions: later'), page.index('title="Questions: superseded'))
        self.assertIn('<tr class="detail" id="q_todo-PX">', page)  # OV-D17, OV-D38: the todo detail row is unchanged

    def test_ov_d55_the_changes_group_counts_superseded_in_the_html_markdown_and_json(self):
        """OV-D55: a superseded change counts in a `superseded` column of the Changes group in the three outputs, the
        first letters of the group's columns differ, and the JSON key is c_superseded (format 3)."""
        from dq_design import output
        root = self.copy([(C3, "Status: open", "Status: superseded; by P-C1"),
                          (C3, "- *Outcome:*", "- *Outcome:* Folded into P-C1.")])
        out_json = os.path.join(root, "..", "out.json")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", os.path.join(root, "..", "out.html"),
               "--json", out_json, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        with open(out_json, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertIn("C superseded", status)
        self.assertIn('title="Changes: superseded', page)
        self.assertIn('<tr class="detail" id="c_superseded-', page)
        self.assertEqual(data["format"], 3)  # OV-D60: the added `archive` key does not raise it
        self.assertEqual(data["root"]["counts"]["c_superseded"], 1)
        self.assertNotIn("c_folded", data["root"]["counts"])
        labels = [label for _, label in output.COLUMNS[0][1]]
        self.assertEqual(len({label[0] for label in labels}), len(labels))  # OV-D7: the narrow page shows one letter

    def test_ov_d51_the_waiting_list_of_ready_says_todo_questions_to_answer(self):
        from dq_design.output import ready as ready_out
        self.assertEqual(ready_out._WAITING_ACTIONS[1], ("answer", "answer todo questions"))

    def test_ov_d25_root_row_has_project_prefix(self):
        """OV-D25: the top row carries [ids] project_prefix in both HTML and STATUS.md, matching layer rows."""
        with open(os.path.join(self.base, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("| **P: All of repo** |", status)
        self.assertIn('<tr class="root"><td class="name">P: All of repo</td>', page)
        root = self.copy([("dq-design.toml", None, 'schema = 1\n[ids]\nproject_prefix = "Z"\n')])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("| **Z: All of repo** |", status)
        self.assertIn('<tr class="root"><td class="name">Z: All of repo</td>', page)

    def test_ov_d26_direct_change_subrows_and_outdented_totals(self):
        """OV-D26: rollup rows show plain totals (left-aligned in HTML), and direct project-/layer-scoped changes appear
        on their own indented sub-rows with empty progress/stale cells."""
        with open(os.path.join(self.base, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        # Base fixture has a done project-scoped change (P-C2) and an open layer-P change (P-C3), and none on layer K.
        self.assertIn("| &nbsp;&nbsp;Project-scoped |  | · | · | 1 |", status)
        self.assertIn("| &nbsp;&nbsp;Layer-scoped |  | 1 |", status)
        self.assertEqual(status.count("Layer-scoped"), 1)  # layer K has no layer-scoped changes
        self.assertIn('<tr class="sub own"><td class="name">Project-scoped</td><td></td>', page)
        self.assertIn('<tr class="sub own"><td class="name">Layer-scoped</td><td></td>', page)
        self.assertNotIn('class="own"', page)  # no inline (own) span on rollup rows
        self.assertIn("tr.root td.c:not(.z),tr.layer td.c:not(.z){text-indent:-1.2rem}", page)
        self.assertIn("tr.sub td.hl{background:#fff8c5", page)
        # Layer-scoped sub-row has empty progress/stale cells (not "no items" or "uncommitted").
        layer_own_row = page.split('<tr class="sub own"><td class="name">Layer-scoped</td>')[1].split("</tr>")[0]
        self.assertIn('<td class="g z">&middot;</td><td class="z">&middot;</td><td class="z">&middot;</td>',
                      layer_own_row)
        self.assertNotIn("no items", layer_own_row)
        # Re-scoping C3 to project drops Layer-scoped completely and moves C3 into Project-scoped.
        root = self.copy([(C3, "Scope: P", "Scope: project")])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("| &nbsp;&nbsp;Project-scoped |  | 1 | · | 1 |", status)
        self.assertNotIn("Layer-scoped", status)
        self.assertIn('<tr class="sub own"><td class="name">Project-scoped</td><td></td>', page)
        self.assertNotIn("Layer-scoped", page)
        # Rollup row itself has plain totals, not "1 (1)".
        root_line = [ln for ln in status.splitlines() if ln.startswith("| **P: All of repo**")][0]
        self.assertNotIn("(1)", root_line)

    def test_ov_d27_all_change_cells_are_interactive(self):
        """OV-D27: every non-zero Changes cell in HTML is interactive: local rows (subsystems, Project-scoped,
        Layer-scoped) expand an inline list across all five change columns, while rollup totals link to changes.md.html
        and the 'later' column header still links to the deferred-changes page."""
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        # Local rows: Project-scoped has done (P-C2), Layer-scoped has open (P-C3), PX has accepted (P-C1).
        for row_id in ("c_done-project", "c_open-layer-P", "c_accepted-PX"):
            self.assertIn('<label class="tog" for="cb-%s"' % row_id, page)
            self.assertIn('<tr class="detail" id="%s">' % row_id, page)
        # Rollup rows link every non-zero change total to changes.md.html in a new tab.
        changes_href = 'href="status.files/design/changes.md.html" target="_blank" rel="noopener"'
        root_row = page.split('<tr class="root">')[1].split("</tr>")[0]
        layer_p_row = page.split('<tr class="layer"><td class="name">P: Platform</td>')[1].split("</tr>")[0]
        self.assertEqual(root_row.count(changes_href), 3)  # open, accepted, done
        self.assertEqual(layer_p_row.count(changes_href), 2)  # open, accepted
        # Rejected and deferred change columns on a subsystem row also expand inline, and rollup 'later' links to
        # changes.md.html while the 'later' header still links to *-deferred-changes.html.
        root = self.copy([
            (C3, "Status: open", "Status: deferred"),
            (C1, "Status: accepted", "Status: rejected"),
            (C1, "- *Outcome:*\n", "- *Outcome:* not needed\n"),
        ])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            out_page = fh.read()
        self.assertIn('<label class="tog" for="cb-c_rejected-PX"', out_page)
        self.assertIn('<tr class="detail" id="c_rejected-PX">', out_page)
        self.assertIn('<label class="tog" for="cb-c_deferred-layer-P"', out_page)
        self.assertIn('href="out-deferred-changes.html#P-C3" target="_blank"', out_page)
        self.assertIn('<a class="pg" href="out-deferred-changes.html" target="_blank" rel="noopener">'
                      '<span class="full">later', out_page)
        out_root = out_page.split('<tr class="root">')[1].split("</tr>")[0]
        self.assertEqual(out_root.count('href="out.files/design/changes.md.html" target="_blank" rel="noopener"'), 3)

    def test_ov_d38_accepted_changes_are_yellow_like_open_ones(self):
        """OV-D38: a non-zero accepted-change count on a local row is highlighted like an open one; a zero cell and
        a rollup row are not (OV-D28)."""
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        px_row = page.split('<tr class="sub"')[1:]
        accepted = [r for r in px_row if "c_accepted-PX" in r.split("</tr>")[0]][0].split("</tr>")[0]
        self.assertIn('<td class="c hl"><label class="tog" for="cb-c_accepted-PX"', accepted)
        self.assertIn("change open or accepted", page)
        self.assertNotIn("c z hl", page)

    def test_ov_d48_the_spawned_column_counts_the_done_and_lists_the_pending(self):
        """OV-D48, OV-D62: in the table of open and accepted changes, the Spawned column reads `<n> done` and then the
        pending ids; with nothing done it is the plain list, with nothing pending the count alone. The full
        table of every change and the JSON still list every id."""
        spawned = "- *Spawned:* `PX-D3`"
        cases = [
            ("`PX-D1`, `PX-D3`, `PX-Q1`, `PX-Q2`", "2 done, `PX-D3`, `PX-Q2`", "2 done, PX-D3, PX-Q2"),
            ("`PX-D1`, `PX-Q1`", "2 done", "2 done"),
            ("`PX-D3`, `PX-Q2`", "`PX-D3`, `PX-Q2`", "PX-D3, PX-Q2"),
        ]
        for line, md_cell, html_text in cases:
            root = self.copy([(C1, spawned, "- *Spawned:* " + line)])
            rc, _, _, _, err = run(root, "--markdown")
            self.assertEqual(rc, 0, err)
            with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
                status = fh.read()
            row = [r for r in status.splitlines() if r.startswith("| [P-C1 ")][0]
            self.assertIn("| PX | %s |" % md_cell, row, row)
            with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
                page = fh.read()
            table = page.split("Changes: open and accepted</h2>")[1].split("</table>")[0]
            cell = [r for r in table.split("</tr>") if "P-C1" in r][0]
            self.assertIn(">%s</td>" % html_text, re.sub(r"</?(code|a)[^>]*>", "", cell), cell)
            with open(os.path.join(root, "design", "changes.md"), encoding="utf-8") as fh:
                self.assertNotIn("%d done" % 2, fh.read())
            self.assertNotIn("not-pending", status + page)

    def test_ov_d57_the_target_is_replaced_by_a_rename_and_no_temporary_file_is_left(self):
        """OV-D57: a generated file is written to a temporary file and renamed over the target; the content and the line
        endings are as before (UTF-8, LF)."""
        from dq_design import atomic
        with tempfile.TemporaryDirectory() as folder:
            target = os.path.join(folder, "out.html")
            with open(target, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("old")
            real = os.replace
            calls = []

            def spy(src, dst):
                calls.append((src, dst))
                self.assertEqual(os.path.dirname(src), os.path.dirname(dst))
                real(src, dst)

            with mock.patch("os.replace", spy):
                atomic.write_text(target, "a\nb é\n")
            self.assertEqual(len(calls), 1)
            with open(target, "rb") as fh:
                self.assertEqual(fh.read(), "a\nb é\n".encode("utf-8"))
            self.assertEqual(os.listdir(folder), ["out.html"])

    def test_ov_d57_a_failed_rename_is_retried_and_then_falls_back_to_the_in_place_write(self):
        """OV-D57: a rename that fails (a sharing violation) is tried again; when it keeps failing the target is written
        in place and no temporary file is left."""
        from dq_design import atomic
        with tempfile.TemporaryDirectory() as folder:
            target = os.path.join(folder, "out.md")
            real = os.replace
            attempts = []

            def once(src, dst):
                attempts.append(1)
                if len(attempts) < 3:
                    raise PermissionError("sharing violation")
                real(src, dst)

            with mock.patch("os.replace", once), mock.patch.object(atomic, "RETRY_PAUSE", 0):
                atomic.write_text(target, "retried\n")
            self.assertEqual(len(attempts), 3)
            with open(target, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "retried\n")

            attempts.clear()

            def never(src, dst):
                attempts.append(1)
                raise PermissionError("sharing violation")

            with mock.patch("os.replace", never), mock.patch.object(atomic, "RETRY_PAUSE", 0):
                atomic.write_text(target, "in place\n")
            self.assertEqual(len(attempts), atomic.RETRIES)
            with open(target, "rb") as fh:
                self.assertEqual(fh.read(), b"in place\n")
            self.assertEqual(os.listdir(folder), ["out.md"])

    def test_ov_d57_build_writes_the_overview_files_through_the_rename(self):
        """OV-D57: the files `build` writes (the overview page, STATUS.md, the HTML copies) go through one atomic write."""
        from dq_design import atomic
        with tempfile.TemporaryDirectory() as base:
            root = os.path.join(base, "repo")
            build_base(root)
            seen = []
            real = atomic.write_text

            def spy(path, text):
                seen.append(os.path.basename(path))
                real(path, text)

            with mock.patch.object(atomic, "write_text", spy):
                from dq_design.cli import main
                with mock.patch("sys.stdout"):
                    main(["build", "--root", root, "-o", os.path.join(base, "page.html")])
            self.assertIn("STATUS.md", seen)
            self.assertIn("page.html", seen)

    def test_ov_d56_the_open_and_accepted_changes_are_sorted_by_change_number(self):
        """OV-D56: the open and accepted changes below the table, in the HTML and in STATUS.md, are sorted by the number
        of the change id (P-C20 before P-C100 before P-C107), whatever the year folder; the changes index keeps its order."""
        def change(num, year):
            text = FIXTURE[C3].replace("P-C3", "P-C%d" % num)
            if year != "2026":
                text = text.replace("*Created:* 2026-12-01", "*Created:* %s-12-01" % year)
            return ("design/changes/%s/P-C%d-numbered.md" % (year, num), None, text)
        root = self.copy([change(107, "2025"), change(100, "2026"), change(20, "2026")])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        rows = status.split("## Changes: open and accepted")[1].split("\n## ")[0].splitlines()
        md_ids = re.findall(r"^\| \[(P-C\d+) ", "\n".join(rows), re.M)
        self.assertEqual(md_ids, ["P-C1", "P-C3", "P-C20", "P-C100", "P-C107"])
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        table = page.split("Changes: open and accepted</h2>")[1].split("</table>")[0]
        html_ids = re.findall(r"<tr><td class=\"l\"><code>(?:<a [^>]*>)?(P-C\d+)", table)
        self.assertEqual(html_ids, ["P-C1", "P-C3", "P-C20", "P-C100", "P-C107"])
        # The changes index is not changed by OV-D56: it keeps its own order (P-C100 is listed before P-C1).
        with open(os.path.join(root, "design", "changes.md"), encoding="utf-8") as fh:
            index_ids = re.findall(r"\bP-C\d+\b", fh.read())
        first = []
        for i in index_ids:
            if i not in first:
                first.append(i)
        self.assertLess(first.index("P-C100"), first.index("P-C1"), first)

    def test_ov_d35_ov_d36_detail_rows_render_inline_markdown_without_path_and_line(self):
        """OV-D35, OV-D36: an expandable detail row shows inline Markdown as formatting (not literal asterisks or backticks),
        keeps raw HTML as text, still links ids, and no longer shows the file path and line number."""
        root = self.copy([(DES, "Which port does it use?",
                           "Which *port* does it use, **really**, via `PX-D1` and <b>x</b>?")])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        row = page.split('<tr class="detail" id="q_todo-PX">')[1].split("</tr>")[0]
        self.assertIn("Which <em>port</em> does it use, <strong>really</strong>", row)
        self.assertIn("<code><a href=", row)  # an id in a code span still links
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", row)
        self.assertNotIn("*", row)
        self.assertNotIn(DES + ":", row)
        self.assertNotIn('class="mute"', row)

    def test_links_to_other_files_open_in_a_new_tab(self):
        """OV-D8: every link to a file opens in a new tab; the in-page toggles are labels, not links (OV-D19)."""
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        anchors = re.findall(r"<a [^>]*>", page)
        self.assertTrue(any("design.md" in a for a in anchors), anchors)
        self.assertTrue(any("implementation.md" in a for a in anchors), anchors)
        self.assertTrue(any("changes/" in a for a in anchors), anchors)
        for a in anchors:
            self.assertIn('target="_blank" rel="noopener"', a)
            self.assertNotIn('href="#', a)

    def test_open_detail_rows_survive_the_refresh(self):
        """OV-D19: a count is a label for a hidden checkbox in its detail row, which CSS alone shows while checked; the
        page reloads by a script, which keeps the open rows in the tab's sessionStorage (keyed by the page's path),
        saving on every toggle and before the reload, and checking them again on load."""
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertNotIn("http-equiv=refresh", page)
        rows = re.findall(r'<tr class="detail" id="([^"]+)"><td colspan="\d+"><input type="checkbox" class="tog" '
                          r'id="cb-([^"]+)" autocomplete="off" hidden>', page)
        self.assertTrue(rows, "the fixture has no detail row")
        for row_id, box in rows:
            self.assertEqual(row_id, box)
            self.assertIn('<label class="tog" for="cb-%s"' % row_id, page)
        self.assertIn("tr.detail{display:none}tr.detail:has(input.tog:checked){display:table-row}", page)
        script = page[page.rindex("<script>"):]
        self.assertIn("sessionStorage", script)
        self.assertNotIn("localStorage", script)
        self.assertIn("location.pathname", script)
        self.assertIn("b.checked=true", script)  # the restore on load
        self.assertIn("if(e.target.matches('input.tog'))save();", script)  # the save on toggle
        self.assertIn("setTimeout(function(){save();location.reload();},15000)", script)
        self.assertLess(script.index("b.checked=true"), script.index("addEventListener('change'"))
        for name in ("changes", "questions", "research", "decisions"):
            with open(os.path.join(self.base, "..", "status-deferred-%s.html" % name), encoding="utf-8") as fh:
                deferred = fh.read()
            self.assertNotIn("http-equiv=refresh", deferred)
            self.assertIn("setTimeout(function(){location.reload();},15000)", deferred)

    def test_page_works_without_scripts(self):
        """OV-D20, OV-D21: with no scripts, a narrow window shows the headers' first letters, and every link to a
        deferred page is marked so that it shows as plain text."""
        with open(os.path.join(self.base, "..", "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("@media (scripting:none){a.pg{pointer-events:none;", page)
        self.assertIn("@media (scripting:none) and (max-width:1000px){#overview th .full{display:none}"
                      "#overview th .short{display:inline}}", page)
        to_pages = [a for a in re.findall(r"<a [^>]*>", page) if "-deferred-" in a]
        self.assertTrue(to_pages, "the fixture has no link to a deferred page")
        for a in to_pages:
            self.assertIn('class="pg"', a)
        self.assertNotIn('class="pg"', "".join(a for a in re.findall(r"<a [^>]*>", page) if "-deferred-" not in a))

    def test_status_md_generated_before_a_commit_is_current_after_it(self):
        """OV-D18, P-C13: STATUS.md holds nothing taken from git, so one generated with nothing committed yet still
        checks clean once it is committed together with the docs."""
        root = self.copy()
        shutil.rmtree(os.path.join(root, ".git"), onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        git(root, "init", "-q")
        run(root, "--markdown")
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        self.assertNotIn("Last change", status)
        self.assertNotIn("Oldest waiting", status)
        self.assertNotIn("uncommitted", status)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "docs and status together")
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertNotIn("status-stale", kinds)
        self.assertEqual(rc, 0, (kinds, err))

    def test_first_sentence(self):
        """OV-D17: where the first sentence of an item's text ends."""
        from dq_design.model.docs import first_sentence
        cases = [
            ("Is it exact? Today the free text is not.", "Is it exact?"),
            ("Run the check. `.githooks/pre-commit` stays.", "Run the check."),
            ("Use build_overview.py and 0.2.0 here. Then stop.", "Use build_overview.py and 0.2.0 here."),
            ("See OV-D17. Then OV-D18.", "See OV-D17."),
            ("Pick one, e.g. Rust or Go. Then build.", "Pick one, e.g. Rust or Go."),
            ("A code span `x. Y` is skipped. Next.", "A code span `x. Y` is skipped."),
            ("It ends (here.) Next one.", "It ends (here.)"),
            ("Lower case after. it goes on. Then.", "Lower case after. it goes on."),
            ("No end at all", "No end at all"),
            ("Ends at the end.", "Ends at the end."),
        ]
        for text, want in cases:
            self.assertEqual(first_sentence(text), want, text)
        long = "word " * 100 + "end."
        cut = first_sentence(long)
        self.assertTrue(cut.endswith("word…"), cut)
        self.assertLessEqual(len(cut), 301)

    def test_wrapped_items_show_their_first_sentence(self):
        """OV-D17: a waiting or deferred item wrapped over several lines shows its whole first sentence, in STATUS.md,
        the overview's lists and the deferred pages; a nested list item is not part of it."""
        root = self.copy([
            (DES, "- **PX-Q2** *(todo)* Which port does it use?\n",
             "- **PX-Q2** *(todo)* Which port does it use, the one in the\n  config or a fixed one? It matters for tests.\n"
             "- **PX-Q3** *(deferred)* Which log\n  format? Later.\n"
             "- **PX-Q4** *(todo)* Which user runs it\n  - a nested point. More.\n"),
        ])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        self.assertIn("Which port does it use, the one in the config or a fixed one?\n", status)
        self.assertNotIn("It matters for tests", status)
        self.assertIn("Which user runs it\n", status)
        out = os.path.join(root, "..")
        with open(os.path.join(out, "out.html"), encoding="utf-8") as fh:
            overview = fh.read()
        self.assertIn("Which port does it use, the one in the config or a fixed one?</li>", overview)
        self.assertIn("Which log format?", overview)
        with open(os.path.join(out, "out-deferred-questions.html"), encoding="utf-8") as fh:
            questions = fh.read()
        self.assertIn("Which log format?", questions)
        self.assertNotIn("Later.", questions)

    def test_deferred_items_are_on_pages_of_their_own(self):
        """OV-D14, OV-D15: each kind's deferred items are on a page of their own, grouped by layer and subsystem, and
        the overview links to them; neither the Changes list nor STATUS.md lists a deferred change."""
        root = self.copy([
            (C3, "Status: open", "Status: deferred"),  # scoped to the layer P
            (DES, "Which port does it use?\n", "Which port does it use?\n"
                                               "- **PX-Q3** *(deferred)* Which log format?\n"),
            (DES, "asked for by P-C1.\n", "asked for by P-C1.\n- **PX-R2** *(deferred)* Load survey.\n"),
            (KX_DES, "A kind exists.\n", "A kind exists.\n- **KX-D2** *(deferred)* A second kind.\n"),
        ])
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        out = os.path.join(root, "..")

        def page(name):
            with open(os.path.join(out, name), encoding="utf-8") as fh:
                return fh.read()
        changes, questions = page("out-deferred-changes.html"), page("out-deferred-questions.html")
        research, decisions = page("out-deferred-research.html"), page("out-deferred-decisions.html")
        self.assertIn('<h2 id="layer-P">', changes)
        self.assertIn('<li id="P-C3">', changes)
        self.assertNotIn('id="project"', changes)  # no deferred change is scoped to the project
        self.assertNotIn("until</span>", changes)  # a `deferred` change is bare, with no `until` (MI-D43 (2))
        self.assertIn('<h3 id="sub-PX">', questions)
        self.assertIn('<li id="PX-Q3">', questions)
        self.assertNotIn("until</span>", questions)  # a `deferred` tag has no `until` (MI-D37 (2))
        self.assertIn('<li id="PX-R2">', research)
        self.assertIn('<h2 id="layer-K">', decisions)
        self.assertIn('<li id="KX-D2">', decisions)
        self.assertNotIn("until</span>", decisions)
        overview = page("out.html")
        for name in ("changes", "questions", "research", "decisions"):  # each later header opens its page
            self.assertIn('<a class="pg" href="out-deferred-%s.html" target="_blank" rel="noopener">'
                          '<span class="full">later' % name, overview)
        # OV-D27: Changes rollup totals link to changes.md.html; non-change later rollups keep their deferred page.
        self.assertIn('href="out.files/design/changes.md.html" target="_blank"', overview)
        self.assertIn('href="out-deferred-changes.html#P-C3" target="_blank"', overview)  # Layer-scoped detail list
        self.assertIn('href="out-deferred-decisions.html#layer-K" target="_blank"', overview)
        self.assertEqual(overview.count('<a class="pg" href="out-deferred-changes.html" target="_blank"'), 1)
        self.assertIn('href="out-deferred-questions.html#PX-Q3" target="_blank"', overview)  # the subsystem's list
        listed = overview.split("<h2>Changes: open and accepted</h2>")[1].split("<h2>")[0]
        self.assertIn("Quiet mode", listed)
        self.assertNotIn("A second platform", listed)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        self.assertIn("## Changes: open and accepted", status)
        self.assertNotIn("A second platform", status)
        self.assertNotIn("deferred-", status)

    def _site(self, root, site, *more):
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "--site", site, *more, env=PKG_ENV)
        return r

    def test_ov_d52_site_mode_writes_one_self_contained_folder_with_relative_links(self):
        """OV-D52 (1): index.html, the four deferred pages, the archive page (OV-D59), the copies folder and .nojekyll,
        every link between them relative and resolving inside the folder."""
        root = self.copy([])
        site = os.path.join(root, "..", "site-out")
        r = self._site(root, site)
        self.assertEqual(r.returncode, 0, r.stderr)
        names = set(os.listdir(site))
        self.assertEqual(names, {"index.html", "index-archive.html", "index.files", ".nojekyll"} | {
            "index-deferred-%s.html" % n for n in ("changes", "questions", "research", "decisions")})
        for name in sorted(n for n in names if n.endswith(".html")):
            with open(os.path.join(site, name), encoding="utf-8") as fh:
                page = fh.read()
            hrefs = re.findall(r'href="([^"#]*)', page)
            self.assertTrue(hrefs, name)
            for href in hrefs:
                if not href or "://" in href or href.startswith(("mailto:", "/")):
                    continue
                self.assertFalse(os.path.isabs(href), href)
                target = os.path.normpath(os.path.join(site, urllib.parse.unquote(href)))
                self.assertTrue(os.path.exists(target) and target.startswith(os.path.normpath(site)), (name, href))

    def test_ov_d52_site_mode_writes_nothing_tracked_and_leaves_the_checkout_clean(self):
        """OV-D52 (2): STATUS.md, the changes index and the goals index are left as they are."""
        root = self.copy([])
        before = {}
        for path in ("design/STATUS.md", "design/changes.md"):
            full = os.path.join(root, *path.split("/"))
            if os.path.exists(full):
                with open(full, "rb") as fh:
                    before[path] = fh.read()
        site = os.path.join(root, "..", "site-clean")
        r = self._site(root, site)
        self.assertEqual(r.returncode, 0, r.stderr)
        for path, data in before.items():
            with open(os.path.join(root, *path.split("/")), "rb") as fh:
                self.assertEqual(fh.read(), data, path)
        status = sh(root, "git", "status", "--porcelain")
        self.assertEqual(status.stdout.strip(), "", status.stdout)

    def test_ov_d52_site_mode_removes_a_file_the_run_did_not_write(self):
        """OV-D52 (4): a stale file, a stale folder and a stale copy go; the copies and pages stay."""
        root = self.copy([])
        site = os.path.join(root, "..", "site-stale")
        self.assertEqual(self._site(root, site).returncode, 0)
        os.makedirs(os.path.join(site, "old", "deeper"))
        for rel in ("stale.txt", "old/deeper/x.html", "index.files/stale.html"):
            with open(os.path.join(site, *rel.split("/")), "w", encoding="utf-8") as fh:
                fh.write("x")
        r = self._site(root, site)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(site, "stale.txt")))
        self.assertFalse(os.path.exists(os.path.join(site, "old")))
        self.assertFalse(os.path.exists(os.path.join(site, "index.files", "stale.html")))
        self.assertTrue(os.path.exists(os.path.join(site, "index.html")))
        self.assertTrue(os.path.exists(os.path.join(site, ".nojekyll")))

    def test_ov_d52_site_mode_refuses_the_repository_itself(self):
        """OV-D52 (4): the removal never reaches the checkout."""
        root = self.copy([])
        r = self._site(root, root)
        self.assertEqual(r.returncode, 2)
        self.assertTrue(os.path.exists(os.path.join(root, "design")))

    def test_ov_d52_without_site_the_default_build_is_unchanged(self):
        """OV-D52 (3): the pages stay where -o puts them, with the names of OV-D11 and OV-D15, and STATUS.md is written."""
        root = self.copy([])
        out = os.path.join(root, "..", "plain-out", "page.html")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", out, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        names = set(os.listdir(os.path.dirname(out)))
        self.assertEqual(names, {"page.html", "page.files", "page-archive.html", "page-deferred-changes.html",
                                 "page-deferred-questions.html",
                                 "page-deferred-research.html", "page-deferred-decisions.html"})

    def test_ids_link_to_their_definition_in_a_rendered_copy(self):
        """OV-D11: every link to a file opens its rendered copy; an id links to the element that defines it (a
        decision's list item, an item's heading)."""
        out = os.path.join(self.base, "..")
        with open(os.path.join(out, "status.html"), encoding="utf-8") as fh:
            page = fh.read()
        links = [(h, t) for h, t in re.findall(r'<a href="([^"]*)"[^>]*>([^<]*)</a>', page) if h != "#"]
        self.assertTrue(any("-D" in t for h, t in links if "#" in h), links)
        with open(os.path.join(out, "status.files", "design", "platform", "example", "implementation.md.html"),
                  encoding="utf-8") as fh:
            self.assertIn('<h3 id="PX-I1">PX-I1 Start</h3>', fh.read())
        for href, text in links:
            path, _, anchor = urllib.parse.unquote(html.unescape(href)).partition("#")
            self.assertTrue(path.startswith("status.files/") and path.endswith(".md.html"), href)
            self.assertTrue(os.path.exists(os.path.join(self.base, path[len("status.files/"):-len(".html")])), href)
            with open(os.path.join(out, path), encoding="utf-8") as fh:
                copy = fh.read()
            self.assertIn("<main>", copy)
            if anchor:
                self.assertEqual(anchor, text)
                self.assertRegex(copy, r'<li id="%s">(?:\s*<p>)?<strong>%s</strong>|<h\d id="%s">%s\b'
                                 % ((re.escape(anchor),) * 4))

    def test_copy_renders_the_docs_markdown(self):
        """OV-D11: a copy renders tables, lists nested by two spaces and <placeholders> as text, puts the anchors on
        definitions, and points links to the copies of docs files or to the original of anything else."""
        from dq_design.grammar import default_grammar
        from dq_design.output import copies
        g = default_grammar()
        text = ("# A file\n\n## Decisions\n\n- **PX-D1** *(approved)* Use `<id>` and <n> here.\n"
                "  - nested\n\n### PX-I2 An item\n\nSummary: PX-I2 Status: todo Blocked By: Desc: x\n\n"
                "| a | b |\n|---|---|\n| 1 | 2 |\n\n"
                "[other](../other/design.md#decisions), [conv](../../../docs/conventions.md), [web](https://x.y/)\n")
        out = copies.render(text, "design/platform/example/design.md", "design", "../../../../repo/design/platform/example",
                            g.copy_def_re, g.copy_item_head_re)
        self.assertIn('<li id="PX-D1"><strong>PX-D1</strong>', out)
        self.assertIn('<h3 id="PX-I2">PX-I2 An item</h3>', out)
        self.assertIn('<h2 id="decisions">', out)
        self.assertIn("<table>", out)
        self.assertRegex(out, r"(?s)<li id=\"PX-D1\">.*<ul>\s*<li>nested</li>")
        self.assertIn("<code>&lt;id&gt;</code> and &lt;n&gt; here", out)
        self.assertIn('href="../other/design.md.html#decisions"', out)
        self.assertIn('href="../../../../repo/design/platform/example/../../../docs/conventions.md"', out)
        self.assertIn('href="https://x.y/"', out)

    def ov_d61_render(self, text):
        from dq_design.grammar import default_grammar
        from dq_design.output import copies
        g = default_grammar()
        return copies.render(text, "design/platform/example/design.md", "design", "../../../../repo/design/platform/example",
                             g.copy_def_re, g.copy_item_head_re)

    def test_ov_d61_a_one_line_and_a_two_line_record_break_the_line_after_the_title(self):
        """OV-D61 (1): the text of a titled record starts after a line break, whatever the source form, and the anchor
        stays on the list item."""
        two = self.ov_d61_render("- **PX-D1** *(approved)* **A title.**\n  The text of it.\n")
        one = self.ov_d61_render("- **PX-D1** *(approved)* **A title.** The text of it.\n")
        for out in (two, one):
            self.assertIn('<li id="PX-D1">', out)
            self.assertIn("<strong>A title.</strong><br />\nThe text of it.", out)
        self.assertNotIn("<strong>A title.</strong> The", one)

    def test_ov_d61_a_record_without_a_title_or_a_later_bold_span_gets_no_break(self):
        """OV-D61 (1): only the title of MI-D54 is followed by a break."""
        out = self.ov_d61_render("- **PX-D1** *(approved)* Plain **bold.** text.\n- **PX-D2** *(approved; by PX-D1)* **No stop** text.\n")
        self.assertNotIn("<br", out)

    def test_ov_d61_the_lists_of_the_overview_print_the_title_alone(self):
        """OV-D61 (2): the change only touches the copies (copies.py), so the overview renderers do not use it."""
        for name in ("html.py", "markdown.py", "json.py"):
            with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "dq_design", "output", name), encoding="utf-8") as fh:
                self.assertNotIn("_break_after_title", fh.read())

    def test_copies_are_rewritten_only_when_stale(self):
        """OV-D12: a build leaves a copy alone while its source and the renderer are unchanged, rewrites it when the
        source changes, and removes the copy of a file that is gone."""
        root = self.copy()
        page = os.path.join(root, "..", "c.html")

        def build():
            r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, "--verbose", env=PKG_ENV)
            m = re.search(r"(\d+) written, (\d+) unchanged, (\d+) removed", r.stdout)
            self.assertTrue(m, r.stdout + r.stderr)
            return tuple(int(n) for n in m.groups())

        written, kept, removed = build()
        self.assertTrue(written > 0 and kept == 0 and removed == 0, (written, kept, removed))
        self.assertEqual(build(), (0, written, 0))
        copy = os.path.join(root, "..", "c.files", *DES.split("/")) + ".html"
        before = os.path.getmtime(copy)
        with open(os.path.join(root, DES), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\nMore text.\n")
        self.assertEqual(build(), (1, written - 1, 0))
        with open(copy, encoding="utf-8") as fh:
            self.assertIn("More text.", fh.read())
        self.assertGreaterEqual(os.path.getmtime(copy), before)
        ports = "design/platform/example/research/PX-R1-ports.md"
        os.remove(os.path.join(root, ports))
        # The design.md copy names the path, so removing the file rewrites it: the path is no longer a link.
        self.assertEqual(build(), (1, written - 2, 1))
        self.assertFalse(os.path.exists(os.path.join(root, "..", "c.files", *ports.split("/")) + ".html"))
        with open(copy, encoding="utf-8") as fh:
            self.assertNotIn("PX-R1-ports.md.html", fh.read())

    def test_ov_d40_changelog_copy(self):
        """OV-D40: a CHANGELOG.md at the root gets a copy with every defined id linked, a doc's link or path to it
        opens the copy, and removing the file removes the copy."""
        root = self.copy()
        page = os.path.join(root, "..", "c.html")
        log = os.path.join(root, "CHANGELOG.md")
        copy = os.path.join(root, "..", "c.files", "CHANGELOG.md.html")
        design_copy = os.path.join(root, "..", "c.files", *DES.split("/")) + ".html"
        up = "../" * DES.count("/")
        with open(os.path.join(root, DES), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\nSee [the log](%sCHANGELOG.md#x) and `%sCHANGELOG.md`.\n" % (up, up))

        def build():
            r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, "--verbose", env=PKG_ENV)
            self.assertRegex(r.stdout, r"\d+ written, \d+ unchanged, \d+ removed", r.stderr)
            with open(design_copy, encoding="utf-8") as fh:
                return fh.read()

        self.assertNotIn('href="%sCHANGELOG.md.html' % up, build())
        self.assertFalse(os.path.exists(copy))
        with open(log, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Changelog\n\n- **PX-D1** is in [the design](%s).\n" % DES)
        out = build()
        self.assertIn('href="%sCHANGELOG.md.html#x"' % up, out)
        self.assertIn('<code><a href="%sCHANGELOG.md.html">' % up, out)
        with open(copy, encoding="utf-8") as fh:
            body = fh.read()
        self.assertIn('<a href="%s.html#PX-D1">PX-D1</a>' % DES, body)
        self.assertIn('href="%s.html"' % DES, body)
        self.assertNotIn('<li id="PX-D1"', body)
        os.remove(log)
        self.assertNotIn('href="%sCHANGELOG.md.html' % up, build())
        self.assertFalse(os.path.exists(copy))

    def test_ov_d41_changelog_link(self):
        """OV-D41: the overview links to the changelog's copy under the title, only when there is one, and neither the
        deferred pages nor STATUS.md do."""
        root = self.copy()
        page = os.path.join(root, "..", "c.html")
        status = os.path.join(root, "..", "status.md")
        link = '<a href="c.files/CHANGELOG.md.html" target="_blank" rel="noopener">Changelog</a>'

        def build():
            sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, "--markdown", status, env=PKG_ENV)
            with open(page, encoding="utf-8") as fh:
                return fh.read()

        self.assertNotIn("CHANGELOG", build())
        with open(os.path.join(root, "CHANGELOG.md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Changelog\n")
        out = build()
        self.assertIn('design overview</h1>\n<div class="sub">%s</div>' % link, out)
        for other in (status, os.path.join(root, "..", "c-deferred-changes.html")):
            with open(other, encoding="utf-8") as fh:
                self.assertNotIn("CHANGELOG", fh.read())

    def test_ov_d47_another_projects_ids_link_through_its_checkout_in_the_html_pages_only(self):
        """OV-D47: a cited `<project>-<id>` of a project with a path links to the other project's Markdown file, or
        to its own built copy when it has one; an id it does not define and a project with only a url stay text;
        STATUS.md and the JSON never hold a path."""
        cite = (DES, BOTH, BOTH + " (see other-PX-D1 and `other-P-C1`, other-PX-D77, and gone-PX-D1).")
        root = self.copy(OTHER_PROJECT + [cite])
        with open(os.path.join(root, "dq-design.toml"), "a", encoding="utf-8", newline="\n") as fh:
            fh.write('[projects.gone]\nurl = "https://example.com/gone"\n')
        page = os.path.join(root, "..", "c.html")
        status = os.path.join(root, "..", "status.md")
        data = os.path.join(root, "..", "c.json")
        design_copy = os.path.join(root, "..", "c.files", *DES.split("/")) + ".html"

        def build():
            r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, "--markdown", status,
                   "--json", data, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(design_copy, encoding="utf-8") as fh:
                return fh.read()

        other_root = os.path.join(root, "other")
        md_uri = pathlib.Path(os.path.join(other_root, *DES.split("/"))).as_uri()
        out = build()  # the other project has built no copy: the link opens its Markdown file
        self.assertIn('<a href="%s">other-PX-D1</a>' % md_uri, out)
        self.assertRegex(out, r'<code><a href="file:[^"]*/P-C1-[^"]*\.md">other-P-C1</a></code>')
        self.assertNotIn(">other-PX-D77</a>", out)
        self.assertNotIn(">gone-PX-D1</a>", out)
        for committed in (status, data):
            with open(committed, encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("file:", text)
            self.assertNotIn(other_root.replace("\\", "/"), text.replace("\\\\", "/"))
        r = sh(other_root, PY, "-m", "dq_design", "build", "--root", other_root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        built = pathlib.Path(os.path.join(other_root, "target", "design-overview.files", *DES.split("/")) + ".html").as_uri()
        self.assertIn('<a href="%s#PX-D1">other-PX-D1</a>' % built, build())  # the stamp noticed the new copy

    def test_ov_d53_a_cited_foreign_id_is_text_in_site_mode_and_a_link_without_it(self):
        """OV-D53: with --site the id of another project is plain text and no page of the folder holds a file: link;
        without --site it links as OV-D47 says."""
        cite = (DES, BOTH, BOTH + " (see other-PX-D1 and `other-P-C1`).")
        root = self.copy(OTHER_PROJECT + [cite])
        site = os.path.join(root, "..", "site-foreign")
        r = self._site(root, site)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        seen = 0
        for dirpath, _dirs, names in os.walk(site):
            for name in names:
                if name.endswith(".html"):
                    with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                        page = fh.read()
                    self.assertNotIn("file:", page, name)
                    seen += page.count("other-PX-D1")
        self.assertTrue(seen)
        page = os.path.join(root, "..", "plain-foreign.html")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        copy = os.path.join(root, "..", "plain-foreign.files", *DES.split("/")) + ".html"
        with open(copy, encoding="utf-8") as fh:
            self.assertIn('">other-PX-D1</a>', fh.read())

    def _shallow(self, name="shallow-clone"):
        root = self.copy([])
        clone = os.path.join(root, "..", name)
        r = sh(root, "git", "clone", "-q", "--depth", "1", pathlib.Path(root).resolve().as_uri(), clone)
        self.assertEqual(r.returncode, 0, r.stderr)
        return clone

    def test_ov_d54_a_shallow_clone_stops_site_mode_before_writing(self):
        """OV-D54: git_age on and a shallow clone: exit non-zero, the message names the full fetch and the setting."""
        clone = self._shallow()
        site = os.path.join(clone, "..", "site-shallow")
        r = self._site(clone, site)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("fetch", r.stderr)
        self.assertIn("git_age = false", r.stderr)
        self.assertFalse(os.path.exists(site))

    def test_ov_d54_a_full_clone_a_shallow_clone_without_ages_and_a_plain_build_are_unchanged(self):
        """OV-D54: only the shallow clone with git_age on is refused."""
        root = self.copy([])
        full = os.path.join(root, "..", "site-full")
        self.assertEqual(self._site(root, full).returncode, 0)
        clone = self._shallow()
        write(os.path.join(clone, "dq-design.toml"), "schema = 1\n[status]\ngit_age = false\n")
        off = os.path.join(clone, "..", "site-off")
        r = self._site(clone, off)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(off, "index.html")))
        clone2 = self._shallow("shallow-clone-2")
        plain = os.path.join(clone2, "..", "plain-shallow.html")
        r = sh(clone2, PY, "-m", "dq_design", "build", "--root", clone2, "-o", plain, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_copy_links_defined_ids(self):
        """OV-D22: rendered copies turn defined ids in prose and inline code into relative links to their definitions,
        skip own definitions, existing links and code blocks, and refresh copies when a referenced definition changes."""
        from dq_design.grammar import default_grammar
        from dq_design.output import copies
        g = default_grammar()
        defined = {
            "PX-D1": "design/platform/example/design.md",
            "PX-Q1": "design/platform/example/design.md",
            "PX-R1": "design/platform/example/design.md",
            "PX-I1": "design/platform/example/implementation.md",
            "P-C1": "design/changes/2026/P-C1-quiet-mode.md",
        }
        text = (
            "# Example\n\n"
            "- **PX-D1** *(approved)* Settles PX-Q1, built by `PX-I1`, asked in P-C1; not PX-D99.\n"
            "- **PX-Q1** *(done; by PX-D1)* Also see `PX-R1` and `see PX-D1, PX-I1`.\n"
            "- **PX-R1** *(done; findings research/PX-R1-ports.md)* The findings path opens its copy.\n\n"
            "A path naming no docs file research/PX-R1-nope.md stays text.\n\n"
            "Existing link [PX-D1](../other/design.md) stays one link.\n\n"
            "```\nPX-D1 and P-C1 in a fence\n```\n\n"
            "    PX-D1 in an indented block\n"
        )
        out = copies.render(
            text, "design/platform/example/design.md", "design", "../../../../repo/design/platform/example",
            g.copy_def_re, g.copy_item_head_re,
            defined, g.id_link_re, g.whole_file_id_re,
            {"design/platform/example/research/PX-R1-ports.md"},
        )
        # Own definition is not linked; references in prose and inline code are.
        self.assertIn('<li id="PX-D1"><strong>PX-D1</strong>', out)
        self.assertIn('<a href="#PX-Q1">PX-Q1</a>', out)
        self.assertIn('<code><a href="implementation.md.html#PX-I1">PX-I1</a></code>', out)
        self.assertIn('<a href="../../changes/2026/P-C1-quiet-mode.md.html">P-C1</a>', out)
        self.assertIn('<code><a href="#PX-R1">PX-R1</a></code>', out)
        self.assertIn('<code>see <a href="#PX-D1">PX-D1</a>, <a href="implementation.md.html#PX-I1">PX-I1</a></code>', out)
        # OV-D22: the id at the start of a file name is not a citation of that id; OV-D23: the path itself links.
        self.assertIn('<li id="PX-R1"><strong>PX-R1</strong>', out)
        self.assertIn('<a href="research/PX-R1-ports.md.html">research/PX-R1-ports.md</a>', out)
        self.assertIn("research/PX-R1-nope.md stays text", out)
        self.assertNotIn("PX-R1-nope.md.html", out)
        self.assertNotIn('href="#PX-R1">PX-R1</a>-ports', out)
        self.assertIsNone(g.id_link_re.search("research/PX-R1-ports.md"))
        self.assertIsNotNone(g.id_link_re.search("see PX-R1, then"))
        # Undefined id, existing link, fenced code block and indented code block stay unlinked.
        self.assertIn("not PX-D99.", out)
        self.assertNotIn('href="#PX-D99"', out)
        self.assertIn('<a href="../other/design.md.html">PX-D1</a>', out)
        self.assertNotIn('<a href="../other/design.md.html"><a ', out)
        self.assertIn("<code>PX-D1 and P-C1 in a fence\n</code>", out)
        self.assertIn("<code>PX-D1 in an indented block\n</code>", out)
        # A change's own heading does not link to itself; its body links to other ids.
        chg = copies.render(
            "# P-C1 Quiet mode\n\nSpawned `PX-D1`.\n",
            "design/changes/2026/P-C1-quiet-mode.md", "design", "../../../../repo/design/changes/2026",
            g.copy_def_re, g.copy_item_head_re,
            defined, g.id_link_re, g.whole_file_id_re,
        )
        self.assertIn('<h1 id="p-c1-quiet-mode">P-C1 Quiet mode</h1>', chg)
        self.assertIn('<code><a href="../../platform/example/design.md.html#PX-D1">PX-D1</a></code>', chg)

        # End-to-end build and staleness stamp: adding and removing a definition refreshes only copies mentioning it.
        root = self.copy()
        page = os.path.join(root, "..", "links.html")
        files_dir = os.path.join(root, "..", "links.files")
        ports = "design/platform/example/research/PX-R1-ports.md"
        with open(os.path.join(root, ports), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\nWait for `PX-D9`.\n")

        def build():
            r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, "--verbose", env=PKG_ENV)
            m = re.search(r"(\d+) written, (\d+) unchanged, (\d+) removed", r.stdout)
            self.assertTrue(m, r.stdout + r.stderr)
            return tuple(int(n) for n in m.groups())

        written, _, _ = build()
        ports_copy = os.path.join(files_dir, *ports.split("/")) + ".html"
        impl_copy = os.path.join(files_dir, *IMPL.split("/")) + ".html"
        with open(impl_copy, encoding="utf-8") as fh:
            impl_html = fh.read()
        self.assertIn('<h3 id="PX-I1">PX-I1 Start</h3>', impl_html)
        self.assertIn('<code><a href="design.md.html#PX-D1">PX-D1</a></code>', impl_html)
        with open(ports_copy, encoding="utf-8") as fh:
            self.assertIn("<code>PX-D9</code>", fh.read())

        # Adding PX-D9 to design.md refreshes design.md, ports.md and STATUS.md.
        with open(os.path.join(root, DES), encoding="utf-8") as fh:
            orig_des = fh.read()
        with open(os.path.join(root, DES), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(orig_des.replace("## Questions", "- **PX-D9** *(proposed)* Added.\n\n## Questions"))
        # The generated STATUS.md lists the proposed decision, so build rewrites it (TC-D60) and its copy is refreshed too.
        self.assertEqual(build(), (3, written - 3, 0))
        with open(ports_copy, encoding="utf-8") as fh:
            self.assertIn('<code><a href="../design.md.html#PX-D9">PX-D9</a></code>', fh.read())

        # Removing PX-D9 from design.md refreshes the same three, turning it back into plain text.
        with open(os.path.join(root, DES), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(orig_des)
        self.assertEqual(build(), (3, written - 3, 0))
        with open(ports_copy, encoding="utf-8") as fh:
            self.assertIn("<code>PX-D9</code>", fh.read())

    def test_ov_d43_modifies_and_modified_by_ids_are_links_in_the_copy(self):
        root = self.copy([
            (DES, "- **PX-D1** *(approved)*", "- **PX-D1** *(approved; modified by PX-D2, PX-D3)*"),
            (DES, "- **PX-D2** *(approved)*", "- **PX-D2** *(approved; modifies PX-D1)*")])
        page = os.path.join(root, "..", "mods.html")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, env=PKG_ENV)
        with open(os.path.join(root, "..", "mods.files", *DES.split("/")) + ".html", encoding="utf-8") as fh:
            copy = fh.read()
        self.assertIn('<em>(approved; modified by <a href="#PX-D2">PX-D2</a>, <a href="#PX-D3">PX-D3</a>)</em>',
                      copy, r.stdout + r.stderr)
        self.assertIn('<em>(approved; modifies <a href="#PX-D1">PX-D1</a>)</em>', copy)
        # A decision without the tags is rendered as before.
        self.assertIn("<strong>PX-D3</strong> <em>(proposed)</em>", copy)

    @classmethod
    def case_runs(cls):
        """One run of every CASES and PROBLEMS entry, on 8 threads, made once and shared by the tests that need them."""
        if cls._case_runs is None:
            specs = [(k, e) for k, e in CASES.items()] + [("problem:" + k, e) for k, e in PROBLEMS.items()]
            roots = [(k, cls.copy(e)) for k, e in specs]  # copies are made one after the other (they share a counter)
            with ThreadPoolExecutor(max_workers=8) as pool:
                cls._case_runs = list(pool.map(lambda kr: (kr[0], run(kr[1])), roots))
        return cls._case_runs

    def test_cx_d16_readme_findings_are_one_group_that_reports_each_mistake_once(self):
        kinds = set(config.CHECK_GROUPS["readme"])
        self.assertEqual(len(kinds), 7)
        runs = dict(self.case_runs())
        for key, expected in (("readme-no-layer", 1), ("readme-layer-heading", 1), ("readme-layer-duplicate", 1),
                              ("readme-row-duplicate", 1), ("readme-row-duplicate#folder", 1),
                              ("readme-row-malformed", 1), ("readme-row-malformed#two cells", 1),
                              ("readme-row-before-layer", 1), ("readme-folder-missing", 1)):
            with self.subTest(case=key):
                rc, found, messages, problems, err = runs[key]
                own = [m for m in messages if m.split(":", 1)[0] == key.split("#")[0]]
                self.assertEqual(len(own), expected, own)  # one finding for the one mistake, none repeated
                self.assertTrue(key.split("#")[0] in kinds)

    def test_cx_d17_a_done_item_on_a_proposed_decision_is_reported_and_an_approved_one_is_not(self):
        runs = dict(self.case_runs())
        rc, kinds, messages, problems, err = runs["done-covers-proposed"]
        hits = [m for m in messages if m.startswith("done-covers-proposed")]
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("PX-I1", hits[0])  # names the item
        self.assertIn("PX-D3", hits[0])  # and the decision
        # Quiet: the unchanged fixture covers approved decisions only.
        quiet = run(self.copy(()))
        self.assertNotIn("done-covers-proposed", quiet[1])

    def test_tc_d123_the_blocked_by_finished_message_names_the_fix_for_each_kind(self):
        runs = dict(self.case_runs())
        for key, status in (("blocked-by-finished", "`todo`"), ("blocked-by-finished#tag", "`proposed`"),
                            ("blocked-by-finished#change", "`open`")):
            with self.subTest(case=key):
                own = [m for m in runs[key][2] if m.startswith("blocked-by-finished:")]
                self.assertEqual(len(own), 1, own)
                self.assertIn("remove PX-I1 from its blockers", own[0])
                self.assertIn("set it back to " + status, own[0])

    def test_tc_d123_the_blocked_by_finished_finding_is_printed_first(self):
        edits = list(CASES["blocked-by-finished#change"]) + list(CASES["blocked-by-deferred"])
        root = self.copy(edits)
        r = sh(root, PY, "-m", "dq_design", "check", "--root", root, env=PKG_ENV)
        lines = [l for l in r.stderr.splitlines() if l.startswith("check[")]
        kinds = [re.match(r"check\[([^\]]+)\]", l).group(1) for l in lines]
        self.assertIn("blocked-by-deferred", kinds)  # a kind that sorts before it, so the order is a rule
        self.assertEqual(kinds[0], "blocked-by-finished", kinds)
        summary = [l.split()[0] for l in r.stdout.splitlines() if re.match(r"  [a-z-]+ +\d+$", l)]
        self.assertEqual(summary[0], "blocked-by-finished", r.stdout)
        self.assertGreater(len(summary), 1, r.stdout)

    def test_cx_d29_the_checks_of_blocked_by_name_the_holder_the_blocker_and_report_a_cycle_once(self):
        runs = dict(self.case_runs())
        for key, holder, blocker in (("blocked-by-unknown#tag", "PX-D3", "PX-I66"), ("blocked-by-unknown#change", "P-C3", "PX-D66"),
                                     ("blocked-by-finished#tag", "PX-D3", "PX-I1"), ("blocked-by-finished#change", "P-C3", "PX-I1"),
                                     ("blocked-by-deferred", "PX-Q2", "PX-D3"), ("blocked-by-deferred#item", "PX-I2", "PX-D3"),
                                     ("blocked-by-self", "PX-Q2", "PX-Q2"), ("blocked-by-self#item", "PX-I2", "PX-I2")):
            with self.subTest(case=key):
                rc, kinds, messages, problems, err = runs[key]
                own = [m for m in messages if m.startswith(key.split("#")[0] + ":")]
                self.assertEqual(len(own), 1, messages)
                self.assertIn(holder, own[0])
                self.assertIn(blocker, own[0])
        for key, cycle in (("blocked-by-cycle", {"PX-D3", "PX-Q2"}), ("blocked-by-cycle#item", {"PX-D3", "PX-I2"})):
            with self.subTest(case=key):
                own = [m for m in runs[key][2] if m.startswith("blocked-by-cycle:")]
                self.assertEqual(len(own), 1, own)  # once for the whole cycle
                self.assertTrue(all(i in own[0] for i in cycle), own)
        self.assertNotIn("depends-cycle", runs["blocked-by-cycle#item"][1])
        self.assertNotIn("change-deferred-finished", config.ALL_KINDS)  # CX-D33 (5)
        self.assertNotIn("change-folded", config.ALL_KINDS)
        for kind in ("blocked-by-deferred", "blocked-by-cycle", "blocked-by-self"):
            self.assertIn(kind, config.OTHER_KINDS)  # always on

    def test_cx_d33_each_malformed_change_and_goal_is_one_finding_that_names_the_rule_and_the_fix(self):
        runs = dict(self.case_runs())
        expected = {
            "change-malformed": "superseded by itself",
            "change-malformed#old": "blocked; by <ids>",
            "change-malformed#by nothing": "not a change",
            "change-malformed#by a decision": "exactly one change id",
            "change-malformed#spacing": "one space",
            "change-malformed#field": "not a field of a change",
            "change-malformed#twice": "written twice",
            "change-malformed#spawned": "holds ids only",
            "change-malformed#looks like a field": "looks like a field",
            "change-malformed#heading": "no title",
            "change-malformed#summary": "write `Summary:`",
            "change-malformed#superseded outcome": "needs an `Outcome`",
            "goal-malformed": "not a status word",
            "goal-malformed#blocked": "never `blocked`",
            "goal-malformed#field": "not a field of a goal",
            "goal-malformed#outcome": "needs an `Outcome`",
            "goal-malformed#spacing": "one space",
        }
        for key, fragment in expected.items():
            with self.subTest(case=key):
                kind = key.split("#")[0]
                own = [m for m in runs[key][2] if m.startswith(kind + ":")]
                self.assertTrue(any(fragment in m for m in own), runs[key][2])  # a case may break more than one rule
                self.assertIn(kind, runs[key][1])
        # A message names the line.
        self.assertRegex([m for m in runs["change-malformed#field"][2] if m.startswith("change-malformed")][0], r"\.md:\d+")

    def test_cx_d33_a_missing_outcome_of_a_done_change_stays_change_outcome_and_is_not_also_malformed(self):
        kinds = dict(self.case_runs())["change-outcome"][1]
        self.assertIn("change-outcome", kinds)
        self.assertNotIn("change-malformed", kinds)
        # The heading that is not followed by the Summary line stays `change-summary`.
        self.assertNotIn("change-malformed", dict(self.case_runs())["change-summary"][1])
        self.assertNotIn("goal-malformed", dict(self.case_runs())["goal-summary#other"][1])

    def test_cx_d33_the_kinds_are_in_the_ratchet_and_the_old_kinds_are_gone(self):
        for kind in ("change-malformed", "goal-malformed"):
            self.assertIn(kind, config.ALL_KINDS)
        self.assertNotIn("change-folded", config.ALL_KINDS)
        self.assertNotIn("change-deferred-finished", config.ALL_KINDS)
        root = self.copy(CASES["change-malformed#old"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        with open(os.path.join(root, "design", "design-baseline.txt"), encoding="utf-8") as fh:
            self.assertIn("change-malformed", fh.read())
        sh(root, PY, "-m", "dq_design", "build", "--root", root, env=PKG_ENV)  # refresh STATUS.md and the changes index
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual(rc, 0, (messages, err))  # known to the baseline, so it does not stop the run

    def test_cx_d33_a_change_superseded_by_another_change_and_a_clean_goal_are_not_reported(self):
        root = self.copy([(C1, "Status: accepted", "Status: superseded; by P-C3"), (C1, "- *Outcome:*", "- *Outcome:* Folded."),
                          goal(1, "planned", "`PX-I2`")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertNotIn("change-malformed", kinds, messages)
        self.assertNotIn("goal-malformed", kinds, messages)

    def test_cx_d34_each_malformed_item_is_a_finding_that_names_the_rule_and_the_fix(self):
        runs = dict(self.case_runs())
        expected = {
            "item-malformed": "not a status word",
            "item-malformed#spacing": "one space",
            "item-malformed#blocked": "names nothing in `Blocked By:`",
            "item-malformed#blocked by": "empty unless the status is `blocked`",
            "item-malformed#field": "not a field of an item",
            "item-malformed#twice": "written twice",
            "item-malformed#looks like a field": "looks like a field",
            "item-malformed#none": "holds ids only",
            "item-malformed#covers": "`Covers:` holds decision ids",
            "item-malformed#heading": "no title",
            "item-malformed#stray": "outside every item",
        }
        for key, fragment in expected.items():
            with self.subTest(case=key):
                own = [m for m in runs[key][2] if m.startswith("item-malformed:")]
                self.assertTrue(any(fragment in m for m in own), runs[key][2])
                self.assertRegex(own[0], r"\.md:\d+")  # the message names the line
        # An id of another kind in the dependencies stays `depends-wrong-kind` and is not malformed.
        self.assertNotIn("item-malformed", runs["depends-wrong-kind"][1])
        # The Summary line's number, place and name stay `item-summary`.
        self.assertNotIn("item-malformed", runs["item-summary"][1])

    def test_cx_d34_the_kind_is_in_the_ratchet_and_a_baselined_item_does_not_stop_the_run(self):
        self.assertIn("item-malformed", config.OTHER_KINDS)
        self.assertIn("item-malformed", config.ALL_KINDS)
        root = self.copy(CASES["item-malformed#spacing"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        with open(os.path.join(root, "design", "design-baseline.txt"), encoding="utf-8") as fh:
            self.assertIn("item-malformed", fh.read())
        sh(root, PY, "-m", "dq_design", "build", "--root", root, env=PKG_ENV)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual(rc, 0, (messages, err))

    def test_cx_d34_a_malformed_summary_line_leaves_the_item_registered_and_uncounted(self):
        rc, kinds, messages, problems, err = dict(self.case_runs())["item-malformed"]
        self.assertNotIn("dangling-ref", kinds, messages)  # PX-I2 is still a known id
        self.assertFalse([p for p in problems if "Summary" in p], problems)  # no warning of the model is left

    def test_mi_d45_an_item_with_an_unreadable_summary_line_is_in_no_ready_list(self):
        root = self.copy(CASES["item-malformed"])  # PX-I2's status is `wip`, so its Summary line is unreadable
        for view in ("--ready", "--blocked", "--waiting", "--next"):
            with self.subTest(view=view):
                r = sh(root, PY, "-m", "dq_design", "ready", "--root", root, view, "--json", env=PKG_ENV)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("PX-I2", [it["id"] for it in json.loads(r.stdout)["items"]])
        # `check` still reports it, and a clean item is unchanged.
        self.assertIn("item-malformed", dict(self.case_runs())["item-malformed"][1])
        clean_root = self.copy(())
        clean = sh(clean_root, PY, "-m", "dq_design", "ready", "--root", clean_root, "--ready", "--json", env=PKG_ENV)
        self.assertIn("PX-I2", [it["id"] for it in json.loads(clean.stdout)["items"]])

    def test_mi_d46_a_blocked_item_with_a_finished_blocker_keeps_it_as_stale(self):
        root = self.copy([(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-I1 Desc")])
        r = sh(root, PY, "-m", "dq_design", "ready", "--root", root, "--blocked", "--json", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        rec = {it["id"]: it for it in json.loads(r.stdout)["items"]}["PX-I2"]
        self.assertEqual([b["id"] for b in rec["stale_blockers"]], ["PX-I1"])  # PX-I1 is done
        self.assertEqual(rec["blockers"], [])
        self.assertIn("status blocked with finished blockers", rec["reason"])

    def test_mi_d47_an_item_that_covers_no_decision_on_purpose_is_ready_to_start(self):
        def stage(edit):
            root = self.copy(edit)
            r = sh(root, PY, "-m", "dq_design", "ready", "--root", root, "--ready", "--json", env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            return {it["id"]: it for it in json.loads(r.stdout)["items"]}["PX-I2"]["stage"]
        self.assertEqual(stage([(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* none (a cleanup)")]), "ready to start")
        self.assertEqual(stage([(IMPL, "- *Covers:* `PX-D2`", "- *Covers:*")]), "ready to refine")
        root = self.copy([(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* none (a cleanup)")])
        self.assertNotIn("item-malformed", run(root)[1])

    def test_cx_d29_an_item_cycle_of_dependencies_alone_stays_depends_cycle(self):
        rc, kinds, messages, problems, err = dict(self.case_runs())["depends-cycle"]
        self.assertIn("depends-cycle", kinds)
        self.assertNotIn("blocked-by-cycle", kinds, messages)

    def test_cx_d25_a_reading_list_heading_is_reported_and_says_to_delete_it(self):
        runs = dict(self.case_runs())
        rc, kinds, messages, problems, err = runs["reading-list-unsupported"]
        hits = [m for m in messages if m.startswith("reading-list-unsupported")]
        self.assertEqual(len(hits), 1, messages)
        self.assertRegex(hits[0], r"implementation\.md:\d+")  # names the file and the line
        self.assertIn("no longer supported", hits[0])
        self.assertIn("delete", hits[0])  # tells the AI what to do
        # The list is not read any more: one that omits PX-D2 and names the proposed PX-D3 raises only the heading.
        for gone in ("reading-missing", "reading-unknown", "reading-superseded"):
            self.assertNotIn(gone, kinds, messages)
        # Quiet: the unchanged fixture has no such section.
        quiet = run(self.copy(()))
        self.assertNotIn("reading-list-unsupported", quiet[1])

    def test_mi_d32_the_field_is_read_under_its_new_name_and_not_under_the_old_one(self):
        # The new name is read: an unknown id in it is reported, as for the old name before.
        new = [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Implementation Item Dependencies:* `PX-I55`")]
        self.assertIn("depends-unknown", run(self.copy(new))[1])
        # The old name is not read: the same unknown id raises no depends-unknown, only the rename finding.
        old = [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Depends on items:* `PX-I55`")]
        rc, kinds, messages, problems, err = run(self.copy(old))
        self.assertNotIn("depends-unknown", kinds, messages)
        self.assertIn("depends-on-items-renamed", kinds, messages)

    def test_cx_d27_the_old_field_name_is_reported_and_says_to_rename_it(self):
        old = [(IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Depends on items:* `PX-I1`")]
        rc, kinds, messages, problems, err = run(self.copy(old))
        hits = [m for m in messages if m.startswith("depends-on-items-renamed")]
        self.assertEqual(len(hits), 1, messages)
        self.assertRegex(hits[0], r"implementation\.md:\d+")  # names the file and the line
        self.assertIn("Implementation Item Dependencies", hits[0])  # gives the new name
        self.assertIn("rename", hits[0])  # tells the AI what to do
        # Quiet: the unchanged fixture uses only the new name.
        self.assertNotIn("depends-on-items-renamed", run(self.copy(()))[1])

    def test_cx_d28_builds_on_and_wrong_ids_in_implementation_item_dependencies_are_reported(self):
        dep = "- *Implementation Item Dependencies:* `PX-I1`"

        def hits(kind, edits):
            return [m for m in run(self.copy(edits))[2] if m.startswith(kind)]

        # Quiet: ids of every kind that exist, a finished one included, are no finding; neither is an empty or `none` field.
        quiet = [(IMPL, dep, dep + "\n- *Builds On:* `PX-D1`, `PX-Q1`, `PX-I1`, `PX-Q2`")]
        for kind in ("builds-on-unknown", "builds-on-retired", "depends-wrong-kind"):
            self.assertEqual(hits(kind, quiet), [], kind)
        self.assertEqual(hits("depends-wrong-kind", [(IMPL, dep, "- *Implementation Item Dependencies:*")]), [])
        # An id that does not exist.
        found = hits("builds-on-unknown", [(IMPL, dep, dep + "\n- *Builds On:* `PX-D99`")])
        self.assertEqual(len(found), 1, found)
        self.assertIn("PX-D99", found[0])
        # A retired id: a superseded decision. It blocks nothing, so it is the only finding about the item.
        edits = [D3_SUPERSEDED, (IMPL, dep, dep + "\n- *Builds On:* `PX-D3`")]
        found = hits("builds-on-retired", edits)
        self.assertEqual(len(found), 1, found)
        self.assertIn("PX-D3", found[0])
        self.assertIn("review", found[0])
        # An id of another kind, and a word that is no id, in Implementation Item Dependencies: both named, with the way out.
        found = hits("depends-wrong-kind", [(IMPL, dep, "- *Implementation Item Dependencies:* `PX-I1`, `PX-D1` and later")])
        self.assertEqual(len(found), 1, found)
        self.assertRegex(found[0], r"implementation\.md:\d+")
        for needle in ("PX-D1", "later", "Builds On"):
            self.assertIn(needle, found[0])
        self.assertNotIn("PX-I1,", found[0])

    def test_mi_d30_the_tool_does_not_read_a_reading_list(self):
        # A list that omits a covered decision used to raise reading-missing; now only the heading is reported.
        omit = "## Reading list\n\nThe decisions an implementer must read: `PX-D1`.\n\n## Seams"
        rc, kinds, messages, problems, err = run(self.copy([(IMPL, "## Seams", omit)]))
        self.assertIn("reading-list-unsupported", kinds, messages)
        self.assertNotIn("reading-missing", kinds, messages)

    def test_mi_d31_modifies_and_modified_by_are_read_from_the_tag_and_leave_the_status_alone(self):
        from dq_design import config
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model

        root = self.copy([
            (DES, "- **PX-D1** *(approved)*", "- **PX-D1** *(approved; modified by PX-D2, PX-D3)*"),
            (DES, "- **PX-D2** *(approved)*", "- **PX-D2** *(approved; modifies PX-D1)*")])
        model = build_model.build(Grammar(config.load(root, None), root))
        d1, d2, d3 = (model["tags"]["PX-D%d" % n] for n in (1, 2, 3))
        self.assertEqual((d1["word"], d1["modified_by"], d1["modifies"]), ("approved", ["PX-D2", "PX-D3"], []))
        self.assertEqual((d2["word"], d2["modifies"], d2["modified_by"]), ("approved", ["PX-D1"], []))
        self.assertEqual((d3["modifies"], d3["modified_by"]), ([], []))
        # The status role is as without the suffix: the same counts as the unchanged fixture.
        plain_root = self.copy(())
        plain = build_model.build(Grammar(config.load(plain_root, None), plain_root))
        self.assertEqual({k: t["word"] for k, t in model["tags"].items()},
                         {k: t["word"] for k, t in plain["tags"].items()})

    def test_mi_d51_the_model_holds_the_decisions_a_decision_supersedes(self):
        from dq_design import config
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model

        root = self.copy([
            (DES, "- **PX-D1** *(approved)*", "- **PX-D1** *(approved; supersedes PX-D2 and PX-D3)*")])
        model = build_model.build(Grammar(config.load(root, None), root))
        self.assertEqual(model["tags"]["PX-D1"]["supersedes"], ["PX-D2", "PX-D3"])
        self.assertEqual(model["tags"]["PX-D1"]["word"], "approved")
        # A decision with no clause reads as before.
        self.assertEqual(model["tags"]["PX-D2"]["supersedes"], [])
        plain_root = self.copy(())
        plain = build_model.build(Grammar(config.load(plain_root, None), plain_root))
        self.assertEqual({k: t["word"] for k, t in model["tags"].items()},
                         {k: t["word"] for k, t in plain["tags"].items()})

    DROP_I2 = [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc: The service stops.",
                "Summary: PX-I2 Status: dropped Blocked By: Desc: The service stops."),
               (IMPL, "- *Evidence:*\n\n## Coverage", "- *Evidence:* moved into PY-I1.\n\n## Coverage")]

    def test_cx_d19_a_dropped_item_is_out_of_the_covers_and_coverage_checks(self):
        gone = (IMPL, "| `PX-D2` | `PX-I2` | `px_d2_*` |", "| `PX-D2` | none | no code: moved to another subsystem |")
        covers = ("coverage-mismatch", "covers-unknown", "covers-superseded", "done-covers-proposed")
        # The dropped item is not in the table and its Covers still names PX-D2.
        rc, kinds, messages, problems, err = run(self.copy(self.DROP_I2 + [gone]))
        self.assertFalse(set(covers) & set(kinds), messages)
        # Still listed in the table, with a Covers that does not name the decision: not checked either.
        rc, kinds, messages, problems, err = run(self.copy(self.DROP_I2 + [
            (IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D1`")]))
        self.assertNotIn("coverage-mismatch", kinds, messages)
        # The same, with the item live: the table and Covers must agree.
        rc, kinds, messages, problems, err = run(self.copy([(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D1`")]))
        self.assertIn("coverage-mismatch", kinds, messages)
        # A dropped item that covers a proposed decision while done items cannot: no done-covers-proposed either.
        rc, kinds, messages, problems, err = run(self.copy(self.DROP_I2 + [
            (IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2`, `PX-D3`")]))
        self.assertNotIn("done-covers-proposed", kinds, messages)

    def test_cx_d19_a_row_with_only_dropped_items_needs_none_and_a_reason(self):
        # With no_code_reason on, a row whose items are all dropped is reported like a bare 'none'.
        rc, kinds, messages, problems, err = run(self.copy([NO_CODE_ON] + self.DROP_I2))
        hits = [m for m in messages if m.startswith("coverage-none-reason")]
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("PX-D2", hits[0])
        self.assertIn("PX-I2", hits[0])
        # With the reason, it is quiet; and the switch off, nothing is reported.
        rc, kinds, messages, problems, err = run(self.copy([NO_CODE_ON] + self.DROP_I2 + [
            (IMPL, "| `PX-D2` | `PX-I2` | `px_d2_*` |", "| `PX-D2` | `PX-I2` | no code: dropped, see PY-I1 |")]))
        self.assertNotIn("coverage-none-reason", kinds, messages)
        rc, kinds, messages, problems, err = run(self.copy(self.DROP_I2))
        self.assertNotIn("coverage-none-reason", kinds, messages)

    def test_cx_d41_a_decision_heading_two_rows_is_reported_with_both_lines_and_the_fix(self):
        two = [(IMPL, "| `PX-D2` | `PX-I2` | `px_d2_*` |", "| `PX-D2` | `PX-I2` | `px_d2_*` |\n| `PX-D2` | `PX-I1` | `px_d2_*` |")]
        rc, kinds, messages, problems, err = run(self.copy(two))
        hits = [m for m in messages if m.startswith("coverage-repeated")]
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("PX-D2", hits[0])
        self.assertRegex(hits[0], r"lines \d+, \d+")
        self.assertIn("merge them into one row", hits[0])
        self.assertIn("reread the note", hits[0])
        # A 'none' row beside an item row is two rows too.
        rc, kinds, messages, problems, err = run(self.copy([
            (IMPL, "| `PX-D2` | `PX-I2` | `px_d2_*` |", "| `PX-D2` | `PX-I2` | `px_d2_*` |\n| `PX-D2` | none | no code: x |")]))
        self.assertEqual(len([m for m in messages if m.startswith("coverage-repeated")]), 1, messages)

    def test_cx_d41_one_row_listing_several_items_is_not_reported(self):
        one = [(IMPL, "| `PX-D2` | `PX-I2` | `px_d2_*` |", "| `PX-D2` | `PX-I2, PX-I1` | `px_d2_*` |"),
               (IMPL, "- *Covers:* `PX-D1`", "- *Covers:* `PX-D1`, `PX-D2`")]
        rc, kinds, messages, problems, err = run(self.copy(one))
        self.assertNotIn("coverage-repeated", kinds, messages)

    def test_cx_d45_a_covers_field_repeating_a_decision_is_reported_with_the_item_the_decision_and_the_fix(self):
        rc, kinds, messages, problems, err = run(self.copy([(IMPL, "- *Covers:* `PX-D1`", "- *Covers:* `PX-D1`, `PX-D1`")]))
        hits = [m for m in messages if m.startswith("coverage-repeated")]
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("PX-I1", hits[0])
        self.assertIn("PX-D1 2 times", hits[0])
        self.assertRegex(hits[0], r"implementation.md:\d+")
        self.assertIn("name it once", hits[0])
        self.assertIn("Done when", hits[0])
        self.assertEqual([m for m in messages if m.startswith("covers-")], [], messages)  # the repeat is not reported twice

    def test_cx_d45_a_decision_named_once_or_by_two_different_items_is_not_reported(self):
        rc, kinds, messages, problems, err = run(self.copy([(IMPL, "- *Covers:* `PX-D1`", "- *Covers:* `PX-D1`, `PX-D2`")]))
        self.assertNotIn("coverage-repeated", kinds, messages)
        rc, kinds, messages, problems, err = run(self.copy([(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D1`")]))
        self.assertNotIn("coverage-repeated", kinds, messages)  # PX-I1 and PX-I2 both cover PX-D1

    def test_cx_d45_a_covers_none_with_a_reason_is_not_read_as_an_id(self):
        rc, kinds, messages, problems, err = run(self.copy([
            (IMPL, "- *Covers:* `PX-D1`", "- *Covers:* none (no decision: a PX-D1 PX-D1 note)")]))
        self.assertNotIn("coverage-repeated", kinds, messages)

    def test_cx_d41_the_same_decision_in_the_tables_of_two_subsystems_is_not_reported(self):
        other = ("design/platform/other/implementation.md", None,
                 "# Other: implementation\n\n## Coverage\n\n| Decision | Item | Test names |\n|---|---|---|\n"
                 "| `PY-D1` | none | no code: x |\n| `PX-D1` | `PX-I1` | `px_d1_*` |\n")
        rc, kinds, messages, problems, err = run(self.copy([other]))
        self.assertNotIn("coverage-repeated", kinds, messages)

    def test_every_check_fires(self):
        for key, (rc, kinds, messages, problems, err) in self.case_runs():
            with self.subTest(check=key):
                if key.startswith("problem:"):
                    self.assertTrue(any(key[8:] in p for p in problems), "no problem mentions %r: %s" % (key[8:], problems))
                else:
                    self.assertIn(key.split("#")[0], kinds, "found only %s: %s" % (sorted(kinds), messages[:3]))

    def test_no_false_positives(self):
        roots = [(k, self.copy(e)) for k, e in QUIET.items()]

        def quiet(root):
            # STATUS.md quotes the design, so regenerate it before the strict run, as the author of the change would.
            run(root, "--markdown")
            return run(root, "--strict")

        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda kr: (kr[0], quiet(kr[1])), roots))
        for key, (rc, kinds, messages, problems, err) in results:
            with self.subTest(case=key):
                self.assertEqual((rc, messages, problems), (0, [], []), err)

    def test_newly_approved_is_a_notice_and_the_override_makes_findings_notices(self):
        root = self.copy([(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(approved)*")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertIn("notice[newly-approved]", err)
        root = self.copy(CASES["approved-text-changed"])
        self.assertEqual(run(root, "--strict")[0], 1)
        rc, kinds, _, _, err = run(root, "--strict", env={"DQ_DESIGN_ALLOW_APPROVED_EDIT": "1"})
        self.assertEqual(rc, 0, err)
        self.assertIn("notice[approved-text-changed]", err)

    def test_cx_d24_an_approved_decision_citing_a_superseded_one_may_be_revised(self):
        old = "- **PX-D2** *(approved)* The service stops cleanly."
        cites = old + " It undoes what PX-D1 does."
        # Mentions PX-D1 only in sentences about replacement, one of them across the lines of the bullet.
        history = old + " It replaced PX-D1."
        supersede = (DES, "**PX-D1** *(approved)* The service starts and says so.",
                     "**PX-D1** *(superseded; by PX-D4)* The service starts and says so.\n"
                     "- **PX-D4** *(approved)* The service starts quietly.")
        revised = "- **PX-D2** *(approved; revised %s)* The service stops cleanly. It undoes what PX-D4 " \
                  "does (which supersedes PX-D1)."

        def guard(at_head, *edits):
            root = self.copy([(DES, old, at_head)])
            git(root, "commit", "--allow-empty", "-am", "D2 as approved")
            apply(root, [supersede] + [(DES, at_head, new) for new in edits])
            _, kinds, _, _, err = run(root)
            return "approved-text-changed" in kinds, "notice[newly-revised]: PX-D2" in err, err

        refused, noticed, err = guard(cites, revised % "2026-12-02")
        self.assertEqual((refused, noticed), (False, True), err)
        second = cites.replace("approved", "approved; revised 2026-12-02")
        refused, noticed, err = guard(second, revised % "2026-12-03")  # CX-D44: the date is replaced
        self.assertEqual((refused, noticed), (False, True), err)
        for why, new in (("an earlier date", "2026-12-01"), ("a date in the future", "2999-01-01"),
                         ("a repeated clause", "2026-12-02; revised 2026-12-03")):
            refused, noticed, err = guard(second, revised % new)
            self.assertEqual((refused, noticed), (True, False), "cx_d44 %s\n%s" % (why, err))

        unchanged_tag = revised.replace("; revised %s", "")
        for why, at_head, new in (
                ("no revised date", cites, unchanged_tag),
                ("a date in the future", cites, revised % "2999-01-01"),
                ("not a date", cites, revised % "2026-13-45"),
                ("no new revised date", second, revised % "2026-12-02"),
                ("cites nothing superseded", old, revised % "2026-12-02"),
                ("only mentions it as replaced", history, revised % "2026-12-02")):
            refused, noticed, err = guard(at_head, new)
            self.assertEqual((refused, noticed), (True, False), "%s\n%s" % (why, err))

    def test_cx_d26_a_backed_tag_only_edit_adding_modifies_is_a_notice_and_other_edits_are_refused(self):
        d1, d2 = "**PX-D1** *(approved)*", "**PX-D2** *(approved)*"
        base = "- **PX-D1** *(approved)* The service starts and says so."

        def guard(*edits):
            root = self.copy()
            apply(root, [(DES, "- **PX-D3** *(proposed)*", "- **PX-D3** *(approved)*")])
            git(root, "commit", "--allow-empty", "-am", "D3 as approved")
            apply(root, edits)
            _, kinds, messages, _, err = run(root)
            return kinds, messages, err

        both = [(DES, d1, "**PX-D1** *(approved; modified by PX-D2)*"),
                (DES, d2, "**PX-D2** *(approved; modifies PX-D1)*")]
        kinds, messages, err = guard(*both)
        self.assertNotIn("approved-text-changed", kinds, messages)
        self.assertNotIn("modifies-mismatch", kinds, messages)
        self.assertIn("notice[newly-modified]: PX-D1", err)
        self.assertIn("notice[newly-modified]: PX-D2", err)
        # Only one side written: the edited decision names one that does not name it back.
        kinds, messages, err = guard(both[0])
        self.assertIn("approved-text-changed", kinds, messages)
        self.assertIn("modifies-mismatch", kinds, messages)
        self.assertNotIn("newly-modified", err)
        # A target that does not exist, a proposed target and a changed text are refused.
        kinds, messages, err = guard((DES, d1, "**PX-D1** *(approved; modified by PX-D77)*"))
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages, err = guard((DES, "- **PX-D3** *(approved)*", "- **PX-D3** *(proposed; modifies PX-D1)*"),
                                     (DES, d1, "**PX-D1** *(approved; modified by PX-D3)*"))
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages, err = guard(both[0], both[1], (DES, "The service starts and says so.", "The service starts."))
        self.assertIn("approved-text-changed", kinds, messages)
        # Citing a modified decision is no finding, and a superseded base needs no tag on its other side.
        kinds, messages, err = guard(*both, (DES, "The service stops cleanly.", "The service stops cleanly (see PX-D1)."))
        self.assertNotIn("modifies-mismatch", kinds, messages)

    def test_cx_d26_modification_untagged_is_off_by_default_and_quiet_when_the_decision_names_the_base(self):
        text = (DES, "A flag is spelled `--quiet`.", "A flag is spelled `--quiet`. It extends PX-D1.")
        _, kinds, messages, _, _ = run(self.copy([text]))
        self.assertNotIn("modification-untagged", kinds, messages)  # off by default
        _, kinds, messages, _, _ = run(self.copy([MODIFICATIONS_ON, text]))
        hits = [m for m in messages if m.startswith("modification-untagged")]
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("modifies PX-D1", hits[0])  # tells the AI what to add
        self.assertIn("modified by PX-D3", hits[0])
        # Quiet when the decision already names the base (the pair is a mismatch for modifies-mismatch, not this kind).
        _, kinds, messages, _, _ = run(self.copy([MODIFICATIONS_ON, text, (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; modifies PX-D1)*")]))
        self.assertNotIn("modification-untagged", kinds, messages)
        # Quiet for a sentence that only names the decision.
        _, kinds, messages, _, _ = run(self.copy([MODIFICATIONS_ON, (DES, "A flag is spelled `--quiet`.", "A flag is spelled `--quiet`, as PX-D1 says.")]))
        self.assertNotIn("modification-untagged", kinds, messages)

    def test_cx_d12_moving_docs_folder_follows_head_config(self):
        """CX-D12: moving [project] docs (e.g. docs/ -> design/) is quiet for unchanged decisions (including undated
        pre-existing approvals) and still catches edits, reopenings, and removals."""
        root = self.copy()
        # Commit the fixture under docs/ with an undated pre-existing approval (reproducing P-C16).
        apply(root, [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved)*")])
        git(root, "mv", "design", "docs")
        write(os.path.join(root, "dq-design.toml"), 'schema = 1\n\n[project]\ndocs = "docs"\n')
        self.assertEqual(run(root, "--markdown")[0], 0)
        git(root, "add", "-A")
        git(root, "commit", "-m", "move to docs")

        # Move docs/ -> design/ and drop [project] docs (reverts to default "design").
        git(root, "mv", "docs", "design")
        write(os.path.join(root, "dq-design.toml"), "schema = 1\n")
        self.assertEqual(run(root, "--markdown")[0], 0)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)
        self.assertNotIn("notice[newly-approved]", err)

        # Editing an approved decision in the moved folder still triggers approved-text-changed.
        apply(root, [(DES, "The service starts and says so.", "The service starts silently.")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("approved-text-changed", kinds)

        # Reopening an approved decision in the moved folder still triggers approved-reopened.
        apply(root, [(DES, "The service starts silently.", "The service starts and says so."),
                     (DES, "**PX-D2** *(approved)*", "**PX-D2** *(proposed)*")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("approved-reopened", kinds)

        # Removing an approved decision during the move still triggers approved-removed.
        apply(root, [(DES, "**PX-D2** *(proposed)*", "**PX-D2** *(approved)*"),
                     (DES, "- **PX-D2** *(approved)* The service stops cleanly.\n", "")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("approved-removed", kinds)

    def test_cx_d12_moving_file_within_docs_staged_and_unstaged(self):
        """CX-D12: moving a design file within [project] docs (staged git mv or unstaged mv) compares against HEAD."""
        for staged in (True, False):
            with self.subTest(staged=staged):
                root = self.copy()
                apply(root, [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved)*")])
                git(root, "add", "-A")
                git(root, "commit", "--allow-empty", "-m", "undated approval")
                moved = "design/platform/example/moved.md"
                if staged:
                    git(root, "mv", DES, moved)
                else:
                    os.rename(os.path.join(root, DES), os.path.join(root, moved))
                rc, kinds, _, _, err = run(root, "--strict")
                self.assertNotIn("approved-removed", kinds, err)
                self.assertNotIn("notice[newly-approved]", err)
                apply(root, [(moved, "The service starts and says so.", "The service starts quietly.")])
                rc, kinds, _, _, err = run(root, "--strict")
                self.assertIn("approved-text-changed", kinds, err)

    def test_cx_d12_git_mv_from_outside_docs_without_head_config(self):
        """CX-D12: git diff -M follows a git mv from outside [project] docs when HEAD had no dq-design.toml."""
        root = self.copy()
        apply(root, [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved)*")])
        git(root, "mv", "design", "docs")
        git(root, "add", "-A")
        git(root, "commit", "-m", "pre-0.3.0 docs tree with no config")

        git(root, "mv", "docs", "design")
        self.assertEqual(run(root, "--markdown")[0], 0)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)
        self.assertNotIn("notice[newly-approved]", err)

        apply(root, [(DES, "The service starts and says so.", "The service starts differently.")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("approved-text-changed", kinds)

    def test_cx_d12_history_move_not_treated_as_live_head(self):
        """CX-D12: a file moved from history/ into live docs is not treated as already approved in HEAD."""
        root = self.copy()
        hist = "design/platform/example/history/old.md"
        write(os.path.join(root, hist), "# Old\n\n- **PX-D9** *(approved)* Retired decision.\n")
        git(root, "add", "-A")
        git(root, "commit", "-m", "add history file")

        live = "design/platform/example/revived.md"
        git(root, "mv", hist, live)
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertIn("notice[newly-approved]: PX-D9", err)
        self.assertNotIn("approved-removed", kinds, err)

    def test_cx_d31_the_migrations_tag_edits_are_accepted_and_other_tag_edits_are_refused(self):
        d1, d2, d3 = "**PX-D1** *(approved 2026-12-01)*", "**PX-D2** *(approved 2026-12-01)*", "**PX-D3** *(proposed)*"
        dated = [(DES, "**PX-D1** *(approved)*", d1), (DES, "**PX-D2** *(approved)*", d2)]  # as an earlier release wrote them

        def guard(at_head, *edits):
            """Commit the decisions as `at_head` says, apply `edits`, and return the kinds and the stderr."""
            root = self.copy(dated + at_head)
            git(root, "commit", "--allow-empty", "-am", "tags at HEAD")
            apply(root, edits)
            _, kinds, messages, _, err = run(root)  # no bypass variable
            return kinds, messages, err

        # The date is dropped.
        kinds, messages, err = guard([], (DES, d1, "**PX-D1** *(approved)*"))
        self.assertNotIn("approved-text-changed", kinds, messages)
        # `extends` becomes `modifies`, with the `modified by` on the decision it names.
        head = [(DES, d2, "**PX-D2** *(approved 2026-12-01; extends PX-D1)*")]
        both = [(DES, "**PX-D2** *(approved 2026-12-01; extends PX-D1)*", "**PX-D2** *(approved; modifies PX-D1)*"),
                (DES, d1, "**PX-D1** *(approved; modified by PX-D2)*")]
        kinds, messages, err = guard(head, *both)
        self.assertNotIn("approved-text-changed", kinds, messages)
        self.assertIn("notice[newly-modified]: PX-D2", err)
        # ... and only when the decision it names says so too.
        kinds, messages, err = guard(head, both[0])
        self.assertIn("approved-text-changed", kinds, messages)
        # `extends ID, which supersedes ID` becomes `modifies ID; supersedes ID`.
        sup = [(DES, d2, "**PX-D2** *(approved 2026-12-01; extends PX-D1, which supersedes PX-D3)*")]
        kinds, messages, err = guard(sup, (DES, "*(approved 2026-12-01; extends PX-D1, which supersedes PX-D3)*",
                                           "*(approved; modifies PX-D1; supersedes PX-D3)*"), both[1])
        self.assertNotIn("approved-text-changed", kinds, messages)
        # A bare change id becomes `settles <id>`.
        bare = [(DES, d2, "**PX-D2** *(approved 2026-12-01; P-C1)*")]
        kinds, messages, err = guard(bare, (DES, "*(approved 2026-12-01; P-C1)*", "*(approved; settles P-C1)*"))
        self.assertNotIn("approved-text-changed", kinds, messages)
        # Any other edit of the tag is refused: another id, another word, a changed date, a dropped clause, a changed text.
        kinds, messages, err = guard(bare, (DES, "*(approved 2026-12-01; P-C1)*", "*(approved; settles P-C2)*"))
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages, err = guard([], (DES, d1, "**PX-D1** *(approved 2026-11-01)*"))
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages, err = guard(bare, (DES, "*(approved 2026-12-01; P-C1)*", "*(approved)*"))
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages, err = guard([], (DES, d1, "**PX-D1** *(approved; settles P-C1)*"))
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages, err = guard([], (DES, d1, "**PX-D1** *(approved)*"),
                                     (DES, "The service starts and says so.", "The service starts."))
        self.assertIn("approved-text-changed", kinds, messages)
        # An approved tag that carries a date is no guard finding, and the two kinds are gone.
        kinds, messages, err = guard([], (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(approved)*"))
        self.assertIn("notice[newly-approved]: PX-D3", err)
        self.assertFalse({"approved-date-invalid", "approved-undated-new"} & set(config.ALL_KINDS), config.ALL_KINDS)

    def test_cx_d31_the_guard_reads_an_and_list_of_ids_in_modifies_and_modified_by(self):
        """P-C89 (1): MI-D38 separates the ids by `, ` or ` and `, and the guard reads both."""
        d1, d2, d3 = "**PX-D1** *(approved)*", "**PX-D2** *(approved)*", "**PX-D3** *(proposed)*"
        approved = (DES, d3, "**PX-D3** *(approved)*")
        root = self.copy([approved, (DES, d1, "**PX-D1** *(approved)*"), (DES, d2, "**PX-D2** *(approved)*")])
        git(root, "commit", "--allow-empty", "-am", "three approved decisions")
        d1n = "**PX-D1** *(approved; modifies PX-D2 and PX-D3)*"
        edits = [(DES, "**PX-D1** *(approved)*", d1n),
                 (DES, "**PX-D2** *(approved)*", "**PX-D2** *(approved; modifies PX-D3; modified by PX-D1)*"),
                 (DES, "**PX-D3** *(approved)*", "**PX-D3** *(approved; modified by PX-D1 and PX-D2)*")]
        apply(root, edits)
        _, kinds, messages, _, err = run(root)  # no bypass variable
        self.assertNotIn("approved-text-changed", kinds, messages)
        self.assertNotIn("modifies-mismatch", kinds, messages)
        self.assertIn("notice[newly-modified]: PX-D3", err)
        # An id of the list that the decision it names does not name back is still refused.
        root = self.copy([approved, (DES, d1, "**PX-D1** *(approved)*"), (DES, d2, "**PX-D2** *(approved)*")])
        git(root, "commit", "--allow-empty", "-am", "three approved decisions")
        apply(root, [(DES, "**PX-D1** *(approved)*", d1n),
                     (DES, "**PX-D3** *(approved)*", "**PX-D3** *(approved; modified by PX-D1 and PX-D2)*")])
        _, kinds, messages, _, err = run(root)
        self.assertIn("approved-text-changed", kinds, messages)

    def test_cx_d3_a_by_clause_of_a_superseded_tag_is_no_citation(self):
        """P-C89 (2): the id after `superseded; by` is the replacement, so it is not `cites-superseded`."""
        chain = [(DES, "**PX-D1** *(approved)*", "**PX-D1** *(superseded; by PX-D2)*"),
                 (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(superseded; by PX-D1)*")]
        root = self.copy(chain)
        with open(os.path.join(root, DES), encoding="utf-8") as f:
            at = ["design.md:%d " % n for n, line in enumerate(f, 1) if "**PX-D3**" in line or "**PX-D1**" in line]
        _, kinds, messages, _, err = run(root)
        self.assertEqual([m for m in messages if m.startswith("cites-superseded") and any(a in m for a in at)], [])
        # A real citation of a superseded decision is still reported.
        apply(root, [(DES, "The service stops cleanly.", "The service stops cleanly, like PX-D3 says.")])
        _, kinds, messages, _, err = run(root)
        self.assertTrue([m for m in messages if m.startswith("cites-superseded") and "cites PX-D3" in m], messages)

    def test_cx_d14_manual_markers_in_code_fences_and_inline_spans_are_ignored(self):
        """CX-D14: covers blocks and stub markers inside fenced code blocks or inline code spans are ignored."""
        root = self.copy()
        page = os.path.join(root, "manual", "start.md")
        # Quoted examples appear BEFORE the real covers block and quote the default stub marker.
        write(page, (
            "# Start\n\n"
            "Example fence:\n\n"
            "```\n"
            "<!-- covers: PX-I9 -->\n"
            "<!-- stub -->\n"
            "```\n\n"
            "Tilde fence:\n\n"
            "~~~\n"
            "<!-- covers: PX-I8 -->\n"
            "<!-- stub -->\n"
            "~~~\n\n"
            "Inline examples: `<!-- covers: PX-I7 -->` and ``<!-- stub -->``.\n\n"
            "<!-- covers: PX-I1 -->\n"
        ))
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)

        # A page whose only covers block is inside a code fence is reported as manual-no-covers.
        write(page, "# Start\n\n```\n<!-- covers: PX-I1 -->\n```\n")
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("manual-no-covers", kinds)
        self.assertNotIn("manual-covers-missing", kinds)

        # A real stub marker outside code still triggers manual-stub even when another is quoted in inline code.
        write(page, "<!-- covers: PX-I1 -->\n# Start\n\nInline `<!-- stub -->` and real:\n<!-- stub -->\n")
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("manual-stub", kinds)

    def test_cx_d14_manual_covers_skips_non_project_prefixes(self):
        """CX-D14: ids in a covers block whose prefix is not a subsystem of the project are skipped."""
        off = ("dq-design.toml", None, 'schema = 1\n[checks]\ndisable_kinds = ["id-unknown-prefix"]\n')  # CX-D20 (3)
        root = self.copy([off, ("manual/start.md", "<!-- covers: PX-I1 -->", "<!-- covers: PX-I1, ZZ-I9 -->")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)

        # Unknown id with a project subsystem prefix is still reported; non-project prefix is not.
        apply(root, [("manual/start.md", "<!-- covers: PX-I1, ZZ-I9 -->", "<!-- covers: PX-I1, ZZ-I9, PX-I9 -->")])
        rc, kinds, messages, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertIn("manual-covers-unknown", kinds)
        self.assertTrue(any("PX-I9" in m for m in messages), messages)
        self.assertFalse(any("ZZ-I9" in m for m in messages), messages)

    def test_cx_d22_goal_findings_show_the_chain_and_follow_the_switch(self):
        broken = [goal(1, "active", "`PX-I2`", excludes="`PX-I1`", done_when="")]
        root = self.copy(broken)
        run(root, "--markdown")
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        self.assertTrue(any("P-G1 -> PX-I2 -> PX-I1" in m for m in messages), messages)
        self.assertEqual(kinds, {"goal-incomplete", "goal-excluded-needed"}, messages)
        apply(root, [("dq-design.toml", None, "schema = 1\n\n[checks]\ngoals = false\n")])
        run(root, "--markdown")
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages), (0, []), err)

    def test_cx_d23_a_done_goal_is_checked_only_as_it_is_closed(self):
        both = {"goal-done-unfinished", "goal-excluded-needed"}
        root = self.copy([goal(1, "active", "`PX-I2`", excludes="`PX-I1`")])
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "active goal")
        apply(root, [("design/goals/P-G1-goal.md", "Status: active", "Status: done")])
        _, kinds, messages, _, err = run(root, "--strict")
        self.assertEqual(kinds & both, both, messages)
        # Neither can be written to the baseline.
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--allow-new", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, "design", "design-baseline.txt"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertFalse(any(kind in text for kind in both), text)
        self.assertIn("check[goal-excluded-needed]", r.stderr)
        # Once done at HEAD, neither is reported, whatever is written afterwards.
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "closed")
        _, kinds, messages, _, err = run(root, "--strict")
        self.assertEqual(kinds & both, set(), messages)

    def test_mi_d27_another_projects_id_in_a_goal_is_misplaced(self):
        acme = ("dq-design.toml", None, "schema = 1\n[projects.acme]\n")
        for needs, excludes in (("`PX-I2`, `acme-PX-D88`", ""), ("`PX-I2`", "`acme-PX-I7`"),
                                ("`PX-I2`,\n  `acme-P-G1`", "")):
            with self.subTest(needs=needs, excludes=excludes):
                root = self.copy([acme, goal(1, "planned", needs, excludes=excludes)])
                run(root, "--markdown")
                rc, kinds, messages, problems, err = run(root, "--strict")
                self.assertEqual(kinds, {"project-id-misplaced"}, messages)
        root = self.copy([acme, goal(1, "planned", "`PX-I2`")])
        with open(os.path.join(root, "design", "goals", "P-G1-goal.md"), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\nSee acme-PX-D88.\n")
        run(root, "--markdown")
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages), (0, []), err)

    def test_cx_d15_change_question_checks_follow_the_status_and_the_switch(self):
        """CX-D15: the question checks fire per status, and `[checks] changes = false` turns them off."""
        broken = [(C3, "\n## Questions to settle when accepted\n\nNone.\n", ""),
                  (C1, "done; by PX-I2", "done; by PX-D99"),
                  (C2, "- *Spawned:* `PX-D1`, `PX-I1`", "- *Spawned:*"),
                  (C2, "None.", "1. How does it start?")]
        root = self.copy(broken)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual(rc, 1, err)
        for kind in ("change-questions-missing", "change-question-ref", "change-nothing-spawned",
                     "change-question-untagged"):
            self.assertIn(kind, kinds)
        # An open change needs no tag, an accepted one allows a proposed decision, a done one does not.
        root = self.copy([(C3, "None.", "1. Which one?"), (C1, "done; by PX-I2", "done; by PX-D3"),
                          (C2, "None.", "1. *(done; by PX-D3)* How does it start?")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual([k for k in kinds if k.startswith("change-question")], ["change-question-ref"], messages)
        self.assertTrue(any("PX-D3" in m and "not approved" in m for m in messages), messages)
        # The switch.
        apply(root, broken[:0] + [("dq-design.toml", None, "schema = 1\n\n[checks]\nchanges = false\n")])
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertFalse([k for k in kinds if k.startswith("change-")], messages)

    def test_a_proposed_decision_may_be_edited(self):
        root = self.copy([(DES, "A flag is spelled `--quiet`.", "A flag is spelled `--silent`.")])
        # STATUS.md quotes every proposed decision, so the edit makes it stale; regenerate it, as the author would.
        self.assertEqual(run(root, "--markdown")[0], 0)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages), (0, []), err)

    def test_ratchet(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "design", "design-baseline.txt")
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1, "a finding with no baseline is new: " + err)
        rc, _, _, _, err = run(root, "--update-baseline")
        self.assertEqual(rc, 1, err)
        self.assertFalse(os.path.exists(base), "refused, so nothing is written")
        rc, _, _, _, err = run(root, "--update-baseline", "--allow-new")
        self.assertEqual(rc, 0, err)
        with open(base, encoding="utf-8") as fh:
            self.assertIn("coverage-missing PX-D3", fh.read())
        self.assertEqual(run(root, "--strict")[0], 0, "a baselined finding is tolerated")
        write(os.path.join(root, IMPL), FIXTURE[IMPL])  # fix it: the entry is now gone
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 1)
        self.assertIn("baseline-fixed", err)
        self.assertEqual(run(root, "--update-baseline")[0], 0, "shrinking never needs --allow-new")
        self.assertEqual(run(root, "--strict")[0], 0)

    def _cr_d5_stdout(self, root, *args):
        r = sh(root, PY, "-m", "dq_design", "check", "--root", root, *args, env=PKG_ENV)
        return r.returncode, r.stdout, r.stderr

    def test_cr_d5_a_grown_baseline_lists_the_added_lines(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "design", "design-baseline.txt")
        write(base, "# dq-design baseline format: 2\n")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "empty baseline")
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        rc, out, err = self._cr_d5_stdout(root)
        self.assertIn("grew by 1 entry since HEAD", out)
        self.assertIn("+ coverage-missing PX-D3", out)
        # Same findings, JSON and exit status without the notice (the committed baseline has the entry).
        rc2, _, msgs2, _, _ = run(root, "--strict")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "grown")
        rc3, _, msgs3, _, _ = run(root, "--strict")
        self.assertEqual((rc2, msgs2), (rc3, msgs3))

    def test_cr_d5_nothing_is_printed_when_unchanged_or_shrunk(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "design", "design-baseline.txt")
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "baseline")
        self.assertNotIn("grew by", self._cr_d5_stdout(root)[1], "unchanged")
        write(os.path.join(root, IMPL), FIXTURE[IMPL])
        self.assertEqual(run(root, "--update-baseline")[0], 0)
        self.assertNotIn("grew by", self._cr_d5_stdout(root)[1], "shrunk")

    def test_cr_d5_nothing_is_printed_when_new_in_the_repository_or_no_git(self):
        root = self.copy(CASES["coverage-missing"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        self.assertNotIn("grew by", self._cr_d5_stdout(root)[1], "baseline new in the repository")
        shutil.rmtree(os.path.join(root, ".git"), onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        self.assertNotIn("grew by", self._cr_d5_stdout(root)[1],
                         "not a git repository")

    def test_cr_d5_nothing_is_printed_when_there_is_no_head(self):
        root = self.copy(CASES["coverage-missing"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        shutil.rmtree(os.path.join(root, ".git"), onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        git(root, "init", "-q")
        self.assertNotIn("grew by", self._cr_d5_stdout(root)[1])

    def test_the_baseline_has_a_format_line_and_survives_rewording(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "design", "design-baseline.txt")
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        with open(base, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.splitlines()[0], "# dq-design baseline format: 2")
        self.assertIn("coverage-missing PX-D3 " + IMPL, text)
        # A reworded message is the same finding: the entry matches on the kind and the subjects.
        old = "coverage-missing PX-D3 " + IMPL
        self.assertEqual(old, fingerprint("coverage-missing", "%s is not in the Coverage table of %s" % ("PX-D3", IMPL)))
        self.assertEqual(old, fingerprint("coverage-missing", "the Coverage table of %s lacks a row for PX-D3" % IMPL))
        self.assertEqual(old, fingerprint("coverage-missing", "%s:42: PX-D3 has no row (wording changed)" % IMPL))
        self.assertNotEqual(old, fingerprint("coverage-missing", "the Coverage table of %s lacks PX-D4" % IMPL))
        self.assertNotEqual(old, fingerprint("coverage-unknown", "%s is not in the Coverage table of %s" % ("PX-D3", IMPL)))

    def test_every_finding_of_every_case_has_a_subject(self):
        # A finding whose message names no id, test or path would be identified by its kind alone.
        bare = []
        for name, (_, _, messages, _, _) in self.case_runs():
            if name.startswith("problem:"):
                continue
            for m in messages:
                kind, _, msg = m.partition(": ")
                if not subjects(msg, kind):
                    bare.append("%s: %r" % (name, m))
        self.assertEqual(bare, [], "findings that name no id, test or path")

    def test_a_format_1_baseline_still_matches_and_is_upgraded(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "design", "design-baseline.txt")
        write(base, "# an old baseline\ncoverage-missing PX-D3 is not in the Coverage table of %s\n" % IMPL)
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertIn("notice[baseline-format]", err)
        self.assertEqual(run(root, "--update-baseline")[0], 0, "an upgrade adds nothing, so it needs no --allow-new")
        with open(base, encoding="utf-8") as fh:
            self.assertIn("# dq-design baseline format: 2", fh.read())
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("baseline-format", err)

    def test_an_empty_headerless_baseline_gives_no_notice(self):
        root = self.copy()
        write(os.path.join(root, "design", "design-baseline.txt"), "# only comments\n")
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("baseline-format", err)

    def test_a_baseline_from_a_newer_format_is_refused(self):
        root = self.copy()
        write(os.path.join(root, "design", "design-baseline.txt"), "# dq-design baseline format: 99\n")
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 2)
        self.assertIn("format 99", err)

    def test_ephemeral_findings_are_never_baselined(self):
        root = self.copy(CASES["approved-text-changed"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        with open(os.path.join(root, "design", "design-baseline.txt"), encoding="utf-8") as fh:
            self.assertNotIn("approved-text-changed", fh.read())
        self.assertEqual(run(root, "--strict")[0], 1)

    def test_a_line_shift_does_not_make_a_baselined_finding_new(self):
        root = self.copy(CASES["gap-untracked"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        apply(root, [(IMPL, "## Seams", "Some added text above.\n\nMore.\n\n## Seams")])
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)

    def test_every_kind_has_a_test(self):
        checks_dir = os.path.join(SRC, "dq_design", "checks")
        src = "\n".join(open(os.path.join(checks_dir, f), encoding="utf-8").read()
                        for f in sorted(os.listdir(checks_dir)) if f.endswith(".py"))
        emitted = set(re.findall(r'\(\(?"([a-z]+(?:-[a-z]+)+)"\s*,', src))
        emitted -= {"newly-approved", "newly-revised", "newly-modified", "workflow-pin-old",
                     "modification-chain-deep"}  # notices, not findings; their own tests cover them
        tested = {k.split("#")[0] for k in CASES} | {"status-stale"}
        missing = sorted(emitted - tested - UNTESTED)
        self.assertEqual(missing, [], "checks/ reports these kinds and no case in CASES breaks the fixture for them")


# ------------------------------------------------------------------------------------------------- the config file

# A project whose settings differ from the defaults in every table: other folder and file names, a narrower prefix, other id
# project prefix, other output paths (the id letters and the status words are fixed, TC-D81). variant() rewrites FIXTURE to match, and the result must check clean.
VARIANT_TOML = """schema = 1

[project]
name = "Acme"
docs = "notes"
readme = "INDEX.md"
stale_days = 30

[layout]
design_file = "design-notes.md"
implementation_file = "impl.md"
history_dir = "archive"
top_level_ignore = ["RULES.md"]
unlisted_dirs = ["scratch"]
diagram_aliases = ["KP=KQ"]

[approval]
bypass_env = "ACME_ALLOW_EDIT"

[manual]
folder = "guides"
covers_keyword = "applies-to"
stub_marker = "<!-- draft -->"
ignore_files = ["INDEX.md"]

[ids]
prefix = "[KP][XY]"
project_prefix = "W"

[changes]
folder = "requests"

[output]
html = "out/overview.html"
markdown = "notes/STATUS-OVERVIEW.md"
json = "out/overview.json"
baseline = "notes/baseline.txt"
icon = "notes/logo.png"

[notify]
urls = []
glyph = "🧪"

[work]
commit_per_implementation_item = true
"""
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + bytes(range(32))  # not a real picture; the tool never decodes an icon
def variant(path, text):
    """One file of FIXTURE as the project of VARIANT_TOML writes it: (new path, new text)."""
    if path == "design/README.md":
        path = "notes/INDEX.md"
    elif path.startswith("manual/"):
        path = "guides/" + path[len("manual/"):]
    elif path.startswith("design/changes/"):
        path = re.sub(r"P-C(\d+)-", r"W-C\1-", "notes/requests/" + path[len("design/changes/"):])
    elif path.startswith("design/"):
        path = "notes/" + path[len("design/"):]
        path = re.sub(r"/design\.md$", "/design-notes.md", path)
        path = re.sub(r"/implementation\.md$", "/impl.md", path)
    text = text.replace("manual/", "guides/").replace("<!-- covers:", "<!-- applies-to:")
    text = re.sub(r"\bP-C(\d+)", r"W-C\1", text)  # change ids: the project prefix
    return path, text


def build_variant(base):
    for path, text in FIXTURE.items():
        write(os.path.join(base, *variant(path, text)[0].split("/")), variant(path, text)[1])
    write(os.path.join(base, "notes", "scratch", "design-notes.md"), "# Scratch\n")  # a folder of unlisted_dirs
    write(os.path.join(base, "dq-design.toml"), VARIANT_TOML)
    with open(os.path.join(base, "notes", "logo.png"), "wb") as fh:  # OV-D58: an icon at a non-default path
        fh.write(PNG_BYTES)
    git(base, "init", "-q")
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "fixture")
    r = sh(base, PY, "-m", "dq_design", "build", "--root", base, env=PKG_ENV)
    assert r.returncode == 0, r.stderr
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "status")


def run_json(root, *args):
    """Runs the tool in a copy of a fixture; returns (returncode, the JSON it wrote or None, stderr)."""
    out = os.path.join(root, "..", "run.json")
    if os.path.exists(out):
        os.remove(out)
    r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", os.path.join(root, "..", "run.html"), "--json", out, *args,
           env=PKG_ENV)
    data = None
    if os.path.exists(out):
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
    return r.returncode, data, r.stderr


def counts(data):
    return [data["root"]["counts"]] + [s["counts"] for l in data["layers"] for s in l["subsystems"]]


CONFIG_ERRORS = [
    ("", "schema = 1"),
    ("schema = 2\n", "schema = 1"),
    ("schema = 1\n[checks]\nmodification_chain_depth = -1\n", "modification_chain_depth must be 0"),
    ("schema = 1\n[checks]\ndecision_max_chars = 0\n", "decision_max_chars must be"),
    ("schema = 1\n[nope]\n", "unknown table [nope]"),
    ("schema = 1\n[project]\ncolour = 1\n", "unknown key colour in [project]"),
    ("schema = 1\n[project]\ndocs = 3\n", "must be a string"),
    ("schema = 1\n[project]\nstale_days = true\n", "must be an integer"),
    ("schema = 1\n[project]\nstale_days = 0\n", "at least 1"),
    ("schema = 1\n[project]\ndocs = '/abs'\n", "relative to the project root"),
    ("schema = 1\n[project]\ndocs = '../up'\n", "inside the project root"),
    ("schema = 1\n[layout]\ndesign_file = 'a/b.md'\n", "plain name"),
    ("schema = 1\n[ids]\ndecision = 'D'\n", "unknown key decision in [ids]"),  # TC-D81: fixed, not a setting
    ("schema = 1\n[ids]\ngoal = 'G'\n", "unknown key goal in [ids]"),
    ("schema = 1\n[goals]\nword = 'goal'\n", "unknown key word in [goals]"),
    ("schema = 1\n[ids]\nprefix = '([A-Z]{2})'\n", "capturing groups"),
    ("schema = 1\n[ids]\nprefix = '[A-Z'\n", "not a valid regex"),
    ("schema = 1\n[source]\ntest_name = '[a-z'\n", "[source] test_name is not a valid regex"),
    ("schema = 1\n[source]\ntest_name = '^px_d(?P<number>[0-9]+)'\n", "needs the named groups"),
    ("schema = 1\n[source]\npython_tests = []\n", "python_tests needs at least one glob pattern"),
    ("schema = 1\n[status.decision]\nproposed = 'maybe'\n", "unknown key decision in [status]"),
    ("schema = 1\n[checks]\ndisable_kinds = ['made-up']\n", "not a finding kind"),
    ("schema = 1\n[work]\ncommit_per_implementation_item = 'yes'\n", "must be true or false"),  # TC-D106
    ("schema = 1\n[work]\ncommit_per_item = true\n", "unknown key commit_per_item in [work]"),
    ("schema = 1\n[source]\nlanguages = ['cobol']\n", "the adapters are"),
    ("schema = 1\n[source]\nroots = ['/abs']\n", "relative to the project root"),
    ("schema = 1\n[source]\nskip_dirs = ['a/b']\n", "plain folder names"),
    ("schema = 1\n[project\n", "dq-design.toml"),
    ("schema = 1\n[ids]\nproject_prefix = 'PX'\n", "could be a subsystem prefix"),
    ("schema = 1\n[ids]\nproject_prefix = 'p'\n", "must be capital letters"),
    ("schema = 1\n[ids]\nchange = 'C'\n", "unknown key change in [ids]"),
    ("schema = 1\n[changes]\nfolder = '../up'\n", "inside the project root"),
    ("schema = 1\n[projects.Healthly]\n", "lower-case letters and digits"),
    ("schema = 1\n[projects.health-ly]\n", "lower-case letters and digits"),
    ("schema = 1\n[projects]\nhealthly = 'x'\n", "must be a table"),
    ("schema = 1\n[projects.healthly]\ncolour = 'x'\n", "unknown key colour in [projects.healthly]"),
    ("schema = 1\n[projects.healthly]\npath = 3\n", "path must be a non-empty string"),
    ("schema = 1\n[projects.healthly]\nurl = ''\n", "url must be a non-empty string"),
    ("schema = 1\n[project]\nname = 'Healthly'\n[projects.healthly]\n", "is this project itself"),
    ("schema = 1\n[checks]\nunknown_prefix_skip = ['/abs']\n", "relative to the project root"),
    ("schema = 1\n[checks]\nunknown_prefix_skip = 'manual'\n", "must be a list of strings"),
]
# case of CASES -> the [checks] settings that turn its finding off
CHECK_SWITCHES = [
    ("coverage-missing", '[checks]\ndisable_kinds = ["coverage-missing"]\n'),
    ("gap-untracked", "[checks]\nknown_gaps = false\n"),
    ("coverage-none-reason", "[checks]\nno_code_reason = false\n"),
    ("approved-text-changed", "[checks]\napproval_guard = false\n"),
    ("source-unknown-ref", "[checks]\nsource = false\n"),
    ("manual-stub", "[checks]\nmanual = false\n"),
    ("id-unknown-prefix", "[checks]\nprojects = false\n"),
    ("project-id-unresolved", '[checks]\nprojects = false\n[projects.other]\npath = "other"\n'),
    # the case adds a decision that no item covers, so that finding goes off too
    ("id-gap", '[checks]\nlayout = false\ndisable_kinds = ["coverage-missing"]\n'),
    ("readme-row-malformed", "[checks]\nreadme = false\n"),
    ("change-outcome", "[checks]\nchanges = false\n"),  # an Outcome is not in STATUS.md, so it stays current
]


class ConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-config-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.variant = os.path.join(cls.tmp, "variant", "repo")
        build_variant(cls.variant)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def copy(cls, root, edits=()):
        cls.n += 1
        top = os.path.join(cls.tmp, "case%d" % cls.n)
        shutil.copytree(os.path.dirname(root), top)
        out = os.path.join(top, "repo")
        apply(out, edits)
        return out

    def test_the_defaults_are_the_agreed_ones(self):
        r = sh(self.base, PY, "-m", "dq_design", "--root", self.base, "--show-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        shown = tomllib.loads(r.stdout)
        self.assertEqual(shown.pop("schema"), 1)
        shown.setdefault("init", {})  # an empty [init] table is not printed (TC-D32 (3))
        shown.setdefault("projects", {})  # nor an empty [projects] table (MC-D7)
        self.assertEqual(shown["notify"].pop("glyph"), config.default_config().notify_glyph(self.base))  # MC-D13
        expected = dict(config.default_config().data, notify={"urls": []})
        expected["ids"] = dict(expected["ids"], enabled=False)  # the fixture switches the check of TC-D116 off (build_base)
        expected["checks"] = dict(expected["checks"], titles=False)  # and the group of CX-D53, its records being untitled
        self.assertEqual(shown, expected)
        self.assertEqual(shown["output"], {
            "html": "target/design-overview.html", "markdown": "design/STATUS.md",
            "json": "target/design-overview.json", "baseline": "design/design-baseline.txt",
            "icon": "design/favicon.svg"})
        self.assertNotIn("pre-coding-checklist.md", shown["layout"]["top_level_ignore"])
        self.assertEqual(shown["ids"], {"prefix": "[A-Z]{2,3}", "project_prefix": "P", "enabled": False,
                                        "remote": "origin", "namespace": "dq-design/ids"})  # TC-D112 (5)
        self.assertEqual(shown["changes"], {"folder": "changes"})
        self.assertEqual(shown["goals"], {"folder": "goals"})
        self.assertEqual(shown["status"], {"git_age": True})  # MC-D11: the only key of [status]
        self.assertEqual(shown["work"], {"commit_per_implementation_item": False})  # TC-D106: off by default
        self.assertTrue(shown["checks"]["changes"])

    def test_a_config_round_trips_through_show_config(self):
        r = sh(self.variant, PY, "-m", "dq_design", "--root", self.variant, "--show-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        shown, written = tomllib.loads(r.stdout), tomllib.loads(VARIANT_TOML)
        for table in ("checks", "source", "evidence", "worktree", "claims", "perf", "status"):  # the file does not set these
            default = config.default_config().data[table]
            if table == "checks":  # `write` switches the group of CX-D53 off in a fixture file, its records being untitled
                default = dict(default, titles=False)
            self.assertEqual(shown.pop(table), default)
        self.assertEqual(shown.pop("goals"), config.default_config().data["goals"])  # the file does not set them either
        for key in ("enabled", "remote", "namespace"):  # TC-D112 (5): the file sets only prefix and project_prefix of [ids]
            self.assertEqual(shown["ids"].pop(key), config.default_config().data["ids"][key])
        self.assertEqual(shown, written)

    def test_a_bad_config_is_refused_with_a_message(self):
        for text, expected in CONFIG_ERRORS:
            root = self.copy(self.base)
            write(os.path.join(root, "dq-design.toml"), text)
            rc, _, _, _, err = run(root, "--strict")
            self.assertEqual(rc, 2, "%r: %s" % (text, err))
            self.assertIn(expected, err, text)
            self.assertIn("error:", err)
        root = self.copy(self.base)
        rc, _, _, _, err = run(root, "--config", "nowhere.toml")
        self.assertEqual(rc, 2)
        self.assertIn("does not exist", err)

    def test_every_finding_kind_is_known_to_the_config(self):
        checks_dir = os.path.join(SRC, "dq_design", "checks")
        src = "\n".join(open(os.path.join(checks_dir, f), encoding="utf-8").read()
                        for f in sorted(os.listdir(checks_dir)) if f.endswith(".py"))
        emitted = set(re.findall(r'\(\(?"([a-z]+(?:-[a-z]+)+)"\s*,', src)) | {"evidence-missing-path",
                                                                                "deliverable-missing-path", "status-stale"}
        emitted -= {"newly-approved", "newly-revised", "newly-modified", "workflow-pin-old",
                     "modification-chain-deep"}  # notices, not findings
        self.assertEqual(sorted(emitted - set(config.ALL_KINDS)), [], "kinds the code reports that the config does not know")
        tested = {k.split("#")[0] for k in CASES} | {"status-stale"}
        self.assertEqual(sorted(set(config.ALL_KINDS) - tested - UNTESTED), [], "kinds the config lists that no case breaks")

    def test_the_settings_of_a_different_project_check_clean_and_count_the_same(self):
        rc, data, err = run_json(self.variant, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertEqual((data["problems"], data["checks"]), ([], []))
        rc, base_data, err = run_json(self.base, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertEqual(counts(data), counts(base_data))
        self.assertGreater(data["root"]["counts"]["d_approved"], 0)
        self.assertGreater(data["root"]["counts"]["i_done"], 0)

    def test_cx_d47_the_variant_fixture_with_a_goal_checks_clean_and_the_goal_has_a_copy(self):
        goal_text = ("# W-G1 Goal\n\nSummary: W-G1 Status: planned Desc: An outcome.\n\n- *Created:* 2026-12-01\n"
                     "- *Needs:* `PX-I2`\n- *Excludes:*\n- *Done when:* It works.\n- *Outcome:*\n")
        ids_off = ("dq-design.toml", 'project_prefix = "W"', 'project_prefix = "W"\nenabled = false')  # not the check of TC-D116
        root = self.copy(self.variant, [("notes/goals/W-G1-goal.md", None, goal_text), ids_off])
        rc, data, err = run_json(root, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertEqual((data["problems"], data["checks"]), ([], []))
        self.assertTrue(os.path.exists(os.path.join(root, "..", "run.files", "notes", "goals", "W-G1-goal.md.html")))

    def test_the_project_name_and_the_output_paths_come_from_the_config(self):
        root = self.copy(self.variant)
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "--strict", "--json", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, "out", "overview.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("<h1>Acme design overview</h1>", page)
        self.assertTrue(os.path.exists(os.path.join(root, "out", "overview.json")))
        with open(os.path.join(root, "notes", "STATUS-OVERVIEW.md"), encoding="utf-8") as fh:
            self.assertIn("# Acme design status", fh.read())
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--root", root, "--allow-new", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "notes", "baseline.txt")))
        self.assertFalse(os.path.exists(os.path.join(root, "design")))
        self.assertIn("data:image/png;base64,%s" % base64.b64encode(PNG_BYTES).decode(), page)  # OV-D58

    def ov_d58_pages(self, root, toml=None, icon_file=None, verbose=True):
        """Builds the pages of a copy of the base fixture into a fresh folder; returns (the result, the folder). `toml`
        is the text of its dq-design.toml, `icon_file` a (path, bytes) to put in it first."""
        if toml is not None:
            write(os.path.join(root, "dq-design.toml"), toml)
        if icon_file:
            os.makedirs(os.path.dirname(os.path.join(root, icon_file[0])), exist_ok=True)
            with open(os.path.join(root, icon_file[0]), "wb") as fh:
                fh.write(icon_file[1])
        folder = os.path.join(os.path.dirname(root), "pages")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", os.path.join(folder, "index.html"),
               *(["--verbose"] if verbose else []), env=PKG_ENV)
        return r, folder

    @staticmethod
    def ov_d58_html_files(folder):
        return sorted(os.path.join(d, n) for d, _, names in os.walk(folder) for n in names if n.endswith(".html"))

    def test_ov_d58_the_default_file_is_embedded_in_all_three_kinds_of_page(self):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>'
        root = self.copy(self.base)
        r, folder = self.ov_d58_pages(root, icon_file=("design/favicon.svg", svg))
        self.assertEqual(r.returncode, 0, r.stderr)
        link = '<link rel=icon href="data:image/svg+xml;base64,%s">' % base64.b64encode(svg).decode()
        pages = self.ov_d58_html_files(folder)
        names = [os.path.relpath(p, folder).replace("\\", "/") for p in pages]
        self.assertIn("index.html", names)
        self.assertTrue(any(n.startswith("index-deferred-") for n in names), names)
        self.assertTrue(any(n.startswith("index.files/") for n in names), names)
        for page in pages:
            with open(page, encoding="utf-8") as fh:
                text = fh.read()
            self.assertEqual(text.count(link), 1, page)
            self.assertLess(text.index(link), text.index("<title>"), page)

    def test_ov_d58_no_file_means_no_link_and_an_empty_setting_turns_it_off(self):
        root = self.copy(self.base)
        r, folder = self.ov_d58_pages(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        for page in self.ov_d58_html_files(folder):
            with open(page, encoding="utf-8") as fh:
                self.assertNotIn("rel=icon", fh.read(), page)
        root = self.copy(self.base)
        r, folder = self.ov_d58_pages(root, toml="schema = 1\n[output]\nicon = ''\n",
                                      icon_file=("design/favicon.svg", b"<svg/>"))
        self.assertEqual(r.returncode, 0, r.stderr)
        for page in self.ov_d58_html_files(folder):
            with open(page, encoding="utf-8") as fh:
                self.assertNotIn("rel=icon", fh.read(), page)

    def test_ov_d58_a_named_icon_that_cannot_be_used_stops_the_run_with_its_name(self):
        for toml, icon_file, expected in [
                ("schema = 1\n[output]\nicon = 'art/none.svg'\n", None, "art/none.svg"),
                ("schema = 1\n[output]\nicon = 'art/logo.gif'\n", ("art/logo.gif", b"GIF89a"), "art/logo.gif"),
                ("schema = 1\n[output]\nicon = 'art/big.svg'\n", ("art/big.svg", b"x" * (16 * 1024 + 1)), "art/big.svg"),
                ("schema = 1\n[output]\nicon = '/abs/logo.svg'\n", None, "relative to the project root")]:
            root = self.copy(self.base)
            r, folder = self.ov_d58_pages(root, toml=toml, icon_file=icon_file)
            self.assertEqual(r.returncode, 2, "%s: %s" % (toml, r.stderr))
            self.assertIn(expected, r.stderr)
            self.assertFalse(os.path.exists(folder), toml)
        root = self.copy(self.base)  # exactly 16 KB is allowed
        r, _ = self.ov_d58_pages(root, toml="schema = 1\n[output]\nicon = 'art/ok.svg'\n",
                                 icon_file=("art/ok.svg", b"x" * (16 * 1024)))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_ov_d58_png_and_ico_get_their_mime_type(self):
        for ext, mime in [("png", "image/png"), ("ico", "image/x-icon"), ("SVG", "image/svg+xml")]:
            root = self.copy(self.base)
            r, folder = self.ov_d58_pages(root, toml="schema = 1\n[output]\nicon = 'art/logo.%s'\n" % ext,
                                          icon_file=("art/logo.%s" % ext, b"\x00\x01data"))
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(os.path.join(folder, "index.html"), encoding="utf-8") as fh:
                self.assertIn('<link rel=icon href="data:%s;base64,' % mime, fh.read())

    def test_ov_d58_an_edited_icon_rewrites_the_copies_and_an_unchanged_one_keeps_them(self):
        root = self.copy(self.base)
        r, _ = self.ov_d58_pages(root, icon_file=("design/favicon.svg", b"<svg>1</svg>"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(" 0 unchanged", r.stdout)
        r, _ = self.ov_d58_pages(root)
        self.assertIn(" 0 written", r.stdout)  # the same bytes: every copy is kept
        r, folder = self.ov_d58_pages(root, icon_file=("design/favicon.svg", b"<svg>2</svg>"))
        self.assertIn(" 0 unchanged", r.stdout)  # an edited icon: every copy is stale
        os.remove(os.path.join(root, "design", "favicon.svg"))
        r, folder = self.ov_d58_pages(root)  # a removed icon: stale again, and the links are gone
        self.assertIn(" 0 unchanged", r.stdout)
        for page in self.ov_d58_html_files(folder):
            with open(page, encoding="utf-8") as fh:
                self.assertNotIn("rel=icon", fh.read(), page)

    def test_ov_d58_show_config_lists_the_icon_and_init_mentions_it(self):
        r = sh(self.base, PY, "-m", "dq_design", "--root", self.base, "--show-config", env=PKG_ENV)
        self.assertIn('icon = "design/favicon.svg"', r.stdout)
        root = os.path.join(self.tmp, "fresh")
        r = sh(self.tmp, PY, "-m", "dq_design", "init", "--root", root, "--yes", "--force-human", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("[output] icon", r.stdout + r.stderr)

    def test_the_variant_needs_its_config(self):
        root = self.copy(self.variant)
        os.remove(os.path.join(root, "dq-design.toml"))
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 2, err)  # its docs folder is not the default one
        # Each setting counts: put the config back with one setting changed and the project no longer checks clean.
        for old, new in [('docs = "notes"', 'docs = "design"'),
                         ('design_file = "design-notes.md"', 'design_file = "design.md"'),
                         ('prefix = "[KP][XY]"', 'prefix = "[PQ][XY]"'),
                         ('folder = "guides"', 'folder = "manual"'),
                         ('covers_keyword = "applies-to"', 'covers_keyword = "covers"'),
                         ('unlisted_dirs = ["scratch"]', 'unlisted_dirs = []'),
                         ('folder = "requests"', 'folder = "changes"'),
                         ('project_prefix = "W"', 'project_prefix = "Z"')]:
            root = self.copy(self.variant)
            write(os.path.join(root, "dq-design.toml"), VARIANT_TOML.replace(old, new))
            rc, _, _, _, err = run(root, "--strict")
            self.assertEqual(rc, 2 if old.startswith("docs") else 1, "%s -> %s: %s" % (old, new, err))

    def test_the_manual_stub_marker_and_the_approval_bypass_come_from_the_config(self):
        root = self.copy(self.variant, [("guides/start.md", "# Start", "<!-- draft -->\n# Start")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertIn("manual-stub", kinds, err)
        root = self.copy(self.variant, [("guides/start.md", "# Start", "<!-- stub -->\n# Start")])
        self.assertEqual(run(root, "--strict")[0], 0)  # the default marker means nothing here
        root = self.copy(self.variant, [("notes/kinds/example/design-notes.md", "A kind exists.", "A kind is edited.")])
        self.assertEqual(run(root, "--strict")[0], 1)
        # the variant's prefix is [KP][XY], so its approved decision is KX-A1 in kinds/example
        rc, _, _, _, err = run(root, "--strict", env={"DQ_DESIGN_ALLOW_APPROVED_EDIT": "1"})
        self.assertEqual(rc, 1, "the default variable name must mean nothing here: " + err)
        rc, _, _, _, err = run(root, "--strict", env={"ACME_ALLOW_EDIT": "1"})
        self.assertEqual(rc, 0, err)
        self.assertIn("notice[approved-text-changed]", err)

    def test_a_diagram_alias_lets_a_subsystem_use_another_box(self):
        diagram = "\n```mermaid\nflowchart TB\n  KE -.-> PX\n```\n"
        edits = [("design/README.md", "| `PY-` | Other | `platform/other/` |\n",
                  "| `PY-` | Other | `platform/other/` |\n" + diagram), CASES["layer-direction"][0]]
        root = self.copy(self.base, edits)
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertIn("layer-direction", kinds, err)
        write(os.path.join(root, "dq-design.toml"), 'schema = 1\n\n[layout]\ndiagram_aliases = ["KX=KE"]\n')
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertNotIn("layer-direction", kinds, err)

    def test_a_group_or_a_kind_can_be_switched_off(self):
        for name, toml in CHECK_SWITCHES:
            root = self.copy(self.base, CASES[name])
            rc, kinds, _, _, err = run(root, "--strict")
            self.assertIn(name, kinds, "the case must fire without the switch: " + err)
            write(os.path.join(root, "dq-design.toml"), "schema = 1\n\n" + toml)
            rc, kinds, messages, _, err = run(root, "--strict")
            self.assertEqual((rc, messages), (0, []), "%s: %s" % (name, err))


JAVA_TESTS = """package acme;

// PX-D1 is cited in a comment
public class StartTest {
    @Test
    void px_d1_starts() {
        run(1);
    }

    @Test
    @Disabled
    void px_d1_skipped() {}

    @Test
    @Disabled("flaky on CI")
    void px_d1_skipped_with_reason() {}

    @org.junit.jupiter.api.Test @Disabled()
    public void px_d2_inline() {}

    void px_d1_helper() {
        return helper(2);
    }

    @ParameterizedTest
    void px_d99_unknown(int x) {}
}
"""


class ProjectsConfigTests(unittest.TestCase):
    """MC-D7 (the [projects] table) and MC-D8 (the local settings file)."""

    SHARED = 'schema = 1\n\n[projects.healthly]\nurl = "https://example.com/healthly"\n'
    LOCAL = 'schema = 1\n\n[projects.healthly]\npath = "../healthly"\n'

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-projects-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self, edits=()):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, edits)
        return root

    def shown(self, root, *args):
        r = sh(root, PY, "-m", "dq_design", "--root", root, "--show-config", *args, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_mc_d7_a_listed_project_has_a_path_and_a_url_and_both_are_optional(self):
        root = self.copy([("dq-design.toml", None, self.SHARED + "\n[projects.other]\n")])
        cfg = config.load(root)
        self.assertEqual(cfg.projects, {"healthly": {"url": "https://example.com/healthly"}, "other": {}})
        self.assertIsNone(cfg.project_checkout("healthly", root))
        self.assertIsNone(cfg.project_checkout("nobody", root))
        shown = tomllib.loads(self.shown(root))
        self.assertEqual(shown["projects"], cfg.projects)
        self.assertEqual(run(root, "--strict")[0], 0)

    def test_mc_d7_a_relative_path_is_taken_from_the_project_root_and_an_absolute_one_is_kept(self):
        root = self.copy([("dq-design.toml", None, 'schema = 1\n[projects.a]\npath = "../a"\n'
                                                  '[projects.b]\npath = "%s"\n' % os.path.abspath(self.tmp).replace("\\", "/"))])
        cfg = config.load(root)
        self.assertEqual(cfg.project_checkout("a", root), os.path.normpath(os.path.join(root, "..", "a")))
        self.assertEqual(cfg.project_checkout("b", root), os.path.normpath(os.path.abspath(self.tmp)))

    def test_mc_d7_a_bad_projects_table_stops_the_run(self):
        for text, expected in CONFIG_ERRORS:
            if "[projects" not in text:
                continue
            root = self.copy([("dq-design.toml", None, text)])
            rc, _, _, _, err = run(root, "--strict")
            self.assertEqual(rc, 2, "%r: %s" % (text, err))
            self.assertIn(expected, err, text)

    def test_mc_d8_the_local_file_is_laid_over_the_shared_one(self):
        root = self.copy([("dq-design.toml", None, self.SHARED + '\n[source]\nroots = ["core"]\n'),
                          ("dq-design.local.toml", None, self.LOCAL + '\n[source]\nroots = ["src", "tests"]\n'
                                                                    '[checks]\nno_code_reason = true\n')])
        cfg = config.load(root)
        self.assertEqual(cfg.projects["healthly"], {"url": "https://example.com/healthly", "path": "../healthly"})
        self.assertEqual(cfg.source_roots, ["src", "tests"])  # a list is replaced whole, not appended
        self.assertTrue(cfg.enabled("no_code_reason"))  # any table is accepted
        self.assertEqual(cfg.local_file, os.path.join(root, "dq-design.local.toml"))

    def test_mc_d8_a_missing_local_file_changes_nothing(self):
        root = self.copy([("dq-design.toml", None, self.SHARED)])
        cfg = config.load(root)
        self.assertEqual(cfg.projects, {"healthly": {"url": "https://example.com/healthly"}})
        self.assertEqual(cfg.local_keys, frozenset())
        self.assertNotIn("# from", self.shown(root))
        self.assertEqual(run(root, "--strict")[0], 0)

    def test_mc_d8_a_local_file_beside_no_shared_file_is_not_read(self):
        # the local file means nothing without a dq-design.toml next to it: the defaults apply
        root = self.copy([("$git", "rm", "-q", "-f", "dq-design.toml"), ("dq-design.local.toml", None, self.LOCAL)])
        self.assertEqual(config.load(root).projects, {})

    def test_mc_d8_show_config_marks_the_values_that_came_from_the_local_file(self):
        root = self.copy([("dq-design.toml", None, self.SHARED), ("dq-design.local.toml", None, self.LOCAL)])
        out = self.shown(root)
        self.assertIn('path = "../healthly"  # from dq-design.local.toml', out)
        self.assertIn('url = "https://example.com/healthly"\n', out)
        shown = tomllib.loads(out)  # the marks are comments, so the output is still TOML
        self.assertEqual(shown["projects"]["healthly"]["path"], "../healthly")

    def test_mc_d8_a_problem_in_the_local_file_names_that_file(self):
        for text, expected in [("schema = 1\n[nope]\n", "unknown table [nope]"),
                               ("schema = 2\n", "schema must be 1"),
                               ("schema = 1\n[projects.Bad]\n", "lower-case"),
                               ("schema = 1\n[project\n", "dq-design.local.toml")]:
            root = self.copy([("dq-design.toml", None, self.SHARED), ("dq-design.local.toml", None, text)])
            rc, _, _, _, err = run(root, "--strict")
            self.assertEqual(rc, 2, "%r: %s" % (text, err))
            self.assertIn("dq-design.local.toml", err)
            self.assertIn(expected, err)

    def test_mc_d8_a_bad_value_names_the_file_that_causes_it(self):
        ok = "schema = 1\n"
        stale = "schema = 1\n[project]\nstale_days = 0\n"
        same = "schema = 1\n[layout]\ndesign_file = 'implementation.md'\n"  # wrong only beside the other default
        kinds = "schema = 1\n[checks]\ndisable_kinds = ['nope']\n"
        for shared, local, name, expected in [
                (ok, stale, "dq-design.local.toml", "stale_days"),
                (ok, same, "dq-design.local.toml", "must differ"),
                (stale, ok, "dq-design.toml", "stale_days"),
                (stale, kinds, "dq-design.toml", "stale_days"),  # the shared file's error is the one reported
                (kinds, stale, "dq-design.local.toml", "stale_days")]:
            with self.assertRaises(config.ConfigError) as caught:
                config.load_text(shared, "dq-design.toml", local, "dq-design.local.toml")
            message = str(caught.exception)
            self.assertTrue(message.startswith(name + ": "), message)
            self.assertIn(expected, message)

    def test_mc_d8_the_local_file_may_leave_out_schema(self):
        root = self.copy([("dq-design.toml", None, self.SHARED),
                          ("dq-design.local.toml", None, '[projects.healthly]\npath = "../healthly"\n')])
        self.assertEqual(config.load(root).projects["healthly"]["path"], "../healthly")

    def test_mc_d8_the_local_file_is_looked_up_next_to_the_file_named_by_config(self):
        root = self.copy([("conf/shared.toml", None, self.SHARED), ("conf/dq-design.local.toml", None, self.LOCAL),
                          ("dq-design.local.toml", None, 'schema = 1\n[projects.wrong]\n')])
        cfg = config.load(root, os.path.join(root, "conf", "shared.toml"))
        self.assertEqual(sorted(cfg.projects), ["healthly"])
        self.assertEqual(cfg.projects["healthly"]["path"], "../healthly")

    def test_mc_d8_a_generated_file_is_the_same_with_and_without_a_local_path(self):
        shared = self.copy([("dq-design.toml", None, self.SHARED)])
        local = self.copy([("dq-design.toml", None, self.SHARED), ("dq-design.local.toml", None, self.LOCAL)])
        outputs = {}
        for name, root in (("shared", shared), ("local", local)):
            rc, data, err = run_json(root, "--strict")
            self.assertEqual(rc, 0, err)
            files = {}
            for rel in ("design/STATUS.md", "design/changes.md"):
                with open(os.path.join(root, rel), encoding="utf-8") as fh:
                    files[rel] = fh.read()
            page = os.path.join(root, "..", "run.html")
            with open(page, encoding="utf-8") as fh:
                files["html"] = re.sub(r"on \d{4}-\d\d-\d\d[^<]*", "", fh.read())
            files["json"] = json.dumps(data, sort_keys=True)
            outputs[name] = files
        for key in outputs["shared"]:
            self.assertEqual(outputs["shared"][key], outputs["local"][key], key)
            self.assertNotIn("../healthly", outputs["local"][key], key)


    # ---- MI-D20: the form <project>-<id>

    HEALTHLY = ("dq-design.toml", None, "schema = 1\n[projects.acme]\n")

    def test_mi_d20_a_listed_projects_id_is_not_one_of_this_projects(self):
        cited = [(DES, BOTH, BOTH + " (see acme-PX-D99 and acme-P-C77).")]
        rc, kinds, messages, _, err = run(self.copy(cited))  # not listed: read as PX-D99, which does not exist
        self.assertIn("dangling-ref", kinds, messages)
        rc, kinds, messages, _, err = run(self.copy([self.HEALTHLY] + cited), "--strict")
        self.assertFalse({"dangling-ref", "project-id-misplaced"} & kinds, messages)

    def test_mi_d20_the_grammar_reads_the_form_and_leaves_it_out_of_the_projects_ids(self):
        g = Grammar(config.load_text("schema = 1\n[projects.acme]\n[projects.other]\n", "t"), None)
        text = "acme-PS-D21 and PX-D3, other-P-C3, P-C4, acme-PS-D1 to acme-PS-D3"
        self.assertEqual(g.expand(text), ["PX-D3"])
        self.assertEqual(g.change_re.findall(text), ["P-C4"])
        self.assertEqual(g.id_link_re.findall(text), ["PX-D3", "P-C4"])
        self.assertEqual(g.foreign_refs(text), [("acme", "PS-D21"), ("other", "P-C3"), ("acme", "PS-D1"),
                                                ("acme", "PS-D3")])
        self.assertEqual(Grammar(config.default_config(), None).foreign_refs(text), [])  # no project listed

    def test_mi_d20_the_form_is_reported_where_an_id_of_this_project_must_stand(self):
        for edit in [(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2`, `acme-PX-D88`"),
                     (IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Implementation Item Dependencies:* `PX-I1`, `acme-PX-I5`"),
                     (IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc",
                      "Summary: PX-I2 Status: blocked Blocked By: acme-PX-I66 Desc"),
                     (C1, "- *Spawned:* `PX-D3`", "- *Spawned:* `PX-D3`, `acme-PX-D9`"),
                     (DES, "(done; by PX-D2)", "(done; by acme-PX-D2)")]:
            rc, kinds, messages, _, err = run(self.copy([self.HEALTHLY, edit]))
            self.assertIn("project-id-misplaced", kinds, "%s: %s" % (edit[2], messages))
            self.assertTrue(any("acme-" in m for m in messages if m.startswith("project-id-misplaced")), messages)
            # and the form never becomes an unknown id of this project
            self.assertFalse({"covers-unknown", "depends-unknown", "blocked-by-unknown", "change-question-ref"} & kinds,
                             messages)

    def test_mi_d20_the_form_in_a_wrapped_value_is_reported_on_its_own_line(self):
        wrapped = (IMPL, "- *Implementation Item Dependencies:* `PX-I1`", "- *Implementation Item Dependencies:* `PX-I1`,\n  `acme-PX-I5`")
        rc, kinds, messages, _, err = run(self.copy([self.HEALTHLY, wrapped]))
        self.assertIn("project-id-misplaced", kinds, messages)

    def test_mi_d20_an_id_of_this_project_in_those_fields_is_not_reported(self):
        rc, kinds, messages, _, err = run(self.copy([self.HEALTHLY]), "--strict")
        self.assertEqual((rc, messages), (0, []), err)


    # ---- CX-D20: other projects' ids are checked

    def test_cx_d20_an_id_in_a_listed_checkout_is_found_and_a_missing_or_superseded_one_is_reported(self):
        cite = lambda *ids: [(DES, BOTH, BOTH + " (see %s)." % " and ".join(ids))]
        rc, kinds, messages, _, err = run(self.copy(OTHER_PROJECT + cite("other-PX-D1", "other-P-C1")), "--strict")
        self.assertNotIn("project-id-unresolved", kinds, messages)
        rc, kinds, messages, _, err = run(self.copy(OTHER_PROJECT + cite("other-PX-D1", "other-PX-D77")))
        unresolved = [m for m in messages if m.startswith("project-id-unresolved")]
        self.assertEqual(len(unresolved), 1, messages)
        self.assertIn("other-PX-D77 does not exist in the checkout of other", unresolved[0])
        gone = ("other/" + DES, "- **PX-D1** *(approved)* The service starts and says so.",
                "- **PX-D1** *(superseded; by PX-D2)* The service starts and says so.")
        rc, kinds, messages, _, err = run(self.copy(OTHER_PROJECT + [gone] + cite("other-PX-D1")))
        self.assertTrue(any("other-PX-D1 is superseded in the checkout of other" in m for m in messages), messages)

    # ---- CX-D47: a goal is a defined id

    def goal_in_other(self, number=1, status="planned"):
        path, _, text = goal(number, status, "`PX-I2`")
        return ("other/" + path, None, text)

    def test_cx_d47_a_goal_the_checkout_defines_is_not_reported_and_one_it_lacks_is(self):
        cite = lambda *ids: [(DES, BOTH, BOTH + " (see %s)." % " and ".join(ids))]
        for status in ("planned", "done", "dropped"):  # whatever its status
            with self.subTest(status=status):
                other = self.goal_in_other(1, status)
                rc, kinds, messages, _, err = run(self.copy(OTHER_PROJECT + [other] + cite("other-P-G1")), "--strict")
                self.assertNotIn("project-id-unresolved", kinds, messages)
        rc, kinds, messages, _, err = run(self.copy(OTHER_PROJECT + [self.goal_in_other()] + cite("other-P-G1", "other-P-G9")))
        unresolved = [m for m in messages if m.startswith("project-id-unresolved")]
        self.assertEqual(len(unresolved), 1, messages)
        self.assertIn("other-P-G9 does not exist in the checkout of other", unresolved[0])
        rc, kinds, messages, _, err = run(self.copy(OTHER_PROJECT + cite("other-P-G1")))  # the checkout has no goal
        self.assertTrue(any("other-P-G1 does not exist in the checkout of other" in m for m in messages), messages)

    def test_cx_d47_a_goal_id_is_in_defined_with_its_file_and_a_malformed_goal_is_not(self):
        from dq_design.model.build import build as build_model
        root = self.copy([goal(1, "planned", "`PX-I2`"), ("design/goals/P-G2-bad.md", None, "No heading here\n\nSummary: P-G2 Status: planned Desc: x.\n")])
        cfg = config.load(root, None)
        model = build_model(Grammar(cfg, root), git_age=False)
        self.assertEqual(model["defined"].get("P-G1"), "design/goals/P-G1-goal.md")
        self.assertNotIn("P-G2", model["defined"])
        self.assertIn("PX-D1", model["defined"])

    def test_cx_d47_a_link_to_a_goal_has_no_anchor_and_the_goal_file_has_an_html_copy(self):
        from dq_design.output import copies
        g = Grammar(config.default_config(), os.getcwd())
        defined = {"P-G1": "design/goals/P-G1-goal.md", "P-C1": "design/changes/2026/P-C1-x.md",
                   "PX-D1": "design/platform/example/design.md"}
        self.assertIsNotNone(g.whole_file_id_re.fullmatch("P-G1"))
        self.assertIsNotNone(g.whole_file_id_re.fullmatch("P-C1"))
        self.assertIsNone(g.whole_file_id_re.fullmatch("PX-D1"))
        self.assertIsNotNone(g.id_link_re.search("see P-G1."))
        out = copies.render("See P-G1, `P-C1` and PX-D1.\n", "design/platform/example/design.md", "design",
                            "../../../../repo/design/platform/example", g.copy_def_re, g.copy_item_head_re,
                            defined, g.id_link_re, g.whole_file_id_re)
        self.assertIn('<a href="../../goals/P-G1-goal.md.html">P-G1</a>', out)
        self.assertIn('<a href="../../changes/2026/P-C1-x.md.html">P-C1</a>', out)
        self.assertIn('<a href="#PX-D1">PX-D1</a>', out)
        # the heading of a goal file is not a link to itself, as for a change
        head = copies.render("# P-G1 Goal\n\nSee PX-D1.\n", "design/goals/P-G1-goal.md", "design", "../../../repo/design/goals",
                             g.copy_def_re, g.copy_item_head_re, defined, g.id_link_re, g.whole_file_id_re)
        self.assertIn('<h1 id="p-g1-goal">P-G1 Goal</h1>', head)
        root = self.copy([goal(1, "planned", "`PX-I2`"), (DES, BOTH, BOTH + " (see P-G1).")])
        page = os.path.join(root, "..", "g.html")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        files = os.path.join(root, "..", "g.files")
        with open(os.path.join(files, "design", "goals", "P-G1-goal.md.html"), encoding="utf-8") as fh:
            self.assertIn('<h1 id="p-g1-goal">P-G1 Goal</h1>', fh.read())
        with open(os.path.join(files, *DES.split("/")) + ".html", encoding="utf-8") as fh:
            self.assertRegex(fh.read(), r'<a href="[^"#]*P-G1-goal\.md\.html">P-G1</a>')

    def test_cx_d47_a_goal_of_another_project_links_to_its_file_without_an_anchor(self):
        cite = (DES, BOTH, BOTH + " (see other-P-G1).")
        root = self.copy(OTHER_PROJECT + [self.goal_in_other(), cite])
        page = os.path.join(root, "..", "f.html")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", page, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(root, "..", "f.files", *DES.split("/")) + ".html", encoding="utf-8") as fh:
            out = fh.read()
        self.assertRegex(out, r'<a href="file:[^"#]*/P-G1-goal\.md">other-P-G1</a>')

    def test_cx_d47_show_prints_a_goal_a_change_and_an_item_each_as_its_kind(self):
        root = self.copy([goal(1, "planned", "`PX-I2`")])
        for ident, header in (("P-G1", "== P-G1 (goal, planned);"), ("P-C1", "== P-C1 (change,"), ("PX-I1", "== PX-I1 (item,")):
            r = sh(root, PY, "-m", "dq_design", "--root", root, "show", ident, "--no-follow", env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(header, r.stdout)
        r = sh(root, PY, "-m", "dq_design", "--root", root, "show", "P-G9", env=PKG_ENV)
        self.assertNotEqual(r.returncode, 0)

    def test_cx_d47_the_tree_ids_hold_a_goal_through_defined_alone(self):
        from dq_design import ids as ids_mod
        from dq_design.model.build import build as build_model
        root = self.copy([goal(7, "planned", "`PX-I2`")])
        model = build_model(Grammar(config.load(root, None), root), git_age=False)
        self.assertEqual(ids_mod.tree_highest(model, "P-G"), 7)
        self.assertEqual(ids_mod.tree_highest(model, "P-C"), 3)
        self.assertIn("P-G7", ids_mod.tree_ids(model))

    def test_cx_d20_a_project_with_no_checkout_is_not_checked_and_prints_nothing(self):
        cite = [(DES, BOTH, BOTH + " (see other-PX-D77).")]
        for listing in ("[projects.other]\n", '[projects.other]\npath = "nowhere"\n',
                        '[projects.other]\npath = "design"\n'):  # no path, a missing folder, a folder with no design tree
            root = self.copy([("dq-design.toml", None, "schema = 1\n" + listing)] + cite)
            rc, kinds, messages, _, err = run(root)
            self.assertFalse({"project-id-unresolved", "id-unknown-prefix", "dangling-ref"} & kinds, messages)
            self.assertNotIn("other", err)

    def test_cx_d20_a_bare_id_with_an_unknown_prefix_is_reported_once_per_file(self):
        root = self.copy([(DES, BOTH, BOTH + " (see ZZ-D9, and ZZ-D9 again; also ZY-Q2).")])
        rc, kinds, messages, _, err = run(root, "--strict")
        found = sorted(re.search(r"\.md:\d+: (\S+) has the prefix", m).group(1)
                       for m in messages if m.startswith("id-unknown-prefix"))
        self.assertEqual(found, ["ZY-Q2", "ZZ-D9"], messages)  # ZZ-D9 twice in the file, reported once
        self.assertEqual(rc, 1)

    def test_cx_d20_the_form_with_a_listed_project_and_the_subsystems_own_ids_are_not_reported(self):
        root = self.copy([("dq-design.toml", None, "schema = 1\n[projects.other]\n"),
                          (DES, BOTH, BOTH + " (see other-ZZ-D9 and PX-D1).")])
        self.assertNotIn("id-unknown-prefix", run(root)[1])
        root = self.copy([(DES, BOTH, BOTH + " (see other-ZZ-D9).")])  # not listed: the id is bare, so it is reported
        self.assertIn("id-unknown-prefix", run(root)[1])

    def test_cx_d20_the_manual_pages_are_read_and_the_history_and_generated_files_are_not(self):
        rc, kinds, messages, _, err = run(self.copy([("manual/start.md", "# Start", "# Start\nSee ZZ-D9.")]))
        self.assertTrue(any(m.startswith("id-unknown-prefix: manual/start.md:") for m in messages), messages)
        root = self.copy([("design/history/old.md", None, "# Old\nSee ZZ-D9.\n")])
        self.assertNotIn("id-unknown-prefix", run(root)[1])

    def test_cx_d20_the_switch_turns_both_kinds_off(self):
        root = self.copy(OTHER_PROJECT + [(DES, BOTH, BOTH + " (see other-PX-D77 and ZZ-D9)."),
                                          ("dq-design.toml", "[projects.other]", "[checks]\nprojects = false\n[projects.other]")])
        rc, kinds, messages, _, err = run(root)
        self.assertFalse({"project-id-unresolved", "id-unknown-prefix"} & kinds, messages)


    # ---- CX-D21: folders where an unknown prefix is not read

    def test_cx_d21_a_listed_folder_is_not_read_for_unknown_prefixes(self):
        page = ("manual/start.md", "# Start", "# Start\nSee ZZ-D9.")
        skip = lambda *folders: ("dq-design.toml", None, "schema = 1\n[checks]\nunknown_prefix_skip = %s\n" % json.dumps(list(folders)))
        self.assertIn("id-unknown-prefix", run(self.copy([page]))[1])
        self.assertNotIn("id-unknown-prefix", run(self.copy([skip("manual"), page]))[1])
        self.assertNotIn("id-unknown-prefix", run(self.copy([skip("manual/"), page]))[1])
        # whole path segments: "man" is not "manual", and another folder is still read
        self.assertIn("id-unknown-prefix", run(self.copy([skip("man"), page]))[1])
        self.assertIn("id-unknown-prefix", run(self.copy([skip("core"), page]))[1])

    def test_cx_d21_the_source_scan_honours_the_list_too(self):
        edit = ("core/src/start.rs", "// PX-D1", "// PX-D1 and ZZ-D9")
        skip = ("dq-design.toml", None, 'schema = 1\n[checks]\nunknown_prefix_skip = ["core"]\n')
        self.assertIn("id-unknown-prefix", run(self.copy([edit]))[1])
        self.assertNotIn("id-unknown-prefix", run(self.copy([skip, edit]))[1])

    def test_cx_d21_a_cited_project_id_in_a_listed_folder_is_still_checked(self):
        root = self.copy(OTHER_PROJECT[1:] + [
            ("dq-design.toml", None, 'schema = 1\n[projects.other]\npath = "other"\n[checks]\nunknown_prefix_skip = ["manual"]\n'),
            ("manual/start.md", "# Start", "# Start\nSee other-PX-D77 and ZZ-D9.")])
        rc, kinds, messages, _, err = run(root)
        self.assertIn("project-id-unresolved", kinds, messages)
        self.assertNotIn("id-unknown-prefix", kinds, messages)

    # ---- CS-D10: the source scan reads the form too

    def test_cs_d10_the_form_in_a_comment_of_every_language_is_read_and_checked(self):
        for lang, ext, mark in (("rust", "rs", "//"), ("python", "py", "#"), ("java", "java", "//"), ("wit", "wit", "//")):
            toml = 'schema = 1\n[source]\nlanguages = ["%s"]\n[projects.other]\npath = "other"\n' % lang
            sources = [("core/src/x." + ext, None, "%s other-PX-D1 is there, other-PX-D77 is not, ZZ-D9 is bare, PX-D1\n" % mark)]
            root = self.copy(OTHER_PROJECT[1:] + [("dq-design.toml", None, toml)] + sources)
            rc, kinds, messages, _, err = run(root, "--strict")
            where = "core/src/x." + ext
            self.assertTrue(any(m.startswith("project-id-unresolved: %s:1: other-PX-D77 " % where) for m in messages),
                            "%s: %s" % (lang, messages))
            self.assertTrue(any(m.startswith("id-unknown-prefix: %s:1: ZZ-D9 " % where) for m in messages),
                            "%s: %s" % (lang, messages))
            self.assertFalse(any("other-PX-D1 " in m for m in messages), "%s: %s" % (lang, messages))  # exists there
            # the form is never one of this project's ids, so PX-D77 is not an unknown reference of ours
            self.assertNotIn("source-unknown-ref", kinds, "%s: %s" % (lang, messages))

    def test_cs_d10_the_projects_own_ids_in_the_source_are_unchanged(self):
        rc, kinds, messages, _, err = run(self.copy([("core/src/start.rs", "// PX-D1", "// PX-D1 and PX-D99")]), "--strict")
        self.assertIn("source-unknown-ref", kinds, messages)
        self.assertNotIn("id-unknown-prefix", kinds, messages)
        rc, kinds, messages, _, err = run(self.copy(), "--strict")
        self.assertEqual((rc, messages), (0, []), err)

    def test_mc_d8_a_tracked_local_file_is_a_finding_and_an_untracked_one_is_not(self):
        root = self.copy([("dq-design.toml", None, "schema = 1\n"), ("dq-design.local.toml", None, "schema = 1\n")])
        self.assertEqual(run(root, "--strict")[0], 0)  # present in the folder but not tracked: nothing
        git(root, "add", "dq-design.local.toml")
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertIn("local-config-tracked", kinds, messages)
        self.assertEqual(rc, 1, err)
        root = self.copy([("dq-design.local.toml", None, "schema = 1\n"), ("dq-design.toml", None, "schema = 1\n"
                          "[checks]\ndisable_kinds = [\"local-config-tracked\"]\n"),
                          ("$git", "add", "dq-design.local.toml")])
        self.assertNotIn("local-config-tracked", run(root, "--strict")[1])


class NotifyConfigTests(unittest.TestCase):
    """MC-D10 (the [notify] table)."""

    ONE = 'schema = 1\n\n[notify]\nurls = ["discord://123/s3cret"]\n'
    TWO = 'schema = 1\n\n[notify]\nurls = ["mailtos://user:hunter2@example.com", "json://localhost/s3cret"]\n'

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-notify-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self, shared, local=None):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        write(os.path.join(root, "dq-design.toml"), shared)
        if local is not None:
            write(os.path.join(root, "dq-design.local.toml"), local)
        return root

    def found(self, root, *args):
        rc, kinds, messages, _, err = run(root, "--strict", *args)
        return rc, [m for m in messages if m.startswith("notify-url-committed")], err

    def shown(self, root):
        r = sh(root, PY, "-m", "dq_design", "--root", root, "--show-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_mc_d10_the_list_is_empty_by_default(self):
        self.assertEqual(config.default_config().notify_urls, [])
        self.assertEqual(config.load_text("schema = 1\n[notify]\n", "t").notify_urls, [])

    def test_mc_d10_the_urls_are_read_from_either_file(self):
        self.assertEqual(config.load(self.copy(self.ONE)).notify_urls, ["discord://123/s3cret"])
        self.assertEqual(config.load(self.copy("schema = 1\n", self.ONE)).notify_urls, ["discord://123/s3cret"])
        self.assertEqual(len(config.load(self.copy(self.ONE, self.TWO)).notify_urls), 2)  # a list is replaced whole

    def test_mc_d10_a_bad_value_stops_the_run_and_is_not_repeated(self):
        for body, expected in [('urls = "json://s3cret"', "must be a list of strings"),
                               ("urls = [3]", "must be a list of strings"),
                               ('urls = ["s3cret"]', "entry 1 must be a URL"),
                               ('urls = ["json://a", ""]', "entry 2 must be a URL"),
                               ('urls = [" json://s3cret"]', "entry 1 must be a URL"),
                               ('urls = ["json://s3cret "]', "entry 1 must be a URL"),
                               ('urls = ["://s3cret"]', "entry 1 must be a URL"),
                               ('urls = ["json://"]', "entry 1 must be a URL"),
                               ('url = ["json://s3cret"]', "unknown key url in [notify]")]:
            bad = "schema = 1\n[notify]\n%s\n" % body
            for shared, local, name in ((bad, None, "dq-design.toml"), ("schema = 1\n", bad, "dq-design.local.toml")):
                rc, _, err = self.found(self.copy(shared, local))
                self.assertEqual(rc, 2, "%s: %s" % (body, err))
                self.assertIn(expected, err, body)
                self.assertIn(name, err, body)
                self.assertNotIn("s3cret", err, body)

    def test_mc_d10_show_config_masks_every_url(self):
        out = self.shown(self.copy(self.TWO))
        self.assertIn('urls = ["mailtos://****", "json://****"]\n', out)
        for secret in ("s3cret", "hunter2", "example.com", "localhost"):
            self.assertNotIn(secret, out)
        out = self.shown(self.copy(self.ONE, self.TWO))
        self.assertIn('urls = ["mailtos://****", "json://****"]  # from dq-design.local.toml', out)
        self.assertNotIn("s3cret", out)
        self.assertEqual(tomllib.loads(out)["notify"]["urls"], ["mailtos://****", "json://****"])

    def test_mc_d10_each_url_of_the_shared_file_is_a_finding_without_the_url(self):
        root = self.copy(self.TWO)
        rc, messages, err = self.found(root)
        self.assertEqual(rc, 1, err)
        self.assertEqual(len(messages), 2, err)
        for secret in ("s3cret", "hunter2", "example.com", "localhost", "://"):
            self.assertNotIn(secret, err)
        for message in messages:
            self.assertEqual(subjects(message.split(": ", 1)[1], "notify-url-committed"),
                             ["dq-design.local.toml", "dq-design.toml"])

    def test_mc_d10_a_url_of_the_local_file_is_not_a_finding(self):
        for shared in ("schema = 1\n", "schema = 1\n[notify]\nurls = []\n"):
            rc, messages, err = self.found(self.copy(shared, self.TWO))
            self.assertEqual((rc, messages), (0, []), err)

    def test_mc_d10_a_url_of_the_shared_file_is_a_finding_though_the_local_list_replaces_it(self):
        rc, messages, err = self.found(self.copy(self.ONE, "schema = 1\n[notify]\nurls = []\n"))
        self.assertEqual((rc, len(messages)), (1, 1), err)

    def test_mc_d10_the_baseline_holds_no_url_and_counts_each_one(self):
        root = self.copy(self.ONE)
        sh(root, PY, "-m", "dq_design", "baseline", "update", "--root", root, "--allow-new", env=PKG_ENV)
        with open(os.path.join(root, "design", "design-baseline.txt"), encoding="utf-8") as fh:
            baseline = fh.read()
        self.assertIn("notify-url-committed dq-design.local.toml dq-design.toml\n", baseline)
        self.assertNotIn("s3cret", baseline)
        self.assertNotIn("discord", baseline)
        self.assertEqual(self.found(root)[0], 0)
        write(os.path.join(root, "dq-design.toml"), self.TWO)  # a second URL is new
        self.assertEqual(self.found(root)[0], 1)

    def test_mc_d10_a_file_named_by_config_is_checked_and_the_kind_can_be_turned_off(self):
        root = self.copy("schema = 1\n")
        write(os.path.join(root, "conf", "shared.toml"), self.ONE)
        rc, messages, err = self.found(root, "--config", os.path.join(root, "conf", "shared.toml"))
        self.assertEqual(len(messages), 1, err)
        self.assertIn("conf/shared.toml", messages[0])
        root = self.copy(self.ONE + '[checks]\ndisable_kinds = ["notify-url-committed"]\n')
        self.assertEqual(self.found(root)[:2], (0, []))

    def test_cx_d12_mc_d10_a_config_file_on_another_drive_is_checked(self):
        root = self.copy("schema = 1\n")
        folder = os.path.join(os.path.dirname(root), "otherdrive")
        write(os.path.join(folder, "shared.toml"), self.ONE)
        write(os.path.join(folder, "dq-design.local.toml"), "schema = 1\n")
        r = sh(root, PY, "-c", OTHER_DRIVE, "check", "--strict", "--root", root, "--config",
               os.path.join(folder, "shared.toml"), env=PKG_ENV)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode, 1, r.stderr)  # the finding, not an error
        self.assertIn("check[notify-url-committed]: %s:" % os.path.join(folder, "shared.toml").replace("\\", "/"), r.stderr)
        self.assertNotIn("s3cret", r.stderr)


# Runs the tool as if every path in a folder named `otherdrive` were on another Windows drive than the rest, where
# os.path.relpath raises: a real second drive is not there on every machine.
OTHER_DRIVE = '''import os
import sys

real = os.path.relpath


def relpath(path, start=os.curdir):
    if ("otherdrive" in os.fspath(path)) != ("otherdrive" in os.fspath(start)):
        raise ValueError("path is on mount 'Q:', start on mount 'C:'")
    return real(path, start)


os.path.relpath = relpath
from dq_design.cli import main
sys.exit(main())
'''


# A stand-in for Apprise: it records what it is given and, like the real one, may log, print or raise the URL. No test
# of `notify` runs without it (or without the one that cannot be imported), so none can send a real message.
FAKE_APPRISE = '''import json
import logging
import os
import sys


class Apprise:
    def add(self, url):
        self.url = url
        logging.getLogger("apprise").error("adding %s", url)
        return "unknown" not in url

    def notify(self, body, title, body_format=None):
        with open(os.environ["FAKE_APPRISE_LOG"], "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"url": self.url, "title": title, "body": body, "format": body_format}) + "\\n")
        print("posting to", self.url)
        print("posting to", self.url, file=sys.stderr)
        logging.getLogger("urllib3").critical("retrying %s", self.url)
        if "boom" in self.url:
            raise RuntimeError("cannot reach " + self.url)
        return "refused" not in self.url
'''


class NotifyGlyphTests(unittest.TestCase):
    """MC-D13, MC-I8: the `[notify] glyph` setting (validated, a default picked by the project name, listed by --show-config)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-glyph-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self, shared, local=None, folder="repo"):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        if folder != "repo":
            os.rename(os.path.join(top, "repo"), os.path.join(top, folder))
        root = os.path.join(top, folder)
        write(os.path.join(root, "dq-design.toml"), shared)
        if local is not None:
            write(os.path.join(root, "dq-design.local.toml"), local)
        return root

    def tool(self, root, *args):
        return sh(root, PY, "-m", "dq_design", "--root", root, *args, env=PKG_ENV)

    def glyph(self, body, local=None):
        root = self.copy("schema = 1\n[notify]\n%s\n" % body, local)
        return config.load(root).notify_glyph(root)

    def test_mc_d13_a_set_glyph_is_read_from_either_file(self):
        self.assertEqual(self.glyph('glyph = "🟦"'), "🟦")
        self.assertEqual(self.glyph("", "schema = 1\n[notify]\nglyph = \"🛠\"\n"), "🛠")
        self.assertEqual(self.glyph('glyph = "🟦"', "schema = 1\n[notify]\nglyph = \"ab\"\n"), "ab")
        self.assertEqual(self.glyph('glyph = "12345678"'), "12345678")  # eight characters is the longest

    def test_mc_d13_an_empty_glyph_turns_it_off(self):
        self.assertEqual(self.glyph('glyph = ""'), "")
        self.assertTrue(config.load_text('schema = 1\n[notify]\nglyph = ""\n', "t").glyph_given)

    def test_mc_d13_a_bad_glyph_stops_the_run_with_exit_2(self):
        for body in ('glyph = "a b"', 'glyph = " x"', 'glyph = "x "', 'glyph = "a\\tb"', 'glyph = "a\\nb"',
                     'glyph = "a\\u0000b"', 'glyph = "123456789"', "glyph = 3", "glyph = true", 'glyph = ["x"]'):
            r = self.tool(self.copy("schema = 1\n[notify]\n%s\n" % body), "check")
            self.assertEqual(r.returncode, 2, body)
            self.assertIn("[notify] glyph", r.stderr, body)
        r = self.tool(self.copy("schema = 1\n", "schema = 1\n[notify]\nglyph = \"a b\"\n"), "check")
        self.assertEqual(r.returncode, 2)
        self.assertIn("dq-design.local.toml", r.stderr)  # a bad value of the local file names that file

    def test_mc_d13_the_default_is_one_of_nine_squares_by_the_sha256_of_the_name(self):
        squares = "🟥🟧🟨🟩🟦🟪🟫⬛⬜"
        picked = set()
        for name in ("alpha", "beta", "gamma", "delta", "healthly", "dq-design", "Acme", "x1", "x2", "x3", "x4", "x5"):
            glyph = config.load_text('schema = 1\n[project]\nname = "%s"\n' % name, "t").notify_glyph()
            self.assertIn(glyph, squares, name)
            picked.add(glyph)
            digest = hashlib.sha256(name.encode("utf-8")).digest()
            self.assertEqual(glyph, squares[int.from_bytes(digest, "big") % 9], name)
        self.assertGreater(len(picked), 1)

    def test_mc_d13_the_default_is_the_same_on_two_runs_and_for_two_checkouts(self):
        shared = 'schema = 1\n[project]\nname = "Same"\n'
        one, two = self.copy(shared, folder="one"), self.copy(shared, folder="two")
        a, b = (self.tool(r, "--show-config") for r in (one, two))
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertEqual(tomllib.loads(a.stdout)["notify"]["glyph"], tomllib.loads(b.stdout)["notify"]["glyph"])
        self.assertEqual(self.tool(one, "--show-config").stdout, a.stdout)
        self.assertEqual(config.load(one).notify_glyph(one), config.load(two).notify_glyph(two))

    def test_mc_d13_without_a_project_name_the_root_folder_name_is_hashed(self):
        shared = "schema = 1\n"
        one, two = self.copy(shared, folder="same-name"), self.copy(shared, folder="same-name")
        self.assertEqual(config.load(one).notify_glyph(one), config.load(two).notify_glyph(two))
        named = config.load_text('schema = 1\n[project]\nname = "same-name"\n', "t")
        self.assertEqual(config.load(one).notify_glyph(one), named.notify_glyph())

    def test_mc_d13_show_config_says_set_or_default(self):
        out = self.tool(self.copy('schema = 1\n[notify]\nglyph = "🟦"\n'), "--show-config").stdout
        self.assertIn('glyph = "🟦"  # set\n', out)
        out = self.tool(self.copy("schema = 1\n"), "--show-config").stdout
        self.assertRegex(out, r'glyph = "[🟥🟧🟨🟩🟦🟪🟫⬛⬜]"  # default')
        out = self.tool(self.copy("schema = 1\n", "schema = 1\n[notify]\nglyph = \"\"\n"), "--show-config").stdout
        self.assertIn('glyph = ""  # from dq-design.local.toml\n', out)
        self.assertEqual(tomllib.loads(out)["notify"]["glyph"], "")


class StatusConfigTests(unittest.TestCase):
    """MC-D11, MC-I6: the `[status] git_age` setting (default true, boolean, listed by --show-config)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-status-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self, shared):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        write(os.path.join(root, "dq-design.toml"), shared)
        return root

    def tool(self, root, *args):
        return sh(root, PY, "-m", "dq_design", "--root", root, *args, env=PKG_ENV)

    def test_mc_d11_the_default_is_true(self):
        self.assertIs(config.default_config().status_git_age, True)
        self.assertIs(config.load_text("schema = 1\n[status]\n", "t").status_git_age, True)

    def test_mc_d11_the_key_can_be_set_to_false(self):
        self.assertIs(config.load_text("schema = 1\n[status]\ngit_age = false\n", "t").status_git_age, False)

    def test_mc_d11_a_value_that_is_not_a_boolean_stops_the_run(self):
        for body, word in (('git_age = "no"', "true or false"), ("git_age = 0", "true or false"),
                           ("age = true", "unknown key")):
            r = self.tool(self.copy("schema = 1\n[status]\n%s\n" % body), "check")
            self.assertEqual(r.returncode, 2, body)
            self.assertIn(word, r.stderr, body)

    def test_mc_d11_show_config_lists_the_key(self):
        r = self.tool(self.copy("schema = 1\n"), "--show-config")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("[status]\ngit_age = true", r.stdout)
        r = self.tool(self.copy("schema = 1\n[status]\ngit_age = false\n"), "--show-config")
        self.assertIn("[status]\ngit_age = false", r.stdout)

    def build_outputs(self, shared):
        """Run `build` on a copy with the settings and return the HTML text, the parsed JSON and the timing report."""
        root = self.copy(shared)
        out_json = os.path.join(root, "..", "o.json")
        out_html = os.path.join(root, "target", "design-overview.html")
        timing_json = os.path.join(root, "..", "t.json")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "--json", out_json,
               env=dict(PKG_ENV, DQ_DESIGN_TIMINGS=timing_json))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(out_html, encoding="utf-8") as fh:
            page = fh.read()
        with open(out_json, encoding="utf-8") as fh:
            data = json.load(fh)
        with open(timing_json, encoding="utf-8") as fh:
            timings = json.load(fh)
        return page, data, timings

    def test_ov_d50_with_the_setting_off_the_columns_are_left_out_and_no_git_call_fills_them(self):
        page, data, timings = self.build_outputs("schema = 1\n[status]\ngit_age = false\n")
        self.assertNotIn("Last change", page)
        self.assertNotIn("Oldest waiting", page)
        self.assertNotIn("uncommitted", page)
        self.assertNotIn('<td class="stale">', page)
        for node in [data["root"]] + data["layers"] + [s for l in data["layers"] for s in l["subsystems"]]:
            self.assertNotIn("last_change", node)
            self.assertNotIn("oldest_waiting", node)
        by = timings["git"]["by"]
        self.assertEqual(by["blame_times"]["calls"], 0)
        self.assertEqual(by["last_change"]["calls"], 0)

    def test_ov_d50_with_the_setting_on_or_default_the_columns_and_git_calls_are_unchanged(self):
        for shared in ("schema = 1\n", "schema = 1\n[status]\ngit_age = true\n"):
            page, data, timings = self.build_outputs(shared)
            self.assertIn("Last change", page)
            self.assertIn("Oldest waiting", page)
            self.assertIn("last_change", data["root"])
            self.assertIn("oldest_waiting", data["layers"][0]["subsystems"][0])
            self.assertGreater(timings["git"]["by"]["last_change"]["calls"], 0)


class NotifyTests(unittest.TestCase):
    """TC-D52 (`notify`), TC-D53 (the delayed send and its cancel) and TR-D23 (Apprise is a required dependency)."""

    ROOT = os.path.dirname(HERE)
    URL = "discord://123/s3cret"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dq-send-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.log = os.path.join(self.tmp, "sent.jsonl")
        write(os.path.join(self.tmp, "fake", "apprise.py"), FAKE_APPRISE)
        write(os.path.join(self.tmp, "none", "apprise.py"), "raise ImportError('no apprise here')\n")
        os.makedirs(os.path.join(self.tmp, "state"))
        self.root = self.project("app", [self.URL])

    def project(self, folder, urls, name="Demo"):
        root = os.path.join(self.tmp, folder)
        write(os.path.join(root, "dq-design.toml"), "schema = 1\n[project]\nname = %s\n" % json.dumps(name))
        write(os.path.join(root, "dq-design.local.toml"), "schema = 1\n[notify]\nurls = %s\n" % json.dumps(urls))
        return root

    def env(self, module="fake"):
        state = os.path.join(self.tmp, "state")  # where the waiting sends are kept: the temporary directory
        return dict(os.environ, PYTHONPATH=os.path.join(self.tmp, module) + os.pathsep + SRC, FAKE_APPRISE_LOG=self.log,
                    TMPDIR=state, TEMP=state, TMP=state)

    def command(self, *args, root=None):
        return [PY, "-m", "dq_design", "notify", "--root", root or self.root, *args]

    def notify(self, *args, root=None, module="fake"):
        r = subprocess.run(self.command(*args, root=root), cwd=self.tmp, capture_output=True, text=True,
                           encoding="utf-8", env=self.env(module), timeout=60)
        return r.returncode, r.stdout, r.stderr

    def sent(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh]

    def waiting(self):
        return [f for _, _, files in os.walk(os.path.join(self.tmp, "state")) for f in files]

    def start(self, *args, root=None, markers=1):
        """A delayed send in the background, returned once `markers` sends are waiting."""
        proc = subprocess.Popen(self.command(*args, root=root), cwd=self.tmp, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8", env=self.env())
        self.addCleanup(self.stop, proc)
        deadline = time.monotonic() + 30
        while len(self.waiting()) < markers:
            self.assertIsNone(proc.poll(), "the delayed send ended early")
            self.assertLess(time.monotonic(), deadline, "the delayed send did not start")
            time.sleep(0.05)
        return proc

    def stop(self, proc):
        if proc.poll() is None:
            proc.kill()
        proc.communicate()

    def finish(self, proc):
        out, err = proc.communicate(timeout=30)
        return proc.returncode, out, err

    def test_tc_d52_every_url_gets_the_project_name_the_id_and_the_summary(self):
        root = self.project("two", [self.URL, "json://localhost/t0ken"])
        rc, out, err = self.notify("answer needed", "--id", "P-C51", root=root)
        self.assertEqual((rc, out, err), (0, "sent to 2 of 2 URL(s)\n", ""))
        self.assertEqual(self.sent(), [{"url": url, "title": self.glyph(root) + " Demo", "body": "P-C51\n\nanswer needed",
                                        "format": "markdown"}
                                       for url in (self.URL, "json://localhost/t0ken")])

    def glyph(self, root, name=None):
        return config.load(root).notify_glyph(root)

    def test_tc_d52_without_an_id_the_body_is_the_comment(self):
        self.assertEqual(self.notify("run finished")[0], 0)
        self.assertEqual(self.sent()[0]["body"], "run finished")

    def test_tc_d52_the_title_is_the_folder_without_a_name_and_name_overrides(self):
        root = self.project("shop", [self.URL])
        write(os.path.join(root, "dq-design.toml"), "schema = 1\n[notify]\nglyph = \"\"\n")
        self.assertEqual(self.notify("x", root=root)[0], 0)
        self.assertEqual(self.notify("x", "--name", "Other", root=root)[0], 0)
        self.assertEqual([m["title"] for m in self.sent()], ["shop", "Other"])

    def test_tc_d103_the_four_event_glyphs_and_their_lead_lines(self):
        glyphs = {"question": "❓", "permission": "\U0001F514", "finished": "✅", "aborted": "\U0001F6D1"}
        self.assertEqual(notify_mod.KIND_GLYPHS, glyphs)
        for kind, glyph in glyphs.items():
            self.assertEqual(self.notify("c", "--id", "OV-D58", "--kind", kind)[0], 0)
            self.assertEqual(self.sent()[-1]["body"], "%s OV-D58\n\nc" % glyph, kind)
        self.assertEqual(self.notify("c", "--kind", "question")[0], 0)  # a glyph alone: the comment joins it (TC-D104)
        self.assertEqual(self.sent()[-1]["body"], "❓ c")

    def test_tc_d104_the_comment_joins_a_lead_line_that_is_only_the_glyph(self):
        cfg = config.load(self.root)
        for kind, glyph in notify_mod.KIND_GLYPHS.items():
            self.assertEqual(notify_mod.compose(cfg, self.root, "c", "", kind)[1], "%s c" % glyph, kind)
        self.assertEqual(notify_mod.compose(cfg, self.root, "a\n\nb", "", "finished")[1], "✅ a\n\nb")  # paragraphs kept
        self.assertEqual(notify_mod.compose(cfg, self.root, "", "", "finished")[1], "✅")  # no comment: the glyph alone
        self.assertEqual(notify_mod.compose(cfg, self.root, "c", "OV-D58", "finished")[1], "✅ OV-D58\n\nc")  # an id
        self.assertEqual(notify_mod.compose(cfg, self.root, "c", "", "finished", "Finished")[1], "✅ Finished\n\nc")  # a word
        self.assertEqual(notify_mod.compose(cfg, self.root, "c")[1], "c")  # no kind: the comment alone
        self.assertEqual(notify_mod.compose(cfg, self.root, "c", "", "bogus")[1], "c")  # an unknown kind has no glyph

    def test_tc_d103_no_id_no_comment_and_no_kind_leave_their_part_out(self):
        self.assertEqual(self.notify("c")[0], 0)  # no id, no kind: no lead line
        self.assertEqual(self.sent()[-1]["body"], "c")
        self.assertEqual(self.notify("  c  ", "--id", "OV-D58")[0], 0)  # no kind: the lead line is the id
        self.assertEqual(self.sent()[-1]["body"], "OV-D58\n\n  c  ")
        title, body = notify_mod.compose(config.load(self.root), self.root, "", "OV-D58", "question")
        self.assertEqual(body, "❓ OV-D58")  # no comment: no blank line either
        self.assertEqual(notify_mod.compose(config.load(self.root), self.root, "", "")[1], "")

    def test_tc_d103_the_title_has_the_project_glyph_and_no_heading_mark(self):
        for given, expect in (("", "Demo"), ("\U0001FA7A", "\U0001FA7A Demo")):
            root = self.project("g" + str(len(given)), [self.URL])
            write(os.path.join(root, "dq-design.toml"),
                  "schema = 1\n[project]\nname = \"Demo\"\n[notify]\nglyph = %s\n" % json.dumps(given, ensure_ascii=False))
            self.assertEqual(self.notify("x", root=root)[0], 0)
            self.assertEqual(self.sent()[-1]["title"], expect)
        self.assertEqual(self.sent()[0]["title"].startswith("#"), False)

    def test_tc_d103_apprise_gets_the_markdown_body_format_for_every_url(self):
        root = self.project("fmt", [self.URL, "json://localhost/t0ken"])
        self.assertEqual(self.notify("x", root=root)[0], 0)
        self.assertEqual([m["format"] for m in self.sent()], ["markdown", "markdown"])

    def test_tc_d103_a_comment_with_markdown_reaches_apprise_unchanged(self):
        comment = "**Pick** one:\n\n- `a`_b_\n- [x](y)\n# not escaped"
        self.assertEqual(self.notify(comment, "--id", "OV-D58")[0], 0)
        self.assertEqual(self.sent()[-1]["body"], "OV-D58\n\n" + comment)

    def test_tc_d103_the_id_and_the_item_text_are_escaped_and_the_comment_is_not(self):
        cfg = config.load(self.root)
        _, body = notify_mod.compose(cfg, self.root, "*c*", "#A_B", "finished", "Finished", "> use `x`*y*_z_ [l] \\ w")
        self.assertEqual(body, "✅ Finished \\#A\\_B\n> \\> use \\`x\\`\\*y\\*\\_z\\_ \\[l\\] \\\\ w\n\n*c*")
        self.assertEqual(notify_mod.escape("a\nb  #c"), "a b #c")  # only a leading # or > is escaped
        self.assertEqual(notify_mod.escape("# h"), "\\# h")

    def test_tc_d103_the_quote_line_is_there_for_a_found_id_and_not_for_an_unknown_one(self):
        repo = os.path.join(self.tmp, "design-repo")
        build_base(repo)
        write(os.path.join(repo, "dq-design.toml"), "schema = 1\n")  # the fixture has none, and no local file is read
        write(os.path.join(repo, "dq-design.local.toml"), "schema = 1\n[notify]\nurls = %s\n" % json.dumps([self.URL]))
        cfg = config.load(repo)
        for ident, text in (("PX-I2", "The service stops."), ("P-C1", "The service can run without output.")):
            self.assertEqual(notify_mod.item_text(cfg, repo, ident), text)
            self.assertEqual(self.notify("c", "--id", ident, "--kind", "finished", root=repo)[0], 0)
            self.assertEqual(self.sent()[-1]["body"], "✅ %s\n> %s\n\nc" % (ident, text))
        for unknown in ("PX-I99", "ZZ-I1", "PX-D1"):  # not in the design; a decision has no Desc: or title
            self.assertEqual(notify_mod.item_text(cfg, repo, unknown), "")
            self.assertEqual(self.notify("c", "--id", unknown, root=repo)[0], 0)
            self.assertEqual(self.sent()[-1]["body"], "%s\n\nc" % unknown)

    def test_tc_d103_a_design_that_cannot_be_read_sends_the_bare_id(self):
        self.assertEqual(notify_mod.item_text(config.load(self.root), self.root, "PX-I2"), "")  # no docs folder
        self.assertEqual(self.notify("c", "--id", "PX-I2")[0], 0)
        self.assertEqual(self.sent()[-1]["body"], "PX-I2\n\nc")

    def test_tc_d103_kind_is_one_of_four_and_not_with_cancel_or_skip_end(self):
        for args in (("x", "--kind", "other"), ("--cancel", "k", "--kind", "question"),
                     ("--skip-end", "--kind", "question")):
            rc, _, err = self.notify(*args)
            self.assertEqual(rc, 2, "%s: %s" % (args, err))
        self.assertEqual(self.sent(), [])

    def test_tc_d103_the_help_calls_the_argument_the_comment(self):
        r = subprocess.run([PY, "-m", "dq_design", "notify", "--help"], capture_output=True, text=True,
                           encoding="utf-8", env=self.env(), timeout=60)
        self.assertIn("COMMENT", r.stdout)
        self.assertNotIn("SUMMARY", r.stdout)
        self.assertIn("--kind", r.stdout)

    def test_tc_d52_with_no_url_it_says_so_and_exits_0_without_apprise(self):
        bare = os.path.join(self.tmp, "bare")
        os.makedirs(bare)
        for root in (self.project("empty", []), bare):
            for extra in ((), ("--delay", "600", "--key", "k")):
                rc, out, err = self.notify("x", *extra, root=root, module="none")
                self.assertEqual((rc, out, err), (0, "no URL in [notify] urls, so nothing was sent\n", ""))

    def test_tc_d52_apprise_not_installed_is_an_error(self):
        rc, out, err = self.notify("x", module="none")
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("error: Apprise is not installed", err)
        self.assertIn("reinstall dq-design", err)
        self.assertNotIn("s3cret", err)

    def test_tc_d52_a_failed_send_is_an_error_without_the_url_and_the_others_are_sent(self):
        root = self.project("bad", ["unknown://s3cret", "refused://s3cret", "boom://s3cret", self.URL])
        rc, out, err = self.notify("x", root=root)
        self.assertEqual((rc, out), (1, "sent to 1 of 4 URL(s)\n"), err)
        self.assertEqual(err.splitlines(), [
            "error: [notify] urls entry 1 (unknown://****): Apprise does not accept this URL",
            "error: [notify] urls entry 2 (refused://****): the send failed",
            "error: [notify] urls entry 3 (boom://****): the send failed (RuntimeError)"])
        self.assertEqual(self.sent()[-1]["url"], self.URL)

    def test_tc_d52_a_bad_settings_file_is_an_error_without_the_url(self):
        root = self.project("broken", ["s3cret"])
        rc, out, err = self.notify("x", root=root)
        self.assertEqual((rc, out), (2, ""))
        self.assertIn("dq-design.local.toml", err)
        self.assertNotIn("s3cret", err)

    def test_tc_d53_it_sends_after_the_delay_and_leaves_nothing_behind(self):
        started = time.monotonic()
        rc, out, err = self.notify("x", "--delay", "1.5", "--key", "k")
        self.assertGreaterEqual(time.monotonic() - started, 1.5)
        self.assertEqual((rc, out, err), (0, "sent to 1 of 1 URL(s)\n", ""))
        self.assertEqual(len(self.sent()), 1)
        self.assertEqual(self.waiting(), [])

    def test_tc_d53_a_cancel_before_the_time_stops_the_send(self):
        proc = self.start("x", "--delay", "600", "--key", "k")
        self.assertEqual(self.sent(), [])
        self.assertEqual(self.notify("--cancel", "k"), (0, "cancelled 1 delayed send(s) of k\n", ""))
        self.assertEqual(self.finish(proc), (0, "cancelled, so nothing was sent\n", ""))
        self.assertEqual((self.sent(), self.waiting()), ([], []))

    def test_tc_d53_one_cancel_stops_every_send_of_the_key(self):
        one = self.start("x", "--delay", "600", "--key", "k")
        two = self.start("y", "--delay", "600", "--key", "k", markers=2)
        self.assertEqual(self.notify("--cancel", "k")[1], "cancelled 2 delayed send(s) of k\n")
        self.assertEqual([self.finish(p)[0] for p in (one, two)], [0, 0])
        self.assertEqual(self.sent(), [])

    def test_tc_d53_another_key_or_project_does_not_cancel(self):
        proc = self.start("x", "--delay", "600", "--key", "k")
        other = self.project("other", [self.URL])
        for args, root in ((("--cancel", "K2"), None), (("--cancel", "k"), other)):
            rc, out, _ = self.notify(*args, root=root)
            self.assertEqual((rc, out), (0, "no delayed send of %s is waiting\n" % args[1]))
        self.assertEqual((proc.poll(), len(self.waiting())), (None, 1))

    def test_tc_d53_an_earlier_cancel_does_not_stop_a_later_send(self):
        self.assertEqual(self.notify("--cancel", "k")[0], 0)
        self.assertEqual(self.notify("x", "--delay", "0", "--key", "k")[0], 0)
        self.assertEqual(len(self.sent()), 1)

    def test_tc_d53_a_key_may_hold_any_character(self):
        key = "..\\a/b:c * ?"
        proc = self.start("x", "--delay", "600", "--key", key)
        self.assertEqual(self.notify("--cancel", key)[1], "cancelled 1 delayed send(s) of %s\n" % key)
        self.assertEqual(self.finish(proc)[0], 0)

    def test_tc_d53_cancel_needs_no_usable_settings(self):
        proc = self.start("x", "--delay", "600", "--key", "k")
        write(os.path.join(self.root, "dq-design.toml"), "not toml [")
        self.assertEqual(self.notify("--cancel", "k")[0], 0)
        self.assertEqual(self.finish(proc)[0], 0)
        self.assertEqual(self.sent(), [])

    def test_tc_d53_a_wrong_command_line_sends_nothing(self):
        for args in ((), ("",), ("  ",), ("x", "--delay", "5"), ("x", "--key", "k"), ("x", "--delay", "-1", "--key", "k"),
                     ("x", "--delay", "soon", "--key", "k"), ("x", "--delay", "nan", "--key", "k"),
                     ("x", "--delay", "inf", "--key", "k"), ("x", "--delay", "1", "--key", ""), ("--cancel", ""),
                     ("x", "--cancel", "k"), ("--cancel", "k", "--id", "P-C1"), ("--cancel", "k", "--key", "k")):
            rc, _, err = self.notify(*args)
            self.assertEqual(rc, 2, "%s: %s" % (args, err))
            self.assertIn("error", err, args)
        self.assertEqual((self.sent(), self.waiting()), ([], []))

    def test_tc_d58_skip_end_needs_no_usable_settings_and_rejects_other_options(self):
        write(os.path.join(self.root, "dq-design.toml"), "not toml [")
        rc, out, err = self.notify("--skip-end")
        self.assertEqual(rc, 0, err)
        self.assertIn("skipped", out)
        self.assertEqual(len(self.waiting()), 1)
        for args in (("--skip-end", "x"), ("--skip-end", "--cancel", "k"), ("--skip-end", "--id", "P-C56"),
                     ("--skip-end", "--delay", "5", "--key", "k")):
            rc, _, err = self.notify(*args)
            self.assertEqual(rc, 2, "%s: %s" % (args, err))
            self.assertIn("error", err, args)

    def test_tr_d23_apprise_is_a_dependency_and_the_notify_extra_is_empty(self):
        with open(os.path.join(self.ROOT, "pyproject.toml"), "rb") as fh:
            project = tomllib.load(fh)["project"]
        self.assertEqual([d for d in project["dependencies"] if d.startswith("apprise")], ["apprise>=1.9,<3"])
        self.assertEqual(project["optional-dependencies"]["notify"], [])

    def test_tr_d23_only_the_send_imports_apprise(self):
        found = []
        for folder, _, files in os.walk(os.path.join(SRC, "dq_design")):
            for name in (f for f in files if f.endswith(".py")):
                with open(os.path.join(folder, name), encoding="utf-8") as fh:
                    found += [(name, line) for line in fh.read().splitlines()
                              if re.match(r"\s*(import|from)\s+apprise\b", line)]
        self.assertEqual(found, [("notify.py", "            import apprise")])  # inside a function
        write(os.path.join(self.tmp, "loud", "apprise.py"), "raise SystemExit(99)\n")  # ends a run that imports it
        self.assertEqual(self.notify("--cancel", "k", module="loud")[0], 0)
        r = subprocess.run([PY, "-m", "dq_design", "--root", self.root, "--show-config"], capture_output=True,
                           text=True, encoding="utf-8", env=self.env("loud"), timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)


class AgentHookFixture(unittest.TestCase):
    """A project made by `init --agent-hooks`, with a temporary folder of its own for the waiting sends."""

    URL = "discord://123/s3cret"
    SECRET = "the password in secrets.py is hunter2"  # the text of a question, which no message may hold
    LAUNCHERS = (".claude/hooks/dq_design_hook.py", ".opencode/hooks/dq_design_hook.py",
                 ".agents/hooks/dq_design_hook.py")

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dq-agent-hooks-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        state = os.path.join(self.tmp, "state")
        os.makedirs(state)
        previous = tempfile.tempdir
        tempfile.tempdir = state
        self.addCleanup(setattr, tempfile, "tempdir", previous)
        self.log = os.path.join(self.tmp, "sent.jsonl")
        write(os.path.join(self.tmp, "fake", "apprise.py"), FAKE_APPRISE)
        home = os.path.join(self.tmp, "home")
        os.makedirs(home)
        # `python` on PATH is the Python of the tests; no real Apprise and no real home folder are reached.
        self.env = dict(os.environ, PYTHONPATH=os.path.join(self.tmp, "fake") + os.pathsep + SRC,
                        PATH=os.path.dirname(PY) + os.pathsep + os.environ["PATH"], FAKE_APPRISE_LOG=self.log,
                        HOME=home, USERPROFILE=home, CLAUDECODE="1", TMPDIR=state, TEMP=state, TMP=state)
        self.root = os.path.join(self.tmp, "a project")

    def init(self, *args, root=None):
        return subprocess.run([PY, "-m", "dq_design", "init", "--root", root or self.root, *args], cwd=self.tmp,
                              capture_output=True, text=True, encoding="utf-8", env=self.env, timeout=60)

    def make(self, agents="claude,opencode,antigravity", urls=True, root=None):
        r = self.init("--yes", "--name", "Demo", "--install-for", agents, "--agent-hooks", root=root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        if urls:
            write(os.path.join(root or self.root, "dq-design.local.toml"),
                  "schema = 1\n[notify]\nurls = %s\n" % json.dumps([self.URL]))
        return r

    def tree(self):
        found = {}
        for folder, _, names in os.walk(self.root):
            for name in names:
                path = os.path.join(folder, name)
                with open(path, "rb") as fh:
                    found[os.path.relpath(path, self.root).replace("\\", "/")] = fh.read()
        return found

    def json_of(self, rel):
        with open(os.path.join(self.root, *rel.split("/")), encoding="utf-8") as fh:
            return json.load(fh)

    def waiting(self):
        return [f for _, _, files in os.walk(os.path.join(self.tmp, "state")) for f in files
                if not f.startswith(("note-", "sub-"))]

    def markers(self):
        """The subagent markers (TC-D101), as the kind of each: run or wait."""
        return sorted(f.split("-")[1] for _, _, files in os.walk(os.path.join(self.tmp, "state")) for f in files
                      if f.startswith("sub-"))

    def sent(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh]


class AgentHookInitTests(AgentHookFixture):
    """TC-D55: `init` writes the hooks."""

    FILES = (".claude/settings.json", ".agents/hooks.json", ".agents/dq_design_allow.json",
             ".opencode/plugins/dq-design-notify.js") + AgentHookFixture.LAUNCHERS

    def test_tc_d55_init_writes_the_files_of_the_named_agents(self):
        r = self.make()
        tree = self.tree()
        for rel in self.FILES:
            self.assertIn(rel, tree)
            self.assertNotIn(b"\r\n", tree[rel], rel)
            for machine in (self.tmp, sys.prefix):  # committed files: no path of this machine
                for form in (machine, machine.replace("\\", "/"), machine.replace("\\", "\\\\")):
                    self.assertNotIn(form.encode(), tree[rel], rel)
        self.assertIn("the hooks notify the URLs in [notify] urls", r.stdout)
        self.assertNotIn("extra", r.stdout)
        with open(os.path.join(self.root, "dq-design.toml"), "rb") as fh:
            self.assertEqual(tomllib.load(fh)["init"]["agent-hooks"], "yes")

    def test_tc_d55_only_the_agents_of_install_for_get_hooks(self):
        self.make("opencode,pi", urls=False)
        tree = self.tree()
        self.assertIn(".opencode/plugins/dq-design-notify.js", tree)
        self.assertNotIn(".claude/settings.json", tree)
        self.assertNotIn(".agents/hooks.json", tree)

    def test_tc_d55_no_agent_hooks_and_the_default_write_none(self):
        for args in (("--no-agent-hooks",), ()):
            root = os.path.join(self.tmp, "none%d" % len(args))
            r = self.init("--yes", "--install-for", "claude,opencode,antigravity", *args, root=root)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for rel in self.FILES:
                self.assertFalse(os.path.exists(os.path.join(root, *rel.split("/"))), rel)

    def test_tc_d55_an_agent_without_hooks_is_said(self):
        r = self.make("none", urls=False)
        self.assertIn("no agent hooks written", r.stdout)
        self.assertEqual([f for f in self.tree() if "dq_design_hook" in f], [])

    def test_tc_d55_a_second_run_changes_nothing(self):
        self.make()
        before = self.tree()
        r = self.init()  # every answer is now in the project
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.tree(), before)
        self.assertIn("kept .claude/settings.json (it has the hooks)", r.stdout)

    def test_tc_d55_what_the_files_hold_is_kept(self):
        mine = [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}]
        settings = os.path.join(self.root, ".claude", "settings.json")
        write(settings, json.dumps({"permissions": {"allow": ["Read"]}, "hooks": {"PreToolUse": mine}}, indent=4))
        write(os.path.join(self.root, ".agents", "hooks.json"), json.dumps({"theirs": {"Stop": []}}))
        write(os.path.join(self.root, ".opencode", "plugins", "dq-design-notify.js"), "// edited\n")
        self.make()
        data = self.json_of(".claude/settings.json")
        self.assertEqual(data["permissions"], {"allow": ["Read"]})
        self.assertEqual(data["hooks"]["PreToolUse"][0], mine[0])
        self.assertEqual(len(data["hooks"]["PreToolUse"]), 2)
        self.assertEqual(self.json_of(".agents/hooks.json")["theirs"], {"Stop": []})
        self.assertIn("dq-design-notify", self.json_of(".agents/hooks.json"))
        self.assertEqual(self.tree()[".opencode/plugins/dq-design-notify.js"], b"// edited\n")
        with open(settings, encoding="utf-8") as fh:
            self.assertIn('\n    "permissions"', fh.read())  # the indentation of the file is kept

    def test_tc_d55_a_file_it_cannot_add_to_is_left_alone(self):
        for text in ("{ not json", '{"hooks": []}', "[1]", '{"hooks": {"Stop": {}}}'):
            root = os.path.join(self.tmp, "odd%d" % len(text))
            path = os.path.join(root, ".claude", "settings.json")
            write(path, text)
            r = self.make("claude", urls=False, root=root)
            self.assertIn("dq-design cannot add to it", r.stdout, text)
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), text)

    def test_tc_d55_a_project_already_set_up_is_asked(self):
        r = self.init("--yes", "--install-for", "claude")
        self.assertEqual(r.returncode, 0, r.stderr)
        path = os.path.join(self.root, "dq-design.toml")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        write(path, text.replace('agent-hooks = "no"\n', ""))
        r = self.init()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--agent-hooks (yes) or --no-agent-hooks (no)", r.stdout)
        r = self.init("--agent-hooks")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.root, ".claude", "settings.json")))

    def test_tc_d55_the_written_files_answer_the_question(self):
        self.make("claude", urls=False)
        cfg = config.load(self.root)
        write(os.path.join(self.root, "dq-design.toml"), "schema = 1\n")
        self.assertEqual(initq_mod.known_answers(self.root, config.load(self.root))["agent-hooks"], "yes")
        self.assertEqual(cfg.init_answers["agent-hooks"], "yes")


class AgentHookPresentTests(AgentHookFixture):
    """TC-D70: the implement guide checks the project for the calling agent's hooks."""

    LINE = " notification hooks are in this project"
    NO_HOOK = "**With no hook,** before you ask"

    def guide(self, agent_env, *args, root=None):
        agent_vars = {a.env for a in agents_mod_tests.AGENTS if a.env} | {agents_mod_tests.SHARED_VARIABLE}
        env = {k: v for k, v in self.env.items() if k not in agent_vars}
        env.update(agent_env)
        r = subprocess.run([PY, "-m", "dq_design", "skill", "--implement", *args, "--root", root or self.root],
                           cwd=self.tmp, capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("{{", r.stdout)
        return " ".join(r.stdout.split())

    def test_tc_d70_present_follows_the_files_init_writes(self):
        self.assertFalse(any(agent_hooks_mod.present(a, self.root) for a in agent_hooks_mod.AGENTS))
        self.make(urls=False)
        for agent in agent_hooks_mod.AGENTS:
            self.assertTrue(agent_hooks_mod.present(agent, self.root), agent)
        for agent in ("pi", "gemini", "", None):
            self.assertFalse(agent_hooks_mod.present(agent, self.root), agent)
        self.assertFalse(agent_hooks_mod.present("claude", None))

    def test_tc_d70_one_agent_installed_is_the_only_one_present(self):
        self.make("opencode", urls=False)
        self.assertEqual([a for a in agent_hooks_mod.AGENTS if agent_hooks_mod.present(a, self.root)], ["opencode"])

    def test_tc_d70_a_file_without_the_hooks_is_not_present(self):
        self.make(urls=False)
        settings = os.path.join(self.root, ".claude", "settings.json")
        hooks = os.path.join(self.root, ".agents", "hooks.json")
        for text in ('{"hooks": {}}', '{"permissions": {"allow": []}}', "[1, 2]", "not json", ""):
            write(settings, text)
            self.assertFalse(agent_hooks_mod.present("claude", self.root), text)
        write(settings, '{"hooks": {"Stop": [{"hooks": [{"command": "python .claude/hooks/dq_design_hook.py x"}]}]}}')
        self.assertTrue(agent_hooks_mod.present("claude", self.root))  # one event is enough
        for text in ('{"other": {}}', "not json", "[]"):
            write(hooks, text)
            self.assertFalse(agent_hooks_mod.present("antigravity", self.root), text)
        write(hooks, '{"dq-design-notify": {}}')
        self.assertTrue(agent_hooks_mod.present("antigravity", self.root))

    def test_tc_d70_a_missing_launcher_copy_is_not_present(self):
        self.make(urls=False)
        for agent, rel in agent_hooks_mod.LAUNCHERS.items():
            os.remove(os.path.join(self.root, *rel.split("/")))
            self.assertFalse(agent_hooks_mod.present(agent, self.root), agent)

    def test_tc_d70_the_guide_says_one_line_when_the_callers_hooks_are_present(self):
        self.make(urls=False)
        callers = {"claude": {"CLAUDECODE": "1"}, "opencode": {"OPENCODE": "1"},
                   "antigravity": {"ANTIGRAVITY_AGENT": "1"}}
        names = {"claude": "Claude Code's", "opencode": "OpenCode's", "antigravity": "Antigravity's"}
        for extra in ((), ("--worktrees",)):
            for agent, env in callers.items():
                text = self.guide(env, *extra)
                self.assertIn(names[agent] + self.LINE + ": they do the delayed send, so start none yourself.", text)
                self.assertEqual(text.count(self.LINE), 1, agent)
                self.assertNotIn(self.NO_HOOK, text, agent)
                self.assertNotIn("Look for hooks", text, agent)
                self.assertNotIn(".opencode/plugins", text, agent)
                self.assertIn("**When the run finishes or stops,**", text, agent)

    def test_tc_d70_the_guide_keeps_the_no_hook_bullet_when_the_caller_has_no_hooks_here(self):
        self.make(urls=False)
        other = os.path.join(self.tmp, "other project")
        os.makedirs(other)
        for extra in ((), ("--worktrees",)):
            cases = (
                {"CLAUDECODE": "1"},  # a hook-capable caller, in a project with none
                {"PI_CODING_AGENT": "1"}, {"AI_AGENT": "other"}, {},  # callers with no hooks, in a project with all
            )
            for env in cases:
                for root in (other, self.root):
                    if env.get("CLAUDECODE") and root == self.root:
                        continue
                    text = self.guide(env, *extra, root=root)
                    self.assertNotIn(self.LINE, text, (env, root))
                    self.assertIn(self.NO_HOOK, text, (env, root))
                    self.assertIn("`dq-design notify --cancel <key>` in the same project root", text, (env, root))
                    self.assertNotIn("Look for hooks", text, (env, root))

    def test_tc_d70_the_antigravity_note_stays_with_the_bullet(self):
        self.make(urls=False)
        text = self.guide({"ANTIGRAVITY_AGENT": "1"})
        self.assertIn("Under Antigravity, `dq-design notify` needs outbound network access", text)


class AgentHookTests(AgentHookFixture):
    """TC-D54: each event of each agent, with the input that agent gives."""

    def setUp(self):
        super().setUp()
        write(os.path.join(self.root, "dq-design.toml"), "schema = 1\n[project]\nname = \"Demo\"\n")
        write(os.path.join(self.root, "dq-design.local.toml"),
              "schema = 1\n[notify]\nurls = %s\n" % json.dumps([self.URL]))
        self.started = []  # (delay, message body, marker)
        self.kinds = []  # the event of each started send (TC-D103)

    def hook(self, agent, event, **payload):
        def start(root, marker, delay, what, item, kind):
            self.kinds.append(kind)
            self.started.append((delay, "%s: %s" % (item, what) if item else what, marker))
        agent_hooks_mod.handle(agent, event, self.root, payload, start=start)

    def pending(self):
        """The messages that are still to be sent."""
        return [(delay, body) for delay, body, marker in self.started if os.path.exists(marker)]

    def claude(self, event, **payload):
        self.hook("claude", event, session_id="s1", cwd="/elsewhere", hook_event_name=event, **payload)

    QUESTION = {"questions": [{"question": "Approve PX-D60? " + AgentHookFixture.SECRET, "header": "Approve",
                               "options": [{"label": "Yes", "description": "see PX-I2"}]}]}
    ASKED = (60, "PX-D60: Claude Code has a question for you")
    PERMITTED = (60, "Claude Code needs your permission")

    def test_tc_d54_claude_a_question_starts_the_send_and_the_answer_cancels_it(self):
        self.claude("PreToolUse", tool_name="AskUserQuestion", tool_input=self.QUESTION)
        self.claude("PermissionRequest", tool_name="AskUserQuestion", tool_input=self.QUESTION)
        self.assertEqual(len(self.started), 1)  # the permission event of a question adds no second send
        self.assertEqual(self.pending(), [self.ASKED])
        self.claude("PostToolUse", tool_name="AskUserQuestion", tool_input=self.QUESTION)
        self.assertEqual((self.pending(), self.waiting()), ([], []))

    def test_tc_d103_each_send_carries_the_kind_of_its_event(self):
        self.claude("PreToolUse", tool_name="AskUserQuestion", tool_input=self.QUESTION)
        self.claude("PermissionRequest", tool_name="Bash", tool_input={})
        self.claude("Notification", notification_type="idle_prompt")
        self.assertEqual(self.kinds, ["question", "permission", "finished"])

    def waiting_send(self, item, kind="question", build=None):
        """The message the waiting process sends for `item`, as (title, body); `build` replaces the model build."""
        sent = []
        marker = notify_mod.mark(self.root, "k")
        patches = [mock.patch.object(notify_mod, "send", lambda urls, title, body: sent.append((title, body)))]
        if build:
            patches.append(mock.patch("dq_design.model.build.build", build))
        with contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            agent_hooks_mod.send(self.root, marker, "0", "Claude Code has a question for you", item, kind)
        self.assertEqual(len(sent), 1)
        return sent[0]

    def test_tc_d103_the_waiting_process_looks_the_id_up_and_quotes_its_text(self):
        glyph = config.load(self.root).notify_glyph(self.root)
        with mock.patch.object(notify_mod, "item_text", lambda cfg, root, ident: "The *service* stops."):
            title, body = self.waiting_send("PX-I2")
        self.assertEqual((title, body), (glyph + " Demo", "❓ PX-I2\n> The \\*service\\* stops.\n\n"
                                         "Claude Code has a question for you"))

    def test_tc_d103_the_waiting_process_sends_the_bare_id_when_the_model_cannot_be_built(self):
        def broken(grammar, **kwargs):
            raise RuntimeError("cannot build")

        for item, lead in (("PX-I2", "❓ PX-I2\n\n"), ("", "❓ ")):  # a glyph alone is joined by the comment (TC-D104)
            self.assertEqual(self.waiting_send(item, build=broken)[1], lead + "Claude Code has a question for you")
        self.assertEqual(self.waiting_send("PX-I2")[1], "❓ PX-I2\n\nClaude Code has a question for you")  # no docs

    def test_tc_d54_claude_a_permission_prompt_starts_the_send_and_names_no_id(self):
        self.claude("PermissionRequest", tool_name="Bash", tool_input={"command": "rm PX-D1"})
        self.assertEqual(self.pending(), [self.PERMITTED])
        self.claude("PostToolUse", tool_name="Read", tool_input={})  # another tool that ran meanwhile
        self.claude("PostToolUse", tool_name="Bash", tool_input={}, agent_id="sub")  # or a subagent's
        self.assertEqual(self.pending(), [self.PERMITTED])
        self.claude("PostToolUse", tool_name="Bash", tool_input={})
        self.assertEqual(self.pending(), [])

    def test_tc_d57_claude_a_prompt_is_sent_only_once_seen_still_open(self):
        for agent_id in (None, "sub"):
            for tool in ("Bash", "AskUserQuestion"):
                event = "PreToolUse" if tool == "AskUserQuestion" else "PermissionRequest"
                self.claude(event, tool_name=tool, tool_input={}, agent_id=agent_id)
                marker = self.started[-1][2]
                self.assertFalse(notify_mod.wait_for(marker, 0))  # refused or approved early: no notification came
                self.claude(event, tool_name=tool, tool_input={}, agent_id=agent_id)
                self.claude("Notification", notification_type="permission_prompt", agent_id=agent_id)
                self.assertTrue(notify_mod.wait_for(self.started[-1][2], 0))
        self.assertEqual(self.waiting(), [])
        matcher = agent_hooks_mod.claude_entries()["Notification"][0]["matcher"]
        self.assertEqual(matcher, "idle_prompt|permission_prompt")

    def test_tc_d57_a_release_does_not_undo_a_cancel_and_other_agents_are_not_held(self):
        self.claude("PermissionRequest", tool_name="Bash", tool_input={})
        self.claude("PostToolUse", tool_name="Bash", tool_input={})
        self.claude("Notification", notification_type="permission_prompt")
        self.assertEqual(self.waiting(), [])
        self.hook("opencode", "permission.asked", data={"sessionID": "s2", "id": "p1"})
        self.assertTrue(notify_mod.wait_for(self.started[-1][2], 0))

    def test_tc_d54_claude_an_approved_tool_that_fails_cancels(self):
        self.claude("PermissionRequest", tool_name="Bash", tool_input={})
        self.claude("PostToolUseFailure", tool_name="Bash", tool_input={}, error="Exit code 1", is_interrupt=False)
        self.assertEqual((self.pending(), self.waiting()), ([], []))
        self.assertIn("PostToolUseFailure", agent_hooks_mod.claude_entries())

    def test_tc_d54_claude_a_prompt_or_the_end_of_the_turn_cancels(self):
        for event in ("UserPromptSubmit", "Stop"):
            self.claude("PermissionRequest", tool_name="Bash", tool_input={})
            self.claude(event, prompt="go on")
            self.assertEqual(self.pending(), [], event)
        self.claude("PermissionRequest", tool_name="Bash", tool_input={}, agent_id="sub")
        self.claude("Stop")  # the main agent's turn ends while a background subagent still waits
        self.assertEqual(self.pending(), [self.PERMITTED])
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual(self.pending(), [])

    def test_tc_d54_claude_the_idle_notification_sends_at_once_with_the_id_of_the_last_question(self):
        self.claude("Stop", last_assistant_message="Done CX-D1 first.\n\nShall PX-D61 be approved? " + self.SECRET)
        self.assertEqual(self.started, [])
        self.claude("Notification", notification_type="idle_prompt", message="Claude is waiting for your input")
        self.assertEqual(self.pending(), [(0, "PX-D61: Claude Code finished its turn and is waiting for you")])

    def test_tc_d54_claude_a_turn_without_a_question_names_no_id(self):
        self.claude("Stop", last_assistant_message="Shall PX-D61 be approved?")
        self.claude("UserPromptSubmit", prompt="yes")
        self.claude("Stop", last_assistant_message="PX-D61 is done.")
        self.claude("Notification", notification_type="idle_prompt")
        self.assertEqual(self.pending(), [(0, "Claude Code finished its turn and is waiting for you")])

    def test_tc_d54_claude_a_subagent_ending_and_other_notifications_send_nothing(self):
        self.claude("Stop", agent_id="sub", last_assistant_message="Shall PX-D61?")
        self.claude("Notification", agent_id="sub", notification_type="idle_prompt")
        self.claude("Notification", notification_type="permission_prompt")
        self.claude("PreToolUse", tool_name="Bash", tool_input={})
        self.assertEqual(self.started, [])

    def end_pending(self):
        self.started.clear()
        self.claude("Notification", notification_type="idle_prompt")
        return len(self.pending())

    def background(self, tool="PowerShell", agent_id="sub", task=None, **extra):
        response = {"backgroundTaskId": task} if task else {}
        self.claude("PostToolUse", tool_name=tool, tool_input=dict({"command": "sleep 90"}, **extra), agent_id=agent_id,
                    tool_response=response)

    def age_markers(self):
        """Gives each waiting marker its own modification time, the first one made the oldest."""
        names = sorted((os.path.getmtime(os.path.join(f, n)), os.path.join(f, n))
                       for f, _, files in os.walk(os.path.join(self.tmp, "state")) for n in files if n.startswith("sub-wait-"))
        for i, (_, path) in enumerate(names):
            os.utime(path, (time.time() - 100 + i, time.time() - 100 + i))

    def test_tc_d105_two_shells_that_end_apart_leave_a_marker_after_the_first_end_and_none_after_the_second(self):
        self.claude("SubagentStart", agent_id="sub")
        self.background(task="t1", run_in_background=True)
        self.background(task="t2", run_in_background=True)
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual(self.markers(), ["wait", "wait"])
        self.age_markers()
        self.claude("SubagentStart", agent_id="sub")  # the first shell ended
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual((self.markers(), self.end_pending()), (["wait"], 0))
        self.claude("SubagentStart", agent_id="sub")  # the second ended
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual((self.markers(), self.end_pending()), ([], 1))

    def test_tc_d105_a_start_removes_the_oldest_marker(self):
        self.background(task="t1", run_in_background=True)
        self.background(task="t2", run_in_background=True)
        self.age_markers()
        notify_mod.subagent_mark(self.root, "hook:claude:s1", "wait", "sub", "t1")  # t1 is renewed: t2 is now the oldest
        os.utime(notify_mod._subagent_path(self.root, "hook:claude:s1", "wait", "sub", "t2"), (time.time() - 200,) * 2)
        self.assertTrue(notify_mod.subagent_clear_oldest(self.root, "hook:claude:s1", "sub"))
        left = notify_mod._subagent_path(self.root, "hook:claude:s1", "wait", "sub", "t1")
        self.assertEqual([os.path.exists(left)], [True])
        self.assertFalse(os.path.exists(notify_mod._subagent_path(self.root, "hook:claude:s1", "wait", "sub", "t2")))

    def test_tc_d105_two_shells_that_end_together_leave_none_after_two_starts(self):
        self.background(task="t1", run_in_background=True)
        self.background(task="t2", run_in_background=True)
        self.claude("SubagentStart", agent_id="sub")
        self.claude("SubagentStart", agent_id="sub")
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual((self.markers(), self.end_pending()), ([], 1))

    def test_tc_d105_a_start_that_finds_no_waiting_marker_removes_nothing(self):
        self.background(task="t1", agent_id="other", run_in_background=True)
        self.claude("SubagentStart", agent_id="sub")  # another agent's marker stays
        self.assertEqual(self.markers(), ["run", "wait"])
        self.assertFalse(notify_mod.subagent_clear_oldest(self.root, "hook:claude:s1", "nobody"))

    def test_tc_d105_a_second_call_with_the_same_task_id_makes_no_second_marker(self):
        self.background(task="t1", run_in_background=True)
        self.background(task="t1", run_in_background=True)
        self.assertEqual(self.markers(), ["wait"])

    def test_tc_d105_a_shell_call_without_a_task_id_still_makes_a_marker_each(self):
        self.background(run_in_background=True)
        self.background(run_in_background=True)
        self.assertEqual(self.markers(), ["wait", "wait"])
        self.assertEqual(self.end_pending(), 0)

    def test_tc_d105_an_old_waiting_marker_of_two_is_ignored(self):
        self.background(task="t1", run_in_background=True)
        self.background(task="t2", run_in_background=True)
        old = time.time() - notify_mod.SUBAGENT_AGE - 5
        for folder, _, files in os.walk(os.path.join(self.tmp, "state")):
            for name in files:
                if name.startswith("sub-"):
                    os.utime(os.path.join(folder, name), (old, old))
        self.assertEqual((self.end_pending(), self.markers()), (1, []))

    def test_tc_d101_a_running_marker_stands_after_the_start_and_is_gone_after_the_stop(self):
        self.claude("SubagentStart", agent_id="sub", agent_type="general-purpose")
        self.assertEqual(self.markers(), ["run"])
        self.assertEqual(self.end_pending(), 0)  # dropped, not held
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual(self.markers(), [])
        self.assertEqual(self.end_pending(), 1)

    def test_tc_d101_a_background_shell_of_a_subagent_leaves_a_waiting_marker_until_the_next_start(self):
        self.claude("SubagentStart", agent_id="sub")
        self.background(run_in_background=True)
        self.claude("SubagentStop", agent_id="sub")  # the hand-off
        self.assertEqual(self.markers(), ["wait"])
        self.assertEqual(self.end_pending(), 0)
        self.claude("SubagentStart", agent_id="sub")  # the shell ended
        self.assertEqual(self.markers(), ["run"])
        self.claude("SubagentStop", agent_id="sub")
        self.assertEqual((self.markers(), self.end_pending()), ([], 1))

    def test_tc_d101_the_bash_tool_counts_too(self):
        self.background("Bash", run_in_background=True)
        self.assertEqual(self.markers(), ["wait"])

    def test_tc_d101_a_foreground_call_or_a_main_agent_call_leaves_no_marker(self):
        self.background()
        self.background(run_in_background=False)
        self.background(agent_id=None, run_in_background=True)  # the main agent's own shell
        self.background("Read", run_in_background=True)  # not a shell tool
        self.claude("PostToolUse", tool_name="Bash", tool_input="odd", agent_id="sub")
        self.claude("SubagentStart")  # no agent_id
        self.assertEqual((self.markers(), self.end_pending()), ([], 1))

    def test_tc_d101_a_marker_of_another_session_does_not_hold_the_message_back(self):
        self.hook("claude", "SubagentStart", session_id="s2", agent_id="sub", hook_event_name="SubagentStart")
        self.assertEqual(self.markers(), ["run"])
        self.assertEqual(self.end_pending(), 1)

    def test_tc_d101_an_old_marker_is_ignored(self):
        for kind in ("run", "wait"):
            self.claude("SubagentStart", agent_id="sub")
            if kind == "wait":
                self.background(run_in_background=True)
                self.claude("SubagentStop", agent_id="sub")
            self.assertTrue(notify_mod.subagent_active(self.root, "hook:claude:s1"))
            old = time.time() - notify_mod.SUBAGENT_AGE - 5
            for folder, _, files in os.walk(os.path.join(self.tmp, "state")):
                for name in files:
                    if name.startswith("sub-"):
                        os.utime(os.path.join(folder, name), (old, old))
            self.assertEqual(self.end_pending(), 1, kind)
            self.assertEqual(self.markers(), [], kind)

    def test_tc_d101_init_adds_the_new_event_to_a_project_that_has_the_others(self):
        old = {e: g for e, g in agent_hooks_mod.claude_entries().items() if e != "SubagentStart"}
        write(os.path.join(self.root, ".claude", "settings.json"), json.dumps({"hooks": old}))
        self.make("claude", urls=False)
        hooks = json.loads(open(os.path.join(self.root, ".claude", "settings.json"), encoding="utf-8").read())["hooks"]
        self.assertIn("SubagentStart", hooks)
        self.assertEqual(len(hooks["PostToolUse"]), 2)  # the others are not added twice

    BLOCK = "Change P-C1: Demo\nNext action: do it"
    RUN = "Hand-off line.\n\n```text\n%s\n```\nFor the subagent.\n" % BLOCK

    def shown(self, command, stdout=RUN, agent="claude", event="PostToolUseShow", tool="Bash", **extra):
        """What the hook of one `PostToolUse` event prints, as the list of objects handed to `out`."""
        out = []
        payload = dict(dict(session_id="s1", conversationId="c1", tool_name=tool, tool_input={"command": command},
                            tool_response={"stdout": stdout, "stderr": ""}), **extra)
        agent_hooks_mod.handle(agent, event, self.root, payload, start=lambda *a: None, out=out.append)
        return out

    def test_tc_d102_a_start_work_run_gives_its_block_as_the_system_message(self):
        for command in ("dq-design start-work TC-I1", "PYTHONPATH=src python -m dq_design start-work",
                        "cd x && .venv/Scripts/python -m dq_design --root y start-work P-C1 --restart",
                        "dq-design start-work | cat", "dq-design.exe start-work"):
            self.assertEqual(self.shown(command), [{"systemMessage": self.BLOCK}], command)
        self.assertEqual(self.shown("dq-design start-work", tool="PowerShell"), [{"systemMessage": self.BLOCK}])

    def test_tc_d102_a_command_that_only_mentions_start_work_gives_nothing(self):
        for command in ("git commit -m 'dq-design start-work shows a block'", "grep -rn 'dq-design start-work' design",
                        "echo dq-design start-work", "dq-design end-work", "dq-design show start-work"):
            self.assertEqual(self.shown(command), [], command)
        self.assertEqual(self.shown("grep -rn start-work design", stdout=self.RUN), [])  # output with a fence

    def test_tc_d102_a_result_without_a_block_or_another_tool_gives_nothing(self):
        self.assertEqual(self.shown("dq-design start-work", stdout="error: no session\n"), [])
        self.assertEqual(self.shown("dq-design start-work", stdout=""), [])
        self.assertEqual(self.shown("dq-design start-work", tool="Read"), [])
        self.assertEqual(self.shown("dq-design start-work", tool_response="odd"), [])
        self.assertEqual(self.shown("dq-design start-work", event="PostToolUse"), [])  # the async hook shows nothing

    def test_tc_d102_a_call_with_an_agent_id_is_handled_like_any_other(self):
        self.assertEqual(self.shown("dq-design start-work", agent_id="sub", agent_type="general-purpose"),
                         [{"systemMessage": self.BLOCK}])

    def test_tc_d102_opencode_and_antigravity_print_nothing(self):
        for agent in ("opencode", "antigravity"):
            for event in ("PostToolUse", "PostToolUseShow"):
                self.assertEqual(self.shown("dq-design start-work", agent=agent, event=event), [], agent)

    def test_tc_d102_the_hook_prints_one_json_object(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            agent_hooks_mod.handle("claude", "PostToolUseShow", self.root,
                                   {"session_id": "s1", "tool_name": "Bash", "tool_input": {"command": "dq-design start-work"},
                                    "tool_response": {"stdout": self.RUN}}, start=lambda *a: None)
        self.assertEqual(json.loads(out.getvalue()), {"systemMessage": self.BLOCK})

    def test_tc_d102_init_writes_the_synchronous_entry(self):
        self.make("claude", urls=False)
        groups = self.json_of(".claude/settings.json")["hooks"]["PostToolUse"]
        self.assertEqual([g.get("matcher") for g in groups], [None, "Bash|PowerShell"])
        self.assertTrue(groups[0]["hooks"][0]["async"])
        self.assertNotIn("async", groups[1]["hooks"][0])
        self.assertIn("claude PostToolUseShow", groups[1]["hooks"][0]["command"])

    def test_tc_d102_init_adds_it_to_a_project_that_has_the_async_entry_and_not_twice(self):
        old = {e: g[:1] for e, g in agent_hooks_mod.claude_entries().items()}
        write(os.path.join(self.root, ".claude", "settings.json"), json.dumps({"hooks": old}))
        self.make("claude", urls=False)
        self.make("claude", urls=False)
        groups = self.json_of(".claude/settings.json")["hooks"]["PostToolUse"]
        self.assertEqual(len(groups), 2)
        self.assertTrue(groups[0]["hooks"][0]["async"])
        self.assertNotIn("async", groups[1]["hooks"][0])
        self.assertEqual(len(self.json_of(".claude/settings.json")["hooks"]["Stop"]), 1)

    def test_tc_d102_the_files_of_opencode_and_antigravity_have_no_new_entry(self):
        self.make("opencode,antigravity", urls=False)
        tree = self.tree()
        self.assertNotIn(b"PostToolUseShow", b"".join(tree.values()))
        self.assertEqual(self.json_of(".agents/hooks.json")["dq-design-notify"], agent_hooks_mod.antigravity_entry())

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_tc_d102_the_written_command_prints_the_message(self):
        self.make("claude", urls=False)
        groups = self.json_of(".claude/settings.json")["hooks"]["PostToolUse"]
        command = groups[1]["hooks"][0]["command"]
        env = dict(self.env, CLAUDE_PROJECT_DIR=self.root)
        payload = json.dumps({"session_id": "s1", "tool_name": "Bash", "tool_input": {"command": "dq-design start-work"},
                              "tool_response": {"stdout": self.RUN}})
        rc, out, err, _ = self.run_hook(command, payload, self.tmp, shutil.which("sh"), env)
        self.assertEqual((rc, json.loads(out)), (0, {"systemMessage": self.BLOCK}))

    def antigravity(self, event, conversation="c1", **payload):
        self.hook("antigravity", event, conversationId=conversation, rootConversationId="c1", cwd="/elsewhere",
                  workspacePaths=[self.root], hookEventName=event, **payload)

    def test_tc_d54_antigravity_a_question_starts_the_send_and_the_answer_cancels_it(self):
        call = {"id": "t1", "name": "ask_question", "args": {"questions": [{"question": "TC-Q3: which? " + self.SECRET}]}}
        for answer in ("PostToolUse", "PreInvocation"):
            self.antigravity("PreToolUse", toolCall=call, stepIdx=3)
            self.assertEqual(self.pending(), [(60, "TC-Q3: Antigravity has a question for you")])
            self.antigravity(answer, toolCall=call)
            self.assertEqual(self.pending(), [], answer)
        self.antigravity("PreToolUse", toolCall={"name": "run_command", "args": {}})
        self.assertEqual(self.pending(), [])

    def test_tc_d54_antigravity_the_end_of_a_turn(self):
        self.antigravity("Stop", fullyIdle=False, terminationReason="done")
        self.antigravity("Stop", conversation="c2", fullyIdle=True)  # a subagent's
        self.assertEqual(self.started, [])
        self.antigravity("Stop", fullyIdle=True, terminationReason="done")
        self.assertEqual(self.pending(), [(60, "Antigravity finished its turn and is waiting for you")])
        self.antigravity("PreInvocation", invocationNum=1)
        self.assertEqual(self.pending(), [])

    def opencode(self, event, subagent=None, text=None, **data):
        self.hook("opencode", event, type=event, data=data, **({} if subagent is None else {"subagent": subagent}),
                  **({} if text is None else {"text": text}))

    def test_tc_d54_opencode_a_form_and_a_permission(self):
        form = {"id": "frm_1", "sessionID": "ses_1", "title": "Questions", "metadata": {"kind": "question"},
                "fields": [{"key": "q0", "type": "string", "title": "Approve", "description": "PX-D60 ok? " + self.SECRET}]}
        self.opencode("form.created", form=form)
        self.opencode("permission.asked", id="per_1", sessionID="ses_1", action="bash", resources=["PX-D1"])
        self.assertEqual(self.pending(), [(60, "PX-D60: OpenCode has a question for you"),
                                          (60, "OpenCode needs your permission")])
        self.opencode("form.replied", id="frm_1", sessionID="ses_1", answer={})
        self.assertEqual(self.pending(), [(60, "OpenCode needs your permission")])
        self.opencode("permission.replied", sessionID="ses_1", requestID="per_1", reply="once")
        self.assertEqual(self.pending(), [])
        self.opencode("form.created", form=form)
        self.opencode("form.cancelled", id="frm_1", sessionID="ses_1")
        self.assertEqual(self.pending(), [])

    def test_tc_d54_opencode_the_end_of_a_turn_and_the_next_prompt(self):
        for event in ("session.execution.succeeded", "session.execution.failed"):
            self.opencode(event, subagent=False, text="Is TC-Q2 settled?", sessionID="ses_1")
            self.assertEqual(self.pending(), [(60, "TC-Q2: OpenCode finished its turn and is waiting for you")])
            self.opencode("session.execution.started", sessionID="ses_1")
            self.assertEqual(self.pending(), [])
        self.opencode("session.execution.succeeded", subagent=True, sessionID="ses_1")
        self.opencode("session.execution.succeeded", sessionID="ses_1")  # not known whether it is a subagent's
        for reason in ("user", "shutdown", "superseded"):
            self.opencode("session.execution.interrupted", subagent=False, sessionID="ses_1", reason=reason)
        self.assertEqual(self.pending(), [])
        self.opencode("session.execution.interrupted", subagent=False, sessionID="ses_1", reason="inactivity")
        self.assertEqual(len(self.pending()), 1)

    def test_tc_d54_a_later_send_replaces_the_waiting_one(self):
        for _ in range(3):
            self.claude("PermissionRequest", tool_name="Bash", tool_input={})
        self.assertEqual(len(self.waiting()), 1)

    def test_tc_d54_without_a_url_or_settings_nothing_starts(self):
        for local in ("schema = 1\n[notify]\nurls = []\n", "not toml ["):
            write(os.path.join(self.root, "dq-design.local.toml"), local)
            self.claude("PermissionRequest", tool_name="Bash", tool_input={})
            self.claude("Stop", last_assistant_message="PX-D1?")
        os.remove(os.path.join(self.root, "dq-design.local.toml"))
        self.claude("PermissionRequest", tool_name="Bash", tool_input={})
        self.assertEqual((self.started, [n for _, _, f in os.walk(os.path.join(self.tmp, "state")) for n in f]), ([], []))

    def test_tc_d54_unexpected_input_does_nothing(self):
        for agent in ("claude", "opencode", "antigravity", "other"):
            for payload in (None, [], "x", {}, {"session_id": 1}, {"data": []}, {"conversationId": {}},
                            {"session_id": "s", "tool_name": 3}, {"conversationId": "c", "toolCall": "x"}):
                for event in ("PreToolUse", "PermissionRequest", "PostToolUse", "Stop", "form.created"):
                    agent_hooks_mod.handle(agent, event, self.root, payload, start=self.fail)
        self.assertEqual(self.waiting(), [])

    def test_tc_d58_skip_end_suppresses_one_turn_across_all_three_agents(self):
        # Claude Code: Stop does not consume the skip; idle_prompt consumes it, and the next turn sends again.
        notify_mod.skip_end(self.root)
        self.claude("Stop", last_assistant_message="Waiting for children?")
        self.claude("Notification", notification_type="idle_prompt")
        self.assertEqual(self.pending(), [])
        self.claude("Stop", last_assistant_message="Approve TC-D58?")
        self.claude("Notification", notification_type="idle_prompt")
        self.assertEqual(self.pending(), [(0, "TC-D58: Claude Code finished its turn and is waiting for you")])
        self.claude("UserPromptSubmit", prompt="yes")

        # Claude Code: UserPromptSubmit before idle_prompt clears the pending skip so the next turn is not muted.
        notify_mod.skip_end(self.root)
        self.claude("Stop", last_assistant_message="Waiting for children.")
        self.claude("UserPromptSubmit", prompt="child finished")
        self.claude("Stop", last_assistant_message="Ready for review?")
        self.claude("Notification", notification_type="idle_prompt")
        self.assertEqual(self.pending(), [(0, "Claude Code finished its turn and is waiting for you")])
        self.claude("UserPromptSubmit", prompt="ok")

        # OpenCode: consumed by execution end, and also cleared by execution start.
        notify_mod.skip_end(self.root)
        self.opencode("session.execution.succeeded", subagent=False, text="Waiting?", sessionID="ses_1")
        self.assertEqual(self.pending(), [])
        self.opencode("session.execution.succeeded", subagent=False, text="TC-D58 ok?", sessionID="ses_1")
        self.assertEqual(self.pending(), [(60, "TC-D58: OpenCode finished its turn and is waiting for you")])
        self.opencode("session.execution.started", sessionID="ses_1")
        notify_mod.skip_end(self.root)
        self.opencode("session.execution.started", sessionID="ses_1")
        self.opencode("session.execution.succeeded", subagent=False, text="Done?", sessionID="ses_1")
        self.assertEqual(self.pending(), [(60, "OpenCode finished its turn and is waiting for you")])
        self.opencode("session.execution.started", sessionID="ses_1")

        # Antigravity: mid-turn PreInvocation (after tool call) does NOT clear skip; Stop consumes it.
        notify_mod.skip_end(self.root)
        self.antigravity("PreInvocation", invocationNum=2)
        self.antigravity("Stop", fullyIdle=True, terminationReason="done")
        self.assertEqual(self.pending(), [])
        self.antigravity("Stop", fullyIdle=True, terminationReason="done")
        self.assertEqual(self.pending(), [(60, "Antigravity finished its turn and is waiting for you")])

    def test_tc_d58_skip_end_and_child_mute_leave_questions_and_permissions_active(self):
        call = {"id": "t1", "name": "ask_question", "args": {"questions": [{"question": "TC-D58?"}]}}
        form = {"id": "frm_1", "sessionID": "ses_1", "title": "Q", "fields": [{"description": "TC-D58?"}]}
        for permanent in (False, True):
            notify_mod.skip_end(self.root, permanent=permanent)
            self.claude("PreToolUse", tool_name="AskUserQuestion", tool_input=self.QUESTION)
            self.claude("PermissionRequest", tool_name="Bash", tool_input={})
            self.opencode("form.created", form=form)
            self.opencode("permission.asked", id="per_1", sessionID="ses_1")
            self.antigravity("PreToolUse", toolCall=call)
            self.assertEqual(len(self.pending()), 5, permanent)
            self.claude("UserPromptSubmit", prompt="ok")
            self.opencode("session.execution.started", sessionID="ses_1")
            self.antigravity("PostToolUse", toolCall=call)
            self.assertEqual(self.pending(), [], permanent)

    def test_tc_d58_permanent_mute_survives_turns_and_isolates_projects(self):
        notify_mod.skip_end(self.root, permanent=True)
        for _ in range(2):
            self.claude("UserPromptSubmit", prompt="next")
            self.claude("Stop", last_assistant_message="TC-D58?")
            self.claude("Notification", notification_type="idle_prompt")
            self.opencode("session.execution.started", sessionID="ses_1")
            self.opencode("session.execution.succeeded", subagent=False, text="TC-D58?", sessionID="ses_1")
            self.antigravity("PreInvocation", invocationNum=1)
            self.antigravity("Stop", fullyIdle=True)
        self.assertEqual(self.pending(), [])
        other = os.path.join(self.tmp, "other-project")
        os.makedirs(other, exist_ok=True)
        self.assertFalse(notify_mod.end_suppressed(other))

    # The written command lines, run as the agent runs them.

    def run_hook(self, command, payload, cwd, shell, env=None):
        argv = 'cmd /d /s /c "%s"' % command if shell == "cmd" else [shell, "-c", command]
        started = time.monotonic()
        r = subprocess.run(argv, cwd=cwd, input=payload.encode(), capture_output=True, env=env or self.env, timeout=50)
        return r.returncode, r.stdout.decode().strip(), r.stderr.decode(), time.monotonic() - started

    def claude_written(self, event, env=None, **payload):
        command = [h["command"] for group in self.json_of(".claude/settings.json")["hooks"][event]
                   for h in group["hooks"]][0]
        env = dict(env or self.env, CLAUDE_PROJECT_DIR=self.root)
        return self.run_hook(command, json.dumps(dict(payload, session_id="s1", hook_event_name=event)), self.tmp,
                             shutil.which("sh"), env)

    def antigravity_written(self, event, payload, env=None):
        entry = self.json_of(".agents/hooks.json")["dq-design-notify"][event][0]
        command = entry.get("hooks", [entry])[0]["command"]
        shell = "cmd" if os.name == "nt" else "sh"
        return self.run_hook(command, payload, os.path.join(self.root, ".agents"), shell, env)

    def wait_until(self, what):
        deadline = time.monotonic() + 30
        while not what():
            self.assertLess(time.monotonic(), deadline)
            time.sleep(0.05)

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_tc_d54_the_claude_command_returns_at_once_and_the_delayed_send_outlives_it(self):
        self.make()
        rc, out, err, took = self.claude_written("PermissionRequest", tool_name="Bash", tool_input={})
        self.assertEqual((rc, out, err), (0, "", ""))
        self.assertLess(took, 30)  # the pipes closed although a send waits for 60 s
        self.assertEqual(len(self.waiting()), 1)
        self.assertEqual(self.claude_written("PostToolUse", tool_name="Bash")[:3], (0, "", ""))
        self.assertEqual((self.waiting(), self.sent()), ([], []))

    @unittest.skipUnless(shutil.which("sh"), "needs sh")
    def test_tc_d54_a_message_reaches_apprise_from_the_detached_process(self):
        self.make()
        self.claude_written("Stop", last_assistant_message="TC-D9? " + self.SECRET)
        self.claude_written("Notification", notification_type="idle_prompt")
        self.wait_until(lambda: self.sent())
        title = config.load(self.root).notify_glyph(self.root) + " Demo"  # TC-D103: TC-D9 is not in this design
        self.assertEqual(self.sent(), [{"url": self.URL, "title": title, "format": "markdown",
                                        "body": "✅ TC-D9\n\nClaude Code finished its turn and is waiting for you"}])

    def test_tc_d54_the_antigravity_command_answers_allow_and_waits_in_the_background(self):
        self.make()
        payload = json.dumps({"conversationId": "c1", "toolCall": {"name": "ask_question", "args": {}}})
        rc, out, _, took = self.antigravity_written("PreToolUse", payload)
        self.assertEqual((rc, json.loads(out)), (0, {"decision": "allow"}))
        self.assertLess(took, 30)
        self.assertEqual(len(self.waiting()), 1)
        for event in ("PostToolUse", "PreInvocation"):
            rc, out, _, _ = self.antigravity_written(event, payload)
            self.assertEqual((rc, out), (0, "{}"), event)
        self.assertEqual(self.waiting(), [])
        self.assertEqual(self.antigravity_written("Stop", "garbage")[:2], (0, "{}"))

    def test_tc_d54_without_dq_design_a_hook_is_silent_and_succeeds(self):
        self.make()
        write(os.path.join(self.tmp, "gone", "dq_design", "__init__.py"), "raise ImportError('not installed')\n")
        env = dict(self.env, PYTHONPATH=os.path.join(self.tmp, "gone"))
        if shutil.which("sh"):
            self.assertEqual(self.claude_written("PermissionRequest", env=env, tool_name="Bash")[:3], (0, "", ""))
        rc, out, _, _ = self.antigravity_written("PreToolUse", "{}", env=env)
        self.assertEqual((rc, json.loads(out)), (0, {"decision": "allow"}))
        self.assertEqual(self.waiting(), [])

    def test_tc_d54_without_python_the_antigravity_command_still_answers(self):
        self.make("antigravity")
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        path = empty
        if os.name != "nt":  # sh and cat, and no python
            for tool in ("sh", "cat"):
                os.symlink(shutil.which(tool), os.path.join(empty, tool))
        else:
            path = os.path.join(os.environ["SystemRoot"], "System32")
        env = dict(self.env, PATH=path)
        rc, out, _, _ = self.antigravity_written("PreToolUse", "{}", env=env)
        self.assertEqual((rc, json.loads(out)), (0, {"decision": "allow"}))
        self.assertEqual(self.antigravity_written("Stop", "{}", env=env)[:2], (0, "{}"))

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_tc_d54_the_opencode_plugin_passes_on_the_events(self):
        self.make("opencode")
        folder = os.path.join(self.root, ".opencode")
        shutil.copy(os.path.join(folder, "plugins", "dq-design-notify.js"), os.path.join(folder, "plugins", "p.mjs"))
        log = os.path.join(self.tmp, "hook.jsonl")
        write(os.path.join(folder, "hooks", "dq_design_hook.py"),
              "import json, sys\nwith open(%r, 'a') as fh:\n"
              "    fh.write(json.dumps([sys.argv[1:], json.load(sys.stdin)]) + '\\n')\n" % log)
        write(os.path.join(self.tmp, "drive.mjs"), OPENCODE_DRIVER)
        r = subprocess.run(["node", os.path.join(self.tmp, "drive.mjs"), os.path.join(folder, "plugins", "p.mjs")],
                           capture_output=True, text=True, encoding="utf-8", env=self.env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(log, encoding="utf-8") as fh:
            calls = [json.loads(line) for line in fh]
        self.assertEqual([c[0] for c in calls], [["opencode", c[1]["type"]] for c in calls])
        self.assertEqual([(c[1]["type"], c[1]["data"].get("sessionID"), c[1].get("subagent"), c[1].get("text"))
                          for c in calls], [
            ("form.created", None, None, None),
            ("permission.replied", "root", None, None),
            ("session.execution.started", "root", None, None),
            ("session.execution.succeeded", "root", False, "Is TC-Q1 settled?"),
            ("session.execution.succeeded", "child", True, None),
            ("session.execution.failed", "unknown", True, None)])


OPENCODE_DRIVER = r'''
import { pathToFileURL } from "node:url"

const plugin = (await import(pathToFileURL(process.argv[2]))).default
const sessions = { root: { id: "root" }, child: { id: "child", parentID: "root" } }
const events = [
  { type: "form.created", data: { form: { id: "frm_1", sessionID: "root" } } },
  { type: "session.created", data: { sessionID: "root" } },
  { type: "permission.replied", data: { sessionID: "root", requestID: "per_1" } },
  { type: "permission.replied", data: { sessionID: "x", requestID: "p" }, location: { directory: "/another" } },
  { type: "session.execution.started", data: { sessionID: "root" } },
  { type: "session.text.ended", data: { sessionID: "root", text: "Is TC-Q1 settled?" } },
  { type: "session.execution.succeeded", data: { sessionID: "root" } },
  { type: "session.execution.succeeded", data: { sessionID: "child" } },
  { type: "session.execution.failed", data: { sessionID: "unknown" } },
  null,
  { type: "form.replied" },
]
let done
const finished = new Promise((resolve) => (done = resolve))
const cleanup = await plugin.setup({
  location: { directory: "/here" },
  session: {
    get: async ({ sessionID }) => {
      if (!sessions[sessionID]) throw new Error("no such session")
      return sessions[sessionID]
    },
  },
  event: {
    subscribe: async function* () {
      yield* events
      done()
    },
  },
})
await finished
await new Promise((resolve) => setTimeout(resolve, 5000))
cleanup()
await (await plugin.setup({}))
'''


class WorktreeSetupTests(unittest.TestCase):
    """TC-D50 (`worktree-setup`) and MC-D9 (the [worktree] copy list)."""

    SHARED = 'schema = 1\n\n[worktree]\ncopy = [".env", "certs/**", "absent/*.key", "notes.txt"]\n'
    IGNORE = "dq-design.local.toml\n.env\ncerts/\n"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dq-worktree-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.main = os.path.join(self.tmp, "main")
        self.tree = os.path.join(self.tmp, "elsewhere", "child")

    def make(self, shared=SHARED, local=None, files=(), sub=""):
        """A committed main checkout with a worktree of it; the ignored and untracked files exist only in the main."""
        top = os.path.join(self.main, sub)
        write(os.path.join(top, "dq-design.toml"), shared)
        write(os.path.join(self.main, ".gitignore"), self.IGNORE)
        git(self.main, "init", "-q")
        git(self.main, "add", "-A")
        git(self.main, "commit", "-q", "-m", "project")
        git(self.main, "worktree", "add", "-q", "-b", "child", self.tree)
        if local is not None:
            write(os.path.join(top, "dq-design.local.toml"), local)
        for path, text in files:
            write(os.path.join(top, path), text)
        return os.path.join(self.tree, sub)

    def setup_worktree(self, root, *args):
        r = sh(self.tmp, PY, "-m", "dq_design", "worktree-setup", "--root", root, *args, env=PKG_ENV)
        return r.returncode, r.stdout.splitlines(), r.stderr

    def read(self, *parts):
        with open(os.path.join(*parts), encoding="utf-8") as fh:
            return fh.read()

    def test_tc_d50_copies_the_local_file_and_the_listed_ignored_files(self):
        root = self.make(local="schema = 1\n", files=[(".env", "A=1\n"), ("certs/a/b.pem", "pem\n"),
                                                       ("notes.txt", "not ignored\n")])
        rc, out, err = self.setup_worktree(root)
        self.assertEqual(rc, 0, err)
        self.assertEqual(out, ["copied dq-design.local.toml", "copied .env", "copied certs/a/b.pem",
                               "no file matches absent/*.key", "skipped notes.txt (git does not ignore it)"])
        self.assertEqual(self.read(root, ".env"), "A=1\n")
        self.assertEqual(self.read(root, "certs", "a", "b.pem"), "pem\n")
        self.assertFalse(os.path.exists(os.path.join(root, "notes.txt")))

    def test_tc_d50_a_file_of_the_worktree_is_kept(self):
        root = self.make(files=[(".env", "main\n")])
        write(os.path.join(root, ".env"), "mine\n")
        rc, out, err = self.setup_worktree(root)
        self.assertEqual(rc, 0, err)
        self.assertIn("kept .env (it exists)", out)
        self.assertEqual(self.read(root, ".env"), "mine\n")

    def test_tc_d50_the_main_checkout_may_be_named(self):
        root = self.make(files=[(".env", "main\n")])
        other = os.path.join(self.tmp, "other")
        write(os.path.join(other, ".env"), "other\n")
        rc, _, err = self.setup_worktree(root, other)
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.read(root, ".env"), "other\n")

    def test_tc_d50_a_project_in_a_subfolder_of_the_repository(self):
        root = self.make(files=[(".env", "sub\n")], sub="tools/app")
        rc, _, err = self.setup_worktree(root)
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.read(root, ".env"), "sub\n")

    def test_tc_d50_the_main_checkout_itself_is_refused(self):
        self.make()
        rc, _, err = self.setup_worktree(self.main)
        self.assertEqual(rc, 2, err)
        self.assertIn("is the main checkout", err)

    def test_tc_d50_warns_about_a_relative_project_path_that_leads_nowhere(self):
        os.makedirs(os.path.join(self.tmp, "near"))
        root = self.make(local='[projects.near]\npath = "../near"\n[projects.gone]\npath = "../gone"\n')
        rc, _, err = self.setup_worktree(root)
        self.assertEqual(rc, 0, err)
        self.assertIn("warning: [projects.near] path ../near", err)
        self.assertNotIn("gone", err)  # it leads nowhere from the main checkout too
        self.assertIn('path = "../near"', self.read(root, "dq-design.local.toml"))  # copied as it is

    def test_tc_d50_mc_d8_a_config_file_on_another_drive_is_read_where_it_is(self):
        root = self.make(files=[(".env", "A\n")])
        folder = os.path.join(self.tmp, "otherdrive")
        write(os.path.join(folder, "shared.toml"), "schema = 1\n")
        write(os.path.join(folder, "dq-design.local.toml"), '[worktree]\ncopy = [".env"]\n')
        r = sh(self.tmp, PY, "-c", OTHER_DRIVE, "worktree-setup", "--root", root, "--config",
               os.path.join(folder, "shared.toml"), env=PKG_ENV)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(), ["copied .env"])
        self.assertFalse(os.path.exists(os.path.join(root, "dq-design.local.toml")))

    def test_tc_d58_child_flag_mutes_end_of_turn_in_worktree_only(self):
        state = os.path.join(self.tmp, "notify-state")
        os.makedirs(state, exist_ok=True)
        env = dict(PKG_ENV, TMP=state, TEMP=state, TMPDIR=state)
        old_tempdir = tempfile.tempdir
        tempfile.tempdir = state
        self.addCleanup(setattr, tempfile, "tempdir", old_tempdir)
        root = self.make(shared="schema = 1\n")
        r = sh(self.tmp, PY, "-m", "dq_design", "worktree-setup", "--root", root, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(notify_mod.end_suppressed(root))
        r = sh(self.tmp, PY, "-m", "dq_design", "worktree-setup", "--root", root, "--child", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("muted end-of-turn hook notifications in this worktree", r.stdout)
        self.assertTrue(notify_mod.end_suppressed(root))
        self.assertFalse(notify_mod.end_suppressed(self.main))
        # Running --child in the main checkout fails and does not mute the main checkout.
        r = sh(self.tmp, PY, "-m", "dq_design", "worktree-setup", "--root", self.main, "--child", env=env)
        self.assertEqual(r.returncode, 2)
        self.assertFalse(notify_mod.end_suppressed(self.main))

    def test_mc_d9_the_local_file_may_add_to_the_list(self):
        root = self.make(shared="schema = 1\n", local='[worktree]\ncopy = [".env"]\n', files=[(".env", "A\n")])
        rc, out, err = self.setup_worktree(root)
        self.assertEqual(rc, 0, err)
        self.assertEqual(out, ["copied dq-design.local.toml", "copied .env"])

    def test_mc_d9_the_list_is_empty_by_default_and_stays_inside_the_project(self):
        self.assertEqual(config.default_config().worktree_copy, [])
        for entry in ("../x", "/x", "C:/x", "a\\\\b", ""):
            with self.assertRaises(config.ConfigError, msg=entry):
                config.load_text('schema = 1\n[worktree]\ncopy = ["%s"]\n' % entry, "dq-design.toml")


class LanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-lang-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self, edits=(), toml=""):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.dirname(self.base), top)
        out = os.path.join(top, "repo")
        apply(out, edits)
        if toml:
            write(os.path.join(out, "dq-design.toml"), "schema = 1\n\n" + toml)
        return out

    @staticmethod
    def messages(root):
        rc, _, msgs, problems, err = run(root, "--strict")
        return rc, msgs + problems, err

    def test_the_adapters_read_java_methods_and_annotations(self):
        lang = languages.ADAPTERS["java"]
        got = [(n, name, t, i) for n, name, t, i in lang.functions(JAVA_TESTS.split("\n"))]
        self.assertEqual([g[1:] for g in got], [
            ("px_d1_starts", True, False), ("px_d1_skipped", True, True), ("px_d1_skipped_with_reason", True, False),
            ("px_d2_inline", True, True), ("px_d1_helper", False, False), ("px_d99_unknown", True, False)])

    def test_python_comments_hold_no_function_and_a_test_is_told_by_its_name(self):
        """CS-D7: a Python def is a test when its name matches [source] python_tests (default test_*)."""
        lang = languages.ADAPTERS["python"]
        lines = ["# def test_not_here():", "def test_px_d1_a():", "    def helper():", "def check_b():"]
        got = list(lang.functions(lines))
        self.assertEqual([(g[1], g[2]) for g in got], [("test_px_d1_a", True), ("helper", False), ("check_b", False)])
        saved = lang.test_patterns
        try:
            lang.test_patterns = ("check_*", "*_test")
            got = list(lang.functions(lines + ["def b_test():"]))
            self.assertEqual([g[1] for g in got if g[2]], ["check_b", "b_test"])
        finally:
            lang.test_patterns = saved

    def test_a_coverage_prefix_finds_a_python_test_named_test_prefix(self):
        """CS-D7, CS-D8: `px_d1_*` in a Coverage row is met by a Python test test_px_d1_...; a def that does not match
        [source] python_tests is no test, and the row is then reported."""
        rust = ("core/tests/px_i1.rs", "fn px_d1_starts() {}", "fn starts() {}")
        root = self.copy([rust, ("core/tests/test_px.py", None, "# PX-D1\ndef test_px_d1_starts():\n    pass\n")])
        self.assertEqual(self.messages(root)[:2], (0, []))
        root = self.copy([rust, ("core/tests/test_px.py", None, "# PX-D1\ndef px_d1_starts():\n    pass\n")])
        rc, msgs, err = self.messages(root)
        self.assertTrue(any("no test named px_d1_*" in m for m in msgs), (msgs, err))
        root = self.copy([rust, ("core/tests/test_px.py", None, "# PX-D1\ndef px_d1_starts():\n    pass\n")],
                         "[source]\npython_tests = ['px_*']\n")
        self.assertEqual(self.messages(root)[:2], (0, []))

    def test_a_language_that_is_not_listed_is_not_scanned(self):
        root = self.copy([("core/java/StartTest.java", None, JAVA_TESTS)])
        self.assertEqual(self.messages(root)[:2], (0, []))

    def test_java_tests_are_checked_when_the_language_is_listed(self):
        root = self.copy([("core/java/StartTest.java", None, JAVA_TESTS)],
                         '[source]\nlanguages = ["rust", "python", "wit", "java"]\n')
        rc, msgs, err = self.messages(root)
        self.assertEqual(rc, 1, err)
        text = "\n".join(msgs)
        self.assertIn("StartTest.java:12: the test px_d1_skipped is @Disabled with no reason; give one "
                      '(@Disabled("why")) or run it', text)
        self.assertIn("px_d2_inline is @Disabled with no reason", text)
        self.assertNotIn("px_d1_skipped_with_reason", text)
        self.assertIn("px_d1_helper is named after PX-D1 but has no test attribute", text)
        self.assertIn("the function px_d99_unknown names PX-D99, which does not exist", text)

    def test_the_test_name_rule_comes_from_the_config(self):
        camel = JAVA_TESTS.replace("px_d", "pxD").replace("_", "")
        toml = ('[source]\nlanguages = ["rust", "python", "wit", "java"]\n'
                "test_name = '^(?P<prefix>[a-z]{2,3})D(?P<number>[0-9]+)'\n")
        root = self.copy([("core/java/StartTest.java", None, camel)], toml)
        rc, msgs, err = self.messages(root)
        self.assertEqual(rc, 1, err)
        text = "\n".join(msgs)
        self.assertIn("pxD1helper is named after PX-D1 but has no test attribute", text)
        self.assertIn("the function pxD99unknown names PX-D99, which does not exist", text)
        # the default rule does not see camelCase names
        root = self.copy([("core/java/StartTest.java", None, camel)], toml.split("test_name")[0])
        self.assertNotIn("PX-D99", "\n".join(self.messages(root)[1]))

    def test_the_source_roots_and_skipped_folders_come_from_the_config(self):
        bad = ("src/lib/mod.rs", None, "// PX-D99\n")
        root = self.copy([bad, ("core/target/x.rs", None, "// PX-D98\n")])
        self.assertEqual(self.messages(root)[0], 0)  # src/ is not a root by default
        root = self.copy([bad, ("src/vendor/x.rs", None, "// PX-D98\n")], '[source]\nroots = ["core", "src"]\n'
                         'skip_dirs = ["vendor"]\n')
        rc, msgs, err = self.messages(root)
        self.assertEqual(rc, 1, err)
        self.assertTrue(any("src/lib/mod.rs:1 names PX-D99" in m for m in msgs), msgs)
        self.assertFalse(any("PX-D98" in m for m in msgs), msgs)

    def test_the_evidence_path_rules_come_from_the_config(self):
        ev = (IMPL, EVIDENCE, "- *Evidence:* `core/src/start.rs`, `Nope.java`, `out/gen/x.rs` (1 test).")
        # by default a bare `Nope.java` is not taken for a path (.java is not listed) and out/ is checked
        rc, msgs, err = self.messages(self.copy([ev]))
        self.assertTrue(any("out/gen/x.rs" in m for m in msgs), msgs)
        self.assertFalse(any("Nope.java" in m for m in msgs), msgs)
        toml = '[evidence]\nextensions = [".rs", ".java"]\nignore_dirs = ["out"]\n'
        rc, msgs, err = self.messages(self.copy([ev], toml))
        self.assertTrue(any("Nope.java" in m for m in msgs), msgs)
        self.assertFalse(any("out/gen/x.rs" in m for m in msgs), msgs)


# ------------------------------------------------------------------------------------- one set of cases per language

def render_source(lang, cite, funcs):
    """A source file of the language that cites the ids in `cite` in a comment and holds `funcs`, a list of (name, role).
    Roles: test, helper (named after a decision but not a test), skip (a test skipped with no reason) and skip_reason.
    Returns None when the language cannot express a role (Python has no skip marker, and a def not named test_* is no
    test, which nothing reports)."""
    comment = "#" if lang == "python" else "//"
    out = ["%s %s" % (comment, " ".join(cite))] if cite else []
    if lang == "wit":
        return None if funcs else "\n".join(out + ["interface sample {}", ""])
    if lang == "java":
        out.append("public class Sample {")
    for name, role in funcs:
        if lang == "rust":
            attrs = {"test": ["#[test]"], "helper": [], "skip": ["#[test]", "#[ignore]"],
                     "skip_reason": ["#[test]", '#[ignore = "why"]']}[role]
            out += attrs + ["fn %s() {}" % name]
        elif lang == "python":
            if role in ("skip", "skip_reason"):
                return None
            if role == "helper":
                return None
            out += ["def test_%s():" % name, "    pass"]  # a test is named test_* (CS-D7), then the id (CS-D8)
        elif lang == "java":
            attrs = {"test": ["@Test"], "helper": [], "skip": ["@Test", "@Disabled"],
                     "skip_reason": ["@Test", '@Disabled("why")']}[role]
            out += ["    " + a for a in attrs] + ["    void %s() {}" % name]
    if lang == "java":
        out.append("}")
    return "\n".join(out + [""])


# case -> (ids cited in a comment, functions, the kinds that must appear (None: the run must be clean), the languages
# for which the case has no meaning)
LANGUAGE_CASES = {
    "a comment citing an existing decision is clean": (["PX-D1", "PX-I2"], [], None, ()),
    "a test named after an existing decision is clean": (["PX-D1"], [("px_d1_a", "test")], None, ("wit",)),
    "a comment citing an unknown id": (["PX-D99"], [], {"source-unknown-ref"}, ()),
    "a comment citing a superseded decision": (["PX-D3"], [], {"source-superseded-ref"}, ()),
    "a test named after an unknown decision": ([], [("px_d99_a", "test")], {"source-unknown-ref"}, ("wit",)),
    "a helper named after a decision": ([], [("px_d1_h", "helper")], {"test-not-a-test"}, ("wit", "python")),
    "a test skipped with no reason": ([], [("px_d1_s", "skip")], {"test-ignored"}, ("wit", "python")),
    "a test skipped with a reason is fine": ([], [("px_d1_s", "skip_reason")], None, ("wit", "python")),
}
ALL_LANGUAGES = '[source]\nlanguages = ["rust", "python", "wit", "java"]\n'
LANGUAGE_EXT = {"rust": "rs", "python": "py", "wit": "wit", "java": "java"}


class LanguageMatrixTests(unittest.TestCase):
    """The same scenarios for every adapter, run end to end, so that a language cannot drift from the others."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-matrix-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def copy(cls, edits):
        cls.n += 1
        top = os.path.join(cls.tmp, "case%d" % cls.n)
        shutil.copytree(os.path.dirname(cls.base), top)
        root = os.path.join(top, "repo")
        apply(root, edits)
        write(os.path.join(root, "dq-design.toml"), "schema = 1\n\n" + ALL_LANGUAGES)
        return root

    def test_every_language_meets_the_same_cases(self):
        jobs = []
        for case, (cite, funcs, expect, skip) in LANGUAGE_CASES.items():
            for lang in LANGUAGE_EXT:
                if lang in skip:
                    continue
                text = render_source(lang, cite, funcs)
                self.assertIsNotNone(text, "%s: %s cannot express the case" % (case, lang))
                edits = [("core/lang/Sample.%s" % LANGUAGE_EXT[lang], None, text)]
                if "PX-D3" in cite:  # supersede PX-D3 in the design, as the CASES entry D3_SUPERSEDED does
                    edits.append(D3_SUPERSEDED)
                jobs.append((case, lang, expect, self.copy(edits)))
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda j: run(j[3], "--strict"), jobs))
        for (case, lang, expect, _), (rc, kinds, messages, problems, err) in zip(jobs, results):
            with self.subTest(case=case, language=lang):
                if expect is None:
                    self.assertEqual((rc, messages, problems), (0, [], []), err)
                else:
                    self.assertTrue(expect <= kinds, "%s: wanted %s, got %s" % (lang, sorted(expect), sorted(kinds)))

    def test_every_language_that_has_tests_is_covered_by_a_case(self):
        # a new adapter must be added to LANGUAGE_EXT (and so to every case), or it is not tested end to end
        self.assertEqual(sorted(languages.ADAPTERS), sorted(LANGUAGE_EXT))

    def test_the_rust_adapter(self):
        lines = ["// fn not_here() {}", "#[tokio::test]", "// a comment between", "async fn px_d1_a() {}", "",
                 "#[test]", "#[ignore]", "fn px_d1_b() {}", "#[ignore = \"slow\"]", "#[test]", "fn px_d1_c() {}", "",
                 "fn px_d1_helper() {}"]
        got = [g[1:] for g in languages.ADAPTERS["rust"].functions(lines)]
        self.assertEqual(got, [("px_d1_a", True, False), ("px_d1_b", True, True), ("px_d1_c", True, False),
                               ("px_d1_helper", False, False)])

    def test_the_wit_adapter_holds_no_functions(self):
        self.assertEqual(list(languages.ADAPTERS["wit"].functions(["interface a {", "  f: func()", "}"])), [])


def cli(root, *args):
    """Runs `python -m dq_design <args>` (the arguments say --root themselves when they need to)."""
    return sh(root, PY, "-m", "dq_design", *args, env=PKG_ENV)


class CommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-cmd-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def copy(cls, edits=()):
        cls.n += 1
        top = os.path.join(cls.tmp, "case%d" % cls.n)
        shutil.copytree(os.path.dirname(cls.base), top)
        out = os.path.join(top, "repo")
        apply(out, edits)
        return out

    def test_init_writes_a_tree_that_checks_clean_and_never_overwrites(self):
        root = os.path.join(self.tmp, "fresh", "My Project")
        r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root)
        self.assertEqual(r.returncode, 0, r.stderr)
        change = "design/changes/%d/P-C1-example-change.md" % datetime.date.today().year
        for path in ("dq-design.toml", "design/README.md", "design/example/design.md", change):
            self.assertTrue(os.path.exists(os.path.join(root, *path.split("/"))), path)
        with open(os.path.join(root, *change.split("/")), encoding="utf-8") as fh:
            self.assertIn("Summary: P-C1 Status: open Scope: project Desc: ", fh.read())
        with open(os.path.join(root, "dq-design.toml"), encoding="utf-8") as fh:
            self.assertEqual(tomllib.loads(fh.read())["project"], {"name": "My Project", "docs": "design"})
        git(root, "init", "-q")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "init")
        r = cli(root, "build", "--root", root, "-o", os.path.join(self.tmp, "fresh.html"))
        self.assertEqual(r.returncode, 0, r.stderr)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "status")
        r = cli(root, "check", "--root", root, "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        write(os.path.join(root, "design", "README.md"), "mine\n")
        r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("kept", r.stdout)
        with open(os.path.join(root, "design", "README.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "mine\n")

    def test_init_takes_another_docs_folder_and_refuses_one_outside_the_project(self):
        root = os.path.join(self.tmp, "other")
        self.assertEqual(cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--docs", "design/notes").returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "notes", "README.md")))
        r = cli(root, "check", "--root", root)
        self.assertEqual(r.returncode, 0, r.stderr)  # the config names the docs folder
        # The Markdown page and the baseline follow the docs folder unless [output] names them.
        shown = tomllib.loads(cli(root, "--root", root, "--show-config").stdout)
        self.assertEqual((shown["output"]["markdown"], shown["output"]["baseline"]),
                         ("design/notes/STATUS.md", "design/notes/design-baseline.txt"))
        write(os.path.join(root, "dq-design.toml"), 'schema = 1\n[project]\ndocs = "design/notes"\n'
                                                    '[output]\nmarkdown = "STATUS.md"\n')
        shown = tomllib.loads(cli(root, "--root", root, "--show-config").stdout)
        self.assertEqual((shown["output"]["markdown"], shown["output"]["baseline"]),
                         ("STATUS.md", "design/notes/design-baseline.txt"))
        write(os.path.join(root, "dq-design.toml"), "schema = 1\n")  # the default folder, design/, has no README
        r = cli(root, "check", "--root", root)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("design/README.md does not exist", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        for bad in ("../up", "/abs"):
            self.assertEqual(cli(self.tmp, "init", "--yes", "--force-human", "--root", os.path.join(self.tmp, "bad"), "--docs", bad).returncode, 2)

    def test_check_writes_no_page_and_build_does(self):
        root = self.copy()
        html = os.path.join(root, "target", "design-overview.html")
        r = cli(root, "check", "--root", root, "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(html))
        self.assertNotIn("wrote", r.stdout)
        r = cli(root, "build", "--root", root, "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(html))

    def test_check_fails_on_a_finding_only_with_strict_and_can_write_json(self):
        root = self.copy(CASES["coverage-missing"])
        out = os.path.join(root, "..", "check.json")
        r = cli(root, "check", "--root", root, "--json", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("check[coverage-missing]", r.stderr)
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["format"], 3)  # OV-D51, OV-D55; the `archive` key of OV-D59 is an added key (OV-D60)
        self.assertEqual([c["kind"] for c in data["checks"]], ["coverage-missing"])
        self.assertEqual(cli(root, "check", "--root", root, "--strict").returncode, 1)

    def test_options_may_come_before_or_after_the_command(self):
        root = self.copy(CASES["coverage-missing"])
        before = cli(root, "--root", root, "check", "--strict")
        after = cli(root, "check", "--root", root, "--strict")
        self.assertEqual((before.returncode, after.returncode), (1, 1))
        self.assertEqual(before.stderr, after.stderr)

    def test_baseline_update_refuses_new_findings_without_allow_new(self):
        root = self.copy(CASES["coverage-missing"])
        r = cli(root, "baseline", "update", "--root", root)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("refusing to add", r.stderr)
        r = cli(root, "baseline", "update", "--root", root, "--allow-new")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "design-baseline.txt")))
        self.assertEqual(cli(root, "check", "--root", root, "--strict").returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(root, "target", "design-overview.html")))

    def test_no_command_and_unknown_command(self):
        root = self.copy()
        r = cli(root, "--root", root)
        self.assertEqual(r.returncode, 0, r.stderr)  # TC-D59: default command is ready (read-only)
        self.assertFalse(os.path.exists(os.path.join(root, "target", "design-overview.html")))
        self.assertEqual(cli(root, "frobnicate").returncode, 2)
        self.assertEqual(cli(root, "baseline", "--root", root).returncode, 2)  # needs `update`
        r = cli(root, "--help")
        self.assertEqual(r.returncode, 0)
        for command in ("build", "check", "baseline", "init", "ready"):
            self.assertIn(command, r.stdout)

    def test_tc_d59_default_command_is_ready_and_top_level_ready_flags_work(self):
        root = self.copy()
        html = os.path.join(root, "target", "design-overview.html")
        # Plain invocation matches `ready` and writes nothing.
        default = cli(root, "--root", root)
        explicit = cli(root, "ready", "--root", root)
        self.assertEqual((default.returncode, explicit.returncode), (0, 0), default.stderr)
        self.assertEqual(default.stdout, explicit.stdout)
        self.assertFalse(os.path.exists(html))
        # Top-level ready flags work without naming `ready`.
        for flags in (("--ready",), ("--blocked",), ("--waiting",), ("--next",), ("--order",), ("--tracks",),
                      ("--ai",), ("--ids",), ("--json",), ("--ready", "--json"), ("--ai", "--json"),
                      ("--target", "P-C2"), ("--layer", "P"), ("--limit", "1"), ("--all",)):
            r1 = cli(root, "--root", root, *flags)
            r2 = cli(root, "ready", "--root", root, *flags)
            self.assertEqual((r1.returncode, r2.returncode), (0, 0), (flags, r1.stderr))
            self.assertEqual(r1.stdout, r2.stdout, flags)
        # Top-level --json before `ready` prints valid query JSON (no PATH conflict).
        for argv in (("--json", "--root", root), ("--json", "--root", root, "ready"),
                     ("--root", root, "--json", "ready")):
            r = cli(root, *argv)
            self.assertEqual(r.returncode, 0, (argv, r.stderr))
            data = json.loads(r.stdout)
            self.assertIn("mode", data)

    def test_tc_d62_top_level_help_shows_command_first_and_only_shared_options(self):
        root = self.copy()
        top = cli(root, "--help")
        self.assertEqual(top.returncode, 0, top.stderr)
        self.assertIn("[shared options] <command> [options]", top.stdout)
        self.assertIn("`ready` runs", top.stdout)
        for shown in ("--root", "--config", "--show-config", "--version"):
            self.assertIn(shown, top.stdout)
        for hidden in ("--stale-days", "--ready", "--blocked", "--target", "--json", "--layer", "--limit"):
            self.assertNotIn(hidden, top.stdout, hidden)
        # Each command's own help shows its options.
        for command, options in (("ready", ("--blocked", "--target", "--json", "--stale-days")),
                                 ("build", ("--strict", "--stale-days")), ("check", ("--strict", "--stale-days")),
                                 ("baseline", ("--allow-new", "--stale-days"))):
            r = cli(root, command, "--help")
            self.assertEqual(r.returncode, 0, r.stderr)
            for option in options:
                self.assertIn(option, r.stdout, (command, option))
        # The hidden options are still accepted before the command.
        for argv in (("--json", "--ready"), ("--stale-days", "3"), ("--blocked",)):
            r = cli(root, "--root", root, *argv)
            self.assertEqual(r.returncode, 0, (argv, r.stderr))

    def test_tc_d59_build_only_options_are_rejected_at_top_level(self):
        root = self.copy()
        for bad in (("--strict",), ("-o", "out.html"), ("--output", "out.html"), ("--markdown",),
                    ("--baseline", "b.txt"), ("--update-baseline",), ("--allow-new",), ("--name", "X"),
                    ("--strict", "check")):
            r = cli(root, "--root", root, *bad)
            self.assertEqual(r.returncode, 2, (bad, r.stdout, r.stderr))

    def test_tc_d22_a_clean_check_ends_with_a_next_line(self):
        root = self.copy()
        for args in (("check",), ("check", "--strict"), ("build", "--strict")):
            r = cli(root, "--root", root, *args)
            self.assertEqual(r.returncode, 0, r.stderr)
            lines = r.stdout.splitlines()
            self.assertRegex(lines[-1], r"^Next: ", args)
            # The existing summary line stays, just above it.
            self.assertRegex(lines[-2], r"^\d+ problems; findings: ", args)
        # `baseline update` leaves the line out (`build` prints it too, TC-D60).
        r = cli(root, "--root", root, "baseline", "update")
        self.assertNotIn("Next:", r.stdout)

    def test_tc_d60_build_writes_the_markdown_without_a_flag_and_ends_with_next(self):
        root = self.copy()
        status = os.path.join(root, "design", "STATUS.md")
        index = os.path.join(root, "design", "changes.md")
        os.remove(status)
        os.remove(index)
        r = cli(root, "--root", root, "build", "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(status))
        self.assertTrue(os.path.exists(index))
        self.assertNotIn("deprecated", r.stderr)
        self.assertRegex(r.stdout.splitlines()[-1], r"^Next: ")
        scoped = cli(root, "--root", root, "build", "--strict", "--target", "P-C2")
        self.assertEqual(scoped.returncode, 0, scoped.stderr)
        self.assertEqual(scoped.stdout.splitlines()[-1], "Next: nothing left to implement in P-C2.")

    def test_tc_d60_the_markdown_flag_is_deprecated_but_still_works(self):
        root = self.copy()
        os.remove(os.path.join(root, "design", "STATUS.md"))
        r = cli(root, "--root", root, "build", "--markdown", "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--markdown is deprecated", r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "STATUS.md")))

    def test_tc_d60_check_still_writes_no_page_and_says_to_run_build(self):
        root = self.copy()
        status = os.path.join(root, "design", "STATUS.md")
        os.remove(status)
        r = cli(root, "--root", root, "check", "--strict")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("status-stale", r.stderr)
        self.assertIn("run python -m dq_design build", r.stderr)
        self.assertNotIn("--markdown", r.stderr)
        self.assertFalse(os.path.exists(status))

    def test_tc_d22_a_run_with_new_findings_has_no_next_line(self):
        root = self.copy([("design/README.md", None, "no layers here\n")])
        r = cli(root, "--root", root, "check", "--strict")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Next:", r.stdout)

    def test_tc_d22_the_json_the_run_writes_has_a_next_key(self):
        root = self.copy()
        path = os.path.join(root, "out.json")
        r = cli(root, "--root", root, "check", "--json", path)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(sorted(data["next"]), ["id", "state", "text"])
        self.assertIn(data["next"]["text"], r.stdout)

    def test_tc_d23_target_limits_only_the_next_line(self):
        root = self.copy()
        plain = cli(root, "--root", root, "check", "--strict")
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertIn("PX-I2", plain.stdout.splitlines()[-1])
        # P-C2 is finished, so inside it there is nothing left, though the repository has PX-I2 to do.
        scoped = cli(root, "--root", root, "check", "--strict", "--target", "P-C2")
        self.assertEqual(scoped.returncode, 0, scoped.stderr)
        self.assertEqual(scoped.stdout.splitlines()[-1], "Next: nothing left to implement in P-C2.")
        # Everything above the last line is the same with and without the target.
        self.assertEqual(scoped.stdout.splitlines()[:-1], plain.stdout.splitlines()[:-1])
        self.assertEqual(scoped.stderr, plain.stderr)
        # An item as the target names itself, and `build` takes the option too.
        for args in (("check", "--target", "PX-I2"), ("build", "--strict", "--target", "PX-I2")):
            r = cli(root, "--root", root, *args)
            self.assertIn("implement PX-I2", r.stdout.splitlines()[-1], args)

    def test_tc_d23_target_does_not_change_what_fails(self):
        root = self.copy([("design/README.md", None, "no layers here\n")])
        plain = cli(root, "--root", root, "check", "--strict")
        scoped = cli(root, "--root", root, "check", "--strict", "--target", "P-C2")
        self.assertNotEqual(plain.returncode, 0)
        self.assertEqual((scoped.returncode, scoped.stdout, scoped.stderr), (plain.returncode, plain.stdout, plain.stderr))
        self.assertNotIn("Next:", scoped.stdout)

    def test_tc_d23_an_unknown_target_is_an_error(self):
        root = self.copy()
        r = cli(root, "--root", root, "check", "--target", "ZZ-I99")
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown --target id: ZZ-I99", r.stderr)
        self.assertNotIn("problems;", r.stdout)

    def test_tc_d23_the_json_next_key_follows_the_target(self):
        root = self.copy()
        path = os.path.join(root, "out.json")
        r = cli(root, "--root", root, "check", "--target", "P-C2", "--json", path)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["next"]["text"], "Next: nothing left to implement in P-C2.")

    def test_tc_d23_next_step_names_the_target_when_nothing_is_left(self):
        from dq_design.output import ready as ready_out
        empty = {"sections": {"ready": [], "blocked": [], "waiting": [], "open_changes": [{}]}}
        self.assertEqual(ready_out.next_step(empty, target="P-C9")["text"], "Next: nothing left to implement in P-C9.")
        waiting = {"sections": dict(empty["sections"], waiting=[{"id": "X-D1", "kind": "decision", "action": "approve"}])}
        self.assertIn("settle decision X-D1", ready_out.next_step(waiting, target="P-C9")["text"])

    def test_tc_d22_next_step_wording_for_each_state(self):
        from dq_design.output import ready as ready_out

        def step(ready=(), waiting=(), blocked=(), changes=()):
            sections = {"ready": list(ready), "blocked": list(blocked), "waiting": list(waiting),
                        "open_changes": list(changes)}
            return ready_out.next_step({"sections": sections})

        item = lambda ident, stage: {"id": ident, "stage": stage}
        waiting = lambda ident, kind, action: {"id": ident, "kind": kind, "action": action, "stage": "waiting"}
        # An item to implement beats a person to act, and `ready to start` beats one in progress.
        got = step(ready=[item("X-I2", "in progress"), item("X-I1", "ready to start")], waiting=[waiting("X-D1", "decision", "approve")])
        self.assertEqual((got["state"], got["id"]), ("implement", "X-I1"))
        self.assertEqual(got["text"], "Next: implement X-I1 (run ready --next for details).")
        self.assertIn("finish X-I2", step(ready=[item("X-I2", "in progress")])["text"])
        self.assertIn("refine X-I3", step(ready=[item("X-I3", "ready to refine")])["text"])
        self.assertEqual(step(waiting=[waiting("X-D1", "decision", "approve")])["text"],
                         "Next: the user must settle decision X-D1 before work can continue.")
        self.assertEqual(step(waiting=[waiting("X-Q1", "question", "answer")])["text"],
                         "Next: the user must answer question X-Q1.")
        self.assertEqual(step(waiting=[waiting("P-C1", "change", "close")])["text"],
                         "Next: close change P-C1 (everything it spawned is done).")
        self.assertIn("the user must review in-progress item X-I4", step(waiting=[waiting("X-I4", "item", "review")])["text"])
        got = step(blocked=[{"id": "X-I5", "blockers": ["X-I9", "vendor release"]}])
        self.assertEqual((got["state"], got["id"]), ("blocked", "X-I5"))
        self.assertEqual(got["text"], "Next: nothing is ready; X-I5 is blocked by X-I9, vendor release.")
        got = step()
        self.assertEqual((got["state"], got["id"], got["text"]), ("none", None, "Next: nothing left to implement."))
        self.assertIn("2 open change(s)", step(changes=[{}, {}])["text"])


class HookTests(unittest.TestCase):
    """`init --hooks` writes a git pre-commit hook (TC-D29)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-hooks-")
        cls.n = 0
        cls.sh = shutil.which("sh")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))

    def fresh(self):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n)
        os.makedirs(root)
        git(root, "init", "-q")
        return root

    def read(self, root, path=".githooks/pre-commit"):
        with open(os.path.join(root, *path.split("/")), "rb") as fh:
            return fh.read()

    def test_tc_d29_init_without_hooks_writes_none(self):
        root = self.fresh()
        self.assertEqual(cli(self.tmp, "init", "--yes", "--force-human", "--root", root).returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(root, ".githooks")))
        self.assertFalse(os.path.exists(os.path.join(root, ".pre-commit-config.yaml")))

    def test_tc_d29_hooks_writes_one_file_and_changes_no_git_configuration(self):
        root = self.fresh()
        r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("wrote .githooks/pre-commit"), 1)
        self.assertIn("git config core.hooksPath .githooks", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(root, ".pre-commit-config.yaml")))
        self.assertEqual([f for f in os.listdir(os.path.join(root, ".git", "hooks")) if not f.endswith(".sample")], [])
        out = sh(root, "git", "config", "--local", "--get", "core.hooksPath")
        self.assertEqual(out.stdout.strip(), "", "init never changes git configuration")

    def test_tc_d29_the_script_is_posix_sh_with_lf_endings_and_prefers_the_venv(self):
        root = self.fresh()
        cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks")
        data = self.read(root)
        self.assertNotIn(b"\r", data)
        self.assertTrue(data.startswith(b"#!/bin/sh\n"))
        text = data.decode("utf-8")
        self.assertLess(text.index(".venv/bin/python"), text.index(".venv/Scripts/python"))
        self.assertIn("python -m pip install dq-design", text)
        self.assertIn("exec \"$py\" -m dq_design check --strict", text)
        if os.name != "nt":
            self.assertTrue(os.stat(os.path.join(root, ".githooks", "pre-commit")).st_mode & 0o111)

    def test_tc_d29_the_paths_come_from_the_settings(self):
        root = self.fresh()
        write(os.path.join(root, "dq-design.toml"),
              'schema = 1\n\n[project]\nname = "x"\ndocs = "documentation/design"\n\n[output]\nbaseline = "ci/base.txt"\n')
        self.assertEqual(cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks").returncode, 0)
        text = self.read(root).decode("utf-8")
        self.assertIn("'^documentation/design/'", text)
        self.assertIn("'^ci/base\\.txt$'", text)
        self.assertNotIn("'^design/'", text)
        self.assertIn("docs folder documentation/design, baseline ci/base.txt", text)

    def test_tc_d29_an_existing_hook_is_kept_and_the_lines_are_printed(self):
        root = self.fresh()
        write(os.path.join(root, ".githooks", "pre-commit"), "#!/bin/sh\necho mine\n")
        r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.read(root), b"#!/bin/sh\necho mine\n")
        self.assertIn("kept .githooks/pre-commit", r.stdout)
        self.assertIn("dq_design check --strict", r.stdout)

    def test_tc_d29_running_it_twice_changes_nothing(self):
        root = self.fresh()
        cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks")
        first = self.read(root)
        r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.read(root), first)

    def run_hook(self, root):
        env = {"PYTHONPATH": SRC, "PATH": os.path.dirname(PY) + os.pathsep + os.environ.get("PATH", "")}
        return sh(root, self.sh, ".githooks/pre-commit", env=env)

    def test_tc_d29_the_script_checks_only_when_design_files_are_staged(self):
        if not self.sh:
            self.skipTest("sh is not available")
        root = self.fresh()
        self.assertEqual(cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--hooks").returncode, 0)
        self.assertEqual(cli(root, "build", "--root", root, "-o", os.path.join(self.tmp, "o.html")).returncode, 0)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "init")
        # A clean tree with a design file staged passes.
        write(os.path.join(root, "design", "example", "notes.txt"), "x\n")
        git(root, "add", "-A")
        r = self.run_hook(root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        git(root, "commit", "-q", "-m", "notes")
        # A new finding blocks the commit.
        path = os.path.join(root, "design", "example", "design.md")
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\n- **EX-D99** *(proposed)* Something that nothing covers, and a bad tag.\n")
        write(os.path.join(root, "design", "example", "implementation.md"), "# broken\n\nSummary: EX-I9 Status: bogus\n")
        git(root, "add", "-A")
        r = self.run_hook(root)
        self.assertNotEqual(r.returncode, 0, "a new finding blocks the commit")
        git(root, "commit", "-q", "-m", "broken")
        # An unrelated commit skips the check even though the tree has findings.
        write(os.path.join(root, "src", "a.txt"), "a\n")
        git(root, "add", "src/a.txt")
        r = self.run_hook(root)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))


class PackagingTests(unittest.TestCase):
    ROOT = os.path.dirname(HERE)

    def read(self, name):
        with open(os.path.join(self.ROOT, name), encoding="utf-8") as fh:
            return fh.read()

    def test_the_console_script_points_at_main(self):
        import importlib
        with open(os.path.join(self.ROOT, "pyproject.toml"), "rb") as fh:
            target = tomllib.load(fh)["project"]["scripts"]["dq-design"]
        module, func = target.split(":")
        self.assertEqual(module, "dq_design.cli")
        self.assertTrue(callable(getattr(importlib.import_module(module), func)))

    def test_every_text_file_has_lf_endings(self):
        """TR-D9, TR-D21: only the files git tracks are checked, so a git-ignored local file (for example
        dq-design.local.toml) with CRLF endings does not fail the test or print its contents."""
        listing = subprocess.run(["git", "ls-files", "-z"], cwd=self.ROOT, capture_output=True)
        if listing.returncode != 0:
            self.skipTest("not a git checkout")
        for name in listing.stdout.decode("utf-8").split("\0"):
            path = os.path.join(self.ROOT, name)
            if name.endswith((".py", ".md", ".toml", ".yaml", ".yml", ".txt")) and os.path.isfile(path):
                with open(path, "rb") as fh:
                    self.assertNotIn(b"\r\n", fh.read(), path)


class PerfGeneratorTests(unittest.TestCase):
    """TC-D85, TC-I72: `tools/perf.py generate` builds a repository that checks clean, the same for one seed."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("dq_perf", os.path.join(os.path.dirname(HERE), "tools", "perf.py"))
        cls.perf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.perf)
        cls.tmp = tempfile.mkdtemp(prefix="dq-perf-test-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def make(self, name, items, seed):
        out = os.path.join(self.tmp, name)
        self.perf.generate(out, items, seed)
        return out

    def test_tc_d85_a_small_generated_repository_builds_strict_with_no_problems(self):
        root = self.make("strict", 100, 1)
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "--strict", "-o", os.path.join(self.tmp, "s.html"),
               env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 problems; findings: 0 new", r.stdout)

    def test_tc_d85_other_seeds_and_sizes_also_check_clean(self):
        for items, seed in ((20, 5), (250, 2)):
            root = self.make("clean-%d-%d" % (items, seed), items, seed)
            rc, kinds, messages, problems, err = run(root, "--strict")
            self.assertEqual((rc, messages, problems), (0, [], []), err)

    def test_tc_d85_the_repository_has_the_stated_number_of_items(self):
        files = self.perf.build_files(250, 4)
        text = "\n".join(v for k, v in files.items() if not k.endswith("/archive.md"))  # an entry is no item (MI-D48)
        headings = re.findall(r"^- \*\*[A-Z]+-[DQR]\d+\*\*|^### [A-Z]+-I\d+|^Summary: P-C\d+ ", text, re.M)
        self.assertEqual(len(headings), 250)

    def test_tc_d85_the_mix_has_every_status_and_the_references_between_items(self):
        text = "\n".join(self.perf.build_files(1000, 1).values())
        for tag in ("*(approved)*", "*(proposed)*", "*(superseded; by", "*(todo)*", "*(done; by", "*(deferred)*",
                    "*(dropped)*", "*(done; findings research/", "*(todo)*"):
            self.assertIn(tag, text, tag)
        for status in ("todo", "blocked", "in progress", "done", "dropped"):
            self.assertRegex(text, r"Summary: [A-Z]+-I\d+ Status: %s Blocked By:" % status)
        for status in ("open", "accepted", "done", "rejected"):
            self.assertRegex(text, r"Summary: P-C\d+ Status: %s Scope:" % status)
        self.assertRegex(text, r"It follows [A-Z]+-D\d+")  # decisions cite each other
        self.assertRegex(text, r"Status: blocked Blocked By: [A-Z]+-[IQ]\d+")  # items block each other
        self.assertRegex(text, r"\*Spawned:\* `[A-Z]+-[DI]\d+`")  # changes spawn items and decisions
        self.assertRegex(text, r"(?m)^// [A-Z]+-D\d+")  # source and test files cite ids

    def test_tc_d85_one_seed_gives_the_same_files_and_another_gives_different_ones(self):
        first = self.perf.build_files(100, 7)
        self.assertEqual(first, self.perf.build_files(100, 7))
        self.assertNotEqual(first, self.perf.build_files(100, 8))
        a, b = self.make("same-a/repo", 60, 3), self.make("same-b/repo", 60, 3)  # the folder name is the project name
        for path in first_paths(a):
            with open(os.path.join(a, path), "rb") as fa, open(os.path.join(b, path), "rb") as fb:
                self.assertEqual(fa.read(), fb.read(), path)
        self.assertEqual(first_paths(a), first_paths(b))

    def test_tc_d85_the_command_line_builds_into_a_given_folder_and_refuses_a_used_one(self):
        out = os.path.join(self.tmp, "cli")
        r = sh(self.tmp, PY, os.path.join(os.path.dirname(HERE), "tools", "perf.py"), "generate", "--items", "30",
               "--seed", "2", "--out", out, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(out, "design", "README.md")))
        r = sh(self.tmp, PY, os.path.join(os.path.dirname(HERE), "tools", "perf.py"), "generate", "--items", "30",
               "--out", out, env=PKG_ENV)
        self.assertNotEqual(r.returncode, 0)


class PerfCompareTests(unittest.TestCase):
    """TC-D85, TC-I74: `tools/perf.py compare` flags the hotspots from small synthetic measurements and exits 0."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        cls.script = os.path.join(os.path.dirname(HERE), "tools", "perf.py")
        spec = importlib.util.spec_from_file_location("dq_perf_compare", cls.script)
        cls.perf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.perf)
        cls.tmp = tempfile.mkdtemp(prefix="dq-perf-cmp-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @staticmethod
    def size(items, parse, cross, git_seconds, git_calls, total=None):
        """One measured size: two phases with their seconds, the shares worked out against the total."""
        total = total or (parse + cross)
        return {"counts": {"decisions": items}, "total_seconds": total,
                "git": {"calls": git_calls, "seconds": git_seconds, "share": git_seconds / total},
                "phases": {"parse docs": {"seconds": parse, "share": parse / total},
                           "cross checks": {"seconds": cross, "share": cross / total}}}

    def doc(self, **sizes):
        return {"format": 1, "command": "check", "seed": 1, "runs": 3,
                "machine": {"platform": "test", "processor": "", "python": "3.11.0"},
                "sizes": {str(k): v for k, v in sizes.items()}}

    def base(self):
        return self.doc(**{"100": self.size(100, 1.0, 1.0, 1.0, 12), "1000": self.size(1000, 10.0, 10.0, 10.0, 76)})

    def kinds(self, current):
        return [k for k, _ in self.perf.hotspots(self.base(), current)]

    def test_tc_d85_an_unchanged_measurement_has_no_hotspots(self):
        self.assertEqual(self.perf.hotspots(self.base(), self.base()), [])
        self.assertIn("no hotspots", self.perf.render_compare(self.base(), self.base()))

    def test_tc_d85_a_share_that_rose_more_than_ten_points_is_flagged(self):
        now = self.doc(**{"100": self.size(100, 1.0, 1.0, 1.0, 12), "1000": self.size(1000, 10.0, 10.0, 10.0, 76)})
        now["sizes"]["100"]["phases"]["cross checks"]["share"] = 0.5 + 0.11
        found = self.perf.hotspots(self.base(), now)
        self.assertEqual([k for k, _ in found], ["share"])
        self.assertIn("100 items: cross checks share rose from 50.0% to 61.0%", found[0][1])
        now["sizes"]["100"]["phases"]["cross checks"]["share"] = 0.5 + 0.09  # under the limit
        self.assertEqual(self.perf.hotspots(self.base(), now), [])

    def test_tc_d85_a_time_that_grew_more_than_a_quarter_faster_than_the_items_is_flagged(self):
        # 100 -> 1000 items is x10: parse docs x12 is within 25% more (x12.5), x13 is not
        fine = self.doc(**{"100": self.size(100, 1.0, 1.0, 1.0, 12), "1000": self.size(1000, 12.0, 10.0, 10.0, 76)})
        self.assertEqual([k for k, _ in self.perf.hotspots(self.base(), fine) if k == "growth"], [])
        bad = self.doc(**{"100": self.size(100, 1.0, 1.0, 1.0, 12), "1000": self.size(1000, 13.0, 10.0, 10.0, 76)})
        found = [t for k, t in self.perf.hotspots(self.base(), bad) if k == "growth"]
        self.assertEqual(len(found), 1, found)
        self.assertIn("parse docs time grew x13.0 while the items grew x10.0", found[0])

    def test_tc_d85_a_phase_too_small_to_measure_is_not_flagged_for_growth(self):
        tiny = self.doc(**{"100": self.size(100, 0.001, 1.0, 1.0, 12), "1000": self.size(1000, 0.5, 10.0, 10.0, 76)})
        self.assertEqual([t for k, t in self.perf.hotspots(tiny, tiny) if k == "growth"], [])

    def test_tc_d85_a_changed_git_call_count_is_flagged_exactly(self):
        now = self.base()
        now["sizes"]["1000"]["git"]["calls"] = 77
        found = self.perf.hotspots(self.base(), now)
        self.assertEqual([k for k, _ in found], ["git"])
        self.assertIn("1000 items: git calls changed from 76 to 77", found[0][1])

    def test_tc_d85_absolute_times_are_shown_and_never_flagged(self):
        # every time is ten times slower, the shares, the git calls and the growth are the same
        slow = self.doc(**{"100": self.size(100, 10.0, 10.0, 10.0, 12), "1000": self.size(1000, 100.0, 100.0, 100.0, 76)})
        self.assertEqual(self.perf.hotspots(self.base(), slow), [])
        text = self.perf.render_compare(self.base(), slow)
        self.assertIn("never flagged", text)
        self.assertRegex(text, r"1000\s+20\.00\s+200\.00")

    def run_compare(self, current, name):
        base_file = os.path.join(self.tmp, name + "-base.json")
        now_file = os.path.join(self.tmp, name + "-now.json")
        for path, data in ((base_file, self.base()), (now_file, current)):
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(data, fh)
        return sh(self.tmp, PY, self.script, "compare", "--file", base_file, "--current", now_file, env=PKG_ENV)

    def test_tc_d85_compare_exits_0_with_hotspots_and_with_none(self):
        bad = self.base()
        bad["sizes"]["1000"]["git"]["calls"] = 99
        bad["sizes"]["100"]["phases"]["parse docs"]["share"] = 0.9
        r = self.run_compare(bad, "bad")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("hotspots:", r.stdout)
        self.assertIn("[git]", r.stdout)
        self.assertIn("[share]", r.stdout)
        r = self.run_compare(self.base(), "same")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no hotspots", r.stdout)

    def test_tc_d85_compare_exits_0_when_the_baseline_cannot_be_read(self):
        r = sh(self.tmp, PY, self.script, "compare", "--file", os.path.join(self.tmp, "missing.json"), env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("could not run", r.stdout)

    def test_tc_d85_the_median_of_the_runs_is_taken_for_each_number(self):
        def rep(total, parse, calls):
            return {"counts": {"decisions": 5}, "total_seconds": total,
                    "git": {"calls": calls, "seconds": total / 2, "share": 0.5},
                    "phases": [{"path": ["parse docs"], "seconds": parse, "share": parse / total, "calls": 1}]}
        got = self.perf._median_report([rep(10.0, 4.0, 12), rep(30.0, 6.0, 12), rep(20.0, 5.0, 13)])
        self.assertEqual(got["total_seconds"], 20.0)
        self.assertEqual(got["git"]["calls"], 12)
        self.assertEqual(got["phases"]["parse docs"]["seconds"], 5.0)

    def test_tc_d85_baseline_and_compare_run_on_a_small_generated_size(self):
        base_file = os.path.join(self.tmp, "real.json")
        r = sh(self.tmp, PY, self.script, "baseline", "--sizes", "30", "--runs", "1", "--file", base_file, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(base_file, encoding="utf-8") as fh:
            data = json.load(fh)
        size = data["sizes"]["30"]
        self.assertEqual(data["command"], "check")
        self.assertTrue(data["machine"]["python"] and data["machine"]["platform"])
        self.assertGreater(size["git"]["calls"], 0)
        self.assertGreater(size["total_seconds"], 0)
        self.assertEqual(sum(size["counts"][k] for k in ("decisions", "questions", "research topics", "changes",
                                                         "implementation items")), 30)
        self.assertTrue(size["phases"])
        r = sh(self.tmp, PY, self.script, "compare", "--sizes", "30", "--runs", "1", "--file", base_file, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("absolute times", r.stdout)


def first_paths(root):
    """The files of a generated repository (not .git or the generated HTML), as sorted relative paths."""
    found = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in names:
            found.append(os.path.relpath(os.path.join(folder, name), root))
    return sorted(p for p in found if not p.endswith(".html"))


class OverviewTests(unittest.TestCase):
    def test_the_column_labels_of_a_group_start_with_different_letters(self):
        # A narrow page shows only the first letter of each column header.
        from dq_design.output import COLUMNS, LABEL_MEANS
        for title, fields in COLUMNS:
            letters = [label[0] for _, label in fields]
            self.assertEqual(len(letters), len(set(letters)), "%s: %s" % (title, [l for _, l in fields]))
        self.assertEqual((LABEL_MEANS["later"], LABEL_MEANS["cancelled"]), ("deferred", "dropped"))

    def test_blocker_table_has_no_defined_at_column_in_html(self):
        """OV-D13: the HTML blocker ranking links the blocker instead of naming where it is defined; STATUS.md, whose
        ids are not links, keeps the column."""
        from dq_design.output.html import rank_table_html
        from dq_design.output.markdown import md_rank
        blockers = [{"id": "PX-Q2", "kind": "question", "items": ["PX-I2"], "where": "design/px/design.md:15"}]
        page = rank_table_html(blockers, "", lambda t: '<a href="#">%s</a>' % html.escape(t))
        self.assertIn('<a href="#">PX-Q2</a>', page)
        self.assertNotIn("Defined at", page)
        self.assertNotIn("design.md:15", page)
        self.assertIn("| Defined at |", md_rank(blockers, "")[0])


class ExampleTests(unittest.TestCase):
    def test_the_minimal_example_tree_checks_clean_and_has_a_diagram(self):
        tmp = tempfile.mkdtemp(prefix="dq-example-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        root = os.path.join(tmp, "repo")
        shutil.copytree(os.path.join(os.path.dirname(HERE), "examples", "minimal"), root)
        git(root, "init", "-q")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "example")
        out = os.path.join(tmp, "out.json")
        self.assertEqual(run(root, "--markdown")[0], 0)  # STATUS.md is generated, then committed, as in build_base
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "status")
        rc, _, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", os.path.join(tmp, "o.html"), "--json", out,
               env=PKG_ENV)
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["format"], 3)  # OV-D51, OV-D55; the `archive` key of OV-D59 is an added key (OV-D60)
        self.assertEqual(list(data)[0], "format")  # a reader finds the version first
        self.assertEqual([l["letter"] for l in data["layers"]], ["K", "P"])
        self.assertEqual([b["id"] for b in data["diagram"]["boxes"]], ["P", "K"])
        # the worked implementation file is read: one item done, one blocked on a question
        px = data["layers"][1]["subsystems"][0]
        self.assertEqual((px["counts"]["i_done"], px["counts"]["i_blocked"]), (1, 1))
        self.assertEqual([(b["id"], b["blocked_by"]) for b in px["blocked"]], [("PX-I2", ["PX-Q1"])])
        # the worked change files: one done and one accepted for PX, one open for the whole project
        self.assertEqual([(c["id"], c["status"], c["scope"]) for c in data["changes"]],
                         [("P-C1", "done", "PX"), ("P-C2", "accepted", "PX"), ("P-C3", "open", "project")])
        self.assertEqual((px["counts"]["c_done"], px["counts"]["c_accepted"], px["counts"]["c_open"]), (1, 1, 0))
        self.assertEqual((data["root"]["counts"]["c_open"], data["root"]["own_changes"]["c_open"]), (1, 1))
        self.assertEqual(data["layers"][1]["counts"]["c_done"], 1)
        self.assertEqual(data["layers"][1]["own_changes"]["c_done"], 0)


class QuestionRoleTests(unittest.TestCase):
    """MC-D12, MC-I7: the roles and counters of the question words."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-qroles-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_mc_d12_mi_d37_the_words_of_a_question_are_the_roles_and_the_old_words_are_not_in_the_table(self):
        self.assertEqual(config.STATUS_DEFAULTS["question"],
                         {"todo": "todo", "deferred": "deferred", "done": "done", "superseded": "superseded",
                          "dropped": "dropped", "blocked": "blocked"})
        self.assertEqual(config.STATUS_DEFAULTS["decision"],
                         {"proposed": "proposed", "approved": "approved", "deferred": "deferred",
                          "superseded": "superseded", "blocked": "blocked"})

    def test_mc_d12_the_counters_are_q_todo_q_done_q_deferred_and_q_superseded(self):
        self.assertEqual(config.COUNTERS["question"],
                         {"todo": "q_todo", "deferred": "q_deferred", "done": "q_done",
                          "superseded": "q_superseded", "dropped": "q_done", "blocked": "q_blocked"})

    def test_mc_d12_a_superseded_question_counts_in_q_superseded_and_a_dropped_one_in_q_done(self):
        root = os.path.join(self.tmp, "case", "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, [(DES, "- **PX-Q2** *(todo)* Which port does it use?\n",
                      "- **PX-Q2** *(todo)* Which port does it use?\n- **PX-Q5** *(superseded; by PX-Q2)* Same port?\n"
                      "- **PX-Q6** *(dropped)* Which color?\n- **PX-Q7** *(todo; proposed by PX-D3)* Which flag?\n")])
        code, data, err = run_json(root)
        self.assertIsNotNone(data, err)
        counts = data["root"]["counts"]
        self.assertEqual((counts["q_done"], counts["q_todo"], counts["q_superseded"], counts["q_deferred"]), (2, 2, 1, 0))
        self.assertNotIn("q_open", counts)
        self.assertNotIn("q_settled", counts)


class TagReadingTests(unittest.TestCase):
    """MI-I21: the model reads the first line and the tag of an item with the grammar module, (MI-D36 to MI-D40); an old spelling is
    not read (TC-D91 (3))."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-tagread-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits):
        """A copy of the fixture with `edits` applied: its root."""
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, edits)
        return root

    def model(self, edits=()):
        from dq_design.model.build import build
        root = self.case(edits)
        return build(Grammar(config.default_config(), root), git_age=False)

    def test_mi_d36_a_line_that_is_not_in_the_shape_is_not_read_as_an_item_and_keeps_its_id(self):
        m = self.model([(DES, "**PX-Q2** *(todo)*", "**PX-Q2** (todo)")])
        self.assertNotIn("PX-Q2", m["tags"])
        self.assertIn("PX-Q2", m["seen"])  # the id stays known, so a text that cites it is not dangling (CX-D30 (3))
        self.assertEqual([(x["ident"], x["rule"]) for x in m["malformed"]], [("PX-Q2", "item-line-malformed")])
        self.assertEqual(m["problems"], [])  # the finding kinds of CX-D30 report it, not a model warning
        self.assertEqual(m["root"]["q_todo"], 0)

    def test_mi_d36_mi_d37_the_new_words_are_read_with_their_clauses(self):
        m = self.model([(DES, "- **PX-Q2** *(todo)* Which port does it use?\n",
                         "- **PX-Q2** *(todo)* Which port does it use?\n- **PX-Q5** *(superseded; by PX-Q2)* Same port?\n"
                         "- **PX-Q6** *(dropped)* Which color?\n- **PX-Q7** *(todo; proposed by PX-D3)* Which flag?\n")])
        self.assertEqual(m["problems"], [])
        tags = m["tags"]
        self.assertEqual([tags[i]["word"] for i in ("PX-Q1", "PX-Q2", "PX-Q5", "PX-Q6", "PX-Q7")],
                         ["done", "todo", "superseded", "dropped", "todo"])
        self.assertEqual(tags["PX-Q1"]["by"], ["PX-D2"])
        self.assertEqual(tags["PX-Q5"]["by"], ["PX-Q2"])
        self.assertEqual(tags["PX-Q7"]["proposed_by"], ["PX-D3"])
        self.assertEqual(tags["PX-R1"]["findings"], "research/PX-R1-ports.md")
        c = m["root"]
        self.assertEqual((c["q_done"], c["q_todo"], c["q_superseded"]), (2, 2, 1))

    def test_mi_d37_a_superseded_question_pulls_in_the_question_that_replaced_it(self):
        from dq_design.model.goals import Links, membership
        m = self.model([(DES, "- **PX-Q2** *(todo)* Which port does it use?\n",
                         "- **PX-Q2** *(todo)* Which port does it use?\n- **PX-Q5** *(superseded; by PX-Q2)* Same port?\n")])
        g = Grammar(config.default_config(), self.base)
        goals = {"P-G1": {"needs": ["PX-Q5"], "excludes": [], "status": "planned"}}
        members = membership("P-G1", Links({}, m["tags"], {}, goals, g))[0]
        self.assertEqual(list(members), ["PX-Q5", "PX-Q2"])
        goals = {"P-G1": {"needs": ["PX-Q1"], "excludes": [], "status": "planned"}}
        self.assertEqual(list(membership("P-G1", Links({}, m["tags"], {}, goals, g))[0]), ["PX-Q1", "PX-D2"])

    def test_mi_d38_the_clauses_of_a_decision_are_read_in_any_order_with_lists_of_ids(self):
        m = self.model([(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; settles PX-Q2; modifies PX-D1 and PX-D2)*")])
        t = m["tags"]["PX-D3"]
        self.assertEqual((t["word"], t["settles"], t["modifies"]), ("proposed", ["PX-Q2"], ["PX-D1", "PX-D2"]))
        self.assertEqual(t["detail"], "; settles PX-Q2; modifies PX-D1 and PX-D2")
        self.assertTrue(any("PX-D3" in p and "PX-Q2" in p and "todo" in p for p in m["problems"]), m["problems"])  # not named back

    def test_mi_d39_approved_is_read_with_a_date_and_without_one(self):
        undated = self.model([(DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved)*")])
        dated = self.model()
        for m in (undated, dated):
            self.assertEqual((m["tags"]["PX-D1"]["word"], m["root"]["d_approved"]), ("approved", 4))
        self.assertEqual(undated["tags"]["PX-D1"]["detail"], dated["tags"]["PX-D1"]["detail"])  # the date is not a clause

    def test_mi_d40_the_question_tags_of_a_change_are_read_as_done_by(self):
        from dq_design.model.docs import change_questions
        body = ["## Questions to settle when accepted", "", "1. *(done; by `CX-D1`, `CX-I2`)* A?", "2. B?",
                "3. *(done; by P-C4)* C?"]
        qs = change_questions(body, Grammar(config.default_config(), self.base))
        self.assertEqual([(q["n"], q["tagged"], q["settled"]) for q in qs],
                         [(1, True, ["CX-D1", "CX-I2"]), (2, False, []), (3, True, ["P-C4"])])

    def test_tc_d91_the_old_tag_of_a_change_question_is_not_read(self):
        from dq_design.model.docs import change_questions
        body = ["## Questions to settle when accepted", "", "1. *(settled by `CX-D1`)* A?"]
        g = Grammar(config.default_config(), self.base)
        self.assertFalse(change_questions(body, g)[0]["tagged"])

    def old_tree(self):
        """The fixture written in the spellings of an earlier release, committed, so that HEAD holds them too."""
        root = self.case([
            (DES, "(done; by PX-D2)", "(settled by PX-D2)"),
            (DES, "**PX-Q2** *(todo)* Which port does it use?\n",
             "**PX-Q2***(open)* Which port does it use?\n- **PX-Q3** *(folded into PX-Q2)* Same port?\n"
             "- **PX-Q4** *(open proposed by PX-D3)* Which flag?\n"),
            (DES, "(done; findings research/PX-R1-ports.md)", "(done: research/PX-R1-ports.md)"),
            (DES, "**PX-D2** *(approved)*", "**PX-D2** *(approved; extends PX-D1, PX-D3; P-C1)*"),
            (DES, "## Questions\n", "- **PX-D4** *(superseded by PX-D1)* Old way to start.\n\n## Questions\n"),
            (C1, "(done; by PX-I2)", "(settled by PX-I2)")])
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "old spellings")
        return root

    def test_mi_d36_to_mi_d39_each_old_spelling_is_not_read_and_the_new_spelling_is_named(self):
        from dq_design.model.build import build
        m = build(Grammar(config.default_config(), self.old_tree()), git_age=False)
        reasons = {x["ident"]: " ".join(x["reasons"]) for x in m["malformed"]}
        for ident, fragment in (("PX-Q1", "settled by"), ("PX-Q2", "exactly one space"), ("PX-Q3", "folded into"),
                                ("PX-Q4", "open proposed by"), ("PX-R1", "done: <path>"), ("PX-D2", "extends"),
                                ("PX-D4", "superseded by")):
            self.assertNotIn(ident, m["tags"])
            self.assertIn(ident, m["seen"])  # the id stays known (CX-D30 (3))
            self.assertIn(fragment, reasons[ident], (ident, reasons))

    def test_tc_d91_there_is_no_legacy_mode_left_in_the_grammar_module(self):
        from dq_design import tag_grammar
        self.assertFalse(hasattr(tag_grammar, "LEGACY_MODE"))
        self.assertFalse(hasattr(tag_grammar, "read_legacy"))
        self.assertTrue(callable(tag_grammar.rewrite_line) and callable(tag_grammar.guard_rewrite))

    def test_mi_d37_a_question_waiting_on_a_proposed_decision_says_so_in_the_waiting_queue(self):
        root = self.case([(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(todo; proposed by PX-D3)*")])
        r = sh(root, PY, "-m", "dq_design", "ready", "--root", root, "--waiting", "--json", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        q = {it["id"]: it for it in json.loads(r.stdout)["items"]}["PX-Q2"]
        self.assertEqual((q["status"], q["action"], q["reason"]), ("todo", "answer", "todo question proposed by PX-D3"))

    def test_mi_d37_show_prints_the_status_in_the_new_words(self):
        root = self.case([
            (DES, "## Questions\n", "- **PX-D4** *(superseded; by PX-D1)* Old way to start.\n\n## Questions\n"),
            (DES, "**PX-D2** *(approved)*", "**PX-D2** *(approved; modifies PX-D1, PX-D3; settles P-C1)*")])
        r = sh(root, PY, "-m", "dq_design", "show", "--root", root, "--no-follow", "PX-Q1", "PX-D4", "PX-D2", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("== PX-Q1 (question, done; by PX-D2);", r.stdout)
        self.assertIn("== PX-D4 (decision, superseded; by PX-D1);", r.stdout)
        self.assertIn("== PX-D2 (decision, approved; modifies PX-D1, PX-D3; settles P-C1);", r.stdout)


class CxD30Tests(unittest.TestCase):
    """CX-I25: `tag-malformed` and `item-line-malformed`, the id of a malformed line, and the research file checks
    reading `findings` (CX-D30). One case per fault of the probe of P-C86 is in CASES (`tag-malformed#...`)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-cxd30-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, edits)
        return root

    def model(self, edits=()):
        from dq_design.model.build import build
        return build(Grammar(config.default_config(), self.case(edits)), git_age=False)

    def test_cx_d30_every_case_of_the_probe_reports_its_kind_and_only_it(self):
        keys = [k for k in CASES if k.split("#")[0] in ("tag-malformed", "item-line-malformed")]
        self.assertGreaterEqual(len(keys), 25)
        for key in keys:
            with self.subTest(case=key):
                rc, kinds, messages, problems, err = run(self.case(CASES[key]))
                own = [m for m in messages if m.split(":", 1)[0] == key.split("#")[0]]
                self.assertEqual(len(own), 1, messages)
                self.assertEqual(problems, [], "a malformed line is a finding, not a model warning")

    def test_cx_d30_the_message_names_the_rule_the_line_and_the_fix(self):
        rc, kinds, messages, problems, err = run(self.case(CASES["tag-malformed#old spelling deferred until"]))
        msg = [m for m in messages if m.startswith("tag-malformed")][0]
        self.assertIn("PX-Q2", msg)
        self.assertIn("design/platform/example/design.md:", msg)  # the line
        self.assertIn("MI-D37", msg)  # the rule
        self.assertIn("blocked; by", msg)  # the fix
        self.assertIn("deferred until PX-Q1", msg)  # the line as written
        rc, kinds, messages, problems, err = run(self.case(CASES["tag-malformed#old clause until"]))
        self.assertTrue(any("blocked; by" in m for m in messages if m.startswith("tag-malformed")), messages)
        rc, kinds, messages, problems, err = run(self.case(CASES["tag-malformed#second tag"]))
        self.assertTrue(any("second tag" in m for m in messages if m.startswith("tag-malformed")), messages)
        rc, kinds, messages, problems, err = run(self.case(CASES["item-line-malformed#colon"]))
        msg = [m for m in messages if m.startswith("item-line-malformed")][0]
        self.assertIn("MI-D36", msg)
        self.assertIn("no colon", msg)

    def test_cx_d30_a_malformed_tag_keeps_its_id_and_is_not_counted(self):
        m = self.model(CASES["tag-malformed"])
        self.assertIn("PX-Q2", m["seen"])
        self.assertNotIn("PX-Q2", m["tags"])
        self.assertEqual(m["root"]["q_todo"], 0)
        self.assertEqual([(x["ident"], x["rule"]) for x in m["malformed"]], [("PX-Q2", "tag-malformed")])
        # a text that cites the id is not dangling
        rc, kinds, messages, problems, err = run(self.case(CASES["tag-malformed"] + [(DES, "Port survey,", "Port survey (see PX-Q2),")]))
        self.assertNotIn("dangling-ref", kinds)

    def test_cx_d30_a_line_with_only_its_case_or_bolding_changed_keeps_its_id(self):
        for key in ("item-line-malformed", "item-line-malformed#lower case", "item-line-malformed#not bold",
                    "item-line-malformed#star bullet", "item-line-malformed#colon", "item-line-malformed#two spaces",
                    "item-line-malformed#no text"):
            with self.subTest(case=key):
                m = self.model(CASES[key])
                self.assertIn("PX-Q2", m["seen"])
                self.assertNotIn("PX-Q2", m["tags"])
                self.assertEqual([x["rule"] for x in m["malformed"]], ["item-line-malformed"])

    def test_cx_d30_no_id_is_registered_when_none_can_be_read(self):
        m = self.model([(DES, "**PX-Q2** *(todo)*", "**PX-Q02** *(todo)*")])
        self.assertNotIn("PX-Q02", m["seen"])
        self.assertNotIn("PX-Q2", m["seen"])
        self.assertEqual([(x["ident"], x["rule"]) for x in m["malformed"]], [("PX-Q02", "item-line-malformed")])
        m = self.model([(DES, "**PX-Q2** *(todo)*", "px-q02: *(todo)*")])
        self.assertNotIn("PX-Q02", m["seen"])
        self.assertEqual([x["rule"] for x in m["malformed"]], ["item-line-malformed"])

    def test_cx_d30_a_bullet_of_an_unknown_prefix_or_outside_a_design_file_is_no_item_line(self):
        m = self.model([(DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(todo)* Which port does it use?\n- zz-q9 *(todo)* Another one?\n- ZZ-D1: x")])
        self.assertEqual(m["malformed"], [])
        m = self.model([("design/platform/example/process.md", None, "# Process\n\n- px-q9 *(todo)* Notes.\n* PX-D9: notes.\n")])
        self.assertEqual(m["malformed"], [])
        self.assertNotIn("PX-Q9", m["seen"])
        m = self.model([("design/platform/example/process.md", None, "# Process\n\n- **PX-Q9** (todo) Notes.\n")])
        self.assertEqual([(x["ident"], x["rule"]) for x in m["malformed"]], [("PX-Q9", "item-line-malformed")])
        self.assertIn("PX-Q9", m["seen"])

    def test_cx_d30_a_line_under_history_is_not_reported(self):
        m = self.model([("design/history/old.md", None, "# Old\n\n- **PX-Q9** (todo) Notes.\n- px-q8 *(todo)* More.\n")])
        self.assertEqual(m["malformed"], [])

    def test_cx_d30_a_done_research_topic_with_no_findings_is_tag_malformed_and_the_file_checks_read_findings(self):
        rc, kinds, messages, problems, err = run(self.case(CASES["tag-malformed#done research no path"]))
        self.assertIn("tag-malformed", kinds)
        self.assertNotIn("research-file-missing", kinds)  # the tag is not read, so no path is looked for
        rc, kinds, messages, problems, err = run(self.case(CASES["research-file-missing"]))
        self.assertIn("research-file-missing", kinds)
        self.assertNotIn("tag-malformed", kinds)
        rc, kinds, messages, problems, err = run(self.case(CASES["research-file-name"]))
        self.assertIn("research-file-name", kinds)
        m = self.model()
        self.assertEqual(m["tags"]["PX-R1"]["findings"], "research/PX-R1-ports.md")

    def test_cx_d30_a_question_done_with_no_by_is_tag_malformed(self):
        rc, kinds, messages, problems, err = run(self.case(CASES["tag-malformed#missing clause"]))
        self.assertIn("tag-malformed", kinds)
        self.assertNotIn("settled-no-settler", kinds)

    def test_cx_d30_the_two_kinds_are_configured_and_are_never_guard_kinds(self):
        from dq_design.checks.approval import is_ephemeral
        for kind in ("tag-malformed", "item-line-malformed"):
            self.assertIn(kind, config.OTHER_KINDS)
            self.assertIn(kind, config.ALL_KINDS)
            self.assertFalse(is_ephemeral(kind, "PX-Q2 (x.md:1) message"))

    def test_cx_d30_both_kinds_can_be_baselined_and_the_baseline_shrinks_when_they_are_fixed(self):
        root = self.case(CASES["tag-malformed"] + [(DES, "**PX-R1** *(done;", "**PX-R1** (done;")])
        rc, kinds, messages, problems, err = run(root)
        self.assertEqual({"tag-malformed", "item-line-malformed"} <= set(kinds), True, messages)
        self.assertEqual(run(root, "--strict")[0], 1)
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        path = os.path.join(root, "design", "design-baseline.txt")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertRegex(text, r"(?m)^tag-malformed .*\bPX-Q2\b")
        self.assertRegex(text, r"(?m)^item-line-malformed .*\bPX-R1\b")
        rc, kinds, messages, problems, err = run(root, "--markdown", "--strict")  # the pages first: the counts changed
        self.assertEqual(rc, 0, messages)
        apply(root, [(DES, "**PX-Q2** *(open)*", "**PX-Q2** *(todo)*"), (DES, "**PX-R1** (done;", "**PX-R1** *(done;")])
        self.assertEqual(run(root, "--update-baseline")[0], 0)  # no --allow-new: the baseline only shrinks
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("malformed", text)

    def test_cx_d30_settled_no_settler_and_settled_wrong_kind_still_read_by(self):
        from dq_design.checks import cross
        from dq_design.model.build import build
        g = Grammar(config.default_config(), self.case(()))
        m = build(g, git_age=False)
        self.assertEqual([k for k, _ in cross.run(m, g) if k.startswith("settled")], [])
        m["tags"]["PX-Q1"]["by"] = []
        self.assertEqual([k for k, _ in cross.run(m, g) if k.startswith("settled")], ["settled-no-settler"])
        m["tags"]["PX-Q1"]["by"] = ["PX-Q2"]
        self.assertEqual([k for k, _ in cross.run(m, g) if k.startswith("settled")], ["settled-wrong-kind"])


ARCHIVE = "design/platform/example/archive.md"
D3_FIRST = "**PX-D3** *(proposed)* A flag is spelled `--quiet`."
D3_LIVE = "**PX-D3** *(superseded; by PX-D1)* A flag is spelled `--quiet`."
D3_BODY = "  It is documented in the manual."
D3_STUB = "**PX-D3** *(superseded; by PX-D1)* Archived: see archive.md."
D3_ENTRY = "# Archive\n\n## PX-D3\n\n- " + D3_LIVE + "\n" + D3_BODY + "\n"


class MiD48Tests(unittest.TestCase):
    """MI-I28: the model reads archive.md next to each design.md and attaches each entry to the stub of the same id
    (MI-D48)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-mid48-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, edits)
        return root

    def model(self, edits=()):
        from dq_design.model.build import build
        root = self.case(edits)
        grammar = Grammar(config.default_config(), root)
        return build(grammar, git_age=False), grammar

    LIVE = [(DES, D3_FIRST, D3_LIVE + "\n" + D3_BODY)]
    ARCHIVED = [(DES, D3_FIRST, D3_STUB), (ARCHIVE, None, D3_ENTRY)]

    def test_mi_d48_a_stub_with_an_entry_is_one_decision_with_its_full_text(self):
        m, grammar = self.model(self.ARCHIVED)
        self.assertEqual(m["problems"], [])
        self.assertEqual(m["seen"]["PX-D3"], DES)
        t = m["tags"]["PX-D3"]
        self.assertEqual((t["word"], t["by"], t["stub"], t["archived"]), ("superseded", ["PX-D1"], True, True))
        self.assertEqual(m["archive"]["PX-D3"]["lines"], ["- " + D3_LIVE, D3_BODY])
        from dq_design.model import show as show_model
        records, missing = show_model.show(["PX-D3"], m, grammar, history=True)  # TC-D107 (3)
        self.assertEqual(missing, [])
        self.assertEqual(records[0]["lines"], ["- " + D3_LIVE, D3_BODY])
        self.assertEqual((records[0]["file"], records[0]["line"], records[0]["end_line"]), (ARCHIVE, 5, 6))
        self.assertTrue(records[0]["archived"])

    def test_mi_d48_a_stub_with_no_entry_is_read_as_a_stub(self):
        m, grammar = self.model([(DES, D3_FIRST, D3_STUB)])
        self.assertEqual(m["problems"], [])
        t = m["tags"]["PX-D3"]
        self.assertEqual((t["word"], t["stub"], t["archived"]), ("superseded", True, False))
        self.assertEqual(m["archive"], {})
        self.assertEqual(m["archive_orphans"], [])
        from dq_design.model import show as show_model
        records, _ = show_model.show(["PX-D3"], m, grammar)
        self.assertEqual(records[0]["lines"], ["- " + D3_STUB])
        self.assertNotIn("archived", records[0])

    def test_mi_d48_only_the_exact_stub_text_makes_a_stub(self):
        m, _ = self.model([(DES, D3_FIRST, D3_STUB + " And more.")])
        self.assertFalse(m["tags"]["PX-D3"]["stub"])
        m, _ = self.model(self.LIVE)
        self.assertFalse(m["tags"]["PX-D3"]["stub"])

    def test_mi_d48_an_entry_defines_no_id_and_so_is_no_duplicate(self):
        m, _ = self.model(self.ARCHIVED)
        self.assertEqual(m["problems"], [])
        self.assertEqual(sum(1 for i in m["seen"] if i == "PX-D3"), 1)
        self.assertEqual(m["seen"]["PX-D3"], DES)
        self.assertEqual(m["defined"]["PX-D3"], DES)
        m, _ = self.model(self.ARCHIVED[:1] + [(ARCHIVE, None, D3_ENTRY + "\n## PX-D3\n\n- " + D3_LIVE + "\n")])
        self.assertEqual([p for p in m["problems"] if "defined twice" in p], [])
        self.assertEqual([p for p in m["problems"] if "two entries" in p].__len__(), 1)

    def test_mi_d48_the_file_is_registered_and_not_counted(self):
        m, _ = self.model(self.ARCHIVED)
        self.assertEqual(m["archive_files"], [ARCHIVE])
        subs = {s["prefix"]: s for layer in m["layers"] for s in layer["subsystems"]}
        self.assertEqual(subs["PX"]["archive"], ARCHIVE)
        self.assertIsNone(subs["PY"]["archive"])
        self.assertIn(ARCHIVE, subs["PX"]["files"])
        self.assertEqual(m["root"]["d_superseded"], 1)  # the stub, once

    def test_mi_d48_the_counts_the_rollups_and_the_coverage_are_the_same_before_and_after_archiving(self):
        before, _ = self.model(self.LIVE)
        after, _ = self.model(self.ARCHIVED)
        self.assertEqual(before["problems"], after["problems"])
        self.assertEqual(before["root"], after["root"])
        self.assertEqual(before["blocked"], after["blocked"])
        self.assertEqual(before["impl_status"], after["impl_status"])
        self.assertEqual(sorted(before["seen"]), sorted(after["seen"]))
        self.assertEqual({k: (v["word"], v["by"]) for k, v in before["tags"].items()},
                         {k: (v["word"], v["by"]) for k, v in after["tags"].items()})
        for lb, la in zip(before["layers"], after["layers"]):
            self.assertEqual(lb["total"], la["total"])
            for sb, sa in zip(lb["subsystems"], la["subsystems"]):
                self.assertEqual(sb["c"], sa["c"])
        for edits in (self.LIVE, self.ARCHIVED):  # a decision the coverage table names
            m, _ = self.model(edits + [(IMPL, "| `PX-D3` | none | no code: spelling, proposed |",
                                        "| `PX-D3` | none | no code: spelling, superseded |")])
            self.assertEqual(m["problems"], [])

    def test_mi_d48_an_entry_with_no_stub_in_the_same_folder_is_an_orphan_and_attached_to_nothing(self):
        m, _ = self.model([(ARCHIVE, None, "## PX-D3\n\n- " + D3_LIVE + "\n")])  # PX-D3 is whole in design.md
        self.assertEqual(m["archive"], {})
        self.assertEqual(m["archive_orphans"], [{"id": "PX-D3", "file": ARCHIVE, "line": 1}])
        self.assertFalse(m["tags"]["PX-D3"]["archived"])
        other = "design/platform/other/archive.md"  # a stub of PX in the folder of PY
        m, _ = self.model(self.ARCHIVED + [(other, None, "## PX-D3\n\n- " + D3_LIVE + "\n")])
        self.assertEqual([o["file"] for o in m["archive_orphans"]], [other])
        self.assertEqual(m["archive"]["PX-D3"]["file"], ARCHIVE)
        m, _ = self.model([(ARCHIVE, None, "## PX-D9\n\n- **PX-D9** *(superseded; by PX-D1)* Gone.\n")])
        self.assertEqual([o["id"] for o in m["archive_orphans"]], ["PX-D9"])
        self.assertNotIn("PX-D9", m["seen"])

    def test_mi_d48_a_file_under_history_is_not_an_archive(self):
        m, _ = self.model([("design/platform/example/history/archive.md", None, D3_ENTRY)])
        self.assertEqual(m["archive_files"], [])


D3_HEAD = "- **PX-D3** *(approved)* A flag is spelled `--quiet`.\n" + D3_BODY
D3_MOVED = "# Archive\n\n## PX-D3\n\n- " + D3_LIVE + "\n" + D3_BODY + "\n"  # the entry with the tag of the stub
D3_MOVED_OLD = "# Archive\n\n## PX-D3\n\n" + D3_HEAD + "\n"  # the entry with the tag it had at HEAD
STUB_LINE = "- " + D3_STUB


class CxD35Tests(unittest.TestCase):
    """CX-I29: the approval guard allows an identical move into archive.md, `decision-unarchived` and `archive-orphan`
    are reported, and the checks read the status of an archived decision from its stub (CX-D35, CX-D36)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-cxd35-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def check(self, at_head, in_tree):
        """Commits `at_head` edits, applies `in_tree` ones on top, and runs `check`: (kinds, messages)."""
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, at_head)
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        apply(root, in_tree)
        _, kinds, messages, _, _ = run(root)
        return kinds, messages

    APPROVED = [(DES, "- " + D3_FIRST, D3_HEAD)]  # PX-D3 approved, with a second line, at HEAD
    GUARD = {"approved-text-changed", "approved-removed", "approved-reopened"}

    def test_cx_d35_an_identical_move_into_the_archive_passes(self):
        for entry in (D3_MOVED, D3_MOVED_OLD):
            kinds, messages = self.check(self.APPROVED, [(DES, D3_HEAD, STUB_LINE), (ARCHIVE, None, entry)])
            self.assertEqual(kinds & (self.GUARD | {"decision-unarchived", "archive-orphan", "dangling-ref"}), set(), messages)

    def test_cx_d35_an_entry_that_differs_is_a_guard_violation(self):
        for text in (D3_HEAD.replace("quiet", "quiet."), D3_HEAD.replace("manual", "manuals"), D3_HEAD + "\n  More."):
            entry = "# Archive\n\n## PX-D3\n\n" + text + "\n"
            kinds, messages = self.check(self.APPROVED, [(DES, D3_HEAD, STUB_LINE), (ARCHIVE, None, entry)])
            self.assertIn("approved-text-changed", kinds, messages)

    def test_cx_d35_an_approved_decision_cannot_move_while_it_stays_approved(self):
        stub = "- **PX-D3** *(approved)* Archived: see archive.md."
        kinds, messages = self.check(self.APPROVED, [(DES, D3_HEAD, stub), (ARCHIVE, None, D3_MOVED_OLD)])
        self.assertIn("approved-text-changed", kinds, messages)
        self.assertIn("archive-orphan", kinds, messages)

    def test_cx_d35_a_removed_stub_a_removed_entry_and_an_edited_stub_are_guard_violations(self):
        archived = [(DES, D3_HEAD, STUB_LINE), (ARCHIVE, None, D3_MOVED)]
        kinds, messages = self.check(self.APPROVED + archived, [])
        self.assertEqual(kinds & self.GUARD, set(), messages)
        kinds, messages = self.check(self.APPROVED + archived, [(DES, STUB_LINE + "\n", "")])
        self.assertIn("approved-removed", kinds, messages)
        kinds, messages = self.check(self.APPROVED + archived, [(DES, STUB_LINE, "- " + D3_LIVE + "\n" + D3_BODY),
                                                               (ARCHIVE, D3_MOVED, "# Archive\n")])
        self.assertIn("approved-text-changed", kinds, messages)  # the decision left the archive
        kinds, messages = self.check(self.APPROVED + archived, [(ARCHIVE, "quiet", "silent")])
        self.assertIn("approved-text-changed", kinds, messages)
        kinds, messages = self.check(self.APPROVED + archived, [(DES, "*(superseded; by PX-D1)* Archived", "*(superseded; by PX-D2)* Archived")])
        self.assertIn("approved-text-changed", kinds, messages)

    def test_cx_d35_a_superseded_decision_whose_body_is_in_design_md_is_unarchived(self):
        live = [(DES, "- " + D3_FIRST, "- " + D3_LIVE + "\n" + D3_BODY)]
        kinds, messages = self.check([], live)
        self.assertIn("decision-unarchived", kinds, messages)
        self.assertTrue([m for m in messages if m.startswith("decision-unarchived") and "PX-D3" in m], messages)
        kinds, messages = self.check(live, [(DES, "- " + D3_LIVE + "\n" + D3_BODY, STUB_LINE), (ARCHIVE, None, D3_MOVED)])
        self.assertEqual(kinds & {"decision-unarchived", "archive-orphan", "dangling-ref"}, set(), messages)
        # A decision that is not superseded is no finding, whatever its text.
        kinds, messages = self.check([], [])
        self.assertNotIn("decision-unarchived", kinds, messages)
        kinds, messages = self.check(self.APPROVED, [])
        self.assertNotIn("decision-unarchived", kinds, messages)

    def test_cx_d35_an_entry_without_a_superseded_stub_is_an_orphan(self):
        kinds, messages = self.check([], [(ARCHIVE, None, "## PX-D3\n\n- " + D3_LIVE + "\n")])  # PX-D3 is proposed, whole
        self.assertIn("archive-orphan", kinds, messages)
        kinds, messages = self.check([], [(ARCHIVE, None, "## PX-D9\n\n- **PX-D9** *(superseded; by PX-D1)* Gone.\n")])
        self.assertTrue([m for m in messages if m.startswith("archive-orphan") and "PX-D9" in m], messages)
        stub = "- **PX-D3** *(proposed)* Archived: see archive.md."
        kinds, messages = self.check([], [(DES, "- " + D3_FIRST, stub), (ARCHIVE, None, D3_MOVED)])
        self.assertTrue([m for m in messages if m.startswith("archive-orphan") and "not superseded" in m], messages)
        kinds, messages = self.check([], [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, D3_MOVED)])
        self.assertNotIn("archive-orphan", kinds, messages)  # fixed: a superseded stub with its entry

    def test_cx_d35_a_citation_of_an_archived_id_is_not_dangling_and_reads_the_stub_status(self):
        cite = [(DES, "The service stops cleanly.", "The service stops cleanly, like PX-D3 says.")]
        live = [(DES, "- " + D3_FIRST, "- " + D3_LIVE + "\n" + D3_BODY)]
        archived = [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, D3_MOVED)]
        _, before = self.check([], live + cite)
        _, after = self.check([], archived + cite)
        cites = lambda ms: sorted(m.split(":", 1)[0] + " " + m.rsplit(",", 1)[-1] for m in ms if m.startswith("cites-superseded"))
        self.assertTrue(cites(before), before)
        self.assertEqual(len(cites(after)), len(cites(before)), after)
        self.assertFalse([m for m in after if m.startswith("dangling-ref")], after)

    def test_cx_d36_the_entry_itself_reports_nothing_new(self):
        entry = D3_MOVED.replace("A flag", "A flag (see PX-D1 and PX-D2)")
        archived = [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, entry)]
        kinds, messages = self.check([], archived)
        self.assertEqual(kinds & {"dangling-ref", "cites-closed", "modifies-mismatch",
                                  "modification-untagged", "archive-orphan", "decision-unarchived"}, set(), messages)

    def test_cx_d40_a_citation_inside_an_archive_entry_is_not_reported_but_one_in_design_md_is(self):
        """CX-I32: an entry holds the text as it was; the same citation in a design.md, of an archived id, is reported."""
        cite = "The service stops cleanly, like PX-D3 says."
        archived = [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, D3_MOVED + "\n" + cite + "\n")]
        _, messages = self.check([], archived)
        self.assertEqual([m for m in messages if m.startswith("cites-superseded") and "archive.md" in m], [], messages)
        _, messages = self.check([], archived + [(DES, "The service stops cleanly.", cite)])
        found = [m for m in messages if m.startswith("cites-superseded") and "PX-D3" in m]
        self.assertTrue(found, messages)
        self.assertFalse([m for m in found if "archive.md" in m], messages)
        live = [(DES, "- " + D3_FIRST, "- " + D3_LIVE + "\n" + D3_BODY), (DES, "The service stops cleanly.", cite)]
        _, messages = self.check([], live)
        self.assertTrue([m for m in messages if m.startswith("cites-superseded")], messages)

    def test_cx_d42_a_citation_inside_a_research_findings_file_is_not_reported_but_one_in_a_topic_line_is(self):
        """CX-I34: a findings file under research/ records an investigation as it was; a research topic line is checked."""
        archived = [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, D3_MOVED)]
        findings = "design/platform/example/research/PX-R1-ports.md"
        cited = archived + [(findings, "Port survey", "Port survey\n\nThe service stops cleanly, like PX-D3 says.")]
        _, messages = self.check([], cited)
        self.assertEqual([m for m in messages if m.startswith("cites-superseded") and "research/" in m], [], messages)
        topic = archived + [(DES, "Port survey, asked for by P-C1.", "Port survey, asked for by P-C1, like PX-D3 says.")]
        _, messages = self.check([], topic)
        found = [m for m in messages if m.startswith("cites-superseded") and "PX-D3" in m]
        self.assertTrue(found, messages)
        self.assertFalse([m for m in found if "archive.md" in m or "research/" in m], messages)

    def test_cx_d43_a_done_change_may_name_a_superseded_decision_whose_chain_reaches_an_approved_one(self):
        """CX-I35: change-question-ref follows `superseded by` in a done change, through any number of steps."""
        ask = lambda tagged: (C2, "None.", "1. *(done; by %s)* How does it start?" % tagged)
        refs = lambda ms: [m for m in ms if m.startswith("change-question-ref")]
        d3 = "**PX-D3** *(proposed)* A flag is spelled `--quiet`."
        # one step: PX-D3 is superseded by the approved PX-D1, in design.md and as an archived stub
        _, messages = self.check([], [D3_SUPERSEDED, ask("PX-D3")])
        self.assertEqual(refs(messages), [], messages)
        _, messages = self.check([], [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, D3_MOVED), ask("PX-D3")])
        self.assertEqual(refs(messages), [], messages)
        # two steps: PX-D3 by PX-D4, PX-D4 by the approved PX-D2
        two = (DES, d3, "**PX-D3** *(superseded; by PX-D4)* A flag.\n- **PX-D4** *(superseded; by PX-D2)* Another flag.")
        _, messages = self.check([], [two, ask("PX-D3")])
        self.assertEqual(refs(messages), [], messages)
        # a chain that ends in no approved decision, and a cycle, are reported
        end = (DES, d3, "**PX-D3** *(superseded; by PX-D4)* A flag.\n- **PX-D4** *(proposed)* Another flag.")
        _, messages = self.check([], [end, ask("PX-D3")])
        self.assertTrue([m for m in refs(messages) if "PX-D3" in m and "is superseded" in m], messages)
        loop = (DES, d3, "**PX-D3** *(superseded; by PX-D4)* A flag.\n- **PX-D4** *(superseded; by PX-D3)* Another flag.")
        _, messages = self.check([], [loop, ask("PX-D3")])
        self.assertTrue([m for m in refs(messages) if "PX-D3" in m and "is superseded" in m], messages)
        # an accepted change is still rejected, and so is a dropped item
        _, messages = self.check([], [D3_SUPERSEDED, (C2, "Status: done", "Status: accepted"), ask("PX-D3")])
        self.assertTrue([m for m in refs(messages) if "PX-D3" in m and "is superseded" in m], messages)
        _, messages = self.check([], [(IMPL, "Summary: PX-I2 Status: todo", "Summary: PX-I2 Status: dropped"), ask("PX-I2")])
        self.assertTrue([m for m in refs(messages) if "PX-I2" in m and "is dropped" in m], messages)

    def test_cx_d37_a_stub_with_no_entry_is_reported_and_one_with_its_entry_is_not(self):
        kinds, messages = self.check([], [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, "# Archive\n")])
        self.assertTrue([m for m in messages if m.startswith("stub-without-entry") and "PX-D3" in m], messages)
        kinds, messages = self.check([], [(DES, "- " + D3_FIRST, STUB_LINE), (ARCHIVE, None, D3_MOVED)])
        self.assertNotIn("stub-without-entry", kinds, messages)

    def test_cx_d37_a_stub_in_a_folder_with_no_archive_file_is_reported(self):
        kinds, messages = self.check([], [(DES, "- " + D3_FIRST, STUB_LINE)])
        self.assertTrue([m for m in messages if m.startswith("stub-without-entry") and "PX-D3" in m], messages)

    def test_cx_d37_a_decision_that_only_mentions_the_stub_text_is_not_reported(self):
        mention = "- " + D3_FIRST.replace("quiet", "quiet (a stub reads `Archived: see archive.md.` and nothing else)")
        kinds, messages = self.check([], [(DES, "- " + D3_FIRST, mention)])
        self.assertNotIn("stub-without-entry", kinds, messages)
        kinds, messages = self.check([], [])
        self.assertNotIn("stub-without-entry", kinds, messages)


class CxD38Tests(unittest.TestCase):
    """CX-I31: `supersedes-mismatch` and `notice[modification-chain-deep]` (CX-D38)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-cxd38-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def check(self, edits, *args):
        """Applies `edits` to a copy of the fixture and runs `check`: (kinds, messages, stderr)."""
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, edits)
        _, kinds, messages, _, err = run(root, *args)
        return kinds, messages, err

    @staticmethod
    def tag(ident, text):
        return (DES, "**%s** *(%s)*" % (ident, "proposed" if ident == "PX-D3" else "approved"), "**%s** *(%s)*" % (ident, text))

    def mismatches(self, messages):
        return [m for m in messages if m.startswith("supersedes-mismatch")]

    def test_cx_d38_a_matched_clause_is_clean_with_one_and_with_several_decisions(self):
        _, messages, _ = self.check([self.tag("PX-D1", "superseded; by PX-D3"), self.tag("PX-D3", "proposed; supersedes PX-D1")])
        self.assertEqual(self.mismatches(messages), [], messages)
        _, messages, _ = self.check([self.tag("PX-D1", "superseded; by PX-D3"), self.tag("PX-D2", "superseded; by PX-D3"),
                                     self.tag("PX-D3", "proposed; supersedes PX-D1, PX-D2")])
        self.assertEqual(self.mismatches(messages), [], messages)

    def test_cx_d38_a_clause_naming_a_decision_superseded_by_another_is_reported(self):
        _, messages, _ = self.check([self.tag("PX-D1", "superseded; by PX-D2"), self.tag("PX-D3", "proposed; supersedes PX-D1")])
        hits = self.mismatches(messages)
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("PX-D3", hits[0])
        self.assertIn("superseded by PX-D2", hits[0])

    def test_cx_d38_a_clause_naming_a_decision_that_is_not_superseded_or_does_not_exist_is_reported(self):
        kinds, messages, _ = self.check([self.tag("PX-D3", "proposed; supersedes PX-D1")])
        self.assertIn("not superseded", " ".join(self.mismatches(messages)), messages)
        kinds, messages, _ = self.check([self.tag("PX-D3", "proposed; supersedes PX-D77")])
        self.assertIn("does not exist", " ".join(self.mismatches(messages)), messages)

    def test_cx_d38_two_decisions_superseded_by_one_with_no_clause_are_reported(self):
        both = [self.tag("PX-D1", "superseded; by PX-D3"), self.tag("PX-D2", "superseded; by PX-D3")]
        _, messages, _ = self.check(both)
        hits = self.mismatches(messages)
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("PX-D1, PX-D2", hits[0])
        # a clause that names only one of them is reported too, and names the one left out
        _, messages, _ = self.check(both + [self.tag("PX-D3", "proposed; supersedes PX-D1")])
        hits = self.mismatches(messages)
        self.assertEqual(len(hits), 1, messages)
        self.assertIn("naming PX-D2", hits[0])

    def test_cx_d38_a_one_to_one_supersession_needs_no_clause_and_may_have_one(self):
        old = self.tag("PX-D1", "superseded; by PX-D3")
        _, messages, _ = self.check([old])
        self.assertEqual(self.mismatches(messages), [], messages)
        _, messages, _ = self.check([old, self.tag("PX-D3", "proposed; supersedes PX-D1")])
        self.assertEqual(self.mismatches(messages), [], messages)

    CHAIN = [("PX-D1", "approved; modified by PX-D2, PX-D3"), ("PX-D2", "approved; modifies PX-D1"),
             ("PX-D3", "proposed; modifies PX-D1")]

    def chain(self, depth=None, names=CHAIN):
        edits = [self.tag(i, t) for i, t in names]
        if depth is not None:
            edits.append(("dq-design.toml", None, "schema = 1\n\n[checks]\nmodification_chain_depth = %d\n" % depth))
        return self.check(edits)

    def test_cx_d38_a_chain_of_two_modifiers_prints_the_notice_by_default_and_no_finding(self):
        kinds, messages, err = self.chain()
        self.assertIn("notice[modification-chain-deep]: PX-D1", err)
        self.assertNotIn("modification-chain-deep", kinds)
        self.assertEqual([m for m in messages if "modification-chain" in m], [])

    def test_cx_d38_depth_zero_prints_no_notice_and_the_setting_changes_the_number(self):
        _, _, err = self.chain(0)
        self.assertNotIn("modification-chain-deep", err)
        _, _, err = self.chain(3)
        self.assertNotIn("modification-chain-deep", err)
        _, _, err = self.chain(2)
        self.assertIn("notice[modification-chain-deep]: PX-D1", err)

    def test_cx_d38_one_modifier_prints_no_notice_by_default_but_does_at_depth_one(self):
        one = [("PX-D1", "approved; modified by PX-D2"), ("PX-D2", "approved; modifies PX-D1")]
        _, _, err = self.chain(None, one)
        self.assertNotIn("modification-chain-deep", err)
        _, _, err = self.chain(1, one)
        self.assertIn("notice[modification-chain-deep]: PX-D1", err)

    def test_cx_d38_the_baseline_does_not_hold_the_notice_and_show_config_prints_the_setting(self):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base", "repo"), root)
        apply(root, [self.tag(i, t) for i, t in self.CHAIN])
        rc, _, _, _, err = run(root, "--update-baseline")
        path = os.path.join(root, "design", "design-baseline.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                self.assertNotIn("modification-chain", fh.read())
        r = sh(root, PY, "-m", "dq_design", "--root", root, "--show-config", env=PKG_ENV)
        self.assertEqual(tomllib.loads(r.stdout)["checks"]["modification_chain_depth"], 2, r.stderr)


class TcD108Tests(unittest.TestCase):
    """TC-I104: `dq-design archive` moves the body of every superseded decision into archive.md and leaves the stub
    (TC-D108)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-tcd108-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, at_head, in_tree):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, at_head)
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        apply(root, in_tree)
        return root

    def archive(self, root):
        r = sh(root, PY, "-m", "dq_design", "archive", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def read(self, root, rel):
        with open(os.path.join(root, rel), encoding="utf-8", newline="") as fh:
            return fh.read()

    HEAD = [(DES, "- " + D3_FIRST, D3_HEAD)]
    SUPERSEDE = [(DES, D3_HEAD, "- " + D3_LIVE + "\n" + D3_BODY)]

    def test_tc_d108_one_decision_moves_and_the_entry_equals_the_original(self):
        root = self.case(self.HEAD, self.SUPERSEDE)
        out = self.archive(root)
        self.assertIn("archived PX-D3", out)
        self.assertEqual(self.read(root, ARCHIVE), "## PX-D3\n\n- " + D3_LIVE + "\n" + D3_BODY + "\n")
        design = self.read(root, DES)
        self.assertIn("- " + D3_STUB + "\n", design)
        self.assertNotIn(D3_BODY, design)
        _, kinds, messages, _, _ = run(root)
        self.assertEqual(kinds & {"approved-text-changed", "approved-removed", "approved-reopened",
                                  "decision-unarchived", "archive-orphan", "dangling-ref"}, set(), messages)

    def test_tc_d108_a_second_run_changes_nothing(self):
        root = self.case(self.HEAD, self.SUPERSEDE)
        self.archive(root)
        before = (self.read(root, DES), self.read(root, ARCHIVE))
        self.assertIn("0 decisions archived", self.archive(root))
        self.assertEqual((self.read(root, DES), self.read(root, ARCHIVE)), before)

    def test_tc_d108_other_states_and_other_kinds_stay_where_they_are(self):
        root = self.case([], [(DES, "- " + D3_FIRST, "- " + D3_LIVE + "\n" + D3_BODY)])
        design = self.read(root, DES)
        self.archive(root)
        after = self.read(root, DES)
        self.assertEqual(after.replace("- " + D3_STUB + "\n", "- " + D3_LIVE + "\n" + D3_BODY + "\n"), design)
        self.assertEqual(self.read(root, ARCHIVE).count("## "), 1)
        root = self.case([], [])
        self.assertIn("0 decisions archived", self.archive(root))
        self.assertFalse(os.path.exists(os.path.join(root, ARCHIVE)))

    def test_tc_d108_many_superseded_decisions_convert_in_one_run_in_id_order_next_to_an_existing_archive(self):
        d20 = "- **PX-D20** *(superseded; by PX-D1)* Twentieth.\n  More of it."
        root = self.case([], [(DES, "- " + D3_FIRST, "- " + D3_LIVE + "\n" + D3_BODY + "\n" + d20),
                              (ARCHIVE, None, "# Archive\n\n## PX-D19\n\n- **PX-D19** *(superseded; by PX-D3)* Old.\n")])
        out = self.archive(root)
        self.assertIn("2 decisions archived", out)
        text = self.read(root, ARCHIVE)
        self.assertEqual([l for l in text.split("\n") if l.startswith("## ")], ["## PX-D3", "## PX-D19", "## PX-D20"])
        self.assertTrue(text.startswith("# Archive\n\n## PX-D3\n"))
        self.assertIn("## PX-D20\n\n" + d20 + "\n", text)


class MiD54Tests(unittest.TestCase):
    """MI-I31: the model reads the bold lead-in title of a decision, question or research topic (MI-D54)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-mid54-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, at_head, in_tree=()):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, at_head)
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        apply(root, in_tree)
        return root

    def model(self, root):
        from dq_design.model.build import build
        grammar = Grammar(config.default_config(), root)
        return build(grammar, git_age=False), grammar

    def titles(self, first, replacement):
        root = self.case([], [(DES, D3_FIRST, replacement)])
        m, grammar = self.model(root)
        return m["tags"]["PX-D3"]

    def test_mi_d54_a_title_with_a_full_stop_inside_the_bold_is_read_apart_from_the_text(self):
        t = self.titles(D3_FIRST, "**PX-D3** *(proposed)* **Version 1.2 is out.** A flag is spelled `--quiet`.")
        self.assertEqual((t["title"], t["body"]), ("Version 1.2 is out.", "A flag is spelled `--quiet`."))

    def test_mi_d54_a_bold_span_that_is_not_a_title_stays_in_the_text(self):
        for text in ("**Quiet** flag is spelled.", "**Quiet.**not followed by a space","**Two. Spans** and **more.** text", "**.** text", "**Quiet**. A flag.",
                     "A **bold.** word in the middle."):
            t = self.titles(D3_FIRST, "**PX-D3** *(proposed)* " + text)
            self.assertIsNone(t["title"], text)
            self.assertEqual(t["body"], text)

    def test_mi_d54_a_title_at_the_end_of_the_line_leaves_an_empty_text(self):
        t = self.titles(D3_FIRST, "**PX-D3** *(proposed)* **Only a title.**\n  The rest is on the next line.")
        self.assertEqual((t["title"], t["body"]), ("Only a title.", ""))

    def test_mi_d54_a_question_and_a_research_topic_have_a_title_too(self):
        root = self.case([(DES, D3_FIRST, D3_FIRST + "\n- **PX-Q1** *(todo)* **Which flag.** Which one?\n"
                           "- **PX-R1** *(todo)* **Flag facts.** What exists?")])
        m, _ = self.model(root)
        self.assertEqual((m["tags"]["PX-Q1"]["title"], m["tags"]["PX-R1"]["title"]), ("Which flag.", "Flag facts."))

    def test_mi_d54_a_superseded_stub_with_a_title_is_still_a_stub_and_the_title_is_read(self):
        root = self.case([], [(DES, D3_FIRST, "**PX-D3** *(superseded; by PX-D1)* **Quiet flag.** Archived: see archive.md.")])
        m, _ = self.model(root)
        t = m["tags"]["PX-D3"]
        self.assertEqual((t["title"], t["stub"]), ("Quiet flag.", True))

    def test_mi_d54_the_archive_keeps_the_title_in_the_stub_and_in_the_entry(self):
        live = "**PX-D3** *(superseded; by PX-D1)* **Quiet flag.** A flag is spelled `--quiet`."
        root = self.case([], [(DES, D3_FIRST, live + "\n" + D3_BODY)])
        r = sh(root, PY, "-m", "dq_design", "archive", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(root, DES), encoding="utf-8", newline="") as fh:
            self.assertIn("- **PX-D3** *(superseded; by PX-D1)* **Quiet flag.** Archived: see archive.md.\n", fh.read())
        with open(os.path.join(root, ARCHIVE), encoding="utf-8", newline="") as fh:
            self.assertIn("- " + live + "\n" + D3_BODY + "\n", fh.read())
        m, _ = self.model(root)
        self.assertEqual((m["tags"]["PX-D3"]["title"], m["tags"]["PX-D3"]["stub"], m["tags"]["PX-D3"]["archived"]),
                         ("Quiet flag.", True, True))

    def test_mi_d54_the_json_of_show_carries_the_title_and_null_without_one(self):
        from dq_design.model import show as show_model
        root = self.case([], [(DES, D3_FIRST, "**PX-D3** *(proposed)* **Quiet flag.** A flag is spelled `--quiet`.")])
        m, grammar = self.model(root)
        records, missing = show_model.show(["PX-D3", "PX-D1"], m, grammar, follow=False)
        data = json.loads(show_model.render_json(records, missing))
        self.assertEqual({i["id"]: i["title"] for i in data["items"]}["PX-D3"], "Quiet flag.")
        self.assertIsNone({i["id"]: i["title"] for i in data["items"]}["PX-D1"])

    def test_mi_d54_the_approval_guard_refuses_an_added_title(self):
        root = self.case([(DES, D3_FIRST, "**PX-D3** *(approved)* A flag is spelled `--quiet`.")],
                         [(DES, "*(approved)* A flag", "*(approved)* **Quiet flag.** A flag")])
        _, kinds, messages, _, _ = run(root)
        self.assertIn("approved-text-changed", kinds, messages)


class TcD110Tests(unittest.TestCase):
    """TC-I105: `dq-design consolidate <id>` repoints the citations of the decisions that `<id>` supersedes (TC-D110).
    No test sets the approval-guard bypass variable."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-tcd110-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    RES = "design/platform/example/research/PX-R1-ports.md"
    HIST = "design/platform/example/history/old.md"
    START = "core/src/start.rs"
    D5_HEAD = "- **PX-D5** *(approved)* Quiet mode follows PX-D3. PX-D3 replaced the old flag."
    D5_TREE = "- **PX-D5** *(approved; revised %s)* Quiet mode follows PX-D6. PX-D3 replaced the old flag."
    D6 = "- **PX-D6** *(approved; supersedes PX-D3)* Quiet mode: the flag of PX-D3 is spelled `--quiet`."
    SUMMARY = "Summary: PX-I1 Status: done Blocked By: Desc: The service starts"
    # PX-D3 and PX-D5 are approved at HEAD; the tree supersedes PX-D3 by PX-D6 and cites PX-D3 in every kind of file.
    HEAD = [(DES, "- " + D3_FIRST, D3_HEAD + "\n" + D5_HEAD)]
    TREE = [(DES, D3_HEAD, "- **PX-D3** *(superseded; by PX-D6)* A flag is spelled `--quiet`.\n" + D3_BODY + "\n" + D6),
            (RES, "# PX-R1 Port survey\n", "# PX-R1 Port survey\n\nSee PX-D3 for the flag.\n"),
            (IMPL, SUMMARY + ".", SUMMARY + ", quietly per PX-D3."),
            (START, "// PX-D1\n", "// PX-D1\n// PX-D3 flag\n"),
            (HIST, None, "# Old\n\nPX-D3 was the flag.\n")]

    def today(self):
        return datetime.date.today().isoformat()

    def case(self, at_head=HEAD, in_tree=TREE):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, at_head)
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        apply(root, in_tree)
        return root

    def read(self, root, rel):
        with open(os.path.join(root, rel), encoding="utf-8", newline="") as fh:
            return fh.read()

    def tool(self, root, *args):
        env = {k: v for k, v in os.environ.items() if k != "DQ_DESIGN_ALLOW_APPROVED_EDIT"}
        return sh(root, PY, "-m", "dq_design", *args, "--root", root, env=dict(env, **PKG_ENV))

    def consolidated(self):
        root = self.case()
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return root, r.stdout

    def test_tc_d110_a_citation_in_a_design_file_an_item_and_a_source_comment_is_repointed(self):
        root, out = self.consolidated()
        design = self.read(root, DES)
        self.assertIn(self.D5_TREE % self.today(), design)
        self.assertIn(self.SUMMARY + ", quietly per PX-D6.", self.read(root, IMPL))
        self.assertIn("// PX-D6 flag\n", self.read(root, self.START))
        for where in (DES, IMPL, self.START):
            self.assertRegex(out, r"%s:\d+: PX-D3 -> PX-D6" % re.escape(where))

    def test_tc_d110_a_history_sentence_a_tag_the_decision_itself_the_archive_and_the_history_folder_stay(self):
        root, out = self.consolidated()
        design = self.read(root, DES)
        self.assertIn("PX-D3 replaced the old flag.", design)  # a history sentence
        self.assertIn("- **PX-D3** *(superseded; by PX-D6)* Archived: see archive.md.\n", design)  # the stub and its tag
        self.assertIn(self.D6 + "\n", design)  # the text of the decision itself, tag included
        self.assertEqual(self.read(root, ARCHIVE), "## PX-D3\n\n- **PX-D3** *(superseded; by PX-D6)* A flag is spelled "
                         "`--quiet`.\n" + D3_BODY + "\n")
        self.assertEqual(self.read(root, self.HIST), "# Old\n\nPX-D3 was the flag.\n")
        self.assertNotIn(ARCHIVE, out)
        self.assertNotIn(self.HIST, out)

    def test_tc_d110_an_approved_decision_gets_only_the_citation_and_the_revised_mark_and_the_guard_accepts_it(self):
        root, out = self.consolidated()
        self.assertIn("%s: PX-D5 is approved; its tag gains `revised %s`" % (DES, self.today()), out)
        _, kinds, messages, _, err = run(root)
        self.assertEqual(kinds & {"approved-text-changed", "approved-removed", "approved-reopened",
                                  "source-superseded-ref"}, set(), messages)
        # the research findings file keeps its citation (TC-D111 (2)) and the check skips it (CX-D42); nothing else cites PX-D3
        self.assertEqual([m for m in messages if m.startswith("cites-superseded")], [], messages)
        self.assertIn("PX-D3", open(os.path.join(root, self.RES), encoding="utf-8").read())
        self.assertIn("notice[newly-revised]: PX-D5", err)
        # the same decision at HEAD and in the tree differ in the citation and the mark only
        now = self.D5_TREE % self.today()
        self.assertEqual(now.replace("; revised " + self.today(), "").replace("follows PX-D6", "follows PX-D3"), self.D5_HEAD)

    def test_tc_d110_any_other_edit_of_an_approved_decision_is_still_refused(self):
        root, _ = self.consolidated()
        design = os.path.join(root, DES)
        for label, was, now in (
                ("the mark taken out", "; revised " + self.today(), ""),
                ("a word changed, no mark", "; revised " + self.today() + ")* Quiet mode follows PX-D6", ")* Quiet mode obeys PX-D6")):
            text = self.read(root, DES)
            with open(design, "w", encoding="utf-8", newline="") as fh:
                fh.write(text.replace(was, now))
            _, kinds, messages, _, _ = run(root)
            self.assertIn("approved-text-changed", kinds, label)
            with open(design, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)

    def test_tc_d110_a_manual_citation_edit_without_the_mark_is_refused(self):
        root = self.case()
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        apply(root, [(DES, "Quiet mode follows PX-D3.", "Quiet mode follows PX-D6.")])
        _, kinds, _, _, _ = run(root)
        self.assertIn("approved-text-changed", kinds)

    def test_tc_d110_a_second_run_changes_nothing(self):
        root, _ = self.consolidated()
        before = {p: self.read(root, p) for p in (DES, IMPL, self.RES, self.START, ARCHIVE)}
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 citations repointed to PX-D6 in 0 files", r.stdout)
        self.assertEqual({p: self.read(root, p) for p in before}, before)

    def test_tc_d110_a_decision_that_is_not_approved_or_has_no_clause_or_does_not_exist_is_refused(self):
        root = self.case()
        for ident, why in (("PX-D3", "is superseded, not approved"), ("PX-D2", "no `supersedes` clause"),
                           ("PX-D9", "is not a decision of this project"), ("PX-I1", "is not a decision id")):
            r = self.tool(root, "consolidate", ident)
            self.assertEqual(r.returncode, 2, ident)
            self.assertIn(why, r.stdout, ident)
        apply(root, [(DES, "**PX-D6** *(approved; supersedes PX-D3)*", "**PX-D6** *(proposed; supersedes PX-D3)*")])
        before = {p: self.read(root, p) for p in (DES, IMPL, self.RES, self.START)}
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 2)
        self.assertIn("is proposed, not approved", r.stdout)
        self.assertEqual({p: self.read(root, p) for p in before}, before)

    def test_tc_d110_citations_of_several_superseded_decisions_in_a_run_become_one_citation(self):
        root = self.case()
        apply(root, [(DES, self.D6, "- **PX-D6** *(approved; supersedes PX-D3 and PX-D2)* Quiet mode.\n"
                      "- **PX-D7** *(proposed)* Both PX-D3 and PX-D2 hold here.\n"),
                     (DES, "**PX-D2** *(approved)*", "**PX-D2** *(superseded; by PX-D6)*")])
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d7 = [l for l in self.read(root, DES).split("\n") if l.startswith("- **PX-D7**")]
        self.assertEqual(d7, ["- **PX-D7** *(proposed)* Both PX-D6 hold here."])  # a proposed decision gets no mark

    # TC-I107: the command renames the test functions named after an old decision and lists the repeated rows (TC-D110).
    NAMES = "core/src/names.rs"
    RUST = ("#[test]\nfn px_d3_flag() {}\n#[test]\nfn test_px_d3_loud() {}\n#[test]\nfn px_d3_dup() {}\n"
            "#[test]\nfn px_d6_dup() {}\n#[test]\nfn px_d2_keep() {}\n// see px_d3_flag and test_px_d3_loud, px_d3_dup\n")
    ROWS = [(IMPL, "| `PX-D3` | none | no code: spelling, proposed |\n",
             "| `PX-D3` | `PX-I1` | `px_d3_*` |\n| `PX-D6` | `PX-I2` | `px_d6_*` |\n"),
            (IMPL, "- *Covers:* `PX-D2`\n", "- *Covers:* `PX-D3`, `PX-D1`, `PX-D6`\n")]

    def named(self, rows=True):
        root = self.case(in_tree=self.TREE + [(self.NAMES, None, self.RUST)] + (self.ROWS if rows else []))
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return root, r.stdout

    def test_tc_d110_a_function_named_after_an_old_decision_is_renamed_with_and_without_test_and_its_references(self):
        root, out = self.named()
        text = self.read(root, self.NAMES)
        self.assertIn("fn px_d6_flag() {}", text)
        self.assertIn("fn test_px_d6_loud() {}", text)
        self.assertIn("// see px_d6_flag and test_px_d6_loud, px_d3_dup\n", text)
        self.assertIn("| `PX-D6` | `PX-I1` | `px_d6_*` |", self.read(root, IMPL))  # the coverage row's test names
        self.assertRegex(out, r"names.rs:2: px_d3_flag -> px_d6_flag")
        self.assertRegex(out, r"names.rs:4: test_px_d3_loud -> test_px_d6_loud")

    def test_tc_d110_a_name_that_would_collide_is_left_and_reported_and_an_unrelated_one_is_untouched(self):
        root, out = self.named()
        text = self.read(root, self.NAMES)
        self.assertIn("fn px_d3_dup() {}", text)
        self.assertIn("fn px_d6_dup() {}", text)
        self.assertIn("fn px_d2_keep() {}", text)
        self.assertIn("Not renamed, because the new name already exists in the same file:", out)
        self.assertRegex(out, r"names.rs:6: px_d3_dup \(px_d6_dup\)")
        self.assertNotIn("px_d2_keep", out)
        _, kinds, messages, _, _ = run(root)
        self.assertEqual(sum("px_d3_" in m and "function" in m for m in messages), 1, messages)  # only the colliding one

    def test_tc_d110_two_coverage_rows_and_a_covers_field_that_hold_the_id_twice_are_listed(self):
        root, out = self.named()
        self.assertIn("Rows that now hold PX-D6 more than once (merge them by hand;", out)
        after = out.split("Rows that now hold")[1]
        self.assertEqual(len(re.findall(r"implementation.md:\d+: \| `PX-D6`", after)), 2, after)
        self.assertRegex(after, r"implementation.md:\d+: - \*Covers:\* `PX-D6`, `PX-D1`, `PX-D6`")

    def test_tc_d110_a_second_run_renames_nothing_and_a_repository_without_repeats_prints_no_second_part(self):
        root, _ = self.named(rows=False)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertIn("0 citations repointed to PX-D6 in 0 files", r.stdout)
        self.assertNotIn("Rows that now hold", r.stdout)
        self.assertIn("fn px_d6_flag() {}", self.read(root, self.NAMES))
        _, out = self.consolidated()
        self.assertNotIn("Not renamed", out)
        self.assertNotIn("Rows that now hold", out)

    # TC-I106: the approval guard allows the revision of a citation of a consolidated decision only for the id (CX-D39).
    def guard(self, head_d5, tree_d5, clause="supersedes PX-D3", extra=()):
        """The findings of the guard for PX-D5 as `head_d5` at HEAD and `tree_d5` in the tree, PX-D6 carrying `clause`."""
        d6 = "- **PX-D6** *(approved%s)* Quiet mode." % ("; " + clause if clause else "")
        at_head = [(DES, "- " + D3_FIRST, D3_HEAD + "\n" + head_d5)]
        in_tree = [(DES, D3_HEAD, "- **PX-D3** *(superseded; by PX-D6)* A flag is spelled `--quiet`.\n" + D3_BODY + "\n" + d6),
                   (DES, head_d5, tree_d5)] + list(extra)
        root = self.case(at_head, in_tree)
        _, kinds, messages, _, _ = run(root)
        return "approved-text-changed" in kinds, messages

    def d5(self, body, tag="approved"):
        return "- **PX-D5** *(%s)*%s" % (tag, body)

    def test_tc_d110_a_revision_whose_only_change_is_the_id_the_clause_names_passes(self):
        refused, messages = self.guard(self.d5(" Quiet mode follows PX-D3."),
                                       self.d5(" Quiet mode follows PX-D6.", "approved; revised " + self.today()))
        self.assertFalse(refused, messages)

    def test_tc_d110_several_old_ids_collapsing_to_one_pass(self):
        gone = [(DES, "**PX-D2** *(approved)*", "**PX-D2** *(superseded; by PX-D6)*")]
        refused, messages = self.guard(self.d5(" Quiet mode follows PX-D3 and PX-D2."),
                                       self.d5(" Quiet mode follows PX-D6.", "approved; revised " + self.today()),
                                       "supersedes PX-D3 and PX-D2", gone)
        self.assertFalse(refused, messages)

    def test_tc_d110_a_different_wrap_and_a_longer_tag_that_moves_the_first_words_pass(self):
        tag = "approved; revised " + self.today()
        for head, tree in ((self.d5(" Quiet mode\n  follows PX-D3."), self.d5(" Quiet mode follows PX-D6.", tag)),
                           (self.d5(" Quiet mode follows PX-D3."), self.d5("\n  Quiet mode follows\n  PX-D6.", tag)),
                           (self.d5(" Quiet mode follows the flag of\n  PX-D3."),
                            self.d5(" Quiet mode follows\n  the flag of PX-D6.", tag))):
            refused, messages = self.guard(head, tree)
            self.assertFalse(refused, (head, tree, messages))

    def test_tc_d110_a_changed_word_an_unnamed_id_or_a_sentence_added_or_removed_is_refused(self):
        tag = "approved; revised " + self.today()
        head = self.d5(" Quiet mode follows PX-D3. It is on by default.")
        for why, now in (("a word changed", " Quiet mode obeys PX-D6. It is on by default."),
                         ("an id the clause does not name", " Quiet mode follows PX-D2. It is on by default."),
                         ("a sentence added", " Quiet mode follows PX-D6. It is on by default. It is loud."),
                         ("a sentence removed", " Quiet mode follows PX-D6."),
                         ("the id kept", " Quiet mode follows PX-D3. It is on by default, as PX-D1 says.")):
            refused, messages = self.guard(head, self.d5(now, tag))
            self.assertTrue(refused, why)

    def test_tc_d110_a_hand_revision_of_a_decision_superseded_without_a_clause_keeps_the_rule_of_cx_d24(self):
        refused, messages = self.guard(self.d5(" Quiet mode follows PX-D3."),
                                       self.d5(" Quiet mode obeys PX-D6.", "approved; revised " + self.today()), "")
        self.assertFalse(refused, messages)


    # TC-I108: a `see` citation in a tag is repointed, the history files are left alone, and the guard accepts it (TC-D111).
    D5S = "- **PX-D5** *(approved; see PX-D3)* Quiet mode is loud."
    OTHERS = ("\n- **PX-D9** *(proposed; modifies PX-D3; see PX-D3)* Wider.\n- **PX-D11** *(approved; modified by PX-D3)* Narrower."
              "\n- **PX-R2** *(todo; see PX-D3)* More ports.")

    def seen(self):
        at_head = [(DES, "- " + D3_FIRST, D3_HEAD + "\n" + self.D5S + self.OTHERS)]
        in_tree = [(DES, D3_HEAD, "- **PX-D3** *(superseded; by PX-D6)* A flag is spelled `--quiet`.\n" + D3_BODY + "\n" + self.D6),
                   (self.RES, None, "# PX-R1 Port survey\n\nSee PX-D3 for the flag.\n")]
        root = self.case(at_head, in_tree)
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return root, r.stdout

    def lines(self, root):
        return [l for l in self.read(root, DES).split("\n") if l.startswith("- **PX-D5") or l.startswith("- **PX-D9")
                or l.startswith("- **PX-D11") or l.startswith("- **PX-R2")]

    def test_tc_d111_a_see_citation_in_a_tag_is_repointed_and_the_approved_decision_is_marked_revised(self):
        root, out = self.seen()
        lines = self.lines(root)
        self.assertEqual(lines[0], "- **PX-D5** *(approved; see PX-D6; revised %s)* Quiet mode is loud." % self.today())
        self.assertIn("- **PX-D9** *(proposed; modifies PX-D6; see PX-D6)* Wider.", lines)  # a proposed one gets no mark
        self.assertIn("- **PX-R2** *(todo; see PX-D6)* More ports.", lines)  # a research topic line of a design.md
        self.assertRegex(out, r"design.md:\d+: PX-D3 -> PX-D6")
        _, kinds, messages, _, err = run(root)
        self.assertEqual(kinds & {"approved-text-changed"}, set(), messages)
        text = self.read(root, DES).split("\n")
        for ident in ("PX-D5", "PX-R2"):  # the `see` tags no longer cite the superseded decision
            n = next(i for i, l in enumerate(text, 1) if l.startswith("- **%s**" % ident))
            self.assertFalse([m for m in messages if m.startswith("cites-superseded") and ":%d " % n in m], (ident, messages))
        self.assertIn("notice[newly-revised]: PX-D5", err)

    def test_tc_d111_the_superseded_by_clause_and_the_stub_are_untouched(self):
        root, _ = self.seen()
        self.assertIn("- **PX-D3** *(superseded; by PX-D6)* Archived: see archive.md.", self.read(root, DES))
        # PX-D9 said `modifies PX-D3`, now `modifies PX-D6`, so the tag of PX-D6 gains `modified by PX-D9` (TC-D114); the rest stays
        self.assertIn(self.D6.replace("supersedes PX-D3)", "supersedes PX-D3; modified by PX-D9)") + "\n", self.read(root, DES))

    def test_tc_d111_a_research_findings_file_is_untouched_and_not_listed(self):
        root, out = self.seen()
        self.assertEqual(self.read(root, self.RES), "# PX-R1 Port survey\n\nSee PX-D3 for the flag.\n")
        self.assertNotIn(self.RES, out)

    def test_tc_d111_a_second_run_changes_nothing(self):
        root, _ = self.seen()
        before = {p: self.read(root, p) for p in (DES, IMPL, self.RES, ARCHIVE)}
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 citations repointed to PX-D6 in 0 files", r.stdout)
        self.assertEqual({p: self.read(root, p) for p in before}, before)

    def test_tc_d111_the_list_of_repeated_rows_points_at_the_finding(self):
        root, out = self.named()
        self.assertIn("`coverage-repeated`", out)
        self.assertIn("CX-D41", out)

    def test_tc_d111_the_guard_accepts_a_tag_edit_whose_only_change_is_the_id_the_clause_names(self):
        refused, messages = self.guard(self.d5(" Quiet mode.", "approved; see PX-D3"),
                                       self.d5(" Quiet mode.", "approved; see PX-D6; revised " + self.today()))
        self.assertFalse(refused, messages)

    def test_tc_d111_the_guard_refuses_any_other_edit_of_the_tag(self):
        tag = "approved; see PX-D6; revised " + self.today()
        head = self.d5(" Quiet mode.", "approved; see PX-D3")
        for why, now in (("no revised", self.d5(" Quiet mode.", "approved; see PX-D6")),
                         ("an id the clause does not name", self.d5(" Quiet mode.", "approved; see PX-D1; revised " + self.today())),
                         ("another clause added", self.d5(" Quiet mode.", tag + "; settles PX-Q2")),
                         ("the text edited too", self.d5(" Quiet mode is loud.", tag)),
                         ("a revised date in the future", self.d5(" Quiet mode.", "approved; see PX-D6; revised 2999-01-01"))):
            refused, _ = self.guard(head, now)
            self.assertTrue(refused, why)

    def test_tc_d111_the_guard_refuses_a_tag_edit_when_the_text_still_cites_the_old_id(self):
        refused, _ = self.guard(self.d5(" Quiet mode follows PX-D3.", "approved; see PX-D3"),
                                self.d5(" Quiet mode follows PX-D3.", "approved; see PX-D6; revised " + self.today()))
        self.assertTrue(refused)

    # TC-I112: the `modifies` and `modified by` clauses are repointed, a target gains `modified by` (TC-D113).
    T_D3 = "- **PX-D3** *(approved; modifies PX-D7, PX-D11; modified by PX-D8)* A flag is spelled `--quiet`."
    T_D3_NOW = "- **PX-D3** *(superseded; by PX-D6)* A flag is spelled `--quiet`."
    T_D6 = ("- **PX-D6** *(approved; supersedes PX-D3; modifies PX-D7, PX-D10 and PX-D11; modified by PX-D8)* "
            "Quiet mode.")
    T_OTHERS = ("- **PX-D7** *(approved; modified by PX-D3)* Wide.\n"
                "- **PX-D8** *(approved; modifies PX-D3)* Narrow.\n"
                "- **PX-D10** *(approved)* Plain.\n"
                "- **PX-D11** *(approved; modified by PX-D3 and PX-D6)* Both.\n"
                "- **PX-D12** *(approved; see PX-D1)* Apart.")

    def trial(self):
        """HEAD: PX-D3 modifies PX-D7 and PX-D11. Tree: PX-D6 supersedes PX-D3 and modifies PX-D7, PX-D10, PX-D11."""
        head = [(DES, "- " + D3_FIRST, self.T_D3 + "\n" + D3_BODY + "\n" + self.T_OTHERS)]
        tree = [(DES, self.T_D3, self.T_D3_NOW), (DES, "Apart.", "Apart.\n" + self.T_D6)]
        root = self.case(head, tree)
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return root, r.stdout

    def tag_of(self, root, ident):
        return next(l for l in self.read(root, DES).split("\n") if l.startswith("- **%s**" % ident)).split("*(")[1].split(")*")[0]

    def test_tc_d113_modifies_and_modified_by_clauses_naming_an_old_id_are_repointed_and_a_duplicate_is_merged(self):
        root, out = self.trial()
        t = self.today()
        self.assertEqual(self.tag_of(root, "PX-D7"), "approved; modified by PX-D6; revised " + t)
        self.assertEqual(self.tag_of(root, "PX-D8"), "approved; modifies PX-D6; revised " + t)
        self.assertEqual(self.tag_of(root, "PX-D11"), "approved; modified by PX-D6; revised " + t)  # D3 and D6: once
        self.assertRegex(out, r"design.md:\d+: PX-D3 -> PX-D6")

    def test_tc_d113_the_other_clauses_and_the_new_decision_stay(self):
        root, _ = self.trial()
        self.assertEqual(self.tag_of(root, "PX-D6"), "approved; supersedes PX-D3; modifies PX-D7, PX-D10 and PX-D11; modified by PX-D8")
        self.assertEqual(self.tag_of(root, "PX-D3"), "superseded; by PX-D6")
        self.assertEqual(self.tag_of(root, "PX-D12"), "approved; see PX-D1")
        from dq_design.consolidate import repoint_clauses
        for inner in ("approved; supersedes PX-D3 and PX-D2", "superseded; by PX-D3", "approved; settles P-C1 questions 3",
                      "done; by PX-D3"):
            self.assertEqual(repoint_clauses(inner, {"PX-D3", "PX-D2"}, "PX-D6"), (inner, []), inner)
        self.assertEqual(repoint_clauses("approved; modifies PX-D1, PX-D3 and PX-D2; modified by PX-D3, PX-D2",
                                         {"PX-D3", "PX-D2"}, "PX-D6")[0],
                         "approved; modifies PX-D1 and PX-D6; modified by PX-D6")

    def test_tc_d113_a_decision_that_the_new_one_modifies_gains_modified_by(self):
        root, out = self.trial()
        self.assertEqual(self.tag_of(root, "PX-D10"), "approved; modified by PX-D6; revised " + self.today())
        self.assertRegex(out, r"design.md:\d+: modified by \(none\) -> modified by PX-D6")

    def test_tc_d113_a_second_run_changes_nothing(self):
        root, _ = self.trial()
        before = self.read(root, DES)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 citations repointed to PX-D6 in 0 files", r.stdout)
        self.assertEqual(self.read(root, DES), before)

    def test_tc_d113_the_check_reports_no_mismatch_no_superseded_citation_and_the_guard_accepts_the_edits(self):
        root, _ = self.trial()
        _, kinds, messages, _, err = run(root)
        self.assertEqual(kinds & {"modifies-mismatch", "cites-superseded", "tag-malformed", "approved-text-changed",
                                  "item-line-malformed"}, set(), messages)
        self.assertIn("notice[newly-revised]: PX-D7", err)
        self.assertIn("notice[newly-revised]: PX-D10", err)

    def test_tc_d113_the_guard_refuses_a_text_edit_on_top_an_id_the_clause_does_not_name_and_a_missing_revised(self):
        root, _ = self.trial()
        design, text = os.path.join(root, DES), self.read(root, DES)
        t = self.today()
        for label, was, now in (
                ("text edited too", "modified by PX-D6; revised %s)* Wide." % t, "modified by PX-D6; revised %s)* Wider." % t),
                ("another id", "*(approved; modifies PX-D6; revised %s)* Narrow." % t,
                 "*(approved; modifies PX-D2; revised %s)* Narrow." % t),
                ("no revised", "*(approved; modified by PX-D6; revised %s)* Wide." % t, "*(approved; modified by PX-D6)* Wide."),
                ("an id added that the new one does not modify", "*(approved; modified by PX-D6; revised %s)* Plain." % t,
                 "*(approved; modified by PX-D6, PX-D2; revised %s)* Plain." % t)):
            with open(design, "w", encoding="utf-8", newline="") as fh:
                fh.write(text.replace(was, now))
            self.assertIn("approved-text-changed", run(root)[1], label)
        with open(design, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)

    def test_tc_d113_the_guard_accepts_the_repointed_clause_and_the_added_modified_by_with_revised(self):
        t = "; revised " + self.today()
        refused, messages = self.guard(self.d5(" Quiet mode.", "approved; modified by PX-D3"),
                                       self.d5(" Quiet mode.", "approved; modified by PX-D6" + t),
                                       "supersedes PX-D3; modifies PX-D5")
        self.assertFalse(refused, messages)
        refused, messages = self.guard(self.d5(" Quiet mode.", "approved"),
                                       self.d5(" Quiet mode.", "approved; modified by PX-D6" + t),
                                       "supersedes PX-D3; modifies PX-D5")
        self.assertFalse(refused, messages)
        refused, _ = self.guard(self.d5(" Quiet mode.", "approved"), self.d5(" Quiet mode.", "approved; modified by PX-D6" + t),
                                "supersedes PX-D3")  # PX-D6 does not modify PX-D5
        self.assertTrue(refused)

    # TC-I113: the consolidating decision gains `modified by` each decision whose `modifies` clause was repointed (TC-D114).
    def reverse(self, approved_at_head=False):
        """HEAD: PX-D3 is modified by PX-D8 and PX-D13, which both modify it. PX-D6 supersedes PX-D3 and says `modified by
        PX-D8` only (new in the tree, or already approved at HEAD)."""
        d3 = self.T_D3.replace("modified by PX-D8)", "modified by PX-D8, PX-D13)")
        d13 = "\n- **PX-D13** *(approved; modifies PX-D3)* Later."
        head = [(DES, "- " + D3_FIRST, d3 + "\n" + D3_BODY + "\n" + self.T_OTHERS + d13)]
        d6 = self.T_D6.replace("modifies PX-D7, PX-D10 and PX-D11", "modifies PX-D7 and PX-D11")
        if approved_at_head:
            head = [(DES, "- " + D3_FIRST, d3 + "\n" + D3_BODY + "\n" + self.T_OTHERS + d13 + "\n" + d6)]
            tree = [(DES, d3, self.T_D3_NOW)]
        else:
            tree = [(DES, d3, self.T_D3_NOW), (DES, "Later.", "Later.\n" + d6)]
        root = self.case(head, tree)
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return root, r.stdout

    def test_tc_d114_a_decision_repointed_to_the_new_one_is_listed_in_its_modified_by_none_twice(self):
        root, out = self.reverse()
        self.assertEqual(self.tag_of(root, "PX-D6"), "approved; supersedes PX-D3; modifies PX-D7 and PX-D11; modified by PX-D8, PX-D13")
        self.assertEqual(self.tag_of(root, "PX-D13"), "approved; modifies PX-D6; revised " + self.today())
        self.assertRegex(out, r"design.md:\d+: \*\(approved; supersedes PX-D3; modifies PX-D7 and PX-D11; modified by PX-D8\)\* -> "
                              r"\*\(approved; supersedes PX-D3; modifies PX-D7 and PX-D11; modified by PX-D8, PX-D13\)\*")
        self.assertEqual(self.read(root, DES).count("modified by PX-D8, PX-D13, PX-D13"), 0)

    def test_tc_d114_a_second_run_changes_nothing_and_the_check_reports_no_mismatch(self):
        root, _ = self.reverse()
        before = self.read(root, DES)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 citations repointed to PX-D6 in 0 files", r.stdout)
        self.assertEqual(self.read(root, DES), before)
        _, kinds, messages, _, _ = run(root)
        self.assertEqual(kinds & {"modifies-mismatch", "tag-malformed", "approved-text-changed"}, set(), messages)

    def test_tc_d114_the_guard_accepts_the_added_modified_by_of_a_new_decision_approved_at_head_and_refuses_an_unbacked_id(self):
        root, _ = self.reverse(approved_at_head=True)
        self.assertEqual(self.tag_of(root, "PX-D6"), "approved; supersedes PX-D3; modifies PX-D7 and PX-D11; modified by PX-D8, PX-D13")
        _, kinds, messages, _, err = run(root)
        self.assertEqual(kinds & {"modifies-mismatch", "tag-malformed", "approved-text-changed"}, set(), messages)
        self.assertIn("notice[newly-modified]: PX-D6", err)
        design, text = os.path.join(root, DES), self.read(root, DES)
        with open(design, "w", encoding="utf-8", newline="") as fh:
            fh.write(text.replace("modified by PX-D8, PX-D13)* Quiet", "modified by PX-D8, PX-D12)* Quiet"))
        self.assertIn("approved-text-changed", run(root)[1])  # PX-D12 does not say `modifies PX-D6`

    # TC-I114: a repointed citation followed by a clause number is listed for review (TC-D115).
    def numbered(self, impl_text=", per `PX-D3` (2) to (3).", start_text="// PX-D3 (1), (2) flag\n// PX-D3 flag\n"):
        tree = [e for e in self.TREE if e[0] not in (IMPL, self.START)]
        tree += [(IMPL, self.SUMMARY + ".", self.SUMMARY + impl_text), (self.START, "// PX-D1\n", "// PX-D1\n" + start_text)]
        root = self.case(self.HEAD, tree)
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return root, r.stdout

    def test_tc_d115_a_citation_with_clause_numbers_in_a_design_file_and_a_source_is_listed_once_each(self):
        root, out = self.numbered()
        self.assertIn("Clause numbers to review", out)
        listed = out.split("Clause numbers to review", 1)[1]
        self.assertRegex(listed, r"%s:\d+: PX-D3 \(2\) to \(3\) -> PX-D6 \(2\) to \(3\)" % re.escape(IMPL))
        self.assertRegex(listed, r"%s:\d+: PX-D3 \(1\), \(2\) -> PX-D6 \(1\), \(2\)" % re.escape(self.START))
        self.assertEqual(len(re.findall(r"^  \S+:\d+: PX-D3 \(", listed, re.M)), 2, listed)  # a citation without a number is not listed
        # the text keeps the numbers: the list changes nothing
        self.assertIn(", per `PX-D6` (2) to (3).", self.read(root, IMPL))
        self.assertIn("// PX-D6 (1), (2) flag\n// PX-D6 flag\n", self.read(root, self.START))

    def test_tc_d115_nothing_is_listed_when_no_repointed_citation_has_a_number_and_a_second_run_lists_nothing(self):
        root, out = self.consolidated()
        self.assertNotIn("Clause numbers to review", out)
        root, _ = self.numbered()
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 citations repointed to PX-D6 in 0 files", r.stdout)
        self.assertNotIn("Clause numbers to review", r.stdout)

    def test_tc_d115_a_number_that_does_not_follow_the_citation_directly_is_not_listed(self):
        _, out = self.numbered(", per PX-D3, see (2).", "// PX-D3 flag (2)\n")
        self.assertNotIn("Clause numbers to review", out)

    # CX-I36: a second revision replaces the date of the one `revised` clause (CX-D44).
    def test_cx_d44_the_guard_accepts_a_later_date_in_place_of_the_old_one_and_refuses_the_others(self):
        old = "revised 2026-12-02"
        head = self.d5(" Quiet mode.", "approved; see PX-D3; " + old)
        refused, messages = self.guard(head, self.d5(" Quiet mode.", "approved; see PX-D6; revised " + self.today()))
        self.assertFalse(refused, messages)
        for why, now in (("the same date", self.d5(" Quiet mode.", "approved; see PX-D6; " + old)),
                         ("an earlier date", self.d5(" Quiet mode.", "approved; see PX-D6; revised 2026-12-01")),
                         ("a date in the future", self.d5(" Quiet mode.", "approved; see PX-D6; revised 2999-01-01")),
                         ("a second clause", self.d5(" Quiet mode.", "approved; see PX-D6; %s; revised %s" % (old, self.today())))):
            refused, _ = self.guard(head, now)
            self.assertTrue(refused, why)

    def test_cx_d44_a_repeated_revised_clause_stays_tag_malformed_and_the_notice_names_the_new_date(self):
        root = self.case([(DES, "- " + D3_FIRST, D3_HEAD + "\n" + self.d5(" Quiet mode.", "approved; see PX-D3; revised 2026-12-02"))],
                         [(DES, D3_HEAD, "- **PX-D3** *(superseded; by PX-D6)* A flag is spelled `--quiet`.\n" + D3_BODY +
                           "\n- **PX-D6** *(approved; supersedes PX-D3)* Quiet mode.")])
        self.assertEqual(self.tool(root, "archive").returncode, 0)
        r = self.tool(root, "consolidate", "PX-D6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.tag_of(root, "PX-D5"), "approved; see PX-D6; revised " + self.today())
        _, kinds, messages, _, err = run(root)
        self.assertEqual(kinds & {"tag-malformed", "approved-text-changed"}, set(), messages)
        self.assertIn("notice[newly-revised]: PX-D5", err)
        self.assertIn("revised " + self.today(), err)
        design = os.path.join(root, DES)
        text = self.read(root, DES).replace("revised " + self.today(), "revised 2026-12-02; revised " + self.today())
        with open(design, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        self.assertIn("tag-malformed", run(root)[1])

    def test_cx_d44_consolidate_on_a_decision_already_revised_leaves_one_clause_with_todays_date(self):
        from dq_design.consolidate import _mark_revised
        today = datetime.date(2026, 12, 20)
        line = "- **PX-D5** *(approved; modified by PX-D6; revised 2026-12-02)* Text."
        self.assertEqual(_mark_revised(line, "PX-D5", today),
                         "- **PX-D5** *(approved; modified by PX-D6; revised 2026-12-20)* Text.")
        self.assertEqual(_mark_revised(_mark_revised(line, "PX-D5", today), "PX-D5", today),
                         "- **PX-D5** *(approved; modified by PX-D6; revised 2026-12-20)* Text.")
        self.assertEqual(_mark_revised("- **PX-D5** *(approved)* Text.", "PX-D5", today),
                         "- **PX-D5** *(approved; revised 2026-12-20)* Text.")


class OvD59Tests(unittest.TestCase):
    """OV-I49: the overview leads to the archive of superseded decisions (OV-D59, MI-D48)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-ovd59-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    ARCHIVED = [(DES, D3_FIRST, D3_STUB), (ARCHIVE, None, D3_ENTRY)]

    def case(self, edits=()):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, edits)
        return root

    def build(self, root, *extra):
        folder = os.path.join(os.path.dirname(root), "pages")
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", os.path.join(folder, "index.html"), *extra,
               env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return folder

    @staticmethod
    def read(folder, name):
        with open(os.path.join(folder, *name.split("/")), encoding="utf-8") as fh:
            return fh.read()

    def test_ov_d59_the_stub_links_to_its_entry_and_the_entry_heading_has_the_anchor(self):
        folder = self.build(self.case(self.ARCHIVED))
        design = self.read(folder, "index.files/design/platform/example/design.md.html")
        self.assertIn('<a href="archive.md.html#PX-D3">Archived: see archive.md.</a>', design)
        self.assertIn('id="PX-D3"', design)  # the stub is still the definition
        archive = self.read(folder, "index.files/design/platform/example/archive.md.html")
        self.assertEqual(archive.count('id="PX-D3"'), 1)
        self.assertRegex(archive, r'<h2 id="PX-D3">')

    def test_ov_d59_a_citation_of_an_archived_id_links_to_the_stub(self):
        folder = self.build(self.case(self.ARCHIVED))
        impl = self.read(folder, "index.files/design/platform/example/implementation.md.html")
        self.assertIn('<a href="design.md.html#PX-D3">PX-D3</a>', impl)

    def test_ov_d59_a_stub_without_an_entry_stays_text(self):
        folder = self.build(self.case([(DES, D3_FIRST, D3_STUB)]))
        design = self.read(folder, "index.files/design/platform/example/design.md.html")
        self.assertIn("Archived: see archive.md.", design)
        self.assertNotIn(">Archived: see archive.md.</a>", design)

    def test_ov_d59_the_archive_page_lists_the_archived_decisions_by_layer_and_subsystem(self):
        folder = self.build(self.case(self.ARCHIVED))
        page = self.read(folder, "index-archive.html")
        self.assertIn("<title>", page)
        self.assertRegex(page, r'<h2 id="layer-[A-Z]">')
        self.assertRegex(page, r'<h3 id="sub-PX">')
        self.assertIn('<li id="PX-D3"><code><a href="index.files/design/platform/example/design.md.html#PX-D3"', page)
        self.assertIn("superseded; by ", page)
        self.assertIn('href="index.files/design/platform/example/design.md.html#PX-D1"', page)  # the superseding decision
        self.assertIn('href="index.files/design/platform/example/archive.md.html#PX-D3"', page)  # the full entry
        self.assertNotIn("No decision is archived.", page)

    def test_ov_d59_the_archive_page_says_so_when_nothing_is_archived(self):
        folder = self.build(self.case())
        page = self.read(folder, "index-archive.html")
        self.assertIn("No decision is archived.", page)
        self.assertNotIn("<h3", page)

    def test_ov_d59_a_superseded_count_links_to_the_archive_page_from_every_row(self):
        folder = self.build(self.case(self.ARCHIVED))
        page = self.read(folder, "index.html")
        links = re.findall(r'<a href="index-archive.html" target="_blank" rel="noopener" title="list them">1</a>', page)
        self.assertGreaterEqual(len(links), 3, links)  # the top row, the layer row and the subsystem row
        folder = self.build(self.case())
        self.assertNotIn("index-archive.html", self.read(folder, "index.html"))  # a zero count is not a link

    def test_ov_d59_the_archive_page_is_rewritten_only_when_stale(self):
        root = self.case(self.ARCHIVED)
        folder = self.build(root)
        path = os.path.join(folder, "index-archive.html")
        old = time.time() - 1000
        os.utime(path, (old, old))
        self.build(root)
        self.assertEqual(os.stat(path).st_mtime, old)
        apply(root, [(ARCHIVE, None, "# Archive\n")])  # the entry is gone, so the page changes
        self.build(root)
        self.assertNotEqual(os.stat(path).st_mtime, old)
        self.assertIn("No decision is archived.", self.read(folder, "index-archive.html"))

    def test_ov_d59_the_copy_of_a_stub_is_rewritten_when_its_entry_appears(self):
        root = self.case([(DES, D3_FIRST, D3_STUB)])
        folder = self.build(root)
        self.assertNotIn(">Archived: see archive.md.</a>", self.read(folder, "index.files/design/platform/example/design.md.html"))
        apply(root, [(ARCHIVE, None, D3_ENTRY)])
        folder = self.build(root)
        self.assertIn(">Archived: see archive.md.</a>", self.read(folder, "index.files/design/platform/example/design.md.html"))

    def test_ov_d59_status_md_links_only_a_subsystem_that_has_an_archive(self):
        root = self.case(self.ARCHIVED)
        self.build(root)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        self.assertEqual(status.count("[archive]("), 1)
        self.assertIn("([archive](platform/example/archive.md))", status)
        root = self.case()
        self.build(root)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            self.assertNotIn("[archive](", fh.read())

    def test_ov_d59_the_json_names_each_subsystems_archive_or_null(self):
        root = self.case(self.ARCHIVED)
        out = os.path.join(os.path.dirname(root), "out.json")
        self.build(root, "--json", out)
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["format"], 3)  # OV-D60: an added key does not raise it
        subs ={s["prefix"]: s for layer in data["layers"] for s in layer["subsystems"]}
        self.assertEqual(subs["PX"]["archive"], ARCHIVE)
        self.assertTrue(all(s["archive"] is None for p, s in subs.items() if p != "PX"))
        self.assertTrue(all("archive" in s for s in subs.values()))


class BlockedTagTests(unittest.TestCase):
    """MI-I19: the tag `blocked; by <ids>` of a decision, a question and a research topic, and `Status: blocked by <ids>`
    of a change (MI-D35, MI-D37, MI-D38), and what `ready` and `show` do with it."""

    BLOCK = [
        (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-I2)*"),
        (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked; by PX-D3, PX-I2)*"),
        (DES, "## Research\n", "## Research\n\n- **PX-R2** *(blocked; by PX-Q2 and PX-I2)* A survey of flags.\n"),
        (C3, "Status: open", "Status: blocked; by PX-I2"),
    ]

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-blocked-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits=None):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, self.BLOCK if edits is None else edits)
        return root

    def model(self, root):
        from dq_design.model.build import build
        return build(Grammar(config.default_config(), root), git_age=False)

    def ready(self, root, *args):
        r = sh(root, PY, "-m", "dq_design", "ready", "--root", root, *args, "--json", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def ids(self, data):
        return [it["id"] for it in data["items"]]

    def test_mi_d35_mi_d37_the_status_words_roles_and_counters_of_blocked(self):
        for kind, counter in (("decision", "d_blocked"), ("question", "q_blocked"), ("research", "r_blocked")):
            self.assertEqual(config.STATUS_DEFAULTS[kind]["blocked"], "blocked")
            self.assertEqual(config.COUNTERS[kind]["blocked"], counter)
        self.assertEqual(config.STATUS_DEFAULTS["change"]["blocked"], "blocked")
        self.assertEqual(config.COUNTERS["change"]["blocked"], "c_blocked")

    def test_mi_d35_the_tag_is_read_with_its_blockers_of_any_kind_and_counted_apart(self):
        m = self.model(self.case())
        self.assertEqual(m["problems"], [])
        tags = m["tags"]
        self.assertEqual([tags[i]["word"] for i in ("PX-D3", "PX-Q2", "PX-R2")], ["blocked"] * 3)
        self.assertEqual(tags["PX-D3"]["blocked_by"], ["PX-I2"])
        self.assertEqual(tags["PX-Q2"]["blocked_by"], ["PX-D3", "PX-I2"])
        self.assertEqual(tags["PX-R2"]["blocked_by"], ["PX-Q2", "PX-I2"])
        c = m["root"]
        self.assertEqual((c["d_blocked"], c["q_blocked"], c["r_blocked"], c["c_blocked"]), (1, 1, 1, 1))
        self.assertEqual((c["d_proposed"], c["q_todo"], c["r_todo"], c["c_open"]), (0, 0, 0, 0))  # none of the four is counted in the column it came from

    def test_ov_d49_each_group_has_a_blocked_column_in_the_pages_and_the_counters_in_the_json(self):
        """OV-D49: a blocked item is counted in the blocked column of its group, not in proposed, todo or open, and
        the "Implemented" percentage is unchanged; the JSON carries the four counters."""
        from dq_design.output.json import render_json
        root = self.case()
        before = self.model(self.case([]))  # the same fixture, with no item blocked
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        for letter in "CQRD":
            self.assertIn("%s blocked" % letter, status)
        for title in ("Changes", "Questions", "Research", "Decisions"):
            self.assertIn('title="%s: blocked' % title, page)
        c = self.model(root)["root"]
        self.assertEqual((c["d_blocked"], c["q_blocked"], c["r_blocked"], c["c_blocked"]), (1, 1, 1, 1))
        self.assertEqual(c["d_proposed"], before["root"]["d_proposed"] - 1)  # moved out of its column, not added
        self.assertEqual(c["q_todo"], before["root"]["q_todo"] - 1)
        self.assertEqual(c["c_open"], before["root"]["c_open"] - 1)
        for f in ("i_done", "i_active", "i_todo", "i_blocked"):
            self.assertEqual(c[f], before["root"][f])  # "Implemented" counts implementation items only
        data = json.loads(render_json(self.model(root)))
        for f in ("d_blocked", "q_blocked", "r_blocked", "c_blocked"):
            self.assertEqual(data["root"]["counts"][f], 1)
        self.assertEqual(data["root"]["counts"]["implemented_pct"],
                         json.loads(render_json(before))["root"]["counts"]["implemented_pct"])

    def test_ov_d49_the_detail_row_of_a_blocked_item_names_its_blockers(self):
        """OV-D49: the HTML detail row and the Markdown list of a blocked decision, question, research topic or change
        name what it waits on."""
        root = self.case()
        rc, _, _, _, err = run(root, "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "design", "STATUS.md"), encoding="utf-8") as fh:
            status = fh.read()
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        for f in ("d_blocked", "q_blocked", "r_blocked"):
            self.assertIn('<tr class="detail" id="%s-PX">' % f, page)
        self.assertIn('<tr class="detail" id="c_blocked-layer-P">', page)  # the change is scoped to the layer
        self.assertRegex(page, r">PX-D3</a></code> waits on <b><a [^>]*>PX-I2</a>")
        self.assertRegex(page, r">PX-Q2</a></code> waits on <b><a [^>]*>PX-D3</a>[^<]*</b>, <b><a [^>]*>PX-I2</a>")
        self.assertRegex(page, r">P-C3</a></code> .* waits on <b><a [^>]*>PX-I2</a>")
        self.assertRegex(status, r"- `PX-D3` waits on `PX-I2`")
        self.assertRegex(status, r"- `PX-Q2` waits on `PX-D3` \([^)]*\), `PX-I2`")
        self.assertRegex(status, r"- `PX-R2` waits on `PX-Q2` \([^)]*\), `PX-I2`")

    def test_mi_d35_the_old_spellings_are_not_read_and_the_new_one_is_named(self):
        m = self.model(self.case([
            (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(deferred until PX-I2)*"),
            (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked by PX-I2)*")]))
        for ident in ("PX-D3", "PX-Q2"):
            self.assertNotIn(ident, m["tags"])
            self.assertTrue(any(x["ident"] == ident and x["rule"] == "tag-malformed" and "blocked; by" in " ".join(x["reasons"])
                                for x in m["malformed"]), m["malformed"])  # reported by `tag-malformed` (CX-D30)

    def test_mi_d35_mi_d38_the_word_needs_its_clause_and_no_other_word_takes_it(self):
        m = self.model(self.case([
            (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked)*"),
            (DES, "**PX-D2** *(approved)*", "**PX-D2** *(approved; by PX-I2)*")]))
        for ident in ("PX-D3", "PX-D2"):
            self.assertNotIn(ident, m["tags"])
            self.assertTrue(any(x["ident"] == ident and x["rule"] == "tag-malformed" for x in m["malformed"]), m["malformed"])

    def test_mi_d35_a_blocked_item_is_not_offered_as_a_decision_to_approve_a_question_to_answer_or_a_change_to_pick(self):
        root = self.case()
        waiting = self.ids(self.ready(root, "--waiting"))
        self.assertNotIn("PX-D3", waiting)
        self.assertNotIn("PX-Q2", waiting)
        self.assertNotIn("PX-R2", self.ids(self.ready(root, "--ready")))
        combined = self.ready(root)
        self.assertNotIn("P-C3", [c["id"] for c in combined["sections"]["open_changes"]])

    def test_mi_d35_blocked_lists_each_blocker_with_its_kind_and_live_state(self):
        root = self.case()
        blocked = {it["id"]: it for it in self.ready(root, "--blocked")["items"]}
        self.assertEqual({"PX-D3", "PX-Q2", "PX-R2", "P-C3"} - set(blocked), set())
        self.assertEqual([(b["id"], b["kind"], b["state"]) for b in blocked["PX-D3"]["blockers"]],
                         [("PX-I2", "item", "todo")])
        self.assertEqual([(b["id"], b["kind"], b["state"]) for b in blocked["PX-Q2"]["blockers"]],
                         [("PX-D3", "decision", "blocked"), ("PX-I2", "item", "todo")])
        self.assertEqual(blocked["PX-D3"]["kind"], "decision")
        self.assertEqual(blocked["P-C3"]["kind"], "change")
        self.assertIn("PX-I2 [item: todo]", blocked["PX-D3"]["reason"])

    def test_mi_d35_next_and_order_follow_the_blockers(self):
        root = self.case()
        nxt = self.ready(root, "--next")
        self.assertEqual(self.ids(nxt), ["PX-I2"])  # the unblocked one, not the item that waits on it
        order = self.ids(self.ready(root, "--order"))
        self.assertLess(order.index("PX-I2"), order.index("PX-D3"))
        self.assertLess(order.index("PX-D3"), order.index("PX-Q2"))
        self.assertLess(order.index("PX-Q2"), order.index("PX-R2"))

    def test_mi_d35_a_blocker_that_is_finished_makes_the_item_what_it_was(self):
        root = self.case([
            (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by PX-I2)*"),
            (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(blocked; by PX-I1)*"),
            (DES, "## Research\n", "## Research\n\n- **PX-R2** *(blocked; by PX-I1 and PX-I2)* A survey of flags.\n"
                                   "- **PX-R3** *(blocked; by PX-I1)* Another survey.\n"),
            (C3, "Status: open", "Status: blocked; by PX-I1"),
            (IMPL, "Summary: PX-I2 Status: todo", "Summary: PX-I2 Status: done")])  # PX-I1 is done in the fixture
        waiting = {it["id"]: it for it in self.ready(root, "--waiting")["items"]}
        self.assertEqual((waiting["PX-D3"]["action"], waiting["PX-Q2"]["action"]), ("approve", "answer"))
        ready = self.ids(self.ready(root, "--ready"))
        self.assertIn("PX-R2", ready)
        self.assertIn("PX-R3", ready)
        self.assertIn("P-C3", [c["id"] for c in self.ready(root)["sections"]["open_changes"]])
        self.assertEqual(self.ids(self.ready(root, "--blocked")), [])

    def test_mi_d35_show_prints_blocked_by(self):
        root = self.case()
        r = sh(root, PY, "-m", "dq_design", "show", "--root", root, "--no-follow", "PX-D3", "P-C3", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("== PX-D3 (decision, blocked; by PX-I2); blocked by PX-I2;", r.stdout)
        self.assertIn("blocked by PX-I2;", r.stdout.split("P-C3 (change")[1].splitlines()[0])

    def test_mi_d35_a_plain_deferred_is_unchanged_and_waits_on_nothing(self):
        root = self.case([(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(deferred; see PX-I2)*")])
        m = self.model(root)
        self.assertEqual((m["tags"]["PX-D3"]["word"], m["root"]["d_deferred"], m["root"]["d_blocked"]), ("deferred", 1, 0))
        self.assertNotIn("PX-D3", self.ids(self.ready(root, "--waiting")))

    def test_mi_d35_the_grammar_module_rewrites_deferred_until_and_leaves_a_plain_deferred(self):
        from dq_design import tag_grammar
        self.assertEqual(tag_grammar.rewrite_tag("deferred until PX-I2", "decision"), ("blocked; by PX-I2", ()))
        self.assertEqual(tag_grammar.rewrite_tag("deferred until PX-I2, PX-Q1", "question"), ("blocked; by PX-I2, PX-Q1", ()))
        self.assertEqual(tag_grammar.rewrite_tag("deferred until PX-I2 and PX-R1", "research"),
                         ("blocked; by PX-I2 and PX-R1", ()))
        self.assertEqual(tag_grammar.rewrite_tag("deferred; until PX-I2; see PX-D1", "decision"),
                         ("blocked; by PX-I2; see PX-D1", ()))
        self.assertIsNone(tag_grammar.rewrite_tag("deferred", "decision"))
        self.assertIsNone(tag_grammar.rewrite_tag("deferred until the winter", "decision"))
        self.assertEqual(tag_grammar.rewrite_change_summary(
            "Summary: P-C3 Status: deferred until PX-Q2 Scope: P Desc: x"), "Summary: P-C3 Status: blocked; by PX-Q2 Scope: P Desc: x")
        self.assertIsNone(tag_grammar.rewrite_change_summary("Summary: P-C3 Status: deferred Scope: P Desc: x"))

    def test_mi_d35_migrate_tags_rewrites_deferred_until_for_each_kind_and_a_change(self):
        root = self.case([
            (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(deferred until PX-I2)*"),
            (DES, "**PX-Q2** *(todo)*", "**PX-Q2** *(deferred until PX-D3 and PX-I2)*"),
            (DES, "## Research\n", "## Research\n\n- **PX-R2** *(deferred until PX-Q2)* A survey.\n- **PX-R3** *(deferred)* Later.\n"),
            (C3, "Status: open", "Status: deferred until PX-Q2")])
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "old spellings")
        r = sh(root, PY, "-m", "dq_design", "migrate", "tags", "--root", root, "--write", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, DES), encoding="utf-8") as fh:
            des = fh.read()
        self.assertIn("**PX-D3** *(blocked; by PX-I2)*", des)
        self.assertIn("**PX-Q2** *(blocked; by PX-D3 and PX-I2)*", des)
        self.assertIn("**PX-R2** *(blocked; by PX-Q2)*", des)
        self.assertIn("**PX-R3** *(deferred)* Later.", des)  # a plain deferred is unchanged
        with open(os.path.join(root, C3), encoding="utf-8") as fh:
            self.assertIn("Status: blocked; by PX-Q2", fh.read())
        self.assertNotIn("deferred until", r.stdout.split("cannot rewrite")[-1] if "cannot rewrite" in r.stdout else "")


class MigrateTagsTests(unittest.TestCase):
    """TC-I78:`dq-design migrate tags` rewrites the old tag spellings to the new grammar (TC-D89, MI-D42)."""

    HIST = "design/platform/example/history/old.md"
    # The fixture is written in the new grammar; these give its approved decisions the date of an earlier release.
    DATED = [
        (DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved 2026-12-01)*"),
        (DES, "**PX-D2** *(approved)*", "**PX-D2** *(approved 2026-12-01)*"),
        (KX_DES, "**KX-D1** *(approved)*", "**KX-D1** *(approved 2026-12-01)*"),
        ("design/platform/other/design.md", "(approved)", "(approved 2026-12-01)"),
    ]
    OLD = [
        (DES, "(done; by PX-D2)", "(settled by PX-D2)"),
        (DES, "**PX-Q2** *(todo)* Which port does it use?\n",
         "**PX-Q2***(open)* Which port does it use?\n- **PX-Q3** *(folded into PX-Q2)* Same port?\n"
         "- **PX-Q4** *(open proposed by PX-D3)* Which flag?\n"),
        (DES, "(done; findings research/PX-R1-ports.md)", "(done: research/PX-R1-ports.md)"),
        (DES, "**PX-D2** *(approved 2026-12-01)*", "**PX-D2** *(approved 2026-12-01; extends PX-D1)*"),
        (DES, "## Questions\n",
         "- **PX-D4** *(superseded by PX-D1)* Old way to start.\n"
         "- **PX-D5** *(deferred until PX-I2)* Later.\n"
         "- **PX-D6** *(approved 2026-12-01; P-C66)* A bare change id.\n"
         "- **PX-D8** *(approved)* Already new.\n\n"
         "A line that is not an item, *(approved 2026-12-01)*.\n\n"
         "```\n- **PX-D7** *(approved 2026-12-01)* In a code block.\n```\n\n## Questions\n"),
        (C1, "(done; by PX-I2)", "(settled by PX-I2)"),
        (KX_DES, "**KX-D1** *(approved 2026-12-01)*", "**KX-D1** *(approved 2026-12-01; settles P-C1 questions 1 to 3)*"),
        (HIST, None, "- **PX-D9** *(approved 2026-11-01)* Old thing.\n- **PX-D10** An untagged old thing.\n"),
    ]

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-migrate-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits=None, commit=True):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, self.DATED + (self.OLD if edits is None else edits))
        if commit:
            git(root, "add", "-A")
            git(root, "commit", "-q", "--allow-empty", "-m", "old spellings")
        return root

    def migrate(self, root, *args):
        return sh(root, PY, "-m", "dq_design", "migrate", "tags", "--root", root, *args, env=PKG_ENV)

    def text(self, root, path):
        with open(os.path.join(root, path), encoding="utf-8", newline="") as fh:
            return fh.read()

    def test_tc_d89_the_dry_run_prints_each_edit_as_a_diff_and_changes_nothing(self):
        root = self.case()
        r = self.migrate(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        for old, new in (("-- **PX-Q1** *(settled by PX-D2)*", "+- **PX-Q1** *(done; by PX-D2)*"),
                         ("-- **PX-D2** *(approved 2026-12-01; extends PX-D1)*", "+- **PX-D2** *(approved; modifies PX-D1)*"),
                         ("-- **PX-D1** *(approved 2026-12-01)*", "+- **PX-D1** *(approved; modified by PX-D2)*"),
                         ("-1. *(settled by PX-I2)*", "+1. *(done; by PX-I2)*")):
            self.assertIn(old, r.stdout)
            self.assertIn(new, r.stdout)
        self.assertIn("--- a/" + DES, r.stdout)
        self.assertIn("would rewrite", r.stdout)
        self.assertEqual(sh(root, "git", "status", "--porcelain").stdout, "")

    def test_tc_d89_write_makes_every_rewrite_of_the_decision(self):
        root = self.case()
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("rewrote", r.stdout)
        des = self.text(root, DES)
        for line in ("- **PX-D1** *(approved; modified by PX-D2)* The service starts and says so.",
                     "- **PX-D2** *(approved; modifies PX-D1)* The service stops cleanly.",
                     "- **PX-D4** *(superseded; by PX-D1)* Old way to start.",
                     "- **PX-Q1** *(done; by PX-D2)* How does the service stop?",
                     "- **PX-Q2** *(todo)* Which port does it use?",
                     "- **PX-Q3** *(superseded; by PX-Q2)* Same port?",
                     "- **PX-Q4** *(todo; proposed by PX-D3)* Which flag?",
                     "- **PX-R1** *(done; findings research/PX-R1-ports.md)* Port survey, asked for by P-C1."):
            self.assertIn(line + "\n", des)
        self.assertIn("1. *(done; by PX-I2)* How is the service stopped?", self.text(root, C1))
        self.assertIn("**KX-D1** *(approved; settles P-C1 questions 1, 2 and 3)*", self.text(root, KX_DES))
        self.assertIn("- **PX-D9** *(approved)* Old thing.\n", self.text(root, self.HIST))  # history/ is covered

    def test_tc_d89_a_decision_that_extends_two_and_supersedes_one_becomes_modifies_and_supersedes(self):
        root = self.case([(DES, "**PX-D2** *(approved 2026-12-01)*",
                           "**PX-D2** *(approved 2026-12-01; extends PX-D1, which supersedes PX-D3)*")])
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        des = self.text(root, DES)
        self.assertIn("**PX-D2** *(approved; modifies PX-D1; supersedes PX-D3)*", des)
        self.assertIn("**PX-D1** *(approved; modified by PX-D2)*", des)

    def test_tc_d89_an_existing_modified_by_gets_the_new_id_once(self):
        root = self.case([(DES, "**PX-D1** *(approved 2026-12-01)*", "**PX-D1** *(approved 2026-12-01; modified by PX-D3)*"),
                          (DES, "**PX-D2** *(approved 2026-12-01)*", "**PX-D2** *(approved 2026-12-01; adds to PX-D1)*")])
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        self.assertIn("**PX-D1** *(approved; modified by PX-D3, PX-D2)*", self.text(root, DES))

    def test_tc_d89_the_lines_it_cannot_rewrite_are_listed_and_left_alone(self):
        root = self.case()
        r = self.migrate(root, "--write")
        left = r.stdout[r.stdout.index("cannot rewrite"):]
        self.assertIn("%s:" % DES, left)
        self.assertNotIn("PX-D5", left)  # `deferred until` is rewritten to `blocked; by` (MI-D35 (2))
        self.assertRegex(left, r"PX-D6: .*P-C66")
        self.assertNotIn("PX-D7", left)  # in a code block
        self.assertNotIn("PX-D8", left)  # already new
        self.assertNotIn("PX-D10", left)  # an untagged item under history/
        des = self.text(root, DES)
        self.assertIn("- **PX-D5** *(blocked; by PX-I2)* Later.\n", des)
        self.assertIn("- **PX-D6** *(approved; P-C66)* A bare change id.\n", des)  # the date is dropped, the rest is a person's
        self.assertIn("- **PX-D7** *(approved 2026-12-01)* In a code block.\n", des)
        self.assertIn("A line that is not an item, *(approved 2026-12-01)*.\n", des)
        self.assertIn("- **PX-D8** *(approved)* Already new.\n", des)

    def test_tc_d89_a_modifies_of_a_decision_that_is_not_approved_is_listed(self):
        root = self.case([(DES, "**PX-D2** *(approved 2026-12-01)*", "**PX-D2** *(approved 2026-12-01; extends PX-D3)*")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"PX-D2: it modifies PX-D3, which is not approved")
        des = self.text(root, DES)
        self.assertIn("**PX-D2** *(approved; modifies PX-D3)*", des)
        self.assertIn("**PX-D3** *(proposed)*", des)

    def test_tc_d89_a_second_run_finds_nothing_and_a_clean_tree_says_so(self):
        root = self.case()
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        again = self.migrate(root)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertTrue(again.stdout.startswith("nothing to migrate\n"), again.stdout)
        self.assertNotIn("--- a/", again.stdout)
        clean = self.case([(DES, "**PX-D1** *(approved 2026-12-01)*", "**PX-D1** *(approved)*"),
                           (DES, "**PX-D2** *(approved 2026-12-01)*", "**PX-D2** *(approved)*"),
                           (KX_DES, "(approved 2026-12-01)", "(approved)"),
                           ("design/platform/other/design.md", "(approved 2026-12-01)", "(approved)")])
        r = self.migrate(clean, "--write")
        self.assertEqual((r.returncode, r.stdout), (0, "nothing to migrate\n"), r.stderr)

    def test_tc_d89_the_migrated_tree_checks_clean(self):
        root = self.case(self.OLD[:4] + [(DES, "## Questions\n", "- **PX-D4** *(superseded by PX-D1)* Archived: see archive.md.\n\n## Questions\n"),
                                         ("design/platform/example/archive.md", None,
                                          "# Archive\n\n## PX-D4\n\n- **PX-D4** *(superseded by PX-D1)* Old way to start.\n"),
                                         self.OLD[5]])
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        self.assertEqual(run(root, "--markdown")[0], 0)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages, problems), (0, [], []), err)

    def test_tc_d89_write_refuses_uncommitted_changes_to_a_file_it_would_touch(self):
        root = self.case()
        before = self.text(root, DES)
        apply(root, [(DES, "The service stops cleanly.", "The service stops cleanly and quickly.")])
        edited = self.text(root, DES)
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 2)
        self.assertIn("commit or stash", r.stderr)
        self.assertIn(DES, r.stderr)
        self.assertEqual(self.text(root, DES), edited)
        self.assertNotEqual(before, edited)
        self.assertEqual(self.migrate(root).returncode, 0)  # the dry run is never refused

    def test_tc_d89_write_ignores_uncommitted_changes_to_files_it_would_not_touch(self):
        root = self.case()
        write(os.path.join(root, "notes.txt"), "scratch\n")
        apply(root, [("design/README.md", "# Fixture docs", "# Fixture docs, edited")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("**PX-Q1** *(done; by PX-D2)*", self.text(root, DES))

    def test_mi_d43_the_old_spellings_of_a_change_are_rewritten_and_the_spacing_is_one_space(self):
        root = self.case([
            (C1, "Status: accepted Scope: PX", "Status: blocked by PX-I2, PX-Q1 Scope: PX"),
            (C2, "Status: done Scope: project", "Status: folded into P-C1  Scope: project"),
            (C3, "Status: open Scope: P", "Status:  deferred until PX-Q2 Scope:   P")])
        r = self.migrate(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("+Summary: P-C1 Status: blocked; by PX-I2, PX-Q1 Scope: PX Desc:", r.stdout)
        self.assertEqual(self.text(root, C1).count("blocked by"), 1)  # a dry run changes nothing
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        self.assertIn("Summary: P-C1 Status: blocked; by PX-I2, PX-Q1 Scope: PX Desc:", self.text(root, C1))
        self.assertIn("Summary: P-C2 Status: superseded; by P-C1 Scope: project Desc:", self.text(root, C2))
        self.assertIn("Summary: P-C3 Status: blocked; by PX-Q2 Scope: P Desc:", self.text(root, C3))

    def test_mi_d43_a_goal_gets_one_space_and_a_line_it_cannot_rewrite_is_listed(self):
        root = self.case([goal(1, "planned", "`PX-I2`"),
                          ("design/goals/P-G1-goal.md", "Status: planned Desc", "Status: planned   Desc"),
                          (C3, "Status: open Scope: P", "Status: open - later Scope: P"),
                          (C1, "- *Created:* 2026-12-01", "- *Created:* yesterday")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Summary: P-G1 Status: planned Desc: An outcome.\n", self.text(root, "design/goals/P-G1-goal.md"))
        left = r.stdout[r.stdout.index("cannot rewrite"):]
        self.assertRegex(left, r"%s:\d+: P-C3: .*MI-D43 \(1\)" % re.escape(C3))
        self.assertRegex(left, r"%s:\d+: -: .*MI-D43 \(3\).*Created" % re.escape(C1))
        self.assertIn("Status: open - later", self.text(root, C3))  # left for a person

    def test_mi_d43_the_migration_of_a_change_is_idempotent_and_refuses_over_uncommitted_changes(self):
        root = self.case([(C3, "Status: open Scope: P", "Status: deferred until PX-Q2 Scope: P")])
        apply(root, [(C3, "A second platform", "A second platform, edited")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 2)
        self.assertIn(C3, r.stderr)
        self.assertEqual(self.migrate(root).returncode, 0)  # the dry run is never refused
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "edited")
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        again = self.migrate(root)
        self.assertTrue(again.stdout.startswith("nothing to migrate\n"), again.stdout)

    ITEM_OLD = [
        (IMPL, "Summary: PX-I1 Status: done Blocked By: Desc:", "Summary: PX-I1  Status: done Blocked By:   Desc:  "),
        (IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc:", "Summary: PX-I2 Status: todo Blocked By: nothing. Desc:"),
        (IMPL, "- *Implementation Item Dependencies:*\n", "- *Implementation Item Dependencies:* none\n"),
        (IMPL, "- *Implementation Item Dependencies:* `PX-I1`\n", "- *Implementation Item Dependencies:* `PX-I1`.\n"),
        (IMPL, "- *Covers:* `PX-D2`", "- *Covers:* `PX-D2` (the stop)."),
    ]

    def test_mi_d44_an_item_gets_one_space_and_no_period_or_nothing_in_an_ids_list(self):
        root = self.case(self.ITEM_OLD)
        r = self.migrate(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("+Summary: PX-I1 Status: done Blocked By: Desc: The service starts.", r.stdout)
        self.assertEqual(self.text(root, IMPL).count("Blocked By: nothing."), 1)  # a dry run changes nothing
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        text = self.text(root, IMPL)
        self.assertIn("Summary: PX-I1 Status: done Blocked By: Desc: The service starts.\n", text)
        self.assertIn("Summary: PX-I2 Status: todo Blocked By: Desc: The service stops.\n", text)
        self.assertIn("- *Implementation Item Dependencies:*\n", text)
        self.assertIn("- *Implementation Item Dependencies:* `PX-I1`\n", text)
        self.assertIn("- *Covers:* `PX-D2` (the stop)\n", text)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "migrated")
        again = self.migrate(root)
        self.assertTrue(again.stdout.startswith("nothing to migrate\n"), again.stdout)  # idempotent
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertNotIn("item-malformed", kinds)

    def test_mi_d47_a_bare_none_in_covers_is_listed_but_still_rewritten_in_the_other_lists(self):
        root = self.case([(IMPL, "- *Covers:* `PX-D2`", "- *Covers:* none"),
                          (IMPL, "- *Implementation Item Dependencies:*\n", "- *Implementation Item Dependencies:* none\n")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = self.text(root, IMPL)
        self.assertIn("- *Covers:* none\n", text)  # a reason is for a person to write
        self.assertIn("- *Implementation Item Dependencies:*\n", text)
        self.assertRegex(r.stdout[r.stdout.index("cannot rewrite"):], r"%s:\d+: \S+: MI-D44 \(3\): `Covers:` holds decision ids" % re.escape(IMPL))

    def test_mi_d44_a_line_it_cannot_rewrite_is_listed_and_left_alone(self):
        root = self.case([(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc:", "Summary: PX-I2 Status: wip Blocked By: Desc:"),
                          (IMPL, "- *Evidence:*\n\n## Coverage", "- *Evidence:*\n- *Mood:* fine\n\n## Coverage")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        left = r.stdout[r.stdout.index("cannot rewrite"):]
        self.assertRegex(left, r"%s:\d+: PX-I2: .*MI-D44 \(1\).*not a status word" % re.escape(IMPL))
        self.assertRegex(left, r"%s:\d+: -: .*MI-D44 \(3\).*Mood" % re.escape(IMPL))
        self.assertIn("Status: wip", self.text(root, IMPL))

    def test_mi_d44_a_fenced_example_of_an_item_is_not_rewritten_and_uncommitted_changes_refuse(self):
        fenced = "```\nSummary: PX-I2  Status: todo Blocked By: none. Desc: x\n```\n\n## Coverage"
        root = self.case([(IMPL, "## Coverage", fenced)] + self.ITEM_OLD)
        self.assertIn("Blocked By: none. Desc: x", self.migrate(root, "--write").stdout.replace("+", "") + self.text(root, IMPL))
        self.assertIn("Summary: PX-I2  Status: todo Blocked By: none. Desc: x", self.text(root, IMPL))
        root = self.case(self.ITEM_OLD)
        apply(root, [(IMPL, "The service stops.", "The service stops, edited.")])
        r = self.migrate(root, "--write")
        self.assertEqual(r.returncode, 2)
        self.assertIn(IMPL, r.stderr)
        self.assertEqual(self.migrate(root).returncode, 0)  # the dry run is never refused

    def test_tc_d89_a_file_with_crlf_keeps_its_line_ends(self):
        root = self.case([(DES, "x")])
        self.assertEqual(self.migrate(root, "--write").returncode, 0)
        raw = self.text(root, DES)
        self.assertIn("**PX-D1** *(approved)* The service starts and says so.\r\n", raw)
        self.assertNotIn("\n", raw.replace("\r\n", ""))


class ChangeQuestionTests(unittest.TestCase):
    """MI-D19: the model reads a change's 'Questions to settle when accepted' section."""

    def parse(self, body):
        from dq_design.grammar import Grammar
        from dq_design.model.docs import parse_change
        tmp = tempfile.mkdtemp(prefix="dq-mi19-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        path = os.path.join(tmp, "design", "changes", "2026", "P-C1-x.md")
        os.makedirs(os.path.dirname(path))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# P-C1 X\n\nSummary: P-C1 Status: open Scope: project Desc: x.\n\n- *Created:* 2026-12-01\n"
                     "- *Spawned:*\n- *Outcome:*\n\n" + body)
        return parse_change(path, Grammar(config.default_config(), tmp))

    def test_mi_d19_no_section_is_none_and_none_text_is_an_empty_list(self):
        self.assertIsNone(self.parse("Free text.\n")["questions"])
        self.assertEqual(self.parse("## Questions to settle when accepted\n\nNone.\n")["questions"], [])

    def test_mi_d19_numbered_questions_tags_wrapping_and_section_end(self):
        qs = self.parse("## Questions to settle when accepted\n\n"
                        "1. *(done; by `CX-D1`, `CX-I2`)* Which\n   wrapped question?\n"
                        "2. Untagged question?\n"
                        "3. *(done; by P-C4)* Another change?\n\n"
                        "## Later\n\n4. Not a question of the section.\n")["questions"]
        self.assertEqual([(q["n"], q["tagged"], q["settled"]) for q in qs],
                         [(1, True, ["CX-D1", "CX-I2"]), (2, False, []), (3, True, ["P-C4"])])
        self.assertEqual(qs[0]["text"], "Which wrapped question?")


class InstructionFileTests(unittest.TestCase):
    """The agent instruction files: one real file and links to it (TC-D28)."""

    def setUp(self):
        from dq_design import agents, instructions
        self.agents, self.ins = agents, instructions
        self.root = tempfile.mkdtemp(prefix="dq-instr-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.by_name = {a.name: a for a in agents.AGENTS}

    def path(self, name):
        return os.path.join(self.root, name)

    def write(self, name, text):
        with open(self.path(name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    def read(self, name):
        with open(self.path(name), encoding="utf-8", newline="") as fh:
            return fh.read()

    def sync(self, installed=(), **kw):
        said = []
        kw.setdefault("allowed", lambda root: True)
        self.ins.sync(self.root, "design", [self.by_name[n] for n in installed], say=said.append, **kw)
        return said

    def recording_symlink(self, calls):
        def symlink(link, target):  # a stand-in that makes a pointer-sized file, so no test needs the privilege
            calls.append((os.path.basename(link), target))
            raise_for = getattr(self, "refuse", None)
            if raise_for:
                raise raise_for
            self.ins.write_pointer(link, target)
        return symlink

    def real_symlink_or_skip(self):
        probe = self.path("probe-link")
        try:
            os.symlink("probe-target", probe)
        except (OSError, NotImplementedError):
            self.skipTest("this platform refuses symbolic links")
        os.remove(probe)

    def test_tc_d28_the_agent_table_names_each_agents_file_and_gemini_names_no_caller(self):
        self.assertEqual({a.name: a.instructions for a in self.agents.AGENTS},
                         {"claude": "CLAUDE.md", "opencode": "AGENTS.md", "antigravity": "GEMINI.md", "pi": "AGENTS.md",
                          "gemini": "GEMINI.md"})
        gemini = self.by_name["gemini"]
        self.assertEqual((gemini.commands, gemini.env), (("gemini",), None))
        self.assertIsNone(self.agents.calling_agent({}))
        self.assertIsNone(self.agents.calling_agent({"GEMINI": "1"}))

    def test_tc_d28_with_no_file_the_section_goes_into_a_new_agents_md_and_a_second_run_changes_nothing(self):
        said = self.sync()
        self.assertEqual(sorted(os.listdir(self.root)), ["AGENTS.md"])
        text = self.read("AGENTS.md")
        self.assertEqual(text.count(self.ins.BEGIN), 1)
        self.assertIn("`design/README.md`", text)
        self.assertEqual(len(said), 1)
        self.assertIn("created AGENTS.md", said[0])
        before = {n: self.read(n) for n in os.listdir(self.root)}
        again = self.sync()
        self.assertEqual({n: self.read(n) for n in os.listdir(self.root)}, before)
        self.assertIn("kept AGENTS.md", again[0])

    def test_tc_d28_the_real_file_is_the_first_that_exists_and_its_own_text_is_never_changed(self):
        self.write("CLAUDE.md", "# My rules\n\nKeep this.")
        self.sync(["opencode"], symlink=self.recording_symlink([]))
        text = self.read("CLAUDE.md")
        self.assertTrue(text.startswith("# My rules\n\nKeep this.\n\n" + self.ins.BEGIN), text)
        self.assertNotIn(self.ins.BEGIN, self.read("AGENTS.md"))  # AGENTS.md is the link, not the real file
        self.assertEqual(self.ins.read_state(self.path("AGENTS.md")), (self.ins.POINTER, "CLAUDE.md"))
        # Text outside the markers survives a later run, and a section already there is not written twice.
        self.write("CLAUDE.md", "Top.\n\n" + self.ins.section("design") + "\nBottom.\n")
        self.sync(["opencode"], symlink=self.recording_symlink([]))
        self.assertEqual(self.read("CLAUDE.md"), "Top.\n\n" + self.ins.section("design") + "\nBottom.\n")

    def test_tc_d28_two_different_real_files_get_the_section_in_the_first_only(self):
        self.write("AGENTS.md", "agents text\n")
        self.write("CLAUDE.md", "claude text\n")
        said = self.sync(["claude"])
        self.assertIn(self.ins.BEGIN, self.read("AGENTS.md"))
        self.assertEqual(self.read("CLAUDE.md"), "claude text\n")
        merge = [m for m in said if "CLAUDE.md" in m]
        self.assertEqual(len(merge), 1)
        self.assertIn("separate real file", merge[0])
        self.assertIn("merge it into AGENTS.md and run init again", merge[0])

    def test_tc_d28_a_missing_name_for_an_installed_agent_becomes_a_symbolic_link(self):
        self.real_symlink_or_skip()
        said = self.sync(["claude", "gemini"])
        for name in ("CLAUDE.md", "GEMINI.md"):
            self.assertTrue(os.path.islink(self.path(name)), name)
            self.assertEqual(os.readlink(self.path(name)), "AGENTS.md")  # a relative target
            self.assertEqual(self.ins.read_state(self.path(name)), (self.ins.LINK, "AGENTS.md"))
        self.assertEqual(sum("linked" in m for m in said), 2)
        # A name that is already a link to the real file is left alone.
        again = self.sync(["claude", "gemini"])
        self.assertTrue(all(m.startswith("kept") for m in again), again)

    def test_tc_d28_a_name_nobody_asked_for_is_not_created_but_an_existing_one_is_linked(self):
        calls = []
        self.write("AGENTS.md", "real\n")
        self.sync([], symlink=self.recording_symlink(calls))
        self.assertEqual(calls, [])
        self.assertEqual(sorted(os.listdir(self.root)), ["AGENTS.md"])
        self.write("GEMINI.md", self.ins.pointer_text("AGENTS.md"))  # exists, as a link already
        self.assertEqual(self.sync([], symlink=self.recording_symlink(calls))[-1],
                         "kept GEMINI.md (already linked to AGENTS.md)")

    def test_tc_d28_a_refused_symbolic_link_falls_back_to_a_pointer_file(self):
        for refusal in (OSError(1314, "A required privilege is not held by the client"), PermissionError("no"),
                        NotImplementedError("no symlinks")):
            with self.subTest(refusal=type(refusal).__name__):
                shutil.rmtree(self.root)
                os.makedirs(self.root)
                self.refuse = refusal
                calls = []
                said = self.sync(["claude"], symlink=self.recording_symlink(calls))
                self.assertEqual(calls, [("CLAUDE.md", "AGENTS.md")])
                self.assertEqual(self.read("CLAUDE.md"), "The instructions for this project are in AGENTS.md.\n\n@AGENTS.md\n")
                self.assertEqual(self.ins.read_state(self.path("CLAUDE.md")), (self.ins.POINTER, "AGENTS.md"))
                note = [m for m in said if m.startswith("wrote CLAUDE.md")][0]
                for hint in ("pointer", "Developer Mode", "git config core.symlinks true", "delete CLAUDE.md"):
                    self.assertIn(hint, note)
                # The pointer counts as linked: a second run changes nothing and says it kept the file.
                self.assertEqual(self.sync(["claude"], symlink=self.recording_symlink([]))[-1],
                                 "kept CLAUDE.md (already linked to AGENTS.md)")
        self.refuse = None

    def test_tc_d28_git_core_symlinks_off_writes_the_pointer_without_trying_a_link(self):
        calls = []
        self.sync(["claude"], symlink=self.recording_symlink(calls), allowed=lambda root: False)
        self.assertEqual(calls, [])
        self.assertEqual(self.ins.read_state(self.path("CLAUDE.md")), (self.ins.POINTER, "AGENTS.md"))
        # symlinks_allowed reads the setting from git.
        repo = os.path.join(self.root, "repo")
        os.makedirs(repo)
        git(repo, "init", "-q")
        self.assertTrue(self.ins.symlinks_allowed(repo))
        git(repo, "config", "core.symlinks", "false")
        self.assertFalse(self.ins.symlinks_allowed(repo))

    def test_tc_d28_a_file_that_git_checked_out_in_place_of_a_link_counts_as_linked(self):
        self.write("AGENTS.md", "real\n")
        self.write("CLAUDE.md", "AGENTS.md")  # git writes the target path when it cannot make the link
        self.assertEqual(self.ins.read_state(self.path("CLAUDE.md")), (self.ins.CHECKOUT, "AGENTS.md"))
        said = self.sync(["claude"], symlink=self.recording_symlink([]))
        self.assertEqual(self.read("CLAUDE.md"), "AGENTS.md")  # never written through
        self.assertIn("kept CLAUDE.md (already linked to AGENTS.md)", said)
        # A checked-out link is not a real file, so it is never taken for the one that holds the section.
        self.assertIn(self.ins.BEGIN, self.read("AGENTS.md"))

    def test_tc_d28_a_link_to_somewhere_else_is_left_and_named(self):
        self.write("AGENTS.md", "real\n")
        self.write("CLAUDE.md", "GEMINI.md")
        self.write("GEMINI.md", "other real text\n")
        said = self.sync(["claude"], symlink=self.recording_symlink([]))
        self.assertIn("kept CLAUDE.md (it links to GEMINI.md)", said)

    def test_tc_d28_init_writes_the_section_and_links_and_a_second_run_changes_nothing(self):
        tools = ["claude", "gemini"]
        tmp = tempfile.mkdtemp(prefix="dq-tools-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home, bin_dir = os.path.join(tmp, "home"), os.path.join(tmp, "bin")
        os.makedirs(home)
        os.makedirs(bin_dir)
        for tool in tools:
            fake = os.path.join(bin_dir, tool + (".cmd" if os.name == "nt" else ""))
            with open(fake, "w") as fh:
                fh.write("")
            os.chmod(fake, 0o755)
        env = dict(PKG_ENV, PATH=bin_dir, HOME=home, USERPROFILE=home)
        repo = os.path.join(tmp, "repo")

        def snapshot():
            out = {}
            for base, _, files in os.walk(repo):
                for f in files:
                    full = os.path.join(base, f)
                    with open(full, "rb") as fh:
                        out[os.path.relpath(full, repo)] = (os.path.islink(full), fh.read())
            return out

        r = sh(tmp, PY, "-m", "dq_design", "init", "--yes", "--force-human", "--root", repo, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
            self.assertIn(self.ins.BEGIN, fh.read())
        for name in ("CLAUDE.md", "GEMINI.md"):
            self.assertNotEqual(self.ins.read_state(os.path.join(repo, name))[0], self.ins.REAL, name)
            self.assertTrue(any(name in line for line in r.stdout.splitlines()), r.stdout)
        first = snapshot()
        r = sh(tmp, PY, "-m", "dq_design", "init", "--yes", "--force-human", "--root", repo, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(snapshot(), first)


class SkillTests(unittest.TestCase):
    ROOT = os.path.dirname(HERE)

    @classmethod
    def setUpClass(cls):
        # A project with the default settings: this repository sets `commit_per_implementation_item` (TC-D106), which
        # drops the commit question from the implement guides, so the tests of that question must not read its file.
        cls.DEFAULT_ROOT = tempfile.mkdtemp(prefix="dq-skill-default-")
        cls.addClassCleanup(shutil.rmtree, cls.DEFAULT_ROOT, ignore_errors=True)
        with open(os.path.join(cls.DEFAULT_ROOT, "dq-design.toml"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("schema = 1\n")

    def test_tc_d8_skill_prints_guide_with_effective_project_settings(self):
        tmp = tempfile.mkdtemp(prefix="dq-skill-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        # No dq-design.toml and no git repo: still succeeds with the generic guide.
        r = sh(tmp, PY, "-m", "dq_design", "skill", "--root", tmp, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# dq-design: AI Usage Guide", r.stdout)
        self.assertNotIn("## Effective project settings", r.stdout)

        # With a custom dq-design.toml: prepends effective settings.
        with open(os.path.join(tmp, "dq-design.toml"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(
                'schema = 1\n\n'
                '[project]\nname = "sample"\ndocs = "mydocs"\n\n'
                '[approval]\nbypass_env = "SAMPLE_ALLOW_APPROVED_EDIT"\n\n'
                '[checks]\nmanual = false\n'
            )
        r = sh(tmp, PY, "-m", "dq_design", "skill", "--root", tmp, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("## Effective project settings", r.stdout)
        self.assertIn("`mydocs/`", r.stdout)
        self.assertIn("`SAMPLE_ALLOW_APPROVED_EDIT`", r.stdout)
        self.assertNotIn("Custom status words", r.stdout)  # TC-D81: the status words are fixed
        self.assertIn("Manual checks:** disabled", r.stdout)
        self.assertIn("# dq-design: AI Usage Guide", r.stdout)

        # --no-config suppresses the settings header.
        r = sh(tmp, PY, "-m", "dq_design", "skill", "--root", tmp, "--no-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("## Effective project settings", r.stdout)
        self.assertIn("# dq-design: AI Usage Guide", r.stdout)

    def test_tc_d27_readme_text_is_the_same_in_init_the_example_and_the_reference(self):
        from dq_design import cli as cli_mod

        def read(*parts):
            with open(os.path.join(self.ROOT, *parts), encoding="utf-8") as fh:
                return fh.read()

        self.assertIn(cli_mod.README_INTRO, cli_mod.INIT_README)
        self.assertIn(cli_mod.README_LAYER_TEXT, cli_mod.INIT_README)
        self.assertIn(cli_mod.README_INTRO, read("examples", "minimal", "design", "README.md"))
        for ref in (("src", "dq_design", "skill", "references", "readme-format.md"), ("docs", "readme-format.md")):
            text = read(*ref)
            self.assertIn(cli_mod.README_INTRO, text, ref)
            self.assertIn(cli_mod.README_LAYER_TEXT, text, ref)
        # The prose is ignored by the parser: the starter README still lists its one layer and subsystem.
        root = os.path.join(tempfile.mkdtemp(prefix="dq-init-"), "p")
        self.addCleanup(shutil.rmtree, os.path.dirname(root), ignore_errors=True)
        r = sh(self.ROOT, PY, "-m", "dq_design", "init", "--yes", "--force-human", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, "design", "README.md"), encoding="utf-8") as fh:
            self.assertIn(cli_mod.README_INTRO, fh.read())

    def test_tc_d25_guide_covers_what_projects_restate(self):
        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--no-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        guide = r.stdout
        self.assertIn("Start at `<docs>/README.md`, which names the layers and subsystems", guide)
        self.assertNotIn("Start at `<docs>/STATUS.md`", guide)
        self.assertIn("registered but not counted", guide)
        decisions = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", "decisions.md", env=PKG_ENV).stdout
        self.assertIn("Ask whether to commit the acceptance", decisions)  # moved to decisions.md (TC-D73)
        self.assertNotIn("Ask whether to commit the acceptance", guide)
        self.assertIn("never mark an implementation item `done` while a proposed decision stands behind it", guide)
        self.assertIn("dq-design ready --next --ai --target P-C19", guide)  # TC-D78 (1)
        self.assertIn("dq-design ready --help", guide)
        for dropped in ("--blocked", "--waiting", "--tracks", "grep -rnE", "small gap"):
            self.assertNotIn(dropped, guide)
        for name in ("migrate.md", "conventions.md"):
            ref = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", name, env=PKG_ENV).stdout
            self.assertNotIn("small, no behaviour change", ref)
        migrate = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", "migrate.md", env=PKG_ENV).stdout
        self.assertIn("map from the pre-migration ids", migrate)
        self.assertNotIn("design/STATUS.md`, `design/README.md", migrate)

    def test_tc_d35_a_design_gap_is_recorded_once(self):
        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--no-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("record **one** of these in `design.md`, never both", r.stdout)
        ref = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", "conventions.md", env=PKG_ENV).stdout
        self.assertIn("never both for the same gap", ref)
        rules = " ".join(ref.split("## Working rules for an implementer")[1].split())
        self.assertIn("record a proposed decision or an open question in `design.md`, never both", rules)
        self.assertNotIn("add a question", rules)

    def test_tc_d60_the_working_rules_name_build_strict(self):
        ref = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", "conventions.md", env=PKG_ENV).stdout
        rules = " ".join(ref.split("## Working rules for an implementer")[1].split())
        self.assertIn("Run `dq-design build --strict`", rules)
        self.assertNotIn("`dq-design --strict`", rules)

    def test_tc_d47_the_steps_and_the_commit_rule_are_stated_once(self):
        def run(orca, *args):
            r = self._skill_in(orca, *args, "--no-config")
            self.assertEqual(r.returncode, 0, r.stderr)
            return " ".join(r.stdout.split())

        guide = run(False, "--reference", "decisions.md")  # the steps moved to decisions.md (TC-D73)
        self.assertIn("only when the change is accepted without being implemented", guide)
        self.assertNotIn('also when the user said "implement" in the same turn', guide)
        for text in (run(False, "--implement"), run(False, "--implement", "--worktrees"),
                     run(True, "--implement", "--worktrees")):
            self.assertIn('Do steps 1 to 3 of "Taking on a change" in `decisions.md`', text)
            self.assertNotIn("put every open question to the user", text)
            self.assertIn("If the user's prompt explicitly says to commit, that is a yes: do not ask.", text)

    # TC-D73: the facts that decisions.md and init.md restate from conventions.md. Each must be in both.
    TC_D73_FACTS = {
        "decisions.md": ("`modifies XX-Dn`", "`modified by", "settles XX-Qn", "`; revised YYYY-MM-DD`", "`cites-superseded`",
                         "`## Questions to settle when accepted`", "Spawned", "Outcome", "Created", "Scope",
                         "`accepted`", "`open`", "`done`", "`*(done; by"),
        "init.md": ("`--yes`", "`--json`", "`--force-human`", "`[init]`", "`dq-design.local.toml`", "exits 2",
                    "`--agent-hooks`", "`--hooks`", ".githooks/pre-commit", "git config core.hooksPath .githooks",
                    "60 seconds", "`.gitignore`"),
    }

    def test_tc_d73_the_core_names_its_references_and_each_rule_is_in_its_reference(self):
        from dq_design import skill as skill_mod
        core = " ".join(sh(self.ROOT, PY, "-m", "dq_design", "skill", "--no-config", env=PKG_ENV).stdout.split())
        # Each reference is named in one line of the core that says when to load it.
        raw = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--no-config", env=PKG_ENV).stdout.splitlines()
        lines = [l for l in raw if l.startswith("- ") and "--reference" in l]
        for name in skill_mod.REFERENCES:
            named = [l for l in lines if "--reference %s`" % name in l]
            self.assertEqual(len(named), 1, name)
            self.assertRegex(named[0], r"^- (Before|For|To|When) ", name)
        # The rules the core never lets go are in the core itself; what the moved text carries is in its reference.
        for rule in ("**IDs are permanent.**", "**Only the user approves.**", "`DQ_DESIGN_ALLOW_APPROVED_EDIT`",
                     "never set the approval-guard bypass environment variable",
                     "Put the open questions of `init` to the user, never answer them yourself"):
            self.assertIn(rule, core)
        for moved in ("Ask whether to commit the acceptance", "Superseding a decision", "`modifies XX-Dn`",
                      "settles XX-Qn", "`; revised YYYY-MM-DD`", "A change records an idea"):
            self.assertNotIn(moved, core)
        decisions = " ".join(skill_mod.load_reference("decisions.md").split())
        for rule in ("When you supersede a decision, review every decision that cites it",
                     "When a new decision changes part of an approved one",
                     "When the user settles a question, add a decision",
                     "A change records an idea, not every piece of work", "## Taking on a change",
                     "Put every open question to the user, and wait", "Mark the change `done` last",
                     "only with the user's approval", "Only the user approves"):
            self.assertIn(rule, decisions)
        init = " ".join(skill_mod.load_reference("init.md").split())
        self.assertIn("Put those questions to the user, never answer them yourself", init)
        self.assertIn("A default is not an answer", init)
        for q in initq_mod.QUESTIONS:
            self.assertIn(q.option.split(" ")[0], init, q.id)
        self.assertNotIn("--no-hooks", core)

    def test_tc_d73_a_listed_fact_in_a_reference_is_the_one_in_conventions(self):
        from dq_design import skill as skill_mod
        with open(os.path.join(self.ROOT, "docs", "conventions.md"), encoding="utf-8") as fh:
            conventions = " ".join(fh.read().split())
        for name, facts in self.TC_D73_FACTS.items():
            ref = " ".join(skill_mod.load_reference(name).split())
            for fact in facts:
                self.assertIn(fact, ref, "%s lost %s" % (name, fact))
                self.assertIn(fact, conventions, "%s states %s, conventions.md does not" % (name, fact))
        # The init options are the ones conventions.md lists, and the bypass variable has the same name.
        for q in initq_mod.QUESTIONS:
            self.assertIn(q.option.split(" ")[0], conventions, q.id)
        for name in ("decisions.md", "init.md"):
            self.assertNotIn("DQ_DESIGN_ALLOW_APPROVED_EDIT", skill_mod.load_reference(name))

    def test_tc_d36_skill_implement_serves_the_workflow(self):
        def run(*args):
            r = sh(self.ROOT, PY, "-m", "dq_design", "skill", *args, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout

        title = "# dq-design: implementing a change or a goal"
        text = run("--implement", "--root", self.DEFAULT_ROOT)
        self.assertTrue(text.startswith("**dq-design version:**"))
        self.assertIn("## Effective project settings", text)
        self.assertNotIn("## Effective project settings", run("--implement", "--no-config"))
        flat = " ".join(text.split())
        for rule in (title, "before any code", "Ask the user once whether to commit after each item",
                     "propose one commit message at the end", "ready --ai --target <id>", "Give the task to a subagent",
                     "build --strict", "not a full code review",
                     "If a commit fails", "only when you have no subagents",
                     "changes behaviour, an interface or a file format", "`Blocked By`",
                     "give it to a new subagent", "is part of the item", "returns the observation",
                     "research topic", "Only the user marks a goal `done`"):
            self.assertIn(rule, flat)
        # It is not a reference: neither the list nor --full has it.
        self.assertNotIn("implement", [ln for ln in run("--references").splitlines() if not ln.startswith(" ")])
        self.assertNotIn(title, run("--full", "--root", self.ROOT))
        # The guide and the stubs only say when to run it.
        guide = run("--no-config")
        self.assertIn("**Implement a change or a goal:** run `dq-design skill --implement`", guide)
        self.assertNotIn("build --strict --target <change id>", guide)
        for rel in (("src", "dq_design", "skill"), ("skills", "dq-design"), (".agents", "skills", "dq-design"),
                    (".claude", "skills", "dq-design")):
            with open(os.path.join(self.ROOT, *rel, "SKILL.md"), encoding="utf-8") as fh:
                self.assertIn("DQ_DESIGN skill --implement", fh.read(), rel)

    def _skill_in(self, orca, *args):
        """Run `skill` with the `ORCA_*` variables set or removed, so the result does not depend on where it runs."""
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("ORCA_")}
        env.update(PKG_ENV)
        if orca:
            env["ORCA_WORKTREE_ID"] = "x"
        return subprocess.run([PY, "-m", "dq_design", "skill", *args], cwd=self.ROOT, capture_output=True, text=True,
                              encoding="utf-8", env=env)

    def _worktree_run(self, orca, root=None):
        r = self._skill_in(orca, "--implement", "--worktrees", "--root", root or self.DEFAULT_ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("{{", r.stdout)
        return r.stdout

    def test_tc_d63_implement_guides_say_how_to_record_changes(self):
        plain = self._skill_in(False, "--implement", "--root", self.DEFAULT_ROOT)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        for worktrees, text in ((False, plain.stdout), (True, self._worktree_run(False))):
            flat = " ".join(text.split())
            for phrase in ("it is a gap", "never a change", "searches the open changes for one with the same cause",
                           "`[tracked: <change id>]`"):
                self.assertIn(phrase, flat, (worktrees, phrase))

    def test_tc_d94_implement_guides_return_observations_and_the_parent_asks(self):
        plain = self._skill_in(False, "--implement", "--root", self.DEFAULT_ROOT)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        for worktrees, text in ((False, plain.stdout), (True, self._worktree_run(False))):
            flat = " ".join(text.split())
            for phrase in ("stops the run at once for the rest, as for a gap", "Only the user decides on a change",
                           "one line saying what was seen, where and during which item"):
                self.assertIn(phrase, flat, (worktrees, phrase))
            for old in ("has recorded 3 changes", "is recorded as an `open` change", "any changes it recorded",
                        "before recording one, and to add each change it records"):
                self.assertNotIn(old, flat, (worktrees, old))

    def test_tc_d95_implement_guides_hand_every_item_over_and_print_status_lines(self):
        plain = self._skill_in(False, "--implement", "--root", self.DEFAULT_ROOT)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        flat = " ".join(plain.stdout.split())
        for phrase in ("Implementing <change id>: <summary>",
                       "Implementing goal <goal id>: <summary>",
                       "Handing off <item id> to a subagent: <summary>",
                       "`Desc:` text of the `Summary:` line", "and its title when it has none",
                       "## A change stays in the parent", "Do everything about a change yourself",
                       "closing it with an `Outcome:`", "done entirely by you"):
            self.assertIn(phrase, flat, phrase)
        self.assertIn("tem yourself, with the same rules", flat)  # the no-subagents fallback
        # No case where the parent does the item itself because the target needs only one.
        self.assertNotIn("needs only one item", flat)
        self.assertIn("every item, however many remain", flat)
        self.assertIn("only when you have no subagents", flat)
        # The worktrees guide has no hand-off line and no item-by-item cycle: its child runs its own `start-work` (TC-D125).
        wt = " ".join(self._worktree_run(False).split())
        for gone in ("Handing off <item id>", "to a child:", "Every item gets its own child worktree",
                     "Where you cannot start a child", "## Status lines", "## A change stays in the parent"):
            self.assertNotIn(gone, wt, gone)

    def test_tc_d97_both_guides_run_start_work_and_end_work_and_drop_the_hand_written_sections(self):
        plain = self._skill_in(False, "--implement", "--root", self.DEFAULT_ROOT)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        run_heading = "## The run: start-work, do what it prints, repeat"
        flat = " ".join(plain.stdout.split())
        for phrase in (run_heading, "`dq-design start-work <target id>`", "run `dq-design start-work` with no id",
                       "run `dq-design end-work`", "`dq-design end-work --abort`", "`--restart`",
                       "Only you** run `start-work` and `end-work`", "`dq-design state` and `dq-design notify` stay",
                       "`dq-design claim <id>` and `dq-design release <id>` stay as the lower-level commands"):
            self.assertIn(phrase, flat, phrase)
        wt = " ".join(self._worktree_run(False).split())
        for gone in ("## Claiming what you work on", "## Recording what you work on", "## What to tell the subagent",
                     "## What to tell the child", "Recording what you work on", "What to tell the"):
            self.assertNotIn(gone, flat, gone)
            self.assertNotIn(gone, wt, gone)
        # In the worktrees guide the child runs the commands, not the parent (TC-D125).
        self.assertNotIn(run_heading, wt)
        self.assertIn("You run neither `start-work` nor `end-work`", wt)

    def test_tc_d97_the_guides_say_the_tool_prints_the_status_lines_with_the_progress_prefix(self):
        plain = self._skill_in(False, "--implement", "--root", self.DEFAULT_ROOT)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        flat = " ".join(plain.stdout.split())
        self.assertIn("`start-work` prints an instruction, then the status as one fenced `text` block of three lines", flat)
        self.assertIn("report the block exactly, as the text of your next message and before any tool call", flat)
        self.assertIn("`<change id> stands at <n> of <m> items done. Handing off <item id> to a subagent: <summary>`", flat)
        self.assertIn("with `m` the items the change spawned and `n` those that are `done`, counted per change, "
                      "also inside a goal", flat)
        self.assertIn("Give the task to a subagent", flat)
        self.assertIn("`dq-design end-work`", flat)

    def test_tc_d97_the_guides_name_claim_and_release_only_when_claims_are_on(self):
        from dq_design import skill
        cfg_off = config.load_text(self.OFF_CLAIMS, "t")
        for worktrees in (False, True):
            text = skill.render_implement(cfg_off, worktrees=worktrees)
            self.assertNotIn("claim", text.lower(), worktrees)
            self.assertIn("`start-work`", text)

    OFF_CLAIMS = "schema = 1\n[claims]\nenabled = false\n"

    def test_tc_d125_skill_implement_worktrees_serves_the_variant(self):
        for orca in (False, True):
            text = self._worktree_run(orca)
            self.assertTrue(text.startswith("**dq-design version:**"))
            self.assertIn("## Effective project settings", text)
            flat = " ".join(text.split())
            for step in ("# dq-design: implementing with worktrees", "before any code", "what `git status` shows",
                         "git merge <branch>", "build --strict", "not a full code review",
                         "If a commit", "Only the user marks a goal `done`",
                         "git branch -d", "changes behaviour, an interface or a file format",
                         "a new child in that same worktree", "one line saying what was seen"):
                self.assertIn(step, flat, orca)
            # The old item-by-item cycle is gone (TC-D125 supersedes TC-D39, TC-D43, TC-D44, TC-D45 and TC-D46).
            for old in ("`todo` implementation item", "## 3. Implement, one item at a time", "**never to commit",
                        "ready --order", "run in parallel", "after that one is merged", "Wait** until every child",
                        "Ask the user to review", "Remove no worktree or branch before", "give it to a new subagent",
                        "Every item gets its own child worktree", "needs the user's permission to commit",
                        "the run does not start", "before each child worktree", "Handing off"):
                self.assertNotIn(old, flat, (orca, old))
        # The reach-the-user and design-settling sections are the plain run's text.
        plain = self._skill_in(False, "--implement", "--root", self.DEFAULT_ROOT).stdout
        settle = plain[plain.index("## 1. Settle the design before any code"):plain.index("## 2.")]
        self.assertIn(settle, self._worktree_run(False))
        r = self._skill_in(False, "--worktrees")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--worktrees needs --implement", r.stderr)

    def test_tc_d125_orca_instructions_only_under_orca(self):
        with_orca = self._worktree_run(True)
        for text in ("ORCA orchestration worker-start", "--spec-file", "ORCA orchestration ask",
                     "ORCA orchestration reply", "Never poll", "ORCA worktree rm", "`worker_done`", "--name <worktree name>",
                     "exact selector", "never `active`"):
            self.assertIn(text, with_orca)
        self.assertNotIn("git worktree add", with_orca)
        without = self._worktree_run(False)
        self.assertNotIn("ORCA", without)
        self.assertNotIn("Orca", without)
        # The plain run is the same in both places.
        self.assertEqual(self._skill_in(False, "--implement").stdout, self._skill_in(True, "--implement").stdout)

    def test_tc_d49_the_guide_says_how_to_revise_after_a_supersession(self):
        r = self._skill_in(False, "--reference", "decisions.md")  # moved to decisions.md (TC-D73)
        self.assertEqual(r.returncode, 0, r.stderr)
        for rule in ("review every decision that cites it", "depend on it without citing it",
                     "is superseded too", "only with the user's approval", "says which one that supersedes",
                     "; revised YYYY-MM-DD"):
            self.assertIn(rule, r.stdout)

    def test_tc_d48_the_parent_renumbers_clashing_records(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            for rule in ("not a conflict to ask the user about: renumber it",
                         "The record already on your branch keeps its id", "every reference that branch added",
                         "An id that was on your branch before the run never changes",
                         "List the records you renumbered"):
                self.assertIn(rule, flat, orca)
            self.assertNotIn("that is a design conflict too", flat, orca)

    def test_tc_d51_a_child_sets_up_its_worktree_first(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            self.assertIn("run `dq-design worktree-setup --child` in it before anything else", flat, orca)
            self.assertIn("then run `dq-design skill --implement` and follow it", flat, orca)
            self.assertLess(flat.index("worktree-setup --child"), flat.index("then run `dq-design skill --implement`"))
            self.assertNotIn("What to tell the child", flat, orca)

    def test_tc_d58_worktree_run_suppresses_end_of_turn_hooks(self):
        non_orca = " ".join(self._worktree_run(False).split())
        orca = " ".join(self._worktree_run(True).split())
        self.assertNotIn("notify --skip-end", non_orca)
        self.assertIn("**Wait:** run `dq-design notify --skip-end`, then end your turn", orca)
        self.assertIn("run `dq-design notify --skip-end`, and end your turn", orca)

    def test_tc_d56_both_runs_say_how_to_reach_the_user(self):
        # A folder with no agent hooks, as this repository has them installed since 7e916c0 (TC-D70 has the other case).
        with tempfile.TemporaryDirectory() as bare:
            texts = [self._skill_in(False, "--implement", "--root", bare).stdout,
                     self._worktree_run(False, bare), self._worktree_run(True, bare)]
        for text in texts:
            flat = " ".join(text.split())
            # With no agent hooks the "With no hook" bullet stays.
            for rule in ("**Name the id** in every question to the user",
                         "**With no hook,** before you ask", '--id <id> --kind question --delay 60 --key <key>` in the background',
                         "`dq-design notify --cancel <key>` in the same project root",
                         "**When the run finishes or stops,**", "at once, with hooks or without",
                         "Only the parent notifies"):
                self.assertIn(rule, flat)
            self.assertNotIn("Look for hooks", flat)
            self.assertNotIn(".opencode/plugins/dq-design-notify.js", flat)

    def test_tc_d61_antigravity_implement_notes_notify_sandbox(self):
        agent_vars = {a.env for a in agents_mod_tests.AGENTS if a.env} | {agents_mod_tests.SHARED_VARIABLE}

        def run_skill(extra_env, *args):
            env = {k: v for k, v in os.environ.items()
                   if k not in agent_vars and not k.upper().startswith("ORCA_")}
            env.update(PKG_ENV)
            env.update(extra_env)
            r = subprocess.run([PY, "-m", "dq_design", "skill", *args], cwd=self.ROOT, capture_output=True, text=True,
                               encoding="utf-8", env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout

        expected_note = (
            "Under Antigravity, `dq-design notify` needs outbound network access; "
            "if the command sandbox blocks it, retry outside the sandbox, and carry on only if the send still fails."
        )
        # Under Antigravity (via ANTIGRAVITY_AGENT or AI_AGENT=antigravity), both plain and worktree runs include it.
        for ag_env in ({"ANTIGRAVITY_AGENT": "1"}, {"AI_AGENT": "antigravity"}):
            for extra_args, orca_env in (
                (("--implement", "--no-config"), {}),
                (("--implement", "--worktrees", "--no-config"), {}),
                (("--implement", "--worktrees", "--no-config"), {"ORCA_WORKTREE_ID": "x"}),
            ):
                flat = " ".join(run_skill({**ag_env, **orca_env}, *extra_args).split())
                self.assertIn(expected_note, flat, (ag_env, extra_args, orca_env))
                self.assertNotIn("If it fails, carry on.", flat, (ag_env, extra_args, orca_env))
        # Non-Antigravity callers (no agent, other agents, or ANTIGRAVITY_AGENT=0) keep the original wording.
        for other_env in ({}, {"CLAUDECODE": "1"}, {"OPENCODE": "1"}, {"PI_CODING_AGENT": "1"},
                          {"ANTIGRAVITY_AGENT": "0"}):
            for extra_args in (("--implement", "--no-config"), ("--implement", "--worktrees", "--no-config")):
                flat = " ".join(run_skill(other_env, *extra_args).split())
                self.assertIn("If it fails, carry on.", flat, (other_env, extra_args))
                self.assertNotIn("Under Antigravity", flat, (other_env, extra_args))
                self.assertNotIn("command sandbox", flat, (other_env, extra_args))

    def test_tc_d125_the_target_may_be_items(self):
        flat = " ".join(self._worktree_run(False).split())
        self.assertIn("one or several implementation items, or, when the user names none, the items that are ready", flat)

    def test_tc_d125_one_worktree_for_the_set_of_ids_named_for_the_first(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            for rule in ("**One worktree.** Make one worktree and branch for the whole set of ids, named for the first id",
                         "unless the user names another", "ask the user whether to resume it or pick another name",
                         "A second set of ids is a second run, with its own worktree",
                         "You run neither `start-work` nor `end-work`"):
                self.assertIn(rule, flat, (orca, rule))

    def test_tc_d125_the_child_runs_setup_then_the_implement_guide_and_its_own_start_work(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            for rule in ("an agent of the same kind as you", "Run `dq-design start-work <first id> --commit <yes or no>` "
                         "as the first `start-work`", "run `start-work` and `end-work` for one after the other",
                         "return the report of `end-work`", "Never merge, and touch no other worktree",
                         "Put a question for the user to the parent, naming the id"):
                self.assertIn(rule, flat, (orca, rule))

    def test_tc_d125_the_parent_commits_the_design_and_passes_the_answer_about_committing(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            for rule in ("**Commit the settled design** first: a new worktree holds only committed work",
                         "`yes`: commit before and after each item", "`no`: make no commit between items",
                         "make one commit, and at a gap stop with the work staged and uncommitted"):
                self.assertIn(rule, flat, (orca, rule))
        # The setting decides whether the parent asks; `no` is a valid answer either way (the permission rule is gone).
        off, on = self.repo_setting(False), self.repo_setting(True)
        asks = " ".join(cli(off, "skill", "--implement", "--worktrees", "--root", off).stdout.split())
        self.assertIn("Ask the user once whether to commit", asks)
        self.assertNotIn("commit_per_implementation_item", asks)
        sets = " ".join(cli(on, "skill", "--implement", "--worktrees", "--root", on).stdout.split())
        self.assertIn("you do not ask: the answer is `yes`, unless the user's prompt says not to commit, which makes it "
                      "`no`", sets)
        self.assertNotIn("Ask the user once whether to commit", sets)
        for flat in (asks, sets):
            for gone in ("needs the user's permission to commit", "the run does not start", "run `dq-design end-work --abort`",
                         "--squash", "before each child worktree"):
                self.assertNotIn(gone, flat)

    def repo_setting(self, on):
        """A project root whose settings file has `[work] commit_per_implementation_item` on or off."""
        root = tempfile.mkdtemp(prefix="dq-wt-")
        self.addCleanup(shutil.rmtree, root, True)
        write(os.path.join(root, "dq-design.toml"),
              "schema = 1\n[work]\ncommit_per_implementation_item = %s\n" % ("true" if on else "false"))
        return root

    def test_tc_d125_the_parent_merges_into_a_clean_tree_and_checks_before_it_cleans_up(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            for rule in ("**Merge only into a clean tree.** If your working tree is not clean, ask the user",
                         "run `git merge <branch>`", "Regenerate the generated files that conflict",
                         "stop, keep the worktree and ask the user",
                         "`dq-design build --strict` and the project's full build with its tests are clean on the merged "
                         "tree", "If the check is not clean, stop and keep the worktree",
                         "Delete the worktree by its exact selector, never `active`, and then its branch with "
                         "`git branch -d <branch>`, also when the child was started by hand",
                         "run `dq-design release <id>` for each id the run was to implement"):
                self.assertIn(rule, flat, (orca, rule))
        # The release of the claims is named only when claims are on.
        cfg_off = config.load_text(self.OFF_CLAIMS, "t")
        from dq_design import skill
        self.assertNotIn("release", skill.render_implement(cfg_off, worktrees=True, environ={}))

    def test_tc_d125_a_gap_keeps_the_worktree_and_a_new_child_resumes_in_it(self):
        for orca in (False, True):
            flat = " ".join(self._worktree_run(orca).split())
            for rule in ("Do not merge the branch, and keep its worktree",
                         "a new child in that same worktree records the answers, unblocks the item and starts the run again"):
                self.assertIn(rule, flat, (orca, rule))

    def test_tc_d125_without_orca_git_makes_the_worktree_and_the_user_starts_the_session(self):
        flat = " ".join(self._worktree_run(False).split())
        for rule in ("git worktree add -b <branch> <folder> HEAD", "Start the child by hand",
                     "Tell the user the command that starts one", "wait for the user to say that the child has finished",
                     "git worktree remove <folder>", "git branch -d <branch>"):
            self.assertIn(rule, flat, rule)
        for old in ("Give** it to a subagent", "do the items in the worktrees yourself"):
            self.assertNotIn(old, flat)

    def test_tc_d125_the_stub_names_the_worktree_guide_wherever_it_is_installed(self):
        from dq_design import skill
        stub = " ".join(skill.load_stub().split())
        self.assertIn("To implement with git worktrees, run `dq-design skill --implement --worktrees` and follow it.", stub)
        self.assertIn("DQ_DESIGN skill --implement --worktrees", stub)
        self.assertNotIn("Orca", stub)

    def test_tc_d125_the_start_work_task_has_no_worktree_wording(self):
        # The child runs the plain guide and its own `start-work` (TC-D125), so the task it prints for a subagent is the
        # same whether or not the session loaded the worktrees guide.
        from dq_design import workrun
        self.assertFalse(hasattr(workrun.Run, "worktrees"))

    def _skill_ref(self, *args):
        return sh(self.ROOT, PY, "-m", "dq_design", "skill", *args, env=PKG_ENV)

    def test_tc_d74_a_prefix_prints_one_section_with_its_subsections(self):
        with open(os.path.join(self.ROOT, "src", "dq_design", "skill", "references", "decisions.md"),
                  encoding="utf-8") as fh:
            whole = fh.read()
        self.assertIn("{{if.ids}}\n", whole)  # TC-D112: the file holds a marker, so the output is the rendered text
        whole = whole.replace("{{if.ids}}\n", "")
        r = self._skill_ref("--reference", "decisions.md", "--section", "superseding")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("## Superseding a decision\n"))
        self.assertNotIn("## Modifying part of a decision", r.stdout)
        self.assertIn(r.stdout.rstrip("\n"), whole)
        # The top heading holds the whole file, subsections included.
        r = self._skill_ref("--reference", "decisions", "--section", "Decisions, questions")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.rstrip("\n"), whole.rstrip("\n"))

    def test_tc_d74_no_match_or_several_print_the_headings_and_exit_2(self):
        for prefix in ("no such heading", "s"):  # none; and `Superseding` and `Settling` both start with s
            r = self._skill_ref("--reference", "decisions.md", "--section", prefix)
            self.assertEqual(r.returncode, 2, prefix)
            self.assertIn("## Superseding a decision", r.stdout)
            self.assertIn("## Settling a question", r.stdout)
            self.assertNotIn("review every decision that cites it", r.stdout)
        r = self._skill_ref("--section", "x")
        self.assertEqual(r.returncode, 2)

    def test_tc_d74_a_heading_inside_a_fenced_block_is_not_a_heading(self):
        from dq_design import skill
        text = "# One\n\n```text\n# not a heading\n```\n\n~~~\n## nor this\n~~~\n\n## Two\n\nbody\n\n# Three\n"
        self.assertEqual([h[1] for h in skill.reference_headings(text)], ["One", "Two", "Three"])
        self.assertIsNone(skill.reference_section(text, "not"))
        self.assertEqual(skill.reference_section(text, "one"), "# One\n\n```text\n# not a heading\n```\n\n~~~\n## nor "
                                                                "this\n~~~\n\n## Two\n\nbody\n")
        self.assertEqual(skill.reference_section(text, "two"), "## Two\n\nbody\n")

    def test_tc_d74_references_lists_the_headings_of_each_file(self):
        r = self._skill_ref("--references")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        i = lines.index("decisions.md")
        self.assertEqual(lines[i + 1], "  # Decisions, questions and changes: the procedures")
        self.assertIn("    ## Taking on a change", lines)

    def test_tc_d8_skill_references_and_full(self):
        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--references", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([ln for ln in r.stdout.splitlines() if not ln.startswith(" ")],
                         ["conventions.md", "model-files.md", "readme-format.md", "migrate.md", "decisions.md",
                          "init.md"])  # TC-D74: the headings of each file are indented under its name

        with open(os.path.join(self.ROOT, "docs", "conventions.md"), encoding="utf-8") as fh:
            conventions = fh.read()
        for arg in ("conventions.md", "conventions", "references/conventions.md"):
            r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", arg, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout, conventions)

        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", "no-such-doc", env=PKG_ENV)
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown reference", r.stderr)

        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--root", self.ROOT, "--full", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# dq-design: AI Usage Guide", r.stdout)
        self.assertIn("# The conventions dq-design checks", r.stdout)
        self.assertIn("# The files the model is read from", r.stdout)
        self.assertIn("# The docs README: layers, subsystems and the diagram", r.stdout)

    def bundled_texts(self, cfg, root):
        """Every bundled text rendered for `cfg`: name -> text (TC-D79)."""
        from dq_design import skill as skill_mod
        texts = {"guide": skill_mod.render_guide(cfg, root), "implement": skill_mod.render_implement(cfg, root),
                 "stub": skill_mod.render_stub(root)}
        for orca in ({}, {"ORCA_X": "1"}):  # the git rules and the Orca rules of the worktree variant
            texts["worktrees" + ("-orca" if orca else "")] = skill_mod.render_implement(cfg, root, True, environ=orca)
        for agent in ("claude", "opencode", "antigravity", "codex"):  # the sentences that depend on the calling agent
            texts["implement-" + agent] = skill_mod.render_implement(cfg, root, environ={agents_mod_tests.SHARED_VARIABLE: agent})
        for name in skill_mod.list_references():
            texts[name] = skill_mod.render_reference(name, cfg, root)
        return texts

    TAG_RE = re.compile(r"\*\(([^)\n]*)\)\*")

    @staticmethod
    def _concrete_tag(tag):
        """A tag as the text shows it, with its placeholders replaced by ids and values the grammar reads."""
        tag = tag.replace("example-", "")
        tag = re.sub(r"XX-([DQRI])[nm]\b", lambda m: "PC-%s1" % m.group(1), tag)
        tag = re.sub(r"<id>-<slug>", "PC-R1-ports", tag)
        tag = re.sub(r"<file>", "ports", tag)
        tag = re.sub(r"<(?:decision )?ids?>", "PC-D1", tag)
        return tag.replace("P-Cnn", "P-C12").replace("YYYY-MM-DD", "2026-12-03")

    def _item_tags(self, text):
        """The tags of the text that are an item's: not the numbered question of a change, and not one that names
        an id in backticks (a change's question may name an implementation item, which an item's tag may not)."""
        out = []
        for ln in text.splitlines():
            if re.match(r"\s*\d+\.\s", ln) or "`" in ln.replace("`*(", "").replace(")*`", ""):
                continue
            out.extend(self.TAG_RE.findall(ln))
        return out

    def _item_tags_with_ticks(self, text):
        """The tags shown in code spans (`*(done; by XX-Dn)*`), whole in one span."""
        return re.findall(r"`\*\(([^)\n`]*)\)\*`", text)

    def _read_as_item(self, tag):
        from dq_design import tag_grammar
        tag = self._concrete_tag(tag)
        return [k for k in "DQR" if isinstance(tag_grammar.read_item_line("- **PC-%s1** *(%s)* text" % (k, tag)),
                                                 tag_grammar.ItemTag)]

    def test_tc_d90_every_tag_the_bundled_text_shows_is_read_by_the_grammar(self):
        """TC-D90 (2): the guide, the references, the manual and the starter tree show only tags the grammar reads."""
        from dq_design import cli, config as config_mod, measure
        texts = dict(self.bundled_texts(None, self.ROOT))
        for name in ("conventions.md", "model-files.md", "readme-format.md"):
            with open(os.path.join(self.ROOT, "docs", name), encoding="utf-8") as fh:
                texts["docs/" + name] = fh.read()
        texts["init design"] = cli.INIT_DESIGN.format(sub_name="Sub", prefix="PC")
        texts["measure fixture"] = "\n".join(measure.FIXTURE_FILES.values()).replace("%P", "PC")
        seen = 0
        for name, text in texts.items():
            tags = [t for t in self._item_tags_with_ticks(text) if not re.match(r"done; by .*(?:XX-In|PC-I)", t)]
            tags += self._item_tags(text)
            for tag in tags:
                if re.match(r"(?:open|settled by|folded into|done:)", tag) or re.match(r"approved \d", tag):
                    continue  # the old spellings, named so that a project can find them (see the rejection test)
                if tag.startswith("word;") or "..." in tag:
                    continue  # the shape of the line, with its parts named, not a tag
                seen += 1
                self.assertTrue(self._read_as_item(tag), "%s shows a tag the grammar does not read: *(%s)*" % (name, tag))
        self.assertGreater(seen, 60)

    def test_tc_d90_the_old_spellings_the_text_names_are_rejected(self):
        from dq_design import tag_grammar
        old = ["open", "open proposed by PC-D1", "settled by PC-D1", "folded into PC-Q2", "superseded by PC-D2",
               "approved 2026-12-03", "done: research/PC-R1-ports.md", "deferred until PC-I1", "approved; extends PC-D1"]
        for tag in old:
            kind = "Q" if tag.split(" ")[0] in ("open", "settled", "folded") else "D"
            if tag.startswith("done:"):
                kind = "R"
            got = tag_grammar.read_item_line("- **PC-%s1** *(%s)* text" % (kind, tag))
            self.assertIsInstance(got, tag_grammar.Malformed, tag)
            self.assertEqual(got.rule, "tag-malformed", tag)

    def test_tc_d90_the_text_names_the_grammar_and_the_way_for_a_consumer(self):
        """TC-D90 (1): the words, the clauses, the line shape, `approved` without a date and the migration."""
        from dq_design import config as config_mod
        for cfg in (None, config_mod.default_config(), config_mod.load_text(VARIANT_TOML, "variant")):
            texts = self.bundled_texts(cfg, self.ROOT)
            conv = texts["conventions.md"]
            for word in sorted({w for words in config_mod.TAG_WORDS.values() for w in words}):
                self.assertIn("*(%s" % word, conv, word)
            for clause in ("by", "proposed by", "findings", "settles", "modifies", "modified by", "supersedes",
                           "revised", "see"):
                self.assertRegex(conv, r"\| `%s` \|" % clause)
            for text in ("- **XX-Dn** *(word; clause; clause)* The text.", "tag-malformed", "item-line-malformed",
                         "`approved` has no date", "`dq-design migrate tags`", "`dq-design migrate tags --write`",
                         "`dq-design build --strict`", "`\"format\"`"):
                self.assertIn(text, conv, text)
            self.assertIn("A question is done by a decision", conv)
            self.assertNotIn("| `approved-undated-new`", conv)
            self.assertNotIn("| `approved-date-invalid`", conv)
            self.assertIn("`approved-date-invalid` and `approved-undated-new` are gone", conv)
            migrate = texts["migrate.md"]
            for step in ("Upgrade", "dq-design migrate tags`", "Read the diff", "--write", "dq-design build --strict", "Commit"):
                self.assertIn(step, migrate, step)
            guide = texts["guide"]
            self.assertIn("`*(todo)*`; a question is done by a decision", guide)
            self.assertIn("`*(approved)*`", guide)
            self.assertNotIn("*(open)*", guide)
            self.assertNotIn("settled by", guide)
            self.assertNotIn("approved DATE", guide)
            self.assertIn("`done; by XX-Dn`", guide)
            self.assertIn("migrate tags", guide)
            self.assertIn("*(done; by XX-Dn)*", texts["decisions.md"])
            for name in ("implement", "worktrees", "worktrees-orca", "decisions.md", "init.md", "readme-format.md"):
                for old in ("*(open)*", "*(settled by", "*(approved 2"):
                    self.assertNotIn(old, texts[name], name)

    def test_tc_d79_every_bundled_text_renders_with_nothing_left_over(self):
        from dq_design import config as config_mod
        for cfg in (None, config_mod.default_config(), config_mod.load(self.ROOT)):
            for name, text in self.bundled_texts(cfg, self.ROOT).items():
                # conventions.md shows the syntax itself, in code spans written with the literal `{{{{`
                text = "\n".join(ln for ln in text.splitlines() if "`{{" not in ln)
                self.assertNotIn("{{", text, name)
                self.assertNotIn("}}", text, name)

    def test_tc_d79_no_default_setting_survives_in_a_project_with_other_settings(self):
        """The text names the docs folder, the README, the changes folder, the bypass variable, the manual folder and
        the covers keyword through placeholders, so a project that sets them differently never reads the defaults."""
        from dq_design import config as config_mod
        cfg = config_mod.load_text(VARIANT_TOML, "variant")
        defaults = {"docs folder": r"(?<![\w/])design/", "changes folder": r"(?<![\w/])design/changes",
                    "bypass variable": r"DQ_DESIGN_ALLOW_APPROVED_EDIT", "manual folder": r"(?<![\w/])manual/",
                    "covers keyword": r"<!--\s*covers:"}
        mine = {"docs folder": "notes/", "changes folder": "notes/requests/", "bypass variable": "ACME_ALLOW_EDIT",
                "manual folder": "guides/", "covers keyword": "applies-to:"}
        seen = set()
        for name, text in self.bundled_texts(cfg, self.ROOT).items():
            for what, pattern in defaults.items():
                for m in re.finditer(pattern, text):
                    line = text[text.rfind("\n", 0, m.start()) + 1:text.find("\n", m.end())]
                    # the one path that is not a setting: the example project of this repository
                    self.assertIn("examples/minimal/", line, "%s: the default %s survives in: %s" % (name, what, line))
                if mine[what] in text:
                    seen.add(what)
        self.assertEqual(seen, set(defaults), "the variant's own values never appear")

    def test_tc_d79_the_renderer_is_strict(self):
        from dq_design.skill import render as render_mod
        values = {"setting.docs": "notes", "text.empty": "", "text.line": "one"}
        render = lambda text, **more: render_mod.render(text, values, **more)
        self.assertEqual(render("a `{{setting.docs}}/x`"), "a `notes/x`")
        self.assertEqual(render("write {{{{ for it"), "write {{ for it")
        for bad in ("{{setting.nope}}", "{{nokind.docs}}", "a stray {{ here", "{{docs}}", "{{text.line", "{{shared.Missing}}\n"):
            with self.assertRaises(render_mod.RenderError, msg=bad):
                render(bad)
        # an empty value on a line of its own takes the line and one blank line after it; inline it leaves nothing
        self.assertEqual(render("a\n\n{{text.empty}}\n\nb\n"), "a\n\nb\n")
        self.assertEqual(render("a\n{{text.empty}}\n{{text.line}}\nb\n"), "a\none\nb\n")
        self.assertEqual(render("x{{text.empty}}y"), "xy")
        # a shared section is rendered in turn, and a condition keeps or drops the bullet under it
        sections = {"One": "## One\n\nsee {{setting.docs}}\n"}
        self.assertEqual(render("{{shared.One}}\n\nend\n", sections=sections), "## One\n\nsee notes\n\nend\n")
        text = "{{if.flag}}\n- a\n  more\nafter\n"
        self.assertEqual(render(text, conditions={"flag": True}), "- a\n  more\nafter\n")
        self.assertEqual(render(text, conditions={"flag": False}), "after\n")
        with self.assertRaises(render_mod.RenderError):
            render(text)  # no such condition

    def test_tc_d79_show_config_and_the_guide_read_the_same_lookup(self):
        r = sh(self.ROOT, PY, "-m", "dq_design", "--show-config", "--root", self.ROOT, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# {{setting.docs}}: design", r.stdout)
        self.assertIn("# {{setting.bypass-env}}: DQ_DESIGN_ALLOW_APPROVED_EDIT", r.stdout)
        guide = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--root", self.ROOT, env=PKG_ENV).stdout
        self.assertIn("- **Design docs folder:** `design/` (README: `design/README.md`, changes: `design/changes/`", guide)

    def test_tc_d8_install_stub_writes_and_respects_force(self):
        tmp = tempfile.mkdtemp(prefix="dq-stub-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        target = os.path.join(tmp, ".agents", "skills")
        r = sh(tmp, PY, "-m", "dq_design", "skill", "install-stub", "--target", target, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        dest = os.path.join(target, "dq-design", "SKILL.md")
        self.assertTrue(os.path.isfile(dest))
        with open(dest, "rb") as fh:
            written = fh.read()
        self.assertNotIn(b"\r\n", written)
        self.assertIn(b"name: dq-design", written)

        # Without --force, an existing stub is preserved.
        with open(dest, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("custom\n")
        r = sh(tmp, PY, "-m", "dq_design", "skill", "install-stub", "--target", target, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("kept", r.stdout)
        with open(dest, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "custom\n")

        # With --force, it is overwritten; passing .../dq-design does not double-nest.
        nested_target = os.path.join(target, "dq-design")
        r = sh(tmp, PY, "-m", "dq_design", "skill", "install-stub", "--target", nested_target, "--force", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(dest, "rb") as fh:
            self.assertEqual(fh.read(), written)

    def _tc_d20_env(self, tools=()):
        """An environment where only the named tools are found: an empty home, and a PATH folder holding fakes."""
        tmp = tempfile.mkdtemp(prefix="dq-tools-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = os.path.join(tmp, "home")
        bin_dir = os.path.join(tmp, "bin")
        os.makedirs(home)
        os.makedirs(bin_dir)
        for tool in tools:
            with open(os.path.join(bin_dir, tool + (".cmd" if os.name == "nt" else "")), "w") as fh:
                fh.write("")
            os.chmod(os.path.join(bin_dir, tool + (".cmd" if os.name == "nt" else "")), 0o755)
        return dict(PKG_ENV, PATH=bin_dir, HOME=home, USERPROFILE=home)

    def _tc_d20_install(self, env, *extra, command="install-stub"):
        repo = tempfile.mkdtemp(prefix="dq-repo-")
        self.addCleanup(shutil.rmtree, repo, ignore_errors=True)
        args = ["skill", "install-stub"] if command == "install-stub" else ["init", "--yes", "--force-human"]
        r = sh(repo, PY, "-m", "dq_design", *args, "--root", repo, *extra, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        stub = lambda d: os.path.isfile(os.path.join(repo, d, "skills", "dq-design", "SKILL.md"))
        return r, stub(".claude"), stub(".agents")

    def test_tc_d20_install_stub_installs_for_detected_tools(self):
        # Claude Code on PATH: only .claude/skills.
        r, claude, agents = self._tc_d20_install(self._tc_d20_env(["claude"]))
        self.assertEqual((claude, agents), (True, False))
        # OpenCode or Antigravity on PATH: only .agents/skills.
        for tool in ("opencode", "antigravity"):
            r, claude, agents = self._tc_d20_install(self._tc_d20_env([tool]))
            self.assertEqual((claude, agents), (False, True), tool)
        # A per-user folder counts as detected.
        env = self._tc_d20_env()
        os.makedirs(os.path.join(env["HOME"], ".claude"))
        r, claude, agents = self._tc_d20_install(env)
        self.assertEqual((claude, agents), (True, False))

    def test_tc_d20_install_stub_with_nothing_found_installs_nothing_and_says_so(self):
        r, claude, agents = self._tc_d20_install(self._tc_d20_env())
        self.assertEqual((claude, agents), (False, False))
        self.assertIn("--claude", r.stdout)
        self.assertIn("--agents", r.stdout)

    def test_tc_d20_flags_force_their_own_folder_only(self):
        env = self._tc_d20_env()
        self.assertEqual(self._tc_d20_install(env, "--claude")[1:], (True, False))
        self.assertEqual(self._tc_d20_install(env, "--agents")[1:], (False, True))
        self.assertEqual(self._tc_d20_install(env, "--claude", "--agents")[1:], (True, True))
        # A flag skips detection for its own folder only: --agents does not stop Claude Code being detected.
        self.assertEqual(self._tc_d20_install(self._tc_d20_env(["claude"]), "--agents")[1:], (True, True))

    def test_tc_d20_target_ignores_detection(self):
        env = self._tc_d20_env()
        tmp = tempfile.mkdtemp(prefix="dq-target-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        r = sh(tmp, PY, "-m", "dq_design", "skill", "install-stub", "--root", tmp, "--target", os.path.join(tmp, "x"), env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(tmp, "x", "dq-design", "SKILL.md")))

    def test_tc_d20_init_follows_the_same_rules(self):
        r, claude, agents = self._tc_d20_install(self._tc_d20_env(["claude"]), command="init")
        self.assertEqual((claude, agents), (True, False))
        r, claude, agents = self._tc_d20_install(self._tc_d20_env(), "--agents", command="init")
        self.assertEqual((claude, agents), (False, True))

    def test_tc_d20_repo_claude_copy_matches_bundled_stub(self):
        from dq_design import skill as skill_mod
        name = skill_mod.SKILL_NAME
        claude_path = os.path.join(self.ROOT, ".claude", "skills", name, "SKILL.md")
        agents_path = os.path.join(self.ROOT, ".agents", "skills", name, "SKILL.md")
        with open(claude_path, "rb") as fh1, open(agents_path, "rb") as fh2:
            self.assertEqual(fh1.read(), fh2.read(), ".claude/skills/%s out of sync" % name)

    def test_tc_d21_calling_agent_uses_each_agents_own_variable(self):
        from dq_design import agents
        self.assertIsNone(agents.calling_agent({}))
        for variable, value, name in (("CLAUDECODE", "1", "claude"), ("OPENCODE", "1", "opencode"),
                                      ("PI_CODING_AGENT", "true", "pi"), ("ANTIGRAVITY_AGENT", "1", "antigravity")):
            self.assertEqual(agents.calling_agent({variable: value}), name, variable)
        # An agent's own variable wins over the shared one, and an off value does not count.
        self.assertEqual(agents.calling_agent({"CLAUDECODE": "1", "AI_AGENT": "claude-code_2-1-341_agent"}), "claude")
        self.assertIsNone(agents.calling_agent({"CLAUDECODE": "0"}))

    def test_tc_d21_calling_agent_falls_back_to_ai_agent_with_the_raw_value(self):
        from dq_design import agents
        self.assertEqual(agents.calling_agent({"AI_AGENT": "some-new-agent"}), "some-new-agent")
        self.assertIsNone(agents.calling_agent({"AI_AGENT": "  "}))

    def test_tc_d21_calling_agent_ignores_look_alike_variables(self):
        from dq_design import agents
        # Orca sets these in every terminal, plain ones too (TC-R1).
        environ = {"CLAUDE_CODE_PLUGIN_DIRS": "x", "ORCA_OPENCODE_AGENT": "opencode",
                   "ORCA_AGENT_HOOK_OPENCODE_TUI": "1", "OPENCODE_SOMETHING": "1", "ANTIGRAVITY_CONVERSATION_ID": "x"}
        self.assertIsNone(agents.calling_agent(environ))

    def test_tc_d21_installed_agents_found_by_command_or_folder(self):
        # Antigravity is the command agy, and Pi is pi (neither was found by the table of TC-D20).
        for tool in ("agy", "pi"):
            r, claude, agents = self._tc_d20_install(self._tc_d20_env([tool]))
            self.assertEqual((claude, agents), (False, True), tool)
        env = self._tc_d20_env()
        os.makedirs(os.path.join(env["HOME"], ".gemini", "antigravity-cli"))
        self.assertEqual(self._tc_d20_install(env)[1:], (False, True))

    def test_tc_d21_show_config_lists_installed_agents_and_the_caller_and_stays_toml(self):
        env = self._tc_d20_env(["claude", "agy"])
        for variable in ("CLAUDECODE", "OPENCODE", "PI_CODING_AGENT", "ANTIGRAVITY_AGENT", "AI_AGENT"):
            env[variable] = ""  # sh() merges os.environ, so blank what an agent running the tests has set
        tmp = tempfile.mkdtemp(prefix="dq-showcfg-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        r = sh(tmp, PY, "-m", "dq_design", "--root", tmp, "--show-config", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# agents installed: claude, antigravity", r.stdout)
        self.assertIn("# calling agent: none", r.stdout)
        tomllib.loads(r.stdout)
        r = sh(tmp, PY, "-m", "dq_design", "--root", tmp, "--show-config", env=dict(env, OPENCODE="1"))
        self.assertIn("# calling agent: opencode", r.stdout)
        tomllib.loads(r.stdout)

    def test_tc_d21_the_environment_is_never_printed(self):
        env = self._tc_d20_env(["claude"])
        env["ANTIGRAVITY_CSRF_TOKEN"] = "secret-token-value"
        env["ANTIGRAVITY_AGENT"] = "1"
        tmp = tempfile.mkdtemp(prefix="dq-showcfg-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        r = sh(tmp, PY, "-m", "dq_design", "--root", tmp, "--show-config", env=env)
        self.assertNotIn("secret-token-value", r.stdout + r.stderr)

    def test_tc_d8_bundled_files_match_repo_sources(self):
        from dq_design import skill as skill_mod
        docs_mirrored = []
        for name in skill_mod.list_references():
            doc_path = os.path.join(self.ROOT, "docs", name)
            bundled_path = os.path.join(self.ROOT, "src", "dq_design", "skill", "references", name)
            with open(bundled_path, "rb") as fh2:
                bundled = fh2.read()
            self.assertNotIn(b"\r\n", bundled, "%s has CRLF line endings" % bundled_path)
            if os.path.exists(doc_path):
                docs_mirrored.append(name)
                # TC-D79: the manual page is the bundled reference with this repository's own settings filled in
                rendered = skill_mod.render_reference(name, config.load(self.ROOT), self.ROOT)
                with open(doc_path, "rb") as fh1:
                    self.assertEqual(fh1.read(), rendered.encode("utf-8"),
                                     "docs/%s is not the rendering of %s" % (name, bundled_path))
        self.assertEqual(docs_mirrored, ["conventions.md", "model-files.md", "readme-format.md"])
        repo_stub = os.path.join(self.ROOT, "skills", "dq-design", "SKILL.md")
        pkg_stub = os.path.join(self.ROOT, "src", "dq_design", "skill", "SKILL.md")
        with open(repo_stub, "rb") as fh1, open(pkg_stub, "rb") as fh2:
            self.assertEqual(fh1.read(), fh2.read(), "skills/dq-design/SKILL.md out of sync with package stub")

    def test_cx_d10_prefix_layer_message_subjects_and_switches(self):
        from dq_design.checks.baseline import subjects
        tmp = tempfile.mkdtemp(prefix="dq-prefix-layer-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)
        apply(repo, CASES["prefix-layer"])
        r = sh(repo, PY, "-m", "dq_design", "check", "--strict", "--root", repo, env=PKG_ENV)
        self.assertNotEqual(r.returncode, 0)
        lines = [ln for ln in r.stderr.splitlines() if ln.startswith("check[prefix-layer]: ")]
        self.assertEqual(len(lines), 1, r.stderr)
        msg = lines[0][len("check[prefix-layer]: "):]
        self.assertIn("rename the prefix to P<S>- or move the subsystem to layer Z", msg)
        self.assertEqual(subjects(msg, "prefix-layer"), ["ZZ", "design/README.md"])

        # Turning off prefix-layer via disable_kinds or [checks] layout silences it.
        for toml_body in ('schema = 1\n[checks]\ndisable_kinds = ["prefix-layer"]\n',
                          'schema = 1\n[checks]\nlayout = false\n'):
            write(os.path.join(repo, "dq-design.toml"), toml_body)
            r = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, env=PKG_ENV)
            self.assertNotIn("check[prefix-layer]:", r.stderr, toml_body)

    def test_tc_d19_output_is_utf8_whatever_the_console_code_page(self):
        tmp = tempfile.mkdtemp(prefix="dq-utf8-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        env = dict(PKG_ENV, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
        e = dict(os.environ)
        e.update(env)
        r = subprocess.run([PY, "-m", "dq_design", "skill", "--reference", "migrate.md"], cwd=tmp,
                           capture_output=True, env=e)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = r.stdout.decode("utf-8")  # raises if the child wrote cp1252
        self.assertIn("—", text)

    def test_tc_d9_cli_version_flag_show_config_and_skill_header(self):
        from dq_design import package_version
        expected_version = package_version()
        tmp = tempfile.mkdtemp(prefix="dq-version-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)

        # --version and -V work outside a git repo and exit 0.
        for flag in ("--version", "-V"):
            r = sh(tmp, PY, "-m", "dq_design", flag, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), "dq-design %s" % expected_version)

        # --show-config starts with `# dq-design <version>` and remains valid TOML.
        r = sh(tmp, PY, "-m", "dq_design", "--root", tmp, "--show-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], "# dq-design %s" % expected_version)
        self.assertEqual(tomllib.loads(r.stdout)["schema"], 1)

        # `skill` always starts with the version header: without config, with config, and with --no-config.
        version_line = "**dq-design version:** `%s`" % expected_version
        r = sh(tmp, PY, "-m", "dq_design", "skill", "--root", tmp, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], version_line)

        write(os.path.join(tmp, "dq-design.toml"), 'schema = 1\n\n[project]\nname = "vertest"\n')
        r = sh(tmp, PY, "-m", "dq_design", "skill", "--root", tmp, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], version_line)
        self.assertEqual(r.stdout.count("dq-design version:"), 1)

        r = sh(tmp, PY, "-m", "dq_design", "skill", "--root", tmp, "--no-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], version_line)

    def test_tc_d11_bundled_migration_reference(self):
        # Single-sourced in src/dq_design/skill/references/migrate.md (not duplicated in docs/).
        bundled_path = os.path.join(self.ROOT, "src", "dq_design", "skill", "references", "migrate.md")
        self.assertTrue(os.path.isfile(bundled_path))
        self.assertFalse(os.path.exists(os.path.join(self.ROOT, "docs", "migrate.md")))
        from dq_design import skill as skill_mod
        migrate = skill_mod.render_reference("migrate.md", config.load(self.ROOT), self.ROOT)  # TC-D79

        for arg in ("migrate.md", "migrate", "references/migrate.md"):
            r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--reference", arg, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout, migrate)

        for expected in (
            "prefix-layer",
            "depends-unfinished",
            "change-unfinished",
            "notice[newly-approved]",
            "design/MIGRATION.md",
            "design/history/",
            ".gitattributes",
            "install-stub",
        ):
            self.assertIn(expected, migrate)

        # Advertised in the compact guide, discovery stub, and included in --full.
        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--no-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--reference migrate.md", r.stdout)

        r = sh(self.ROOT, PY, "-m", "dq_design", "skill", "--root", self.ROOT, "--full", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# Migrating an existing repository to dq-design", r.stdout)

        with open(os.path.join(self.ROOT, "skills", "dq-design", "SKILL.md"), encoding="utf-8") as fh:
            stub = fh.read()
        self.assertIn("--reference migrate.md", stub)

    def test_tc_d18_stub_triggers_on_design_ids_and_guide_has_taking_on_a_change(self):
        from dq_design import skill as skill_mod
        stub = skill_mod.load_stub()
        description = stub.split("---")[1]
        for word in ("change", "decision", "question", "research", "implementation", "P-C28", "OV-D27",
                     "implement, accept or work on"):
            self.assertIn(word, " ".join(description.split()))
        self.assertIn("run `DQ_DESIGN skill` and read all of it first", stub)
        guide = skill_mod.load_reference("decisions.md")  # the section moved to decisions.md (TC-D73)
        self.assertIn("## Taking on a change", guide)
        section = guide.split("## Taking on a change")[1].split("\n## ")[0]
        for step in ("Accept the change", "open question", "wait", "Spawned:", "done", "last"):
            self.assertIn(step, section)
        # This repository's installed stubs carry the new text and the package's version stamp.
        for rel in ((".agents", "skills"), ("skills",)):
            with open(os.path.join(self.ROOT, *rel, "dq-design", "SKILL.md"), encoding="utf-8") as fh:
                text = fh.read()
            self.assertIn("implement, accept or work on one", " ".join(text.split()), rel)
            self.assertEqual(skill_mod.parse_stub_version(text), skill_mod.parse_stub_version(stub), rel)

    def test_tc_d17_compact_skill_stub_triggers_and_static_cli_injection(self):
        # Bundled stub has "what's next" trigger phrases, quick read-only query hint, and no multi-step resolver.
        with open(os.path.join(self.ROOT, "src", "dq_design", "skill", "SKILL.md"), encoding="utf-8") as fh:
            stub = fh.read()
        self.assertIn("what's next", stub)
        self.assertIn("what to work on next", stub)
        self.assertIn("ready work", stub)
        self.assertIn("Quick read-only queries", stub)
        self.assertIn("DQ_DESIGN ready --next --ai", stub)  # TC-D78 (1)
        self.assertIn("DQ_DESIGN ready --ai", stub)
        self.assertNotIn("Resolve the CLI for this repository", stub)

        # install-stub into a consuming repo injects the static `dq-design` command (or local .venv script).
        tmp = tempfile.mkdtemp(prefix="dq-tc-d17-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        consumer = os.path.join(tmp, "consumer")
        os.makedirs(consumer)
        target_c = os.path.join(consumer, ".agents", "skills")
        rc = sh(consumer, PY, "-m", "dq_design", "skill", "install-stub", "--root", consumer, "--target", target_c, env=PKG_ENV)
        self.assertEqual(rc.returncode, 0, rc.stderr)
        with open(os.path.join(target_c, "dq-design", "SKILL.md"), encoding="utf-8") as fh:
            c_text = fh.read()
        self.assertIn("Use `DQ_DESIGN` = `dq-design` for every command below.", c_text)
        self.assertNotIn("PYTHONPATH=src", c_text)

        # install-stub into the dq-design repo itself (src/dq_design/ present) injects PYTHONPATH=src command.
        self_repo = os.path.join(tmp, "self_repo")
        os.makedirs(os.path.join(self_repo, "src", "dq_design"))
        target_s = os.path.join(self_repo, ".agents", "skills")
        rs = sh(self_repo, PY, "-m", "dq_design", "skill", "install-stub", "--root", self_repo, "--target", target_s, env=PKG_ENV)
        self.assertEqual(rs.returncode, 0, rs.stderr)
        with open(os.path.join(target_s, "dq-design", "SKILL.md"), encoding="utf-8") as fh:
            s_text = fh.read()
        self.assertIn("PYTHONPATH=src python -m dq_design", s_text)

        # This repository's installed .agents/skills/dq-design/SKILL.md matches the self-repo rendered stub.
        with open(os.path.join(self.ROOT, ".agents", "skills", "dq-design", "SKILL.md"), encoding="utf-8") as fh:
            installed = fh.read()
        self.assertIn("PYTHONPATH=src python -m dq_design", installed)
        self.assertIn("DQ_DESIGN ready --ai", installed)

    def test_tc_d41_the_stub_names_the_worktree_variant(self):
        variant = "skill --implement --worktrees"
        for rel in (("src", "dq_design", "skill"), ("skills", "dq-design"), (".agents", "skills", "dq-design"),
                    (".claude", "skills", "dq-design")):
            with open(os.path.join(self.ROOT, *rel, "SKILL.md"), encoding="utf-8") as fh:
                _, frontmatter, body = fh.read().split("---", 2)
            self.assertIn(variant, " ".join(frontmatter.split()), rel)
            self.assertIn("implement with git worktrees", " ".join(frontmatter.split()), rel)
            self.assertIn("DQ_DESIGN " + variant, body, rel)

    def test_tc_d41_the_installed_stub_is_the_same_with_and_without_orca(self):
        stubs = []
        for orca in (False, True):
            tmp = tempfile.mkdtemp(prefix="dq-tc-d41-")
            self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
            r = self._skill_in(orca, "install-stub", "--root", tmp, "--target", os.path.join(tmp, "x"))
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(os.path.join(tmp, "x", "dq-design", "SKILL.md"), "rb") as fh:
                stubs.append(fh.read())
        self.assertEqual(stubs[0], stubs[1])
        self.assertIn(b"DQ_DESIGN skill --implement --worktrees", stubs[0])

    def test_tc_d40_dq_design_is_the_only_skill_installed(self):
        tmp = tempfile.mkdtemp(prefix="dq-tc-d40-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        target = os.path.join(tmp, ".agents", "skills")
        r = sh(tmp, PY, "-m", "dq_design", "skill", "install-stub", "--root", tmp, "--target", target, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(os.listdir(target), ["dq-design"])
        self.assertEqual(r.stdout.count("wrote "), 1, r.stdout)

        # A folder with the removed skill's name is an ordinary target.
        other = os.path.join(tmp, "dq-design-orca")
        r = sh(tmp, PY, "-m", "dq_design", "skill", "install-stub", "--root", tmp, "--target", other, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(os.listdir(other), ["dq-design"])

    def test_tc_d40_the_companion_skill_is_gone(self):
        for folder in ("skills", ".agents/skills", ".claude/skills"):
            self.assertEqual(os.listdir(os.path.join(self.ROOT, *folder.split("/"))), ["dq-design"], folder)
        self.assertFalse(os.path.exists(os.path.join(self.ROOT, "src", "dq_design", "skill", "companions")))
        named = ["pyproject.toml", "README.md", "RELEASE-INSTRUCTIONS.md", "docs/conventions.md"]
        for dp, _, files in os.walk(os.path.join(self.ROOT, "src", "dq_design")):
            named += [os.path.relpath(os.path.join(dp, f), self.ROOT) for f in files if f.endswith((".md", ".py"))]
        for rel in named:
            with open(os.path.join(self.ROOT, rel), encoding="utf-8") as fh:
                text = fh.read()
            # The report of a leftover copy and its manual text name the removed skill (TC-D42).
            if rel.replace("\\", "/") not in ("docs/conventions.md", "src/dq_design/skill/__init__.py",
                                              "src/dq_design/skill/references/conventions.md"):
                self.assertNotIn("dq-design-orca", text, rel)
            self.assertNotIn("companion", text.lower(), rel)

    def _leftover_repo(self):
        """A clean fixture repository, and the environment of a caller that is no AI agent and has an empty home."""
        tmp = tempfile.mkdtemp(prefix="dq-tc-d42-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)
        from dq_design import agents
        names = [a.env for a in agents.AGENTS if a.env] + [agents.SHARED_VARIABLE]
        env = {k: v for k, v in os.environ.items() if k.upper() not in names}
        home = os.path.join(tmp, "home")
        env.update(PKG_ENV, HOME=home, USERPROFILE=home)

        def run(*args, **more):
            return subprocess.run([PY, "-m", "dq_design", *args, "--root", repo], cwd=repo, capture_output=True,
                                  text=True, encoding="utf-8", env=dict(env, **more))

        return repo, home, run

    def _leftover(self, root, skill_dir, marker="<!-- dq-design-stub-version: 0.0.1 -->\n"):
        folder = os.path.join(root, *skill_dir.split("/"), "dq-design-orca")
        write(os.path.join(folder, "SKILL.md"), "---\nname: dq-design-orca\n---\n\n%s\n# old\n" % marker)
        return folder

    def _leftover_lines(self, r):
        return [line for line in r.stderr.splitlines() if "dq-design-orca" in line]

    LEFTOVER_RUNS = (("build",), ("build", "--strict"), ("check", "--strict"), ("ready",), ("ready", "--ai"), ("skill",),
                     ("skill", "--implement"), ("skill", "--references"))
    LEFTOVER_INSTRUCTION = "delete this folder, after asking the user and getting approval"

    def test_tc_d42_a_leftover_copy_is_reported_until_it_is_deleted(self):
        repo, _, run = self._leftover_repo()
        dirs = (".agents/skills", ".claude/skills", "skills")
        folders = [self._leftover(repo, d) for d in dirs]
        for args in self.LEFTOVER_RUNS + ((),):
            r = run(*args)
            self.assertEqual(r.returncode, 0, r.stderr)  # not a finding, and no change of the exit status
            lines = self._leftover_lines(r)
            self.assertEqual(len(lines), 3, (args, r.stderr))
            for d, line in zip(dirs, lines):
                self.assertIn("%s/dq-design-orca" % d, line)
                self.assertNotIn(self.LEFTOVER_INSTRUCTION, line)
            self.assertNotIn("check[", r.stderr)
            self.assertNotIn("dq-design-orca skill", r.stdout)
        for folder in folders:
            self.assertTrue(os.path.isfile(os.path.join(folder, "SKILL.md")))  # the tool deletes nothing
            shutil.rmtree(folder)
        for args in self.LEFTOVER_RUNS:
            self.assertEqual(self._leftover_lines(run(*args)), [], args)

    def test_tc_d42_a_skill_without_the_marker_or_in_the_home_folder_is_not_reported(self):
        repo, home, run = self._leftover_repo()
        self._leftover(repo, ".claude/skills", marker="")
        os.makedirs(os.path.join(repo, "skills", "dq-design-orca"))  # a folder with no SKILL.md
        for d in (".agents/skills", ".claude/skills", "skills"):
            self._leftover(home, d)
        for args in self.LEFTOVER_RUNS:
            r = run(*args)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(self._leftover_lines(r), [], args)

    def test_tc_d42_an_ai_agent_is_told_to_delete_it_with_approval(self):
        repo, _, run = self._leftover_repo()
        self._leftover(repo, ".claude/skills")
        for caller in ({"CLAUDECODE": "1"}, {"AI_AGENT": "some-new-agent"}):
            for args in self.LEFTOVER_RUNS:
                r = run(*args, **caller)
                self.assertEqual(r.returncode, 0, r.stderr)
                lines = self._leftover_lines(r)
                self.assertEqual(len(lines), 1, (args, r.stderr))
                self.assertIn(self.LEFTOVER_INSTRUCTION, lines[0])

    def test_tc_d42_install_stub_reports_without_the_instruction(self):
        repo, _, run = self._leftover_repo()
        folder = self._leftover(repo, ".claude/skills")
        r = run("skill", "install-stub", "--claude", "--force", CLAUDECODE="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self._leftover_lines(r)
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertNotIn(self.LEFTOVER_INSTRUCTION, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(folder, "SKILL.md")))

    def test_tc_d13_skill_stub_version_stamping_and_staleness_check(self):
        from dq_design import package_version, skill as skill_mod

        current = package_version()
        marker = skill_mod.stub_version_marker(current)

        # This repository's own installed/repo stubs are stamped with the running package version.
        self.assertEqual(skill_mod.find_stale_stubs(self.ROOT), [])

        tmp = tempfile.mkdtemp(prefix="dq-tc-d13-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)

        # Absent stubs stay silent on check, ready, and skill.
        for cmd in (["check", "--strict", "--root", repo], ["ready", "--root", repo], ["skill", "--root", repo]):
            r = sh(repo, PY, "-m", "dq_design", *cmd, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("install-stub --force", r.stderr)

        # install-stub stamps every bundled stub with the current version marker. --agents names the target, so the
        # test does not depend on which agent tools are installed on the computer (CI has none).
        r = sh(repo, PY, "-m", "dq_design", "skill", "install-stub", "--root", repo, "--agents", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("install-stub --force", r.stderr)
        core_stub = os.path.join(repo, ".agents", "skills", "dq-design", "SKILL.md")
        with open(core_stub, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(marker, text)
        self.assertEqual(skill_mod.parse_stub_version(text), current)

        # Up-to-date stubs stay silent.
        for cmd in (["check", "--strict", "--root", repo], ["ready", "--root", repo], ["skill", "--root", repo]):
            r = sh(repo, PY, "-m", "dq_design", *cmd, env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("install-stub --force", r.stderr)

        # Missing marker in .agents/skills/dq-design and outdated version in .claude/skills/dq-design.
        write(core_stub, "---\nname: dq-design\n---\n\n# dq-design\n")
        claude_stub = os.path.join(repo, ".claude", "skills", "dq-design", "SKILL.md")
        write(claude_stub, "---\nname: dq-design\n---\n\n<!-- dq-design-stub-version: 0.0.1 -->\n\n# old\n")

        # Advisory goes to stderr on check, ready --json (keeping stdout valid JSON), and skill; exit code stays 0.
        r = sh(repo, PY, "-m", "dq_design", "check", "--strict", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(".agents/skills/dq-design/SKILL.md", r.stderr)
        self.assertIn("missing version marker", r.stderr)
        self.assertIn(".claude/skills/dq-design/SKILL.md", r.stderr)
        self.assertIn("version 0.0.1", r.stderr)
        self.assertIn("dq-design skill install-stub --force", r.stderr)

        r = sh(repo, PY, "-m", "dq_design", "ready", "--json", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["format"], 1)
        self.assertIn(".agents/skills/dq-design/SKILL.md", r.stderr)
        self.assertIn("dq-design skill install-stub --force", r.stderr)

        r = sh(repo, PY, "-m", "dq_design", "skill", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(".agents/skills/dq-design/SKILL.md", r.stderr)
        self.assertIn("dq-design skill install-stub --force", r.stderr)

        # Refreshing with install-stub --force clears the .agents/skills warning without self-warning.
        r = sh(repo, PY, "-m", "dq_design", "skill", "install-stub", "--root", repo, "--force",
               "--target", os.path.join(repo, ".agents", "skills"), env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("out of date", r.stderr)
        r = sh(repo, PY, "-m", "dq_design", "check", "--strict", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn(".agents/skills/dq-design/SKILL.md", r.stderr)
        self.assertIn(".claude/skills/dq-design/SKILL.md", r.stderr)


class ReadyQueryTests(unittest.TestCase):
    """Tests for P-C19 ready-work query (MI-D17, MI-D18, CX-D11, OV-D29, TC-D10)."""

    def _make_repo(self, prefix="dq-ready-"):
        tmp = tempfile.mkdtemp(prefix=prefix)
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = os.path.join(tmp, "repo")
        os.makedirs(repo)
        git(repo, "init", "-q")
        write(os.path.join(repo, "design", "README.md"), "\n".join([
            "# Sample design",
            "",
            "## P: Platform",
            "",
            "| Prefix | Name | Folder |",
            "|---|---|---|",
            "| `PA-` | Alpha | `platform/alpha/` |",
            "| `PB-` | Beta | `platform/beta/` |",
            "",
            "## S: Service",
            "",
            "| Prefix | Name | Folder |",
            "|---|---|---|",
            "| `SC-` | Core | `service/core/` |",
            "",
        ]))
        write(os.path.join(repo, "design", "platform", "alpha", "design.md"), "\n".join([
            "# Alpha",
            "",
            "## Decisions",
            "",
            "- **PA-D1** *(approved)* Approved decision one.",
            "- **PA-D2** *(proposed)* Proposed decision two.",
            "- **PA-D3** *(deferred)* Deferred decision.",
            "",
            "## Questions",
            "",
            "- **PA-Q1** *(todo)* Open question one?",
            "- **PA-Q2** *(done; by PA-D1)* Settled question two.",
            "",
            "## Research",
            "",
            "- **PA-R1** *(todo)* Research topic to investigate.",
            "",
        ]))
        write(os.path.join(repo, "design", "platform", "alpha", "implementation.md"), "\n".join([
            "# Alpha: implementation",
            "",
            "*Status:* in progress",
            "",
            "## Items",
            "",
            "### PA-I1 Already done item",
            "",
            "Summary: PA-I1 Status: done Blocked By: Desc: Finished base work.",
            "",
            "- *Covers:* `PA-D1`",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:* done",
            "",
            "### PA-I2 Ready to start root",
            "",
            "Summary: PA-I2 Status: todo Blocked By: Desc: Ready work that unblocks PB-I1 and SC-I1.",
            "",
            "- *Covers:* `PA-D1`",
            "- *Implementation Item Dependencies:* `PA-I1`",
            "- *Evidence:*",
            "",
            "### PA-I3 Ready to refine no covers",
            "",
            "Summary: PA-I3 Status: todo Blocked By: Desc: Missing Covers line.",
            "",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:*",
            "",
            "### PA-I4 Ready to refine proposed decision",
            "",
            "Summary: PA-I4 Status: todo Blocked By: Desc: Covers a proposed decision.",
            "",
            "- *Covers:* `PA-D2`",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:*",
            "",
            "### PA-I5 Ready with an empty Blocked By",
            "",
            "Summary: PA-I5 Status: todo Blocked By: Desc: A todo item with nothing in Blocked By.",
            "",
            "- *Covers:* `PA-D1`",
            "- *Implementation Item Dependencies:* `PA-I1`",
            "- *Evidence:*",
            "",
            "### PA-I6 Blocked by unknown id",
            "",
            "Summary: PA-I6 Status: blocked Blocked By: PA-I99 Desc: Fail-closed on unknown id.",
            "",
            "- *Covers:* `PA-D1`",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:*",
            "",
            "### PA-I7 Blocked by bare subsystem",
            "",
            "Summary: PA-I7 Status: blocked Blocked By: PB Desc: Fail-closed on bare subsystem prefix.",
            "",
            "- *Covers:* `PA-D1`",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:*",
            "",
            "### PA-I8 Active covering proposed decision",
            "",
            "Summary: PA-I8 Status: in progress Blocked By: Desc: Active work covering proposed PA-D2.",
            "",
            "- *Covers:* `PA-D2`",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:*",
            "",
        ]))
        write(os.path.join(repo, "design", "platform", "beta", "design.md"), "\n".join([
            "# Beta",
            "",
            "## Decisions",
            "",
            "- **PB-D1** *(approved)* Beta decision.",
            "",
        ]))
        write(os.path.join(repo, "design", "platform", "beta", "implementation.md"), "\n".join([
            "# Beta: implementation",
            "",
            "*Status:* not started",
            "",
            "## Items",
            "",
            "### PB-I1 Wave 1 item",
            "",
            "Summary: PB-I1 Status: blocked Blocked By: PA-I2 Desc: Depends on PA-I2.",
            "",
            "- *Covers:* `PB-D1`",
            "- *Implementation Item Dependencies:* `PA-I2`",
            "- *Evidence:*",
            "",
            "### PB-I2 Blocked on open question",
            "",
            "Summary: PB-I2 Status: blocked Blocked By: PA-Q1 Desc: Waiting on open question.",
            "",
            "- *Covers:* `PB-D1`",
            "- *Implementation Item Dependencies:* nothing",
            "- *Evidence:*",
            "",
        ]))
        write(os.path.join(repo, "design", "service", "core", "design.md"), "\n".join([
            "# Core",
            "",
            "## Decisions",
            "",
            "- **SC-D1** *(approved)* Core decision.",
            "",
        ]))
        write(os.path.join(repo, "design", "service", "core", "implementation.md"), "\n".join([
            "# Core: implementation",
            "",
            "*Status:* not started",
            "",
            "## Items",
            "",
            "### SC-I1 Wave 2 item",
            "",
            "Summary: SC-I1 Status: blocked Blocked By: PB-I1 Desc: Depends on PB-I1.",
            "",
            "- *Covers:* `SC-D1`",
            "- *Implementation Item Dependencies:* `PB-I1`",
            "- *Evidence:*",
            "",
        ]))
        write(os.path.join(repo, "design", "changes", "2026", "P-C1-active-chain.md"), "\n".join([
            "# P-C1 Active chain",
            "",
            "Summary: P-C1 Status: accepted Scope: project Desc: Spawns PA-I1, PA-I2, PB-I1, SC-I1.",
            "",
            "- *Created:* 2026-12-01",
            "- *Spawned:* `PA-I1`, `PA-I2`, `PB-I1`, `SC-I1`",
            "- *Outcome:*",
            "",
        ]))
        write(os.path.join(repo, "design", "changes", "2026", "P-C2-ready-to-close.md"), "\n".join([
            "# P-C2 Ready to close",
            "",
            "Summary: P-C2 Status: accepted Scope: PA Desc: All spawned work is done.",
            "",
            "- *Created:* 2026-12-01",
            "- *Spawned:* `PA-I1`, `PA-D1`",
            "- *Outcome:*",
            "",
        ]))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "initial")
        return tmp, repo

    def test_mi_d17_readiness_two_stage_fail_closed_and_research(self):
        _, repo = self._make_repo("dq-mi-d17-")
        # Ready list: PA-I2 (ready to start), PA-I5 (ready to start with stale PA-I1), PA-I3 & PA-I4 (ready to refine),
        # PA-I8 (in progress), PA-R1 (todo research). PA-I6 (unknown id) and PA-I7 (bare subsystem) must be blocked.
        r = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--json", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        by_id = {it["id"]: it for it in data["items"]}
        self.assertEqual(by_id["PA-I2"]["stage"], "ready to start")
        self.assertEqual(by_id["PA-I3"]["stage"], "ready to refine")
        self.assertIn("no Covers: line", by_id["PA-I3"]["refine_reasons"])
        self.assertEqual(by_id["PA-I4"]["stage"], "ready to refine")
        self.assertIn("covers proposed decision PA-D2", by_id["PA-I4"]["refine_reasons"])
        self.assertEqual(by_id["PA-I5"]["stage"], "ready to start")
        self.assertEqual([b["id"] for b in by_id["PA-I5"]["stale_blockers"]], [])  # MI-D44: `todo` takes no Blocked By, so a stale blocker is no longer written on an item
        self.assertEqual(by_id["PA-I8"]["stage"], "in progress")
        self.assertEqual(by_id["PA-R1"]["kind"], "research")
        self.assertEqual(by_id["PA-R1"]["stage"], "ready to start")
        self.assertNotIn("PA-I6", by_id)
        self.assertNotIn("PA-I7", by_id)

        # Blocked list: fail-closed on unknown id (PA-I6) and bare subsystem prefix (PA-I7).
        rb = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--blocked", "--json", env=PKG_ENV)
        self.assertEqual(rb.returncode, 0, rb.stderr)
        b_by_id = {it["id"]: it for it in json.loads(rb.stdout)["items"]}
        self.assertEqual(b_by_id["PA-I6"]["blockers"][0]["kind"], "unknown")
        self.assertEqual(b_by_id["PA-I7"]["blockers"][0]["kind"], "subsystem")
        self.assertEqual(b_by_id["PB-I2"]["blockers"][0]["kind"], "question")
        self.assertEqual(b_by_id["PB-I2"]["blockers"][0]["state"], "todo")

        # --next returns the one item of the first non-empty row (OV-D46): a waiting decision comes first.
        rn = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--next", "--json", env=PKG_ENV)
        self.assertEqual(rn.returncode, 0, rn.stderr)
        n_items = json.loads(rn.stdout)["items"]
        self.assertEqual([it["id"] for it in n_items], ["PA-D2"])
        # With a stage filter it still skips `ready to refine` in favour of `ready to start`.
        rn = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--next", "--status", "ready-to-start", "--json", env=PKG_ENV)
        self.assertEqual([it["id"] for it in json.loads(rn.stdout)["items"]], ["PA-I2"])

        # CX-D11: `ready to refine` is a query stage only, never a check finding (`item-unrefined` does not exist).
        rc = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, env=PKG_ENV)
        self.assertNotIn("item-unrefined", rc.stderr)

    def _goal(self, repo, number, status, needs, excludes=None):
        ident = "P-G%d" % number
        write(os.path.join(repo, "design", "goals", "%s-goal.md" % ident), "\n".join([
            "# %s Goal %d" % (ident, number),
            "",
            "Summary: %s Status: %s Desc: An outcome." % (ident, status),
            "",
            "- *Created:* 2026-12-01",
            "- *Needs:* %s" % needs,
        ] + (["- *Excludes:* %s" % excludes] if excludes else []) + [
            "- *Done when:* it works.",
            "- *Outcome:*",
            "",
        ]))

    def _ready_json(self, repo, *args):
        r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--json", *args, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_mi_d21_goal_summary_line_reads_and_tc_d81_the_goal_word_is_fixed(self):
        _, repo = self._make_repo("dq-mi-d21-")
        self._goal(repo, 1, "active", "`SC-I1`")
        r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--target", "P-G1", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("target P-G1 (goal active): ", r.stdout)
        # TC-D81: the word and the letter are not settings, so a file that sets one stops the run.
        for text, key in (('[goals]\nword = "milestone"\n', "unknown key word in [goals]"),
                          ('[ids]\ngoal = "M"\n', "unknown key goal in [ids]"),
                          ('[ids]\nchange = "G"\n', "unknown key change in [ids]")):
            write(os.path.join(repo, "dq-design.toml"), "schema = 1\n" + text)
            r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, env=PKG_ENV)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(key, r.stderr)

    def test_tc_d81_a_project_file_that_sets_a_status_table_or_an_id_letter_stops_the_run(self):
        _, repo = self._make_repo("dq-tc-d81-")
        for text, key in (('[status.decision]\nproposed = "draft"\n', "unknown key decision in [status]"),
                          ('[ids]\ndecision = "A"\n', "unknown key decision in [ids]")):
            write(os.path.join(repo, "dq-design.toml"), "schema = 1\n" + text)
            r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, env=PKG_ENV)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(key, r.stderr)

    def test_mi_d22_goal_needs_another_goal_and_a_cycle_ends(self):
        _, repo = self._make_repo("dq-mi-d22-")
        self._goal(repo, 1, "planned", "`PA-I3`, `P-G2`")
        self._goal(repo, 2, "planned", "`PB-I2`, `P-G1`")
        data = self._ready_json(repo, "--target", "P-G2")
        ids = {it["id"] for it in data["items"]} | {it["id"] for it in data["sections"]["blocked"]}
        self.assertTrue({"PA-I3", "PB-I2"} <= ids, ids)
        self.assertNotIn("PA-I8", ids)
        self.assertEqual(data["target"]["kind"], "goal")

    def test_mi_d23_membership_follows_the_links_and_excludes_choices(self):
        _, repo = self._make_repo("dq-mi-d23-")

        def scope(number):
            data = self._ready_json(repo, "--target", "P-G%d" % number)
            return {it["id"] for rs in data["sections"].values() for it in rs}, data["target"]

        # An item pulls in what it depends on and what blocks it, and the decisions it covers.
        self._goal(repo, 1, "active", "`SC-I1`")
        ids, target = scope(1)
        self.assertTrue({"SC-I1", "PB-I1", "PA-I2"} <= ids, ids)
        # SC-I1, PB-I1, PA-I2, PA-I1 (done), SC-D1, PB-D1, PA-D1, and nothing else that covers those (MI-D28).
        self.assertNotIn("PB-I2", ids)
        self.assertNotIn("PA-Q1", ids)
        # A question pulls in only what answers it, not the item it blocks.
        self._goal(repo, 2, "active", "`PA-Q1`")
        ids, target = scope(2)
        self.assertEqual((ids, target["done"], target["total"]), ({"PA-Q1"}, 0, 1))
        # An excluded choice (one of the items a change spawned) is left out without a word.
        self._goal(repo, 3, "active", "`P-C1`", excludes="`SC-I1`")
        self.assertNotIn("SC-I1", scope(3)[0])
        # An excluded hard dependency stays a member: the goal cannot be met without it.
        self._goal(repo, 4, "active", "`SC-I1`", excludes="`PA-I2`")
        self.assertIn("PA-I2", scope(4)[0])

    def _scope(self, repo, number):
        data = self._ready_json(repo, "--target", "P-G%d" % number)
        return {it["id"] for rs in data["sections"].values() for it in rs}, data["target"]

    def test_mi_d34_builds_on_pulls_into_a_goal_blocks_nothing_and_is_not_a_hard_link(self):
        _, repo = self._make_repo("dq-mi-d34-")
        core = "design/service/core/implementation.md"
        old = "- *Implementation Item Dependencies:* `PB-I1`"
        # An id of any kind (here an implementation item and a decision) is read from the field.
        apply(repo, [(core, old, old + "\n- *Builds On:* `PA-I3`, `PA-D1`")])
        self._goal(repo, 1, "active", "`SC-I1`")
        ids, _ = self._scope(repo, 1)
        self.assertIn("PA-I3", ids)  # pulled into the goal like the other links (only items are listed there)
        # It blocks nothing: PA-I3 is unfinished and not in Blocked By, and SC-I1 is still ready once PB-I1 is.
        r = run(repo)
        own = [m for m in r[2] if "SC-I1" in m and m.split(":", 1)[0] in ("depends-unfinished", "depends-unknown", "blocked-by-unknown")]
        self.assertEqual(own, [])
        # Not a hard link: an excluded id it names is left out silently, where a hard one is a finding.
        self._goal(repo, 2, "active", "`SC-I1`", excludes="`PA-I3`")
        self.assertNotIn("PA-I3", self._scope(repo, 2)[0])
        self.assertNotIn("goal-excluded-needed", run(repo)[1])

    def test_mi_d28_a_decision_pulls_in_covering_items_only_when_it_is_meant(self):
        _, repo = self._make_repo("dq-mi-d28-")

        def members(needs):
            self._goal(repo, 1, "active", needs)
            return self._scope(repo, 1)[0]

        # PB-I1 and PB-I2 both cover PB-D1: from an item the decision brings no other item with it.
        self.assertNotIn("PB-I2", members("`PB-I1`"))
        self.assertTrue({"PB-I1", "PB-I2"} <= members("`PB-D1`"))
        # Reached both ways, whichever is followed first.
        self.assertIn("PB-I2", members("`PB-I1`, `PB-D1`"))
        self.assertIn("PB-I2", members("`PB-D1`, `PB-I1`"))
        # A change named in Needs means the whole of a decision it spawned.
        write(os.path.join(repo, "design", "changes", "2026", "P-C5-beta.md"),
              "# P-C5 Beta\n\nSummary: P-C5 Status: accepted Scope: project Desc: x.\n\n- *Spawned:* `PB-D1`\n")
        self.assertTrue({"PB-I1", "PB-I2"} <= members("`P-C5`"))
        # A question named in Needs does too; the same question behind an item's Blocked By does not.
        self.assertIn("PA-I2", members("`PA-Q2`"))
        apply(repo, [("design/platform/alpha/implementation.md", "Summary: PA-I5 Status: todo Blocked By: Desc",
                      "Summary: PA-I5 Status: blocked Blocked By: PA-Q2 Desc")])
        self.assertNotIn("PA-I2", members("`PA-I5`"))
        # A superseded decision passes on how it was reached.
        apply(repo, [
            ("design/platform/beta/design.md", "- **PB-D1** *(approved)* Beta decision.",
             "- **PB-D1** *(superseded; by PB-D2)* Beta decision.\n- **PB-D2** *(approved)* New one."),
            ("design/platform/beta/implementation.md", "### PB-I1 Wave 1 item",
             "### PB-I3 New work\n\nSummary: PB-I3 Status: todo Blocked By: Desc: x.\n\n- *Covers:* `PB-D2`\n\n"
             "### PB-I1 Wave 1 item"),
        ])
        self.assertNotIn("PB-I3", members("`PB-I1`"))
        self.assertIn("PB-I3", members("`PB-D1`"))

    def test_mi_d29_a_done_goal_another_goal_needs_is_one_finished_member(self):
        _, repo = self._make_repo("dq-mi-d29-")
        self._goal(repo, 1, "done", "`PB-D1`")  # its items are unfinished
        self._goal(repo, 2, "active", "`P-G1`")
        ids, target = self._scope(repo, 2)
        self.assertEqual((ids & {"PB-I1", "PB-I2"}, target["done"], target["total"]), (set(), 1, 1))
        # A goal that is not done is still followed.
        self._goal(repo, 1, "planned", "`PB-D1`")
        self.assertTrue({"PB-I1", "PB-I2"} <= self._scope(repo, 2)[0])

    def test_ov_d42_the_goals_index_has_no_count_for_a_done_goal(self):
        _, repo = self._make_repo("dq-ov-d42-")
        self._goal(repo, 1, "done", "`PA-I1`")
        self._goal(repo, 2, "active", "`PA-I1`")
        r = sh(repo, PY, "-m", "dq_design", "build", "--root", repo, env=PKG_ENV)
        with open(os.path.join(repo, "design", "goals.md"), encoding="utf-8") as fh:
            rows = {line.split("](")[0].lstrip("| ["): line.split(" | ") for line in fh if line.startswith("| [")}
        self.assertEqual((rows["P-G1"][3], rows["P-G2"][3]), ("", "2 / 2"), r.stderr)

    def test_mi_d24_work_of_active_goals_is_ordered_first(self):
        _, repo = self._make_repo("dq-mi-d24-")
        first = self._ready_json(repo, "--next", "--status", "ready-to-start")["items"][0]["id"]
        self.assertEqual(first, "PA-I2")
        self._goal(repo, 1, "planned", "`PA-I5`")
        self.assertEqual(self._ready_json(repo, "--next", "--status", "ready-to-start")["items"][0]["id"], "PA-I2")
        # PA-I5 covers PA-D1, which every covering item shares, so PA-I2 is left out to tell the two apart.
        self._goal(repo, 1, "active", "`PA-I5`", excludes="`PA-I2`")
        item = self._ready_json(repo, "--next", "--status", "ready-to-start")["items"][0]
        self.assertEqual((item["id"], item["goals"]), ("PA-I5", ["P-G1"]))
        self.assertIn("for P-G1", item["reason"])

    def test_mi_d25_settled_and_dropped_ids_and_progress(self):
        _, repo = self._make_repo("dq-mi-d25-")
        # PA-Q2 is settled by PA-D1: it pulls in the decision and the items that cover it.
        self._goal(repo, 1, "active", "`PA-Q2`")
        data = self._ready_json(repo, "--target", "P-G1")
        ids = {it["id"] for rs in data["sections"].values() for it in rs}
        self.assertTrue({"PA-I2", "PA-I5"} <= ids, ids)
        self.assertGreater(data["target"]["done"], 0)
        self.assertGreater(data["target"]["total"], data["target"]["done"])
        # A dropped item is skipped when reached through a link, and counted as finished when named.
        path = os.path.join(repo, "design", "platform", "alpha", "implementation.md")
        apply(repo, [(os.path.relpath(path, repo), "Summary: PA-I1 Status: done", "Summary: PA-I1 Status: dropped")])
        self._goal(repo, 2, "active", "`PA-I2`")
        self._goal(repo, 3, "active", "`PA-I1`")
        linked = self._ready_json(repo, "--target", "P-G2")["target"]
        named = self._ready_json(repo, "--target", "P-G3")["target"]
        self.assertEqual((linked["done"], linked["total"] - linked["done"] > 0), (1, True))  # only PA-D1 is finished
        self.assertEqual((named["done"], named["total"]), (1, 1))

    def test_ov_d39_ready_shows_goals_and_a_goal_with_nothing_left_waits(self):
        _, repo = self._make_repo("dq-ov-d39-")
        self.assertNotIn("goals", self._ready_json(repo))
        self._goal(repo, 1, "active", "`SC-I1`, `PB-I2`")  # PB-I2 is blocked by the open PA-Q1
        self._goal(repo, 2, "planned", "`PA-D1`")  # items covering it are not finished
        self._goal(repo, 3, "done", "`PA-I2`")
        data = self._ready_json(repo)
        goals = {g["id"]: g for g in data["goals"]}
        self.assertEqual(sorted(goals), ["P-G1", "P-G2"])
        self.assertTrue(goals["P-G1"]["holding"] and goals["P-G1"]["next_ready"], goals["P-G1"])
        self.assertIn("PA-Q1", goals["P-G1"]["holding"])
        r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, env=PKG_ENV)
        self.assertIn("Goals (2):", r.stdout)
        self.assertIn("held up by: ", r.stdout)
        r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--target", "P-G1", env=PKG_ENV)
        self.assertIn("held up by: ", r.stdout)
        # A goal whose only member is finished waits on the user to mark it done.
        write(os.path.join(repo, "design", "goals", "P-G2-goal.md"),
              "# P-G2 Done already\n\nSummary: P-G2 Status: active Desc: x.\n\n- *Needs:* `PA-Q2`\n")
        self._goal(repo, 4, "active", "`P-C4`")
        write(os.path.join(repo, "design", "changes", "2026", "P-C4-gone.md"),
              "# P-C4 Gone\n\nSummary: P-C4 Status: rejected Scope: project Desc: x.\n")
        waiting = [w for w in self._ready_json(repo, "--waiting")["items"] if w["kind"] == "goal"]
        self.assertEqual([(w["id"], w["action"]) for w in waiting], [("P-G4", "close")])

    def test_ov_d39_status_page_and_goals_index(self):
        _, repo = self._make_repo("dq-ov-d39-pages-")

        def read(*parts):
            with open(os.path.join(repo, *parts), encoding="utf-8") as fh:
                return fh.read()

        def cmd(*args):
            return sh(repo, PY, "-m", "dq_design", *args, "--root", repo, env=PKG_ENV)

        # Without goals there is no section, no index and no finding.
        self.assertEqual(cmd("build").returncode, 0)
        self.assertNotIn("Goals: planned", read("design", "STATUS.md"))
        self.assertFalse(os.path.exists(os.path.join(repo, "design", "goals.md")))
        self.assertNotIn("goals-stale", cmd("check").stderr)
        self._goal(repo, 1, "active", "`SC-I1`")
        self.assertIn("check[goals-stale]", cmd("check").stderr)
        r = cmd("build")
        self.assertNotIn("goals-stale", r.stderr)
        self.assertIn("## Goals: planned and active", read("design", "STATUS.md"))
        self.assertIn("## active (1)", read("design", "goals.md"))
        self.assertIn("P-G1", read("design", "goals.md"))
        page = read("target", "design-overview.html")
        self.assertIn("<h2>Goals: planned and active</h2>", page)
        self.assertIn("design/goals.md.html", page)
        self.assertNotIn("goals-stale", cmd("check").stderr)
        # Removing the last goal leaves an index that says there is none.
        os.remove(os.path.join(repo, "design", "goals", "P-G1-goal.md"))
        self.assertIn("check[goals-stale]", cmd("check").stderr)
        cmd("build")
        self.assertIn("No goal is recorded.", read("design", "goals.md"))

    def test_mi_d26_folded_change_and_a_needed_goals_own_exclusions(self):
        _, repo = self._make_repo("dq-mi-d26-")

        def scope(number):
            data = self._ready_json(repo, "--target", "P-G%d" % number)
            return {it["id"] for rs in data["sections"].values() for it in rs}

        # A folded change pulls in what the change it was folded into spawned.
        write(os.path.join(repo, "design", "changes", "2026", "P-C3-folded.md"),
              "# P-C3 Folded\n\nSummary: P-C3 Status: superseded; by P-C1 Scope: project Desc: x.\n")
        self._goal(repo, 1, "active", "`P-C3`")
        self.assertIn("SC-I1", scope(1))
        # A goal another goal needs applies its own exclusions, and they do not reach the outer goal's own needs.
        self._goal(repo, 2, "planned", "`P-C1`", excludes="`SC-I1`")
        self._goal(repo, 3, "active", "`P-G2`")
        self.assertNotIn("SC-I1", scope(3))
        self._goal(repo, 3, "active", "`P-G2`, `SC-I1`")
        self.assertIn("SC-I1", scope(3))

    def test_mi_d18_waves_scores_filters_waiting_change_progress_worktrees_and_since(self):
        tmp, repo = self._make_repo("dq-mi-d18-")

        # Dependency waves and transitive unblock + chain score: PA-I2 (wave 0) -> PB-I1 (wave 1) -> SC-I1 (wave 2).
        ro = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--order", "--json", env=PKG_ENV)
        self.assertEqual(ro.returncode, 0, ro.stderr)
        odata = json.loads(ro.stdout)
        self.assertIn("PA-I2", odata["waves"]["0"])
        self.assertEqual(odata["waves"]["1"], ["PB-I1"])
        self.assertEqual(odata["waves"]["2"], ["SC-I1"])
        o_by_id = {it["id"]: it for it in odata["items"]}
        self.assertEqual(o_by_id["PA-I2"]["unblocks"], ["PB-I1", "SC-I1"])
        self.assertEqual(o_by_id["PA-I2"]["score_parts"], {"transitive_unblocks": 2, "chain_length": 2})
        self.assertEqual(o_by_id["PA-I2"]["score"], 4)

        # Filters: --layer, --subsystem, --kind, --status, --tracks.
        rf = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--kind", "research", "--ids", env=PKG_ENV)
        self.assertEqual(rf.stdout.splitlines(), ["PA-R1"])
        rs = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--status", "in-progress", "--ids", env=PKG_ENV)
        self.assertEqual(rs.stdout.splitlines(), ["PA-I8"])
        rt = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--tracks", "--json", env=PKG_ENV)
        self.assertIn("PA", json.loads(rt.stdout)["tracks"])

        # --target on a change computes Spawned: done/total progress and next_ready.
        rc = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--target", "P-C1", "--json", env=PKG_ENV)
        self.assertEqual(rc.returncode, 0, rc.stderr)
        cdata = json.loads(rc.stdout)
        self.assertEqual(cdata["target"]["done"], 1)
        self.assertEqual(cdata["target"]["total"], 4)
        self.assertEqual(cdata["target"]["next_ready"], "PA-I2")
        self.assertEqual([it["id"] for it in cdata["items"]], ["PA-I2"])

        # Waiting queue: approve (PA-D2), answer (PA-Q1), review (PA-I8), close (P-C2).
        rw = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--waiting", "--json", env=PKG_ENV)
        self.assertEqual(rw.returncode, 0, rw.stderr)
        w_by_id = {it["id"]: it for it in json.loads(rw.stdout)["items"]}
        self.assertEqual(w_by_id["PA-D2"]["action"], "approve")
        self.assertEqual(w_by_id["PA-Q1"]["action"], "answer")
        self.assertNotIn("PA-D3", w_by_id)  # a `deferred` tag names nothing to wait on (MI-D37 (2)); `blocked; by` is MI-I19's
        self.assertEqual(w_by_id["PA-I8"]["action"], "review")
        self.assertEqual(w_by_id["P-C2"]["action"], "close")

        # --worktrees: sibling worktree marks PA-I2 as `in progress` without merging into current tree.
        wt_dir = os.path.join(tmp, "wt-branch")
        git(repo, "worktree", "add", "-q", "-b", "feature-wt", wt_dir)
        wt_impl = os.path.join(wt_dir, "design", "platform", "alpha", "implementation.md")
        with open(wt_impl, encoding="utf-8") as fh:
            txt = fh.read()
        write(wt_impl, txt.replace("Summary: PA-I2 Status: todo ", "Summary: PA-I2 Status: in progress "))
        rwt = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--worktrees", "--json", env=PKG_ENV)
        self.assertEqual(rwt.returncode, 0, rwt.stderr)
        wt_data = json.loads(rwt.stdout)
        pa_i2 = {it["id"]: it for it in wt_data["items"]}["PA-I2"]
        self.assertEqual(pa_i2["status"], "todo")  # not merged!
        self.assertEqual([w["branch"] for w in pa_i2["other_worktrees"]], ["feature-wt"])

        # --since: complete PA-I2 and unblock PB-I1 in working tree, then query --since HEAD.
        alpha_impl = os.path.join(repo, "design", "platform", "alpha", "implementation.md")
        with open(alpha_impl, encoding="utf-8") as fh:
            atxt = fh.read()
        write(alpha_impl, atxt.replace("Summary: PA-I2 Status: todo ", "Summary: PA-I2 Status: done "))
        beta_impl = os.path.join(repo, "design", "platform", "beta", "implementation.md")
        with open(beta_impl, encoding="utf-8") as fh:
            btxt = fh.read()
        write(beta_impl, btxt.replace("Summary: PB-I1 Status: blocked Blocked By: PA-I2 ", "Summary: PB-I1 Status: todo Blocked By: "))
        rsince = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--since", "HEAD", "--json", env=PKG_ENV)
        self.assertEqual(rsince.returncode, 0, rsince.stderr)
        since = json.loads(rsince.stdout)["since"]
        self.assertIn("PA-I2", since["completed"])
        self.assertIn("PB-I1", since["newly_ready"])

    def test_ov_d29_ready_output_formats_and_versioned_json(self):
        from dq_design import package_version
        ver = package_version()
        _, repo = self._make_repo("dq-ov-d29-")

        # Ready-only text output (--ready): versioned count header + one line per item.
        r = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertTrue(lines[0].startswith("dq-design %s · ready: 6 — PA 6" % ver), lines[0])
        self.assertIn("PA-I2", lines[1])
        self.assertIn("wave 0, unblocks 2", lines[1])

        # --explain, --order, --tracks, --next, --ids, --field, --limit.
        rexp = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--explain", "--limit", "1", env=PKG_ENV)
        self.assertEqual(rexp.returncode, 0, rexp.stderr)
        self.assertIn("transitive_unblocks=2, chain_length=2", rexp.stdout)
        self.assertIn("unblocks: PB-I1, SC-I1", rexp.stdout)

        rord = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--order", env=PKG_ENV)
        self.assertIn("Wave 0 (ready):", rord.stdout)
        self.assertIn("Wave 1:", rord.stdout)
        self.assertIn("Wave 2:", rord.stdout)

        rtrk = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--tracks", env=PKG_ENV)
        self.assertIn("PA (Alpha): 6", rtrk.stdout)

        rnxt = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--next", "--status", "ready-to-start", env=PKG_ENV)
        self.assertEqual(len(rnxt.stdout.splitlines()), 2)
        self.assertIn("PA-I2", rnxt.stdout)

        rids = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--ids", "--limit", "2", env=PKG_ENV)
        self.assertEqual(len(rids.stdout.splitlines()), 2)
        self.assertEqual(rids.stdout.splitlines()[0], "PA-I2")

        rfld = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--field", "stage", "--limit", "1", env=PKG_ENV)
        self.assertEqual(rfld.stdout.strip(), "ready to start")

        # --json: starts with format=1 and version, carries counts, checkout and structured items.
        rjs = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, "--json", env=PKG_ENV)
        data = json.loads(rjs.stdout)
        self.assertEqual(list(data)[:2], ["format", "version"])
        self.assertEqual(data["format"], 1)
        self.assertEqual(data["version"], ver)
        for key in ("id", "kind", "status", "stage", "title", "reason", "blockers", "wave", "score", "unblocks", "where"):
            self.assertIn(key, data["items"][0])

    def test_ov_d30_combined_view_open_changes_and_ai_guidance(self):
        from dq_design import config, package_version
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model
        from dq_design.model import ready as ready_model
        from dq_design.output import ready as ready_out

        ver = package_version()
        _, repo = self._make_repo("dq-ov-d30-")
        # Add an open change so all four buckets are non-empty.
        write(
            os.path.join(repo, "design", "changes", "2026", "P-C9-candidate-idea.md"),
            "# P-C9 Candidate idea\n\n"
            "Summary: P-C9 Status: open Scope: project Desc: Try a new query mode.\n\n"
            "- *Created:* 2026-12-08\n"
            "- *Spawned:*\n"
            "- *Outcome:*\n",
        )
        cfg = config.load(repo, None)
        grammar = Grammar(cfg, repo)
        model = build_model.build(grammar)

        res = ready_model.query(model, grammar, mode="combined")
        self.assertEqual(res["mode"], "combined")
        self.assertEqual(res["counts"]["open_changes"], 1)
        self.assertEqual([r["id"] for r in res["sections"]["open_changes"]], ["P-C9"])

        txt = ready_out.render_text(res)
        first = txt.splitlines()[0]
        self.assertIn("dq-design %s · ready: " % ver, first)
        self.assertIn("blocked: ", first)
        self.assertIn("waiting: ", first)
        self.assertIn("open changes: 1", first)
        self.assertIn("Ready (", txt)
        self.assertIn("Blocked (", txt)
        self.assertIn("Waiting on a person (", txt)
        self.assertIn("Open changes (1):", txt)
        self.assertIn("P-C9  [project]  Candidate idea", txt)

        # --ai text output includes guidance header and next steps.
        txt_ai = ready_out.render_text(res, ai=True)
        self.assertIn("AI Guidance: ", txt_ai)
        self.assertNotIn("  next: ", txt_ai)

        # --ai --json attaches structured guidance under top-level "ai" key while keeping format=1.
        js_ai = json.loads(ready_out.render_json(res, ai=True))
        self.assertEqual(js_ai["format"], 1)
        self.assertEqual(js_ai["version"], ver)
        self.assertIn("sections", js_ai)
        self.assertEqual([r["id"] for r in js_ai["sections"]["open_changes"]], ["P-C9"])
        self.assertIn("ai", js_ai)
        self.assertEqual(list(js_ai["ai"].keys()), ["state", "summary", "next_steps"])
        self.assertEqual(js_ai["ai"]["state"], "work-available")
        self.assertTrue(js_ai["ai"]["next_steps"])

        # Empty implementation queue with only open changes reports state="open-changes".
        empty_res = {
            "mode": "combined",
            "counts": {
                "total": 1, "by_subsystem": {}, "ready": 0, "ready_to_start": 0,
                "ready_to_refine": 0, "in_progress": 0, "blocked": 0, "waiting": 0, "open_changes": 1,
            },
            "checkout": {"worktree": repo, "branch": "main"},
            "items": res["sections"]["open_changes"],
            "sections": {"ready": [], "blocked": [], "waiting": [], "open_changes": res["sections"]["open_changes"]},
            "subs": {},
        }
        g_open = ready_out.build_ai_guidance(empty_res)
        self.assertEqual(g_open["state"], "open-changes")
        self.assertIn("open change", g_open["summary"])

    def test_ov_d44_ai_instruction_is_one_line_in_a_fixed_order(self):
        from dq_design.output import ready as ready_out

        def result(counts, records=(), waiting=(), target=None):
            c = {"ready": 0, "ready_to_start": 0, "ready_to_refine": 0, "in_progress": 0, "blocked": 0,
                 "waiting": 0, "open_changes": 0}
            c.update(counts)
            res = {"mode": "combined", "counts": c,
                   "sections": {"ready": list(records), "blocked": [], "waiting": list(waiting), "open_changes": []}}
            if target:
                res["target"] = target
            return res

        start = {"id": "PA-I2", "stage": "ready to start"}
        prog = {"id": "PA-I1", "stage": "in progress"}
        refine = {"id": "PA-I4", "stage": "ready to refine"}
        text = ready_out.build_ai_instruction
        # Waiting on a person comes first, even with ready work, and names no id.
        got = text(result({"waiting": 2, "waiting_by_action": {"approve": 1, "answer": 1}, "ready_to_start": 1,
                           "open_changes": 1}, [start]))
        self.assertEqual(got, "Ask the user to approve proposed decisions, answer todo questions")
        # Then in progress, ready to start, ready to refine, and only then open changes (OV-D46 (1)).
        self.assertEqual(text(result({"open_changes": 1, "ready_to_start": 1}, [start])), "Start PA-I2")
        self.assertEqual(text(result({"in_progress": 1, "ready_to_start": 1}, [start, prog])), "Finish PA-I1")
        self.assertEqual(text(result({"ready_to_start": 1}, [start])), "Start PA-I2")
        self.assertEqual(text(result({"ready_to_refine": 1, "open_changes": 1}, [refine])), "Refine PA-I4")
        self.assertEqual(text(result({"open_changes": 1})), "Ask the user to accept an open change")
        # Only blocked items: the blocker that most of them name.
        res = result({"blocked": 2})
        res["sections"]["blocked"] = [
            {"id": "PA-I5", "stage": "blocked", "blockers": [{"id": "PA-Q1"}, {"id": "PA-I2"}]},
            {"id": "PA-I6", "stage": "blocked", "blockers": [{"id": "PA-I2"}]}]
        self.assertEqual(text(res), "Nothing is ready. Resolve the blocker of PA-I2")
        # Nothing left.
        self.assertEqual(text(result({})), "Nothing is left. Ask the user what to do next")
        self.assertEqual(text(result({}, target={"id": "P-C1", "nothing_left": False})),
                         "This target is done. Ask the user what to do next")
        self.assertEqual(text(result({}, target={"id": "P-C1", "nothing_left": True})),
                         "Check 'Done when:' and mark P-C1 done")

    def test_ov_d46_open_changes_rank_below_implementation_work_and_a_target_names_the_lowest_one(self):
        from dq_design.output import ready as ready_out

        def result(counts, changes=(), target=None, blocked=()):
            c = {"ready": 0, "ready_to_start": 0, "ready_to_refine": 0, "in_progress": 0, "blocked": len(blocked),
                 "waiting": 0, "open_changes": len(changes)}
            c.update(counts)
            res = {"mode": "combined", "counts": c,
                   "sections": {"ready": [], "blocked": list(blocked), "waiting": [],
                                "open_changes": [{"id": i, "stage": "open change"} for i in changes]}}
            if target:
                res["target"] = target
            return res

        text = ready_out.build_ai_instruction
        # Without a target an agent is told to ask the user; it never accepts a change on its own.
        self.assertEqual(text(result({}, ["P-C10", "P-C9"])), "Ask the user to accept an open change")
        # With a target the lowest id in scope is named, by number.
        target = {"id": "P-C9", "nothing_left": False}
        self.assertEqual(text(result({}, ["P-C10", "P-C9"], target)), "Ask the user whether to accept P-C9")
        # Open changes still rank above blocked items.
        blocked = [{"id": "PA-I5", "stage": "blocked", "blockers": [{"id": "PA-I2"}]}]
        self.assertEqual(text(result({}, ["P-C9"], blocked=blocked)), "Ask the user to accept an open change")
        # Nothing in scope: the rows after it apply.
        self.assertEqual(text(result({}, [], target)), "This target is done. Ask the user what to do next")

    def test_ov_d44_ai_text_is_a_flat_list_without_subsystems_hint_or_wave(self):
        from dq_design import config
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model
        from dq_design.model import ready as ready_model
        from dq_design.output import ready as ready_out

        _, repo = self._make_repo("dq-ov-d44-")
        write(
            os.path.join(repo, "design", "changes", "2026", "P-C9-candidate-idea.md"),
            "# P-C9 Candidate idea\n\n"
            "Summary: P-C9 Status: open Scope: project Desc: Try a new query mode.\n\n"
            "- *Created:* 2026-12-08\n"
            "- *Spawned:*\n"
            "- *Outcome:*\n",
        )
        grammar = Grammar(config.load(repo, None), repo)
        res = ready_model.query(build_model.build(grammar), grammar, mode="combined")
        plain = ready_out.render_text(res)
        ai = ready_out.render_text(res, ai=True)
        # The plain text is as before: headings, wave and subsystems.
        self.assertIn("Ready (", plain)
        self.assertIn("wave ", plain)
        self.assertIn("Subsystems (", plain)
        self.assertNotIn("AI Guidance", plain)
        # The `--ai` text has one guidance line and a flat list.
        lines = ai.splitlines()
        self.assertEqual(len([ln for ln in lines if ln.startswith("AI Guidance:")]), 1)
        self.assertNotIn("AI guidance [", ai)
        self.assertNotIn("Subsystems", ai)
        self.assertNotIn("Answer from this output", ai)
        self.assertNotIn("--explain", ai)
        self.assertNotIn("wave ", ai)
        self.assertFalse([ln for ln in lines if not ln])
        for heading in ("Ready (", "Blocked (", "Waiting on a person (", "Open changes ("):
            self.assertNotIn(heading, ai)
        items = [ln for ln in lines if ln.startswith("- ")]
        self.assertTrue(items)
        self.assertTrue(any("[ready to start]" in ln and "unblocks " in ln for ln in items))
        self.assertTrue(any(ln.startswith("- P-C9  [open change]  Candidate idea") for ln in items))
        # The JSON keeps its `ai` key.
        self.assertIn("ai", json.loads(ready_out.render_json(res, ai=True)))

    def test_tc_d78_the_guide_and_the_instruction_section_name_ready_next_ai(self):
        from dq_design import instructions

        _, repo = self._make_repo("dq-tc-d78-")
        guide = sh(repo, PY, "-m", "dq_design", "skill", "--root", repo, env=PKG_ENV).stdout
        self.assertIn("dq-design ready --next --ai", guide)
        self.assertIn("dq-design ready --ai", guide)  # the full view stays, for an overview
        self.assertNotIn("`dq-design ready --ai` for what is next", guide)
        self.assertIn("dq-design ready --next --ai", instructions.section("design"))

    def test_tc_d80_the_guide_lists_the_six_item_types(self):
        _, repo = self._make_repo("dq-tc-d80-")
        guide = sh(repo, PY, "-m", "dq_design", "skill", "--root", repo, env=PKG_ENV).stdout
        self.assertIn("## Item types", guide)
        section = guide.split("## Item types", 1)[1].split("\n## ", 1)[0]
        for name in ("Decision", "Question", "Research topic", "Implementation item", "Change", "Goal"):
            self.assertIn("- **%s**" % name, section)
        # Where each lives, where it starts, and who moves it on.
        self.assertIn("design.md", section)
        self.assertIn("implementation.md", section)
        self.assertIn("-<slug>.md", section)
        for start in ("`*(proposed)*`", "`*(todo)*`", "`todo`", "`open`", "`planned`"):
            self.assertIn(start, section)
        self.assertNotIn("`*(open)*`", section)  # TC-D90: a question starts `*(todo)*`
        self.assertIn("Starts `*(todo)*`; a question is done by a decision", section)
        self.assertIn("only the user approves it", section)
        self.assertIn("only the user marks it `done`", section)
        # The id letters are said once, in the list, not again in the rule.
        self.assertNotIn("question (`-Q<n>`)", guide)

    def test_ov_d46_next_returns_the_one_item_the_guidance_names(self):
        from dq_design import config
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model
        from dq_design.model import ready as ready_model
        from dq_design.output import ready as ready_out

        _, repo = self._make_repo("dq-tc-d78-")
        write(
            os.path.join(repo, "design", "changes", "2026", "P-C9-candidate-idea.md"),
            "# P-C9 Candidate idea\n\n"
            "Summary: P-C9 Status: open Scope: project Desc: Try a new query mode.\n\n"
            "- *Created:* 2026-12-08\n"
            "- *Spawned:*\n"
            "- *Outcome:*\n",
        )
        grammar = Grammar(config.load(repo, None), repo)
        model = build_model.build(grammar)
        def next_text(**kw):
            res = ready_model.query(model, grammar, mode="next", **kw)
            return res, ready_out.render_text(res, ai=True).splitlines()

        # The line and the one item come from the same row (OV-D46 (2), (3)). Waiting comes first.
        res, lines = next_text()
        self.assertEqual([r["id"] for r in res["items"]], ["PA-D2"])
        self.assertIn("AI Guidance: Ask the user to approve PA-D2", lines)
        self.assertTrue([ln for ln in lines if ln.startswith("- PA-D2  [waiting: approve]")])
        self.assertEqual(lines[-1], "read it with: dq-design show PA-D2")
        res, lines = next_text(status="ready-to-start")
        self.assertEqual([r["id"] for r in res["items"]], ["PA-I2"])
        self.assertIn("AI Guidance: Start PA-I2", lines)
        res, lines = next_text(kind="change")
        self.assertEqual([r["id"] for r in res["items"]], ["P-C2"])
        self.assertIn("AI Guidance: Ask the user to close P-C2", lines)
        # An open change: no single item without a target, the one change with it. An agent only asks.
        res, lines = next_text(kind="change", status="open")
        self.assertEqual(res["items"], [])
        self.assertIn("AI Guidance: Ask the user to accept an open change. "
                      "Get the list via dq-design ready --ai --kind change", lines)
        res, lines = next_text(kind="change", status="open", target="P-C9")
        self.assertEqual([r["id"] for r in res["items"]], ["P-C9"])
        self.assertIn("AI Guidance: Ask the user whether to accept P-C9", lines)
        self.assertTrue([ln for ln in lines if ln.startswith("- P-C9  [open change]")])
        # Without `--ai` the text names the same item, and the JSON carries it in `items`.
        self.assertIn("P-C9", ready_out.render_text(res))
        self.assertEqual([i["id"] for i in json.loads(ready_out.render_json(res, ai=True))["items"]], ["P-C9"])

    def test_ov_d31_ai_guidance_names_top_item_and_waiting_breakdown(self):
        from dq_design.output import ready as ready_out

        def rec(ident, stage):
            return {"id": ident, "stage": stage}

        def result(ready, waiting_by_action, start_n):
            waiting_n = sum(waiting_by_action.values())
            return {
                "mode": "combined",
                "counts": {
                    "total": 0, "by_subsystem": {}, "ready": len(ready), "ready_to_start": start_n,
                    "ready_to_refine": 0, "in_progress": 0, "blocked": 1, "waiting": waiting_n,
                    "waiting_by_action": waiting_by_action, "open_changes": 0,
                },
                "checkout": {},
                "items": [],
                "sections": {"ready": ready, "blocked": [], "waiting": [], "open_changes": []},
                "subs": {},
            }

        # The top item is named: no `--next` follow-up, a waiting breakdown, and a drill-down instruction.
        g = ready_out.build_ai_guidance(result([rec("PA-I2", "ready to start")], {"approve": 2, "answer": 1}, 1))
        text = g["summary"] + " " + " ".join(g["next_steps"])
        self.assertNotIn("--next", text)
        self.assertIn("PA-I2", text)
        self.assertIn("2 approve, 1 answer", g["summary"])
        self.assertIn("Answer from this output", g["next_steps"][-1])

        # Nothing ready: the waiting step names each pending action.
        g0 = ready_out.build_ai_guidance(result([], {"approve": 1, "close": 2}, 0))
        self.assertEqual(g0["state"], "waiting-on-person")
        self.assertIn("1 approve, 2 close", g0["summary"])
        self.assertIn("approve proposed decisions, close finished changes", g0["next_steps"][0])

        # Zero actions are omitted from the breakdown.
        self.assertNotIn("answer", ready_out.build_ai_guidance(result([], {"approve": 1}, 0))["summary"])

        # The query records the full breakdown in counts.
        from dq_design import config
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model
        from dq_design.model import ready as ready_model
        _, repo = self._make_repo("dq-ov-d31-")
        grammar = Grammar(config.load(repo, None), repo)
        res = ready_model.query(build_model.build(grammar), grammar, mode="combined")
        self.assertEqual(sum(res["counts"]["waiting_by_action"].values()), res["counts"]["waiting"])

    def test_ov_d37_ready_shows_the_state_of_each_subsystem(self):
        from dq_design import config
        from dq_design.grammar import Grammar
        from dq_design.model import build as build_model
        from dq_design.model import ready as ready_model
        _, repo = self._make_repo("dq-ov-d37-")
        grammar = Grammar(config.load(repo, None), repo)
        model = build_model.build(grammar)
        res = ready_model.query(model, grammar, mode="combined")
        rows = res["subsystem_state"]
        self.assertTrue(rows)
        # The figures equal the STATUS.md rollups.
        by_prefix = {s["prefix"]: s["c"] for layer in model["layers"] for s in layer["subsystems"]}
        for row in rows:
            c = by_prefix[row["subsystem"]]
            self.assertEqual(row["open_items"], c["i_active"] + c["i_todo"] + c["i_blocked"])
            self.assertEqual(row["open_questions"], c["q_todo"])
            self.assertEqual(row["proposed_decisions"], c["d_proposed"])
            self.assertEqual(row["percent_done"], round(build_model.percent(c)))
            self.assertGreater(row["open_items"] + row["open_questions"] + row["proposed_decisions"], 0)
        # A subsystem with nothing left is left out (quiet case); a filter narrows the list.
        left = {r["subsystem"] for r in rows}
        self.assertTrue(set(by_prefix) - left or all(r["open_items"] for r in rows))
        one = ready_model.query(model, grammar, mode="combined", subsystem=rows[0]["subsystem"] + "-")
        self.assertEqual([r["subsystem"] for r in one["subsystem_state"]], [rows[0]["subsystem"]])
        # Single-section modes carry no such key; the text and the JSON carry the figures.
        self.assertNotIn("subsystem_state", ready_model.query(model, grammar, mode="ready"))

        def ready_cmd(*extra):
            return sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, *extra, env=PKG_ENV)

        txt = ready_cmd().stdout
        self.assertRegex(txt, r"Subsystems \(\d+\):\n  " + rows[0]["subsystem"] + r"-  (\d+% done|no items), \d+ open items")
        js = json.loads(ready_cmd("--json").stdout)
        self.assertEqual(js["subsystem_state"], json.loads(json.dumps(rows)))
        for key in ("format", "version", "mode", "counts", "checkout", "items", "sections", "sections_meta"):
            self.assertIn(key, js)

    def test_ov_d32_ov_d33_ov_d34_bounded_combined_output(self):
        _, repo = self._make_repo("dq-ov-d32-")

        def ready_cmd(*extra):
            return sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, *extra, env=PKG_ENV)

        # OV-D32: default combined text is capped per section, with `N of M`, `... N more` and the waiting breakdown.
        txt = ready_cmd().stdout
        self.assertIn("Ready (6):", txt)  # under the budget of 10: no cap
        self.assertIn("Blocked (3 of 5):", txt)
        self.assertIn("... 2 more (dq-design ready --blocked)", txt)
        self.assertRegex(txt, r"Waiting on a person \(3 of 4:[^)]*(approve|answer)[^)]*\):")
        self.assertIn("... 1 more (dq-design ready --waiting)", txt)

        # Single-section modes stay unbounded.
        self.assertEqual(len(ready_cmd("--blocked", "--ids").stdout.splitlines()), 5)

        # OV-D33: --all lifts the budgets; --limit applies a uniform cap; both together are a usage error.
        full = ready_cmd("--all").stdout
        self.assertIn("Blocked (5):", full)
        self.assertNotIn("more (", full)
        lim = ready_cmd("--limit", "2").stdout
        self.assertIn("Ready (2 of 6", lim)
        self.assertIn("... 4 more (dq-design ready --ready)", lim)
        self.assertEqual(ready_cmd("--all", "--limit", "2").returncode, 2)

        # OV-D34: JSON is uncapped by default and reports total/shown/truncated per section.
        js = json.loads(ready_cmd("--json").stdout)
        self.assertEqual(len(js["sections"]["blocked"]), 5)
        self.assertEqual(js["sections_meta"]["blocked"], {"total": 5, "shown": 5, "truncated": False})
        jl = json.loads(ready_cmd("--json", "--limit", "2").stdout)
        self.assertEqual(len(jl["sections"]["blocked"]), 2)
        self.assertEqual(jl["sections_meta"]["blocked"], {"total": 5, "shown": 2, "truncated": True})

    def test_tc_d10_ready_cli_command_read_only_and_skill_guide(self):
        _, repo = self._make_repo("dq-tc-d10-")
        before = set(os.listdir(repo))
        r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(set(os.listdir(repo)), before)  # read-only: writes no target/ or STATUS.md

        # Invalid flags exit 2 cleanly.
        self.assertEqual(sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--target", "NO-I1", env=PKG_ENV).returncode, 2)
        self.assertEqual(sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--field", "nope", env=PKG_ENV).returncode, 2)
        self.assertEqual(sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--blocked", "--waiting", env=PKG_ENV).returncode, 2)
        self.assertEqual(sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, "--since", "no-such-ref-xyz", env=PKG_ENV).returncode, 2)

        # Skill guide recommends `dq-design ready`.
        rsk = sh(repo, PY, "-m", "dq_design", "skill", "--root", repo, env=PKG_ENV)
        self.assertEqual(rsk.returncode, 0, rsk.stderr)
        self.assertIn("dq-design ready", rsk.stdout)

    def test_tc_d16_ready_combined_default_explicit_ready_and_ai_flag(self):
        _, repo = self._make_repo("dq-tc-d16-")
        write(
            os.path.join(repo, "design", "changes", "2026", "P-C9-open-idea.md"),
            "# P-C9 Open idea\n\n"
            "Summary: P-C9 Status: open Scope: PA Desc: Candidate change.\n\n"
            "- *Created:* 2026-12-08\n"
            "- *Spawned:*\n"
            "- *Outcome:*\n",
        )

        # Default `ready` with no mode flag runs the combined view.
        r = sh(repo, PY, "-m", "dq_design", "ready", "--root", repo, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Ready (", r.stdout)
        self.assertIn("Blocked (", r.stdout)
        self.assertIn("Waiting on a person (", r.stdout)
        self.assertIn("Open changes (1):", r.stdout)
        self.assertIn("P-C9  [PA]  Open idea", r.stdout)

        # Explicit `--ready` shows only ready items (no Blocked/Waiting/Open changes sections).
        rr = sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--root", repo, env=PKG_ENV)
        self.assertEqual(rr.returncode, 0, rr.stderr)
        self.assertNotIn("Blocked (", rr.stdout)
        self.assertNotIn("Open changes (", rr.stdout)

        # `--ready` is mutually exclusive with other mode flags.
        self.assertEqual(
            sh(repo, PY, "-m", "dq_design", "ready", "--ready", "--blocked", "--root", repo, env=PKG_ENV).returncode, 2
        )

        # `--ai` adds AI guidance in text and under top-level "ai" in JSON.
        rai = sh(repo, PY, "-m", "dq_design", "ready", "--ai", "--root", repo, env=PKG_ENV)
        self.assertEqual(rai.returncode, 0, rai.stderr)
        self.assertIn("AI Guidance: ", rai.stdout)
        self.assertNotIn("  next: ", rai.stdout)

        rjs = sh(repo, PY, "-m", "dq_design", "ready", "--ai", "--json", "--root", repo, env=PKG_ENV)
        self.assertEqual(rjs.returncode, 0, rjs.stderr)
        data = json.loads(rjs.stdout)
        self.assertEqual(data["mode"], "combined")
        self.assertIn("sections", data)
        self.assertIn("ai", data)
        self.assertEqual(data["ai"]["state"], "work-available")
        self.assertTrue(data["ai"]["next_steps"])

        # Bundled skill guide documents `ready --ai` and points to `ready --help` for the rest (TC-D25).
        rsk = sh(repo, PY, "-m", "dq_design", "skill", "--root", repo, env=PKG_ENV)
        self.assertEqual(rsk.returncode, 0, rsk.stderr)
        self.assertIn("dq-design ready --next --ai", rsk.stdout)  # TC-D78 (1)
        self.assertIn("dq-design ready --ai", rsk.stdout)
        self.assertIn("dq-design ready --help", rsk.stdout)


class GitResilienceTests(unittest.TestCase):
    """Git config-isolation retry fallback, stderr diagnostics, and fail-closed/fallback checks (TC-D14, CX-D13, CS-D9)."""

    def test_tc_d14_git_retries_isolated_on_bad_global_config_and_surfaces_stderr(self):
        from unittest import mock
        from dq_design import git as dq_git

        tmp = tempfile.mkdtemp(prefix="dq_tc_d14_")
        self.addCleanup(shutil.rmtree, tmp, True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)

        # A broken global gitconfig causes normal git calls to exit non-zero (128).
        bad_cfg = os.path.join(tmp, "bad.gitconfig")
        with open(bad_cfg, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("[broken\n")
        env = dict(PKG_ENV)
        env["GIT_CONFIG_GLOBAL"] = bad_cfg

        # Running check --strict from inside the repo (no --root) exercises default_root(), repo_files(),
        # approval_guard(), last_change(), and blame_times() — all must recover via config-isolated retry.
        r = sh(repo, PY, "-m", "dq_design", "check", "--strict", env=env)
        self.assertEqual(r.returncode, 0, r.stderr + "\n" + r.stdout)

        # extract_tree() also recovers via config-isolated retry.
        dest = os.path.join(tmp, "extracted")
        os.makedirs(dest)
        with mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": bad_cfg}):
            ok = dq_git.extract_tree(repo, "HEAD", ["design/README.md"], dest)
        self.assertTrue(ok)
        self.assertTrue(os.path.isfile(os.path.join(dest, "design", "README.md")))

        # Normal successful calls do NOT retry or force isolated config.
        calls = []
        fake_ok = subprocess.CompletedProcess(["git"], 0, stdout="ok\n", stderr="")

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs.get("env")))
            return fake_ok

        with mock.patch("dq_design.git.subprocess.run", side_effect=fake_run):
            out, err = dq_git.run_git_result(repo, "rev-parse", "HEAD")
        self.assertEqual(out, "ok\n")
        self.assertEqual(err, "")
        self.assertEqual(len(calls), 1)
        self.assertIsNone(calls[0][1])

        # Genuine git failure captures stderr in run_git_result() and surfaces it in default_root().
        non_git = os.path.join(tmp, "not_a_repo")
        os.makedirs(non_git)
        out, err = dq_git.run_git_result(non_git, "rev-parse", "--show-toplevel")
        self.assertIsNone(out)
        self.assertTrue(err)

        r_fail = sh(non_git, PY, "-m", "dq_design", "check", env=PKG_ENV)
        self.assertNotEqual(r_fail.returncode, 0)
        self.assertIn("not inside a git repository; pass --root (git:", r_fail.stderr)

    def test_tc_d15_default_root_and_skill_fall_back_to_config_walkup(self):
        tmp = tempfile.mkdtemp(prefix="dq_tc_d15_")
        self.addCleanup(shutil.rmtree, tmp, True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)

        # Remove .git so git rev-parse --show-toplevel fails, leaving dq-design.toml in repo root.
        shutil.rmtree(os.path.join(repo, ".git"), onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        write(os.path.join(repo, "dq-design.toml"), 'schema = 1\n\n[project]\nname = "WalkupApp"\ndocs = "design"\n')
        nested = os.path.join(repo, "design", "platform")
        self.assertTrue(os.path.isdir(nested))

        # Both root and nested subdir resolve --root via dq-design.toml walk-up without --root.
        for cwd in (repo, nested):
            r = sh(cwd, PY, "-m", "dq_design", "ready", env=PKG_ENV)
            self.assertEqual(r.returncode, 0, r.stderr + "\n" + r.stdout)
            self.assertIn("dq-design ", r.stdout)

        # `skill` without --root from a nested subdir also finds the ancestor dq-design.toml.
        r_skill = sh(nested, PY, "-m", "dq_design", "skill", env=PKG_ENV)
        self.assertEqual(r_skill.returncode, 0, r_skill.stderr)
        self.assertIn("**Project:** `WalkupApp`", r_skill.stdout)

        # Broken .git gitfile (like a sandboxed worktree) also falls back to dq-design.toml walk-up.
        write(os.path.join(repo, ".git"), "gitdir: /nonexistent/worktrees/broken\n")
        r_wt = sh(nested, PY, "-m", "dq_design", "ready", env=PKG_ENV)
        self.assertEqual(r_wt.returncode, 0, r_wt.stderr + "\n" + r_wt.stdout)

        # When git rev-parse succeeds, git top-level takes precedence over a nested dq-design.toml (TC-Q4).
        repo_git = os.path.join(tmp, "repo_git")
        build_base(repo_git)
        sub_cfg_dir = os.path.join(repo_git, "subpkg")
        os.makedirs(sub_cfg_dir)
        write(os.path.join(sub_cfg_dir, "dq-design.toml"), 'schema = 1\n\n[project]\nname = "Nested"\ndocs = "missing"\n')
        r_git = sh(sub_cfg_dir, PY, "-m", "dq_design", "ready", env=PKG_ENV)
        self.assertEqual(r_git.returncode, 0, r_git.stderr + "\n" + r_git.stdout)

    def test_cx_d13_approval_guard_fails_closed_on_git_error_and_quiet_without_git(self):
        tmp = tempfile.mkdtemp(prefix="dq_cx_d13_")
        self.addCleanup(shutil.rmtree, tmp, True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)

        # Replace .git directory with a broken .git gitfile (like a sandboxed worktree pointing outside the sandbox).
        shutil.rmtree(os.path.join(repo, ".git"), onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        write(os.path.join(repo, ".git"), "gitdir: /nonexistent/worktrees/broken\n")
        r = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, "--strict", env=PKG_ENV)
        self.assertEqual(r.returncode, 1)
        self.assertIn("check[approval-git-error]:", r.stderr)
        self.assertIn("fatal:", r.stderr.lower())

        # Ephemeral: baseline update never writes approval-git-error to the baseline.
        repo2 = os.path.join(tmp, "repo2")
        build_base(repo2)
        write(os.path.join(repo2, ".git", "HEAD"), "0000000000000000000000000000000000000000\n")
        r2 = sh(repo2, PY, "-m", "dq_design", "baseline", "update", "--root", repo2, env=PKG_ENV)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertIn("check[approval-git-error]:", r2.stderr)
        with open(os.path.join(repo2, "design", "design-baseline.txt"), encoding="utf-8") as fh:
            self.assertNotIn("approval-git-error", fh.read())

        # Disabling approval-git-error or [checks] approval_guard silences it.
        write(os.path.join(repo2, "dq-design.toml"), 'schema = 1\n[checks]\ndisable_kinds = ["approval-git-error"]\n')
        r_dis = sh(repo2, PY, "-m", "dq_design", "check", "--root", repo2, "--strict", env=PKG_ENV)
        self.assertEqual(r_dis.returncode, 0, r_dis.stderr)

        # Non-git directory (no .git) stays quiet for approval guard.
        os.remove(os.path.join(repo, ".git"))
        r_nogit = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, env=PKG_ENV)
        self.assertNotIn("approval-git-error", r_nogit.stderr)

        # Unborn git repo (git init with no commits yet) stays quiet for approval guard.
        git(repo, "init", "-q")
        r_unborn = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, env=PKG_ENV)
        self.assertNotIn("approval-git-error", r_unborn.stderr)

    def test_cs_d9_repo_files_falls_back_to_os_walk_on_git_failure(self):
        from unittest import mock
        from dq_design.checks import source as dq_source

        tmp = tempfile.mkdtemp(prefix="dq_cs_d9_")
        self.addCleanup(shutil.rmtree, tmp, True)
        repo = os.path.join(tmp, "repo")
        build_base(repo)

        # Remove .git so git ls-files fails: check --strict must still verify Evidence/Deliverables paths cleanly
        # without false-positive evidence-missing-path or deliverable-missing-path findings.
        shutil.rmtree(os.path.join(repo, ".git"), onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        r = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, "--strict", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr + "\n" + r.stdout)

        # A genuinely missing path in Evidence is still caught via the os.walk fallback.
        apply(repo, [(IMPL, "- *Evidence:* `core/src/start.rs`", "- *Evidence:* `core/src/does_not_exist.rs`")])
        r_miss = sh(repo, PY, "-m", "dq_design", "check", "--root", repo, "--strict", env=PKG_ENV)
        self.assertEqual(r_miss.returncode, 1)
        self.assertIn("check[evidence-missing-path]:", r_miss.stderr)

        # Fallback skips .git and configured skip_dirs, while a successful empty git ls-files ("") returns set().
        write(os.path.join(repo, "target", "ignored_out.rs"), "// build output\n")
        write(os.path.join(repo, ".git", "HEAD"), "ref: refs/heads/main\n")
        with mock.patch("dq_design.checks.source.git.run_git", return_value=None):
            walked = dq_source.repo_files(repo, skip_dirs=("target",))
        self.assertIn("core/src/start.rs", walked)
        self.assertIn("core/src", walked)
        self.assertNotIn("target/ignored_out.rs", walked)
        self.assertNotIn(".git/HEAD", walked)

        with mock.patch("dq_design.checks.source.git.run_git", return_value=""):
            empty = dq_source.repo_files(repo, skip_dirs=("target",))
        self.assertEqual(empty, set())


class InitQuestionTests(unittest.TestCase):
    """TC-D32: `init` asks questions until every answer is found, then writes the project."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-initq-")
        cls.home = os.path.join(cls.tmp, "home")
        os.makedirs(cls.home)
        cls.env = dict(PKG_ENV, HOME=cls.home, USERPROFILE=cls.home, CLAUDECODE="1")  # run as an AI agent (TC-D31)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_init(self, root, *args):
        return sh(self.tmp, PY, "-m", "dq_design", "init", "--root", root, *args, env=self.env)

    def fresh(self):
        type(self).n += 1
        return os.path.join(self.tmp, "p%d" % self.n)

    ALL = ("--name", "Demo", "--docs", "design", "--layer", "P", "--layer-name", "Platform", "--subsystem", "PX",
           "--subsystem-name", "Example", "--install-for", "none", "--instruction-file", "AGENTS.md", "--no-hooks",
           "--no-agent-hooks")

    def test_tc_d32_no_answers_writes_nothing_and_asks_every_question(self):
        root = self.fresh()
        r = self.run_init(root)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertFalse(os.path.exists(root))
        for q in initq_mod.QUESTIONS:
            if q.depends is None:
                self.assertIn(q.ask, r.stdout, q.id)
        self.assertIn("Do not answer them yourself", r.stdout)
        self.assertIn("--yes", r.stdout)

    def test_tc_d32_a_default_is_not_an_answer(self):
        root = self.fresh()
        r = self.run_init(root, "--name", "Demo")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("What is the project called?", r.stdout)  # answered
        self.assertIn("Already given: --name Demo", r.stdout)
        self.assertIn("Default (not an answer until given): design", r.stdout)
        self.assertFalse(os.path.exists(root))

    def test_tc_d32_a_dependent_question_waits_for_the_earlier_answer(self):
        root = self.fresh()
        r = self.run_init(root, "--name", "Demo")
        self.assertNotIn("prefix of the first subsystem", r.stdout)  # depends on the layer
        self.assertIn("More questions may follow", r.stdout)
        r = self.run_init(root, "--name", "Demo", "--layer", "Q")
        self.assertIn("prefix of the first subsystem", r.stdout)
        self.assertIn("Default (not an answer until given): QX", r.stdout)  # follows the layer letter

    def test_tc_d32_every_answer_ends_the_loop_and_writes_the_project(self):
        root = self.fresh()
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for path in ("dq-design.toml", "design/README.md", "design/example/design.md", "AGENTS.md"):
            self.assertTrue(os.path.exists(os.path.join(root, *path.split("/"))), path)
        self.assertFalse(os.path.exists(os.path.join(root, ".githooks")))
        self.assertFalse(os.path.exists(os.path.join(root, ".claude")))

    def test_tc_d32_the_answers_shape_the_tree(self):
        root = self.fresh()
        r = self.run_init(root, "--name", "Demo", "--docs", "notes/design", "--layer", "C", "--layer-name", "Core",
                          "--subsystem", "CK", "--subsystem-name", "Kernel Parts", "--install-for", "claude",
                          "--instruction-file", "CLAUDE.md", "--hooks", "--agent-hooks")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(root, "notes", "design", "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        self.assertIn("## C: Core", readme)
        self.assertIn("| `CK-` | Kernel Parts | `kernel-parts/` |", readme)
        with open(os.path.join(root, "notes", "design", "kernel-parts", "design.md"), encoding="utf-8") as fh:
            self.assertIn("**CK-D1**", fh.read())
        self.assertTrue(os.path.exists(os.path.join(root, "CLAUDE.md")))
        self.assertTrue(os.path.exists(os.path.join(root, ".claude", "skills", "dq-design", "SKILL.md")))
        self.assertTrue(os.path.exists(os.path.join(root, ".githooks", "pre-commit")))
        self.assertTrue(os.path.exists(os.path.join(root, ".claude", "settings.json")))
        git(root, "init", "-q")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "init")
        r = cli(root, "build", "--root", root, "-o", os.path.join(self.tmp, "x.html"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_tc_d32_a_wrong_value_is_asked_again_with_the_reason(self):
        root = self.fresh()
        r = self.run_init(root, *self.ALL, "--layer", "p")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Rejected: the layer letter must be one capital letter", r.stdout)
        self.assertNotIn("--layer P ", r.stdout)
        r = self.run_init(root, *self.ALL, "--subsystem", "QX")
        self.assertIn("Rejected: the prefix must be the layer letter P", r.stdout)
        r = self.run_init(root, *self.ALL, "--docs", "../up")
        self.assertIn("Rejected: the docs folder must be a folder inside the project", r.stdout)
        r = self.run_init(root, *self.ALL, "--install-for", "emacs")
        self.assertIn("unknown agent 'emacs'", r.stdout)
        self.assertFalse(os.path.exists(root))

    def test_tc_d32_json_prints_the_open_questions_as_data(self):
        root = self.fresh()
        r = self.run_init(root, "--json", "--name", "Demo")
        self.assertEqual(r.returncode, 2)
        data = json.loads(r.stdout)
        self.assertEqual(data["status"], "asking")
        self.assertEqual(data["given"], {"name": "Demo"})
        ids = [q["id"] for q in data["questions"]]
        self.assertIn("docs", ids)
        self.assertNotIn("name", ids)
        self.assertEqual(data["questions"][0]["option"], "--docs")

    def test_tc_d32_yes_takes_every_default_and_ends_the_loop(self):
        root = self.fresh()
        r = self.run_init(root, "--yes")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(root, "dq-design.toml"), encoding="utf-8") as fh:
            self.assertEqual(tomllib.loads(fh.read())["project"], {"name": os.path.basename(root), "docs": "design"})
        self.assertTrue(os.path.exists(os.path.join(root, "design", "example", "design.md")))
        self.assertTrue(os.path.exists(os.path.join(root, "AGENTS.md")))  # no agent is installed under the test's HOME

    def initialised(self):
        """A project that `init` has been run on with every answer (the one the tests below change)."""
        root = self.fresh()
        self.assertEqual(self.run_init(root, *self.ALL).returncode, 0)
        return root

    def toml_path(self, root):
        return os.path.join(root, "dq-design.toml")

    def stored(self, root):
        with open(self.toml_path(root), "rb") as fh:
            return tomllib.load(fh).get("init", {})

    def drop_stored(self, root, *ids):
        """Removes answers from `[init]`, as if a newer release had added those questions."""
        with open(self.toml_path(root), encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        keep = [ln for ln in lines if not any(ln.startswith(i + " = ") for i in ids)]
        write(self.toml_path(root), "\n".join(keep))

    def test_tc_d32_every_answer_is_stored_in_the_init_table(self):
        root = self.initialised()
        self.assertEqual(self.stored(root), {
            "name": "Demo", "docs": "design", "layer": "P", "layer-name": "Platform", "subsystem": "PX",
            "subsystem-name": "Example", "install-for": "none", "instruction-file": "AGENTS.md", "hooks": "no",
            "agent-hooks": "no"})
        with open(self.toml_path(root), encoding="utf-8") as fh:
            self.assertEqual(tomllib.loads(fh.read())["project"]["name"], "Demo")  # the rest of the file is as before
        shown = cli(root, "--show-config", "--root", root).stdout
        self.assertIn("[init]", shown)
        self.assertIn('install-for = "none"', shown)

    def test_tc_d32_an_initialised_project_is_asked_only_the_new_questions(self):
        root = self.initialised()
        self.drop_stored(root, "hooks")  # a newer release asks the hook question
        r = self.run_init(root)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("git pre-commit hook", r.stdout)
        for q in initq_mod.QUESTIONS:
            if q.id != "hooks":
                self.assertNotIn(q.ask, r.stdout, q.id)
        r = self.run_init(root, "--hooks")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.stored(root)["hooks"], "yes")
        self.assertEqual(self.stored(root)["name"], "Demo")  # every earlier answer is kept
        self.assertTrue(os.path.exists(os.path.join(root, ".githooks", "pre-commit")))

    def test_tc_d32_yes_takes_the_default_only_for_the_new_questions(self):
        root = self.initialised()
        self.drop_stored(root, "hooks")
        r = self.run_init(root, "--yes")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        stored = self.stored(root)
        self.assertEqual(stored["hooks"], "no")
        self.assertEqual((stored["name"], stored["install-for"]), ("Demo", "none"))  # not reset to the defaults

    def test_tc_d32_the_project_files_win_over_the_stored_answer(self):
        root = self.initialised()
        readme = os.path.join(root, "design", "README.md")
        with open(readme, encoding="utf-8") as fh:
            text = fh.read()
        write(readme, text.replace("## P: Platform", "## P: Core"))
        r = self.run_init(root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(readme, encoding="utf-8") as fh:
            self.assertIn("## P: Core", fh.read())  # the hand edit is not undone
        self.assertEqual(self.stored(root)["layer-name"], "Core")

    def test_tc_d32_a_project_from_an_older_release_is_asked_what_leaves_no_trace(self):
        root = self.initialised()
        with open(self.toml_path(root), encoding="utf-8") as fh:
            text = fh.read()
        write(self.toml_path(root), text[:text.index("[init]")])  # a dq-design.toml written before the table existed
        r = self.run_init(root)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("Which AI agents", r.stdout)  # no file shows which agents the skills are for
        self.assertIn("git pre-commit hook", r.stdout)  # no hook file shows a "no"
        for q in initq_mod.QUESTIONS:
            if q.id not in ("install-for", "hooks", "agent-hooks"):
                self.assertNotIn(q.ask, r.stdout, q.id)
        r = self.run_init(root, "--install-for", "none", "--no-hooks", "--no-agent-hooks")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.stored(root)["layer"], "P")  # read back from the README, then stored
        self.assertEqual(self.stored(root)["instruction-file"], "AGENTS.md")

    def test_tc_d32_a_changed_command_line_answer_is_stored_and_said(self):
        root = self.initialised()
        r = self.run_init(root, "--install-for", "claude")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("changed the answer to install-for: it was none, now claude", r.stdout)
        self.assertEqual(self.stored(root)["install-for"], "claude")
        self.assertTrue(os.path.exists(os.path.join(root, ".claude", "skills", "dq-design", "SKILL.md")))
        r = self.run_init(root, "--name", "Other")
        self.assertIn("[project] name in dq-design.toml is not changed", r.stdout)
        with open(self.toml_path(root), "rb") as fh:
            self.assertEqual(tomllib.load(fh)["project"]["name"], "Demo")  # a setting is edited by the user

    def test_tc_d32_a_stored_answer_that_fails_its_check_is_asked_again(self):
        root = self.initialised()
        with open(self.toml_path(root), encoding="utf-8") as fh:
            text = fh.read()
        write(self.toml_path(root), text.replace('install-for = "none"', 'install-for = "emacs"'))
        r = self.run_init(root)
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown agent 'emacs'", r.stdout)
        self.assertIn("Which AI agents", r.stdout)

    def test_tc_d32_a_second_run_changes_nothing_in_the_toml(self):
        root = self.initialised()
        with open(self.toml_path(root), "rb") as fh:
            before = fh.read()
        r = self.run_init(root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("updated the [init]", r.stdout)
        with open(self.toml_path(root), "rb") as fh:
            self.assertEqual(fh.read(), before)

    def test_tc_d32_an_init_value_that_is_not_a_string_is_an_error(self):
        root = self.fresh()
        write(self.toml_path(root), "schema = 1\n\n[init]\nhooks = true\n")
        r = self.run_init(root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("[init] hooks must be an answer written as a string", r.stderr)

    def snapshot(self, root):
        files = {}
        for base, _dirs, names in os.walk(root):
            for n in names:
                with open(os.path.join(base, n), "rb") as fh:
                    files[os.path.join(base, n)] = fh.read()
        return files

    def test_tc_d34_init_creates_a_gitignore_with_the_local_settings_file(self):
        root = self.fresh()
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("dq-design.local.toml", r.stdout)
        with open(os.path.join(root, ".gitignore"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "dq-design.local.toml\n")
        before = self.snapshot(root)
        self.assertEqual(self.run_init(root, *self.ALL).returncode, 0)
        self.assertEqual(self.snapshot(root), before)  # a second run changes nothing

    def test_tc_d34_init_appends_one_line_and_changes_no_other(self):
        for existing, expected in (("target/\n*.log\n", "target/\n*.log\ndq-design.local.toml\n"),
                                   ("target/", "target/\ndq-design.local.toml\n"),
                                   ("target/\r\n", "target/\r\ndq-design.local.toml\r\n")):
            root = self.fresh()
            os.makedirs(root)
            with open(os.path.join(root, ".gitignore"), "w", encoding="utf-8", newline="") as fh:
                fh.write(existing)
            r = self.run_init(root, *self.ALL)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(os.path.join(root, ".gitignore"), encoding="utf-8", newline="") as fh:
                self.assertEqual(fh.read(), expected)

    def test_tc_d34_init_adds_nothing_when_git_already_ignores_the_file(self):
        root = self.fresh()
        os.makedirs(root)
        git(root, "init", "-q")
        with open(os.path.join(root, ".gitignore"), "w", encoding="utf-8", newline="") as fh:
            fh.write("*.local.toml\n")  # a pattern, not the name
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("added dq-design.local.toml", r.stdout)
        with open(os.path.join(root, ".gitignore"), encoding="utf-8", newline="") as fh:
            self.assertEqual(fh.read(), "*.local.toml\n")

    def test_tc_d34_init_does_not_repeat_a_line_that_is_already_there(self):
        root = self.fresh()
        os.makedirs(root)
        with open(os.path.join(root, ".gitignore"), "w", encoding="utf-8", newline="") as fh:
            fh.write("dq-design.local.toml\n")  # in a folder that is no repository git cannot say so
        self.assertEqual(self.run_init(root, *self.ALL).returncode, 0)
        with open(os.path.join(root, ".gitignore"), encoding="utf-8", newline="") as fh:
            self.assertEqual(fh.read(), "dq-design.local.toml\n")

    def test_tc_d33_a_project_with_changes_gets_no_example_change(self):
        root = self.fresh()
        write(os.path.join(root, "design", "changes", "2026", "P-C5-mine.md"), "# P-C5 mine\n")
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("left out the example change", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(root, "design", "changes", "2026", "P-C1-example-change.md")))
        self.assertTrue(os.path.exists(os.path.join(root, "design", "example", "design.md")))  # it has no design yet
        before = self.snapshot(root)
        self.assertEqual(self.run_init(root, *self.ALL).returncode, 0)
        self.assertEqual(self.snapshot(root), before)  # a second run changes nothing

    def test_tc_d33_a_changes_file_in_any_year_folder_counts(self):
        root = self.fresh()
        write(os.path.join(root, "design", "changes", "tracker", "ABC-1.md"), "# one\n")
        r = self.run_init(root, *self.ALL)
        self.assertIn("left out the example change", r.stdout)

    def test_tc_d33_a_readme_row_alone_means_the_project_has_design_documents(self):
        root = self.fresh()
        readme = "# Mine\n\n## P: Platform\n\n| Prefix | Name | Folder |\n|---|---|---|\n| `PX-` | Mine | `mine/` |\n"
        write(os.path.join(root, "design", "README.md"), readme)
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("left out the example design layer", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(root, "design", "example")))
        with open(os.path.join(root, "design", "README.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), readme)  # never overwritten
        self.assertTrue(os.path.exists(os.path.join(root, "design", "changes", "2026", "P-C1-example-change.md")))

    def test_tc_d33_an_implementation_file_alone_means_the_project_has_design_documents(self):
        root = self.fresh()
        write(os.path.join(root, "design", "mine", "implementation.md"), "# Mine\n")
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("left out the example design layer", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(root, "design", "example")))
        with open(os.path.join(root, "design", "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        self.assertIn("names the layers and subsystems", readme)  # the README still explains itself
        self.assertNotIn("## P: Platform", readme)  # but names no starter layer

    def test_tc_d33_a_project_with_neither_gets_both_examples(self):
        root = self.fresh()
        r = self.run_init(root, *self.ALL)
        self.assertNotIn("left out", r.stdout)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "example", "design.md")))
        self.assertTrue(os.path.exists(os.path.join(root, "design", "changes", "2026", "P-C1-example-change.md")))

    def test_tc_d33_a_removed_example_comes_back_when_the_project_has_none(self):
        root = self.initialised()
        os.remove(os.path.join(root, "design", "changes", "2026", "P-C1-example-change.md"))
        shutil.rmtree(os.path.join(root, "design", "example"))
        r = self.run_init(root)  # the README row of the example subsystem is still there, so it is not given back
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(root, "design", "example")))
        os.remove(os.path.join(root, "design", "README.md"))
        r = self.run_init(root)  # now the project has no design document and no row
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "changes", "2026", "P-C1-example-change.md")))
        self.assertTrue(os.path.exists(os.path.join(root, "design", "example", "design.md")))

    def test_tc_d33_a_hand_written_section_that_names_the_skill_is_left_alone(self):
        root = self.fresh()
        mine = "# Mine\n\nUse the `dq-design` skill for every design query.\n"
        write(os.path.join(root, "CLAUDE.md"), mine)
        r = self.run_init(root, *[a if a != "AGENTS.md" else "CLAUDE.md" for a in self.ALL])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("kept CLAUDE.md (it already names the dq-design skill", r.stdout)
        self.assertIn(initq_mod.instructions.BEGIN, r.stdout)  # the line says which markers to use
        with open(os.path.join(root, "CLAUDE.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), mine)
        self.assertFalse(os.path.exists(os.path.join(root, "AGENTS.md")))

    def test_tc_d33_a_file_that_does_not_name_the_skill_gets_the_section(self):
        root = self.fresh()
        write(os.path.join(root, "CLAUDE.md"), "# Mine\n\nWe use dq-design for the design.\n")  # the tool, not the skill
        r = self.run_init(root, *[a if a != "AGENTS.md" else "CLAUDE.md" for a in self.ALL])
        self.assertIn("wrote the dq-design section into CLAUDE.md", r.stdout)

    def test_tc_d32_the_init_table_is_set_in_place_and_nothing_else_changes(self):
        text = 'schema = 1\n\n[project]\nname = "x"\n\n[init]\nname = "old"\n\n[checks]\nlayout = false\n'
        new = config.with_init_answers(text, {"name": "x", "hooks": "no"})
        self.assertEqual(new, 'schema = 1\n\n[project]\nname = "x"\n\n[init]\nname = "x"\nhooks = "no"\n\n'
                              '[checks]\nlayout = false\n')
        self.assertEqual(config.with_init_answers(new, {"name": "x", "hooks": "no"}), new)  # the same answers, the same text
        added = config.with_init_answers('schema = 1\n[project]\nname = "x"\n', {"name": "x"})
        self.assertEqual(added, 'schema = 1\n[project]\nname = "x"\n\n[init]\nname = "x"\n')
        crlf = config.with_init_answers("schema = 1\r\n", {"name": "x"})
        self.assertEqual(crlf, 'schema = 1\r\n\r\n[init]\r\nname = "x"\r\n')

    def test_tc_d32_repeating_the_last_call_changes_nothing(self):
        root = self.fresh()
        self.assertEqual(self.run_init(root, *self.ALL).returncode, 0)
        before = {}
        for base, _dirs, names in os.walk(root):
            for n in names:
                with open(os.path.join(base, n), "rb") as fh:
                    before[os.path.join(base, n)] = fh.read()
        r = self.run_init(root, *self.ALL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("wrote ", r.stdout)
        after = {}
        for base, _dirs, names in os.walk(root):
            for n in names:
                with open(os.path.join(base, n), "rb") as fh:
                    after[os.path.join(base, n)] = fh.read()
        self.assertEqual(before, after)

    def test_tc_d32_a_real_instruction_file_is_the_one_asked_about(self):
        root = self.fresh()
        write(os.path.join(root, "CLAUDE.md"), "# mine\n")
        r = self.run_init(root, *self.ALL)  # AGENTS.md is answered, but CLAUDE.md is the real file
        self.assertEqual(r.returncode, 2)
        self.assertIn("CLAUDE.md is already the real instruction file", r.stdout)

    def run_as(self, root, caller, *args):
        """Runs `init` as `caller`: None for a plain terminal, else the name of an agent, or an unlisted AI_AGENT value."""
        env = {k: v for k, v in os.environ.items()
               if k not in [a.env for a in agents_mod_tests.AGENTS if a.env] + ["AI_AGENT"]}
        env.update(self.env)
        env.pop("CLAUDECODE")
        if caller == "unlisted":
            env["AI_AGENT"] = "some-new-agent"
        elif caller:
            env[[a.env for a in agents_mod_tests.AGENTS if a.name == caller][0]] = "1"
        return subprocess.run([PY, "-m", "dq_design", "init", "--root", root, *args], cwd=self.tmp, capture_output=True,
                              text=True, encoding="utf-8", env=env)

    def test_tc_d31_an_agent_writes(self):
        for caller in ("claude", "opencode", "unlisted"):
            root = self.fresh()
            r = self.run_as(root, caller, *self.ALL)
            self.assertEqual(r.returncode, 0, caller + r.stdout + r.stderr)
            self.assertTrue(os.path.exists(os.path.join(root, "design", "README.md")), caller)

    def test_tc_d31_a_plain_terminal_gets_the_command_and_nothing_is_written(self):
        root = self.fresh()
        r = self.run_as(root, None, *self.ALL)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(root))
        self.assertIn("meant to be run by an AI agent", r.stderr)
        self.assertIn("--force-human", r.stderr)
        command = r.stdout.strip()
        self.assertTrue(command.startswith("dq-design init --root "), command)
        for option in ("--name Demo", "--docs design", "--layer P", "--layer-name Platform", "--subsystem PX",
                       "--subsystem-name Example", "--install-for none", "--instruction-file AGENTS.md", "--no-hooks"):
            self.assertIn(option, command)
        self.assertTrue(command.endswith("--force-human"), command)

    def test_tc_d31_the_printed_command_writes_when_it_is_run(self):
        root = self.fresh()
        command = self.run_as(root, None, "--yes").stdout.strip()
        self.assertFalse(os.path.exists(root))
        words = shlex.split(command, posix=False)
        self.assertEqual(words[:2], ["dq-design", "init"])
        r = self.run_as(root, None, *[w.strip('"') for w in words[2:]])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "README.md")))

    def test_tc_d31_a_plain_terminal_still_goes_through_the_questions(self):
        root = self.fresh()
        r = self.run_as(root, None, "--name", "Demo")
        self.assertEqual(r.returncode, 2)
        self.assertIn("not started by an AI agent", r.stdout)
        self.assertIn("What is the letter of the first (lowest) layer?", r.stdout)

    def test_tc_d31_force_human_writes_but_does_not_skip_the_questions(self):
        root = self.fresh()
        r = self.run_as(root, None, "--force-human", "--name", "Demo")
        self.assertEqual(r.returncode, 2)
        self.assertFalse(os.path.exists(root))
        r = self.run_as(root, None, "--force-human", "--yes")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, "design", "README.md")))

    def test_tc_d31_yes_does_not_override_the_agent_rule(self):
        root = self.fresh()
        r = self.run_as(root, None, "--yes")
        self.assertEqual(r.returncode, 1)
        self.assertFalse(os.path.exists(root))

    def test_tc_d32_the_question_table_matches_help_and_the_skill_guide(self):
        helptext = cli(self.tmp, "init", "--help").stdout
        for q in initq_mod.QUESTIONS:
            self.assertIn(q.option.split(" ")[0], helptext, q.id)
        guide = cli(self.tmp, "skill", "--full", "--no-config").stdout
        for q in initq_mod.QUESTIONS:
            self.assertIn(q.option.split(" ")[0], guide, q.id)
        self.assertEqual(len(initq_mod.question_ids()), len(set(initq_mod.question_ids())))


class StateStoreTests(unittest.TestCase):
    """TC-D65 and TC-D66: session identifiers and the layer store."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dq-state-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.docs = os.path.join(self.tmp, "design")
        os.makedirs(self.docs)

    def layers(self, env, **kw):
        return state_mod.find_layers(self.docs, env, **kw)

    def test_tc_d65_each_agent_names_its_session_variable(self):
        by_name = {a.name: a.session for a in agents_mod_tests.AGENTS}
        self.assertEqual(by_name["claude"], "CLAUDE_CODE_SESSION_ID")
        self.assertEqual(by_name["opencode"], "OPENCODE_SESSION_ID")
        self.assertEqual(by_name["antigravity"], "ANTIGRAVITY_CONVERSATION_ID")
        self.assertIsNone(by_name["pi"])
        self.assertIsNone(by_name["gemini"])

    def test_tc_d65_session_of_and_calling_agent_behave(self):
        self.assertEqual(agents_mod_tests.session_of({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": " s1 "}), ("claude", "s1"))
        self.assertIsNone(agents_mod_tests.session_of({"CLAUDECODE": "1"}))
        self.assertIsNone(agents_mod_tests.session_of({"PI_CODING_AGENT": "1", "CLAUDE_CODE_SESSION_ID": "x"}))
        self.assertIsNone(agents_mod_tests.session_of({"AI_AGENT": "other"}))
        self.assertEqual(agents_mod_tests.calling_agent({"CLAUDECODE": "1"}), "claude")
        self.assertEqual(agents_mod_tests.calling_agent({"AI_AGENT": "other"}), "other")
        self.assertIsNone(agents_mod_tests.calling_agent({}))
        self.assertIsNone(self.layers({}))

    def test_tc_d65_files_are_in_the_state_folder_with_a_gitignore_and_a_safe_name(self):
        env = {"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "a/b:c d"}
        layers = self.layers(env)
        state_mod.set_value(layers, "k", "v")
        folder = os.path.join(self.docs, "state")
        self.assertEqual(sorted(os.listdir(folder)), [".gitignore", "claude-a_b_c_d.json"])
        with open(os.path.join(folder, ".gitignore"), encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), "*\n")
        self.assertEqual(state_mod.get(self.layers(env), "k"), "v")
        other = self.layers({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "new"})
        self.assertIsNone(state_mod.get(other, "k"))  # TC-D65 (4): a new session id starts with no state

    def test_tc_d66_a_set_writes_the_innermost_layer_and_a_delete_writes_a_tombstone(self):
        base = {"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "s"}
        parent = self.layers(base)
        state_mod.set_value(parent, "a", "1")
        state_mod.set_value(parent, "b", "2")
        child = self.layers(base, scope="sub")
        self.assertEqual(len(child), 2)
        self.assertEqual(state_mod.get(child, "a"), "1")
        state_mod.set_value(child, "a", "child")
        state_mod.delete(child, "b")
        self.assertEqual(state_mod.get(child, "a"), "child")
        self.assertIsNone(state_mod.get(child, "b"))
        self.assertEqual(state_mod.get(parent, "a"), "1")
        self.assertEqual(state_mod.get(parent, "b"), "2")
        state_mod.set_value(parent, "c", "3")  # the parent's later change shows in the child
        self.assertEqual(state_mod.get(child, "c"), "3")
        state_mod.set_value(parent, "b", "4")  # but not for a key the child deleted
        self.assertIsNone(state_mod.get(child, "b"))
        self.assertEqual(state_mod.get(self.layers(dict(base, DQ_DESIGN_SCOPE="sub")), "a"), "child")

    def test_tc_d66_opencode_layers_use_scope_and_parent_session(self):
        parent = self.layers({"AI_AGENT": "opencode", "OPENCODE": "1", "OPENCODE_SESSION_ID": "P"})
        state_mod.set_value(parent, "k", "from-parent")
        child_env = {"OPENCODE": "1", "OPENCODE_SESSION_ID": "C"}
        self.assertIsNone(state_mod.get(self.layers(child_env), "k"))
        child = self.layers(child_env, parent_session="P")
        self.assertEqual(len(child), 2)
        self.assertEqual(state_mod.get(child, "k"), "from-parent")
        state_mod.set_value(child, "k", "mine")
        self.assertEqual(state_mod.get(parent, "k"), "from-parent")
        scoped = self.layers(child_env, scope="x", parent_session="P")
        self.assertEqual(len(scoped), 3)
        state_mod.delete(scoped, "k")
        self.assertIsNone(state_mod.get(scoped, "k"))
        self.assertEqual(state_mod.get(child, "k"), "mine")

    def test_tc_d66_antigravity_uses_the_root_conversation_id(self):
        root_env = {"ANTIGRAVITY_AGENT": "1", "ANTIGRAVITY_CONVERSATION_ID": "R", "ANTIGRAVITY_ROOT_CONVERSATION_ID": "R"}
        root = self.layers(root_env)
        self.assertEqual(len(root), 1)
        state_mod.set_value(root, "k", "root")
        sub_env = dict(root_env, ANTIGRAVITY_CONVERSATION_ID="S")
        sub = self.layers(sub_env, scope="ignored")
        self.assertEqual(len(sub), 2)
        self.assertEqual(state_mod.get(sub, "k"), "root")
        state_mod.set_value(sub, "k", "sub")
        self.assertEqual(state_mod.get(root, "k"), "root")
        self.assertEqual(sorted(os.listdir(os.path.join(self.docs, "state"))),
                         [".gitignore", "antigravity-R.json", "antigravity-S.json"])

    def test_tc_d65_prune_removes_files_older_than_7_days_and_never_fails(self):
        layers = self.layers({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "old"})
        state_mod.set_value(layers, "k", "v")
        state_mod.set_value(self.layers({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "new"}), "k", "v")
        folder = os.path.join(self.docs, "state")
        old = time.time() - 8 * 86400
        os.utime(os.path.join(folder, "claude-old.json"), (old, old))
        self.assertEqual(state_mod.prune(self.docs), 1)
        self.assertEqual(sorted(os.listdir(folder)), [".gitignore", "claude-new.json"])
        self.assertEqual(state_mod.prune(os.path.join(self.tmp, "missing")), 0)

    def test_tc_d65_every_call_prunes_old_state_files(self):
        root = os.path.join(self.tmp, "repo")
        build_base(root)
        folder = os.path.join(root, "design", "state")
        write(os.path.join(folder, "claude-old.json"), "{}\n")
        write(os.path.join(folder, "claude-new.json"), "{}\n")
        old = time.time() - 8 * 86400
        os.utime(os.path.join(folder, "claude-old.json"), (old, old))
        r = sh(root, PY, "-m", "dq_design", "--root", root, "skill", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(os.listdir(folder)), ["claude-new.json"])
        os.utime(os.path.join(folder, "claude-new.json"), (old, old))
        write(os.path.join(root, "dq-design.toml"), "schema = 99\n[broken\n")  # a bad settings file never fails a prune
        r = sh(root, PY, "-m", "dq_design", "--root", root, "skill", "--no-config", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)


class StateCommandTests(unittest.TestCase):
    """TC-D64 and TC-D66: the `state` command."""

    NO_AGENT = {"CLAUDECODE": "", "OPENCODE": "", "ANTIGRAVITY_AGENT": "", "PI_CODING_AGENT": "", "AI_AGENT": "",
                "CLAUDE_CODE_SESSION_ID": "", "OPENCODE_SESSION_ID": "", "ANTIGRAVITY_CONVERSATION_ID": "",
                "ANTIGRAVITY_ROOT_CONVERSATION_ID": "", "DQ_DESIGN_SCOPE": ""}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-statecmd-")
        cls.root = os.path.join(cls.tmp, "repo")
        build_base(cls.root)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def state(self, *args, session="s1", **env):
        e = dict(PKG_ENV, **self.NO_AGENT)
        if session:
            e.update({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": session})
        e.update(env)
        return sh(self.root, PY, "-m", "dq_design", "state", "--root", self.root, *args, env=e)

    def ready(self, *args, session="s1", **env):
        e = dict(PKG_ENV, **self.NO_AGENT)
        if session:
            e.update({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": session})
        e.update(env)
        return sh(self.root, PY, "-m", "dq_design", *args, "--root", self.root, env=e)

    def test_tc_d64_set_get_delete_and_delete_if_equal(self):
        r = self.state("a.b-c_1", "hello world")
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        r = self.state("a.b-c_1")
        self.assertEqual((r.returncode, r.stdout), (0, "hello world\n"))
        r = self.state("a.b-c_1", "other", "--delete")  # not equal: nothing happens
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertEqual(self.state("a.b-c_1").stdout, "hello world\n")
        r = self.state("a.b-c_1", "hello world", "--delete")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = self.state("a.b-c_1")
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.state("k2", "v")
        self.assertEqual(self.state("k2", "--delete").returncode, 0)
        self.assertEqual(self.state("k2").returncode, 1)
        self.assertEqual(self.state("never-set").returncode, 1)
        self.assertEqual(self.state("a.b-c_1", "v2", "--delete").returncode, 1)  # a deleted key equals nothing

    def test_tc_d64_bad_key_or_value_is_refused_and_no_session_exits_2(self):
        for key in ("Upper", "a b", "a/b", "a:b"):
            r = self.state(key, "v")
            self.assertEqual(r.returncode, 2, key)
            self.assertIn("key", r.stderr)
        r = self.state("k", "line one\nline two")
        self.assertEqual(r.returncode, 2)
        self.assertIn("one line", r.stderr)
        for argv in (("k",), ("k", "v"), ("k", "--delete")):
            r = self.state(*argv, session=None)
            self.assertEqual((r.returncode, r.stdout), (2, ""), argv)
            self.assertIn("no session identifier", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.root, "state")))  # no fallback to the working directory

    def test_tc_d64_state_is_stored_in_the_ignored_state_folder_and_listed_in_the_help(self):
        self.state("stored", "1", session="stored-sid")
        folder = os.path.join(self.root, "design", "state")
        self.assertIn("claude-stored-sid.json", os.listdir(folder))
        self.assertIn(".gitignore", os.listdir(folder))
        self.assertEqual(self.state("stored", session="other-sid").returncode, 1)
        top = cli(self.root, "--help").stdout
        self.assertRegex(top, r"\n\s+state\s+get, set or delete")
        self.assertIn("--scope", cli(self.root, "state", "--help").stdout)

    def test_tc_d98_every_subcommand_accepts_scope_and_parent_session_and_hides_them_unless_it_reads_them(self):
        from dq_design import cli as cli_mod
        for command in cli_mod.COMMANDS:
            plain = self.ready(command, "--help")
            both = self.ready(command, "--scope", "x", "--parent-session", "p", "--help")
            self.assertEqual((both.returncode, both.stdout), (plain.returncode, plain.stdout), command)
            self.assertEqual(both.returncode, 0, command)
            if command in cli_mod.SCOPE_COMMANDS:
                self.assertIn("--scope", plain.stdout, command)
                self.assertIn("--parent-session", plain.stdout, command)
            else:
                self.assertNotIn("--scope", plain.stdout, command)
                self.assertNotIn("--parent-session", plain.stdout, command)

    def test_tc_d98_a_command_that_ignores_the_options_gives_the_same_output_and_exit_code(self):
        for argv in (("show", "PX-D1"), ("show", "NOPE-D1"), ("check",), ("migrate", "tags")):
            plain = self.ready(*argv)
            scoped = self.ready(*argv, "--scope", "x", "--parent-session", "p")
            self.assertEqual((scoped.returncode, scoped.stdout, scoped.stderr),
                             (plain.returncode, plain.stdout, plain.stderr), argv)

    def test_tc_d98_state_and_ready_still_use_the_layer(self):
        self.state("lay98", "parent", session="s98")
        self.assertEqual(self.state("lay98", "--scope", "sub", session="s98").stdout, "parent\n")
        self.state("lay98", "child", "--scope", "sub", session="s98")
        self.assertEqual(self.state("lay98", session="s98").stdout, "parent\n")
        from dq_design import cli as cli_mod
        ap = cli_mod.build_parser()
        for argv in (["ready", "--ai", "--scope", "sub", "--parent-session", "p"],
                     ["--ai", "--scope", "sub", "--parent-session", "p"]):
            args = ap.parse_args(argv)
            self.assertEqual((args.scope, args.parent_session), ("sub", "p"), argv)
        self.assertEqual(self.ready("ready", "--ai", "--scope", "sub", session="s98").returncode, 0)

    def test_tc_d66_scope_gives_a_subagent_its_own_layer_in_claude_code(self):
        self.state("lay", "parent", session="lay-sid")
        self.assertEqual(self.state("lay", "--scope", "sub", session="lay-sid").stdout, "parent\n")
        self.state("lay", "child", "--scope", "sub", session="lay-sid")
        self.assertEqual(self.state("lay", "--scope", "sub", session="lay-sid").stdout, "child\n")
        self.assertEqual(self.state("lay", session="lay-sid").stdout, "parent\n")
        self.state("lay", "--delete", "--scope", "sub", session="lay-sid")
        self.assertEqual(self.state("lay", "--scope", "sub", session="lay-sid").returncode, 1)
        self.assertEqual(self.state("lay", session="lay-sid").stdout, "parent\n")
        # DQ_DESIGN_SCOPE names the same layer.
        self.state("lay", "viaenv", session="lay-sid", DQ_DESIGN_SCOPE="envsub")
        self.assertEqual(self.state("lay", "--scope", "envsub", session="lay-sid").stdout, "viaenv\n")
        self.assertEqual(self.state("lay", session="lay-sid").stdout, "parent\n")

    def test_tc_d66_opencode_parent_session_and_antigravity_root_conversation(self):
        oc = {"CLAUDECODE": "", "OPENCODE": "1"}
        self.state("oc", "from-parent", session=None, OPENCODE="1", OPENCODE_SESSION_ID="P")
        r = self.state("oc", session=None, **dict(oc, OPENCODE_SESSION_ID="C"))
        self.assertEqual(r.returncode, 1)
        r = self.state("oc", "--parent-session", "P", session=None, **dict(oc, OPENCODE_SESSION_ID="C"))
        self.assertEqual(r.stdout, "from-parent\n")
        self.state("oc", "mine", "--parent-session", "P", session=None, **dict(oc, OPENCODE_SESSION_ID="C"))
        self.assertEqual(self.state("oc", session=None, OPENCODE="1", OPENCODE_SESSION_ID="P").stdout, "from-parent\n")
        root = {"ANTIGRAVITY_AGENT": "1", "ANTIGRAVITY_CONVERSATION_ID": "R", "ANTIGRAVITY_ROOT_CONVERSATION_ID": "R"}
        self.state("ag", "root-value", session=None, **root)
        sub = dict(root, ANTIGRAVITY_CONVERSATION_ID="S")
        self.assertEqual(self.state("ag", session=None, **sub).stdout, "root-value\n")
        self.state("ag", "sub-value", session=None, **sub)
        self.assertEqual(self.state("ag", session=None, **root).stdout, "root-value\n")

    def test_tc_d69_worktree_guide_records_itself_and_a_plain_guide_clears_it(self):
        self.implement("--worktrees", session="wt")
        self.assertEqual(self.state("implement", session="wt").stdout, "loaded\n")
        self.assertEqual(self.state("implement-worktrees", session="wt").stdout, "loaded\n")
        self.implement(session="wt")  # a plain run in the same session deletes the worktree key
        self.assertEqual(self.state("implement", session="wt").stdout, "loaded\n")
        self.assertEqual(self.state("implement-worktrees", session="wt").returncode, 1)
        self.implement(session="wt-plain")
        self.assertEqual(self.state("implement-worktrees", session="wt-plain").returncode, 1)
        # No session: the guide is still printed and nothing is written.
        self.implement("--worktrees", session=None)

    def test_tc_d69_ready_takes_scope_and_parent_session_and_the_guide_names_ready(self):
        from dq_design import state as state_mod
        for argv in (("ready", "--ai", "--scope", "sub"), ("--ai", "--scope", "sub", "--parent-session", "P"),
                     ("ready", "--scope", "sub", "--json")):
            r = self.ready(*argv, session="rd-sid")
            self.assertEqual(r.returncode, 0, (argv, r.stderr))
        # The `--scope` sentence is in the task `start-work` prints (TC-D97 (3)), not in the guide.
        # A subagent is a caller with a scope layer, or with more layers than the session's own.
        docs = os.path.join(self.root, "design")
        env = {"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "sub-sid"}
        self.assertFalse(state_mod.in_subagent(state_mod.find_layers(docs, environ=env)))
        self.assertTrue(state_mod.in_subagent(state_mod.find_layers(docs, environ=env, scope="x")))
        oc_env = {"OPENCODE": "1", "OPENCODE_SESSION_ID": "O"}
        self.assertTrue(state_mod.in_subagent(state_mod.find_layers(docs, environ=oc_env, parent_session="P")))
        self.assertFalse(state_mod.in_subagent(state_mod.find_layers(docs, environ=oc_env)))
        self.assertFalse(state_mod.in_subagent(None))

    def test_ov_d45_start_says_in_a_subagent_only_when_all_six_conditions_hold(self):
        from dq_design.output import ready as ready_out

        def result(target="P-C9", ready=1, blocked=1):
            return {"mode": "combined", "target": {"id": target, "nothing_left": False},
                    "counts": {"ready": ready, "ready_to_start": ready, "ready_to_refine": 0, "in_progress": 0,
                               "blocked": blocked, "waiting": 0, "open_changes": 0},
                    "sections": {"ready": [{"id": "PA-I2", "stage": "ready to start"}], "blocked": [],
                                 "waiting": [], "open_changes": []}}

        ctx = {"agent": "claude", "implement": True, "worktrees": False, "subagent": False, "implementing": ["P-C9"]}
        text = ready_out.build_ai_instruction
        self.assertEqual(text(result(), ctx), "Start PA-I2 in a subagent")
        self.assertEqual(text(result(), dict(ctx, agent="opencode")), "Start PA-I2 in a subagent")
        self.assertEqual(text(result(ready=2, blocked=0), ctx), "Start PA-I2 in a subagent")
        # Each condition on its own turns the nudge off.
        for name, got in {
            "no state": text(result(), None),
            "implement not loaded": text(result(), dict(ctx, implement=False)),
            "worktree guide": text(result(), dict(ctx, worktrees=True)),
            "subagent": text(result(), dict(ctx, subagent=True)),
            "nothing implementing": text(result(), dict(ctx, implementing=[])),
            "another target": text(result("P-C1"), ctx),
            "antigravity": text(result(), dict(ctx, agent="antigravity")),
            "unknown agent": text(result(), dict(ctx, agent=None)),
        }.items():
            self.assertEqual(got, "Start PA-I2", name)
        self.assertEqual(text(result(blocked=0), ctx), "Start PA-I2 in a subagent")  # one item suffices (TC-D95 (2))
        no_target = result()
        del no_target["target"]
        self.assertEqual(text(no_target, ctx), "Start PA-I2")
        # A goal counts as well as a change, and the other instructions are untouched.
        self.assertEqual(text(result("P-G1"), dict(ctx, implementing=["P-G1"])), "Start PA-I2 in a subagent")
        waiting = result()
        waiting["counts"]["waiting"] = 1
        self.assertTrue(text(waiting, ctx).startswith("Ask the user to"))

    def test_tc_d95_the_nudge_fires_for_one_remaining_item_and_not_for_none(self):
        from dq_design.output import ready as ready_out

        def result(ready, blocked):
            return {"mode": "combined", "target": {"id": "P-C9", "nothing_left": not (ready or blocked)},
                    "counts": {"ready": ready, "ready_to_start": ready, "ready_to_refine": 0, "in_progress": 0,
                               "blocked": blocked, "waiting": 0, "open_changes": 0},
                    "sections": {"ready": [{"id": "PA-I2", "stage": "ready to start"}], "blocked": [],
                                 "waiting": [], "open_changes": []}}

        ctx = {"agent": "claude", "implement": True, "worktrees": False, "subagent": False, "implementing": ["P-C9"]}
        self.assertEqual(ready_out.build_ai_instruction(result(1, 0), ctx), "Start PA-I2 in a subagent")
        self.assertTrue(ready_out._wants_subagent(result(0, 1), ctx))  # one blocked item is enough (TC-D95 (2))
        self.assertTrue(ready_out._wants_subagent(result(1, 0), ctx))
        self.assertFalse(ready_out._wants_subagent(result(0, 0), ctx))  # none remaining
        # The other conditions of OV-D45 still switch it off with one item left.
        self.assertEqual(ready_out.build_ai_instruction(result(1, 0), dict(ctx, subagent=True)), "Start PA-I2")
        for name, other in {"worktrees": dict(ctx, worktrees=True), "antigravity": dict(ctx, agent="antigravity"),
                            "another target": dict(ctx, implementing=["P-C1"]),
                            "not implementing": dict(ctx, implement=False)}.items():
            self.assertFalse(ready_out._wants_subagent(result(1, 0), other), name)

    def test_ov_d45_the_nudge_reads_the_session_state_and_never_fails_ready(self):
        sid = {"session": "nudge-sid"}
        self.assertEqual(self.ready("ready", "--ai", **sid).returncode, 0)
        self.state("implement", "loaded", **sid)
        self.state("implementing-change", "P-C404", **sid)
        for argv in (("ready", "--ai", "--target", "P-C404"), ("ready", "--ai", "--scope", "s"), ("ready", "--ai")):
            r = self.ready(*argv, **sid)
            self.assertIn(r.returncode, (0, 2), argv)  # an unknown target is an error, not a crash
            self.assertNotIn("Traceback", r.stderr)
            self.assertNotIn("in a subagent", r.stdout)
        plain = self.ready("ready", **sid).stdout
        self.assertNotIn("AI Guidance", plain)
        with_ai = self.ready("ready", "--ai", "--json", **sid).stdout
        self.assertIn('"ai"', with_ai)
        self.assertNotIn("in a subagent", with_ai)

    def implement(self, *args, session="imp", **env):
        e = dict(PKG_ENV, **self.NO_AGENT)
        if session:
            e.update({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": session})
        e.update(env)
        r = sh(self.root, PY, "-m", "dq_design", "skill", "--implement", "--root", self.root, *args, env=e)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("{{", r.stdout)
        return r.stdout

    def test_tc_d64_skill_implement_sets_implement_loaded_in_the_calling_session(self):
        self.assertEqual(self.state("implement", session="imp-a").returncode, 1)
        self.implement(session="imp-a")
        self.assertEqual(self.state("implement", session="imp-a").stdout, "loaded\n")
        self.implement("--worktrees", session="imp-b")
        self.assertEqual(self.state("implement", session="imp-b").stdout, "loaded\n")
        self.assertEqual(self.state("implement", session="imp-c").returncode, 1)  # another session is untouched
        before = set(os.listdir(os.path.join(self.root, "design", "state")))
        self.implement(session=None)  # no session: nothing is written and the guide still prints
        self.assertEqual(set(os.listdir(os.path.join(self.root, "design", "state"))), before)

    def test_tc_d67_implement_guide_runs_the_suite_once_per_item(self):
        plain = " ".join(self.implement().split())
        # What the subagent is told (the suite once, the command and the outcome) is the task `start-work` prints.
        for phrase in ("Do not rerun the test suite", "only when its report names no test result"):
            self.assertIn(phrase, plain)
        self.assertNotIn("Do not rerun the test suite", " ".join(self.implement("--worktrees").split()))

    def test_tc_d68_implement_guides_record_what_the_ai_works_on(self):
        # TC-D97 (8): `start-work` sets the keys and prints the subagent's `implementing` sentences, so the guides carry
        # neither "Recording what you work on" nor the sentences (the task text is tested with `start-work`).
        no_state = "Tell it to set no `implementing` key itself"
        ag = {"ANTIGRAVITY_AGENT": "1", "ANTIGRAVITY_CONVERSATION_ID": "A"}
        for extra in ((), ("--worktrees",)):
            plain = " ".join(self.implement(*extra).split())
            self.assertNotIn("## Recording what you work on", plain, extra)
            self.assertNotIn("`dq-design state implementing-goal <id>`", plain, extra)
        # Only the plain run sets the keys; in the worktrees run the child does, through its own `start-work` (TC-D125).
        self.assertIn("sets the `implementing` keys", " ".join(self.implement().split()))
        worktrees = " ".join(self.implement("--worktrees").split())
        self.assertNotIn("implementing", worktrees.replace("implementing with worktrees", ""))
        for name, text in {"claude": self.implement(), "antigravity": self.implement(session=None, **ag),
                           "opencode": self.implement(session=None, OPENCODE="1", OPENCODE_SESSION_ID="O"),
                           "unknown": self.implement(session=None, AI_AGENT="other"),
                           "none": self.implement(session=None)}.items():
            self.assertNotIn(no_state, text, name)
            self.assertNotIn("{{", text, name)
        self.assertNotIn("{{", worktrees)

    def test_tc_d66_implement_guide_leaves_the_subagent_instruction_to_the_printed_task(self):
        # TC-D97 (8): the `--scope` sentence moved from the guides into the task `start-work` prints (tested there, for
        # each agent), so no guide names it any more, whatever the calling agent.
        ag = {"ANTIGRAVITY_AGENT": "1", "ANTIGRAVITY_CONVERSATION_ID": "A"}
        for extra in ((), ("--worktrees",)):
            texts = {"claude": self.implement(*extra),
                     "opencode": self.implement(*extra, session=None, OPENCODE="1", OPENCODE_SESSION_ID="O"),
                     "antigravity": self.implement(*extra, session=None, **ag),
                     "unknown": self.implement(*extra, session=None, AI_AGENT="other"),
                     "none": self.implement(*extra, session=None)}
            for name, text in texts.items():
                self.assertNotIn("--scope", text, name)
                self.assertNotIn("--parent-session", text, name)
                self.assertNotIn("DQ_DESIGN_SCOPE", text, name)
            self.assertEqual(len(texts["unknown"]), len(texts["none"]))
            self.assertEqual(len(texts["claude"]), len(texts["none"]))


class MeasureTests(unittest.TestCase):
    """TC-D75: the size snapshot (design/token-baseline.json), `baseline update` and `measure --compare`."""

    SNAPSHOT = os.path.join(os.path.dirname(HERE), "design", "token-baseline.json")

    @classmethod
    def setUpClass(cls):
        from dq_design import measure
        cls.measure = measure
        cls.sizes = measure.collect()  # the fixture, once for the class (about 10 seconds)
        cls.tmp = tempfile.mkdtemp(prefix="dq-measure-test-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def snapshot_of(self, sizes, name="before.json"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(self.measure.render_snapshot(sizes))
        return path

    def project_with_snapshot(self, sizes):
        """A fixture project whose docs folder holds a size snapshot made of `sizes`."""
        root = os.path.join(self.tmp, "p%d" % len(os.listdir(self.tmp)), "repo")
        build_base(root)
        with open(os.path.join(root, "design", "token-baseline.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(self.measure.render_snapshot(sizes))
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "snapshot")
        return root

    def test_tc_d75_the_snapshot_holds_the_size_of_each_output_on_the_fixture(self):
        # Fails above the snapshot (a growth) and below it (a cut not recorded): run `baseline update`.
        # TC-D86: manual, runs only with DQ_DESIGN_TOKEN_CHECK=1.
        if os.environ.get("DQ_DESIGN_TOKEN_CHECK") != "1":
            self.skipTest("the size snapshot check is manual: set DQ_DESIGN_TOKEN_CHECK=1 to run it (TC-D86)")
        held = self.measure.read_snapshot(self.SNAPSHOT)
        diff = self.measure.differences(held, self.sizes)
        self.assertEqual(diff, [], "the sizes of the outputs differ from design/token-baseline.json; a cut or a growth "
                                   "is recorded with `python -m dq_design baseline update`:\n" + "\n".join(diff))
        for name in ("build --strict", "skill", "skill --implement", "ready --ai", "ready --next --ai", "check"):
            self.assertIn(name, held)
        self.assertTrue(any(k.startswith("skill --reference ") for k in held))

    def test_tc_d75_a_size_above_or_below_the_snapshot_is_a_difference(self):
        held = dict(self.sizes)
        self.assertEqual(self.measure.differences(held, self.sizes), [])
        within = dict(held, skill=held["skill"] + self.measure.TOLERANCE)
        self.assertEqual(self.measure.differences(within, held), [])
        above = dict(held, skill=held["skill"] - 100)  # the tool now prints 100 bytes more than the snapshot holds
        below = dict(held, skill=held["skill"] + 100)
        self.assertEqual(len(self.measure.differences(above, held)), 1)
        self.assertIn("above", self.measure.differences(above, held)[0])
        self.assertIn("below", self.measure.differences(below, held)[0])
        extra = dict(held, brand_new=1)
        self.assertIn("no longer measured", self.measure.differences(extra, held)[0])
        self.assertIn("not in the snapshot", self.measure.differences(held, extra)[0])

    def test_tc_d75_the_fixture_does_not_depend_on_the_calling_agent(self):
        # The guide and `ready` differ by the calling agent; the measure strips it, so an agent's session measures the same.
        agent = dict(PKG_ENV, CLAUDECODE="1", AI_AGENT="claude", CLAUDE_CODE_SESSION_ID="s")
        r = sh(self.tmp, PY, "-m", "dq_design", "measure", "--json", env=agent)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.measure.differences(self.sizes, json.loads(r.stdout)["outputs"]), [])

    def test_tc_d75_baseline_update_rewrites_the_snapshot(self):
        bigger = {k: v + 500 for k, v in self.sizes.items()}
        root = self.project_with_snapshot(bigger)
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sizes:", r.stdout)
        with open(os.path.join(root, "design", "token-baseline.json"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), self.measure.render_snapshot(self.sizes))

    def test_tc_d86_baseline_update_writes_a_size_above_the_snapshot_and_warns(self):
        smaller = dict(self.sizes, skill=self.sizes["skill"] - 400)
        root = self.project_with_snapshot(smaller)
        path = os.path.join(root, "design", "token-baseline.json")
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("warning: skill grew to", r.stderr)
        self.assertNotIn("size-grew", r.stderr)
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), self.measure.render_snapshot(self.sizes))
        # --allow-new is accepted and changes nothing for the sizes
        root = self.project_with_snapshot(smaller)
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--allow-new", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("warning: skill grew to", r.stderr)

    def test_tc_d86_the_snapshot_test_is_skipped_without_the_variable(self):
        from unittest import mock
        with mock.patch.dict(os.environ):
            os.environ.pop("DQ_DESIGN_TOKEN_CHECK", None)
            with self.assertRaises(unittest.SkipTest) as cm:
                type(self).test_tc_d75_the_snapshot_holds_the_size_of_each_output_on_the_fixture(self)
        self.assertIn("DQ_DESIGN_TOKEN_CHECK", str(cm.exception))

    def test_tc_d75_baseline_update_without_a_snapshot_writes_none(self):
        root = os.path.join(self.tmp, "plain", "repo")
        build_base(root)
        r = sh(root, PY, "-m", "dq_design", "baseline", "update", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("sizes:", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(root, "design", "token-baseline.json")))

    def test_tc_d75_compare_prints_before_after_and_the_saving_per_output_and_scenario(self):
        before = dict(self.sizes, **{"build --strict": self.sizes["build --strict"] + 580,
                                     "skill": self.sizes["skill"] + 2900})
        path = self.snapshot_of(before)
        cwd = tempfile.mkdtemp(prefix="cwd", dir=self.tmp)
        r = sh(cwd, PY, "-m", "dq_design", "measure", "--compare", path, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = {line.split("  ")[0].strip(): line.split() for line in r.stdout.splitlines() if line.strip()}
        build = rows["build --strict"]  # name words, then before, after, saved, tokens
        self.assertEqual(build[-4:], [str(before["build --strict"]), str(self.sizes["build --strict"]), "580",
                                      str(round(before["build --strict"] / 2.2) - round(self.sizes["build --strict"] / 2.2))])
        self.assertEqual(rows["skill"][-2], "2900")
        self.assertEqual(rows["skill"][-1], str(round(before["skill"] / 2.9) - round(self.sizes["skill"] / 2.9)))
        self.assertEqual(rows["ready --ai"][-2], "0")
        for scenario in self.measure.SCENARIOS:
            self.assertIn(scenario, rows)
        self.assertEqual(rows["what is next"][-2], "2900")  # it reads the guide once
        self.assertEqual(rows["implement one item"][-2], str(2900 + 4 * 580))  # the guide once and 4 builds
        self.assertEqual(rows["run the checks and fix findings"][-2], str(4 * 580))
        self.assertEqual(os.listdir(cwd), [])  # the report wrote no file

    def test_tc_d75_compare_without_a_file_reads_the_snapshot_and_a_root_needs_a_file(self):
        root = self.project_with_snapshot(dict(self.sizes, skill=self.sizes["skill"] + 700))
        r = sh(root, PY, "-m", "dq_design", "measure", "--compare", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        skill = [l.split() for l in r.stdout.splitlines() if l.startswith("skill ")][0]
        self.assertEqual(skill[1:4], [str(self.sizes["skill"] + 700), str(self.sizes["skill"]), "700"])
        r = sh(root, PY, "-m", "dq_design", "measure", "--root", root, "--compare", env=PKG_ENV)
        self.assertEqual(r.returncode, 2)
        self.assertIn("name the file of an earlier run", r.stderr)
        r = sh(self.tmp, PY, "-m", "dq_design", "measure", "--compare", os.path.join(self.tmp, "none.json"), env=PKG_ENV)
        self.assertEqual(r.returncode, 2)
        self.assertIn("error:", r.stderr)

    def test_tc_d75_measure_runs_against_a_given_repository_and_writes_nothing_in_it(self):
        root = os.path.join(self.tmp, "given", "repo")
        build_base(root)
        git(root, "status", "--short")
        r = sh(root, PY, "-m", "dq_design", "measure", "--root", root, "--json", env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        first = json.loads(r.stdout)["outputs"]
        self.assertIn("build --strict", first)
        self.assertEqual(sh(root, "git", "status", "--short").stdout, "")  # not a file written, not a file changed
        self.assertFalse(os.path.exists(os.path.join(root, "target")))
        before = self.snapshot_of(dict(first, skill=first["skill"] + 50), "root-before.json")
        r = sh(root, PY, "-m", "dq_design", "measure", "--root", root, "--compare", before, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([l.split()[1:4] for l in r.stdout.splitlines() if l.startswith("skill ")][0],
                         [str(first["skill"] + 50), str(first["skill"]), "50"])
        self.assertEqual(sh(root, "git", "status", "--short").stdout, "")

    def test_tc_d75_the_five_scenarios_are_reported_with_the_ratio_of_their_kind(self):
        self.assertEqual(list(self.measure.SCENARIOS), ["what is next", "implement one item", "settle a question",
                                                        "run the checks and fix findings", "record a new change"])
        report = self.measure.render_report(self.sizes)
        for name in self.measure.SCENARIOS:
            self.assertIn(name, report)
        self.assertEqual(self.measure.tokens("build --strict", 220), 100)
        self.assertEqual(self.measure.tokens("skill", 290), 100)
        self.assertEqual(self.measure.tokens("ready --ai", 260), 100)


class BuildOutputTests(unittest.TestCase):
    """TC-D72: `build` prints what it wrote as one line, and `--verbose` lists the files."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-build-out-")
        cls.root = os.path.join(cls.tmp, "repo")
        build_base(cls.root)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def build(self, *extra):
        return sh(self.root, PY, "-m", "dq_design", "build", "--root", self.root, *extra, env=PKG_ENV)

    def test_tc_d72_a_clean_build_prints_one_line_for_the_files_and_the_result_lines(self):
        r = self.build("--strict")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        wrote = [ln for ln in lines if ln.startswith("wrote ")]
        self.assertEqual(len(wrote), 1, r.stdout)
        self.assertRegex(wrote[0], r"^wrote \d+ files \(STATUS\.md, the changes index, the HTML pages\); \d+ HTML copies written$")
        self.assertNotIn("copies in", r.stdout)
        self.assertNotIn(self.root, wrote[0])
        self.assertTrue(any(ln.startswith("0 problems") for ln in lines), r.stdout)

    def test_tc_d72_verbose_lists_every_file_as_before(self):
        r = self.build("--verbose")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        wrote = [ln for ln in r.stdout.splitlines() if ln.startswith("wrote ")]
        self.assertGreaterEqual(len(wrote), 3, r.stdout)
        self.assertTrue(any("STATUS.md" in ln for ln in wrote), r.stdout)
        self.assertIn("copies in ", r.stdout)
        self.assertNotIn("files (", r.stdout)

    def test_tc_d72_the_files_are_still_written_without_verbose(self):
        status = os.path.join(self.root, "design", "STATUS.md")
        if os.path.exists(status):
            os.remove(status)
        self.build()
        self.assertTrue(os.path.exists(status))


class ShowTests(unittest.TestCase):
    """TC-D77: `dq-design show <id>...` prints the definition of each id and follows references forward."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-show-")
        cls.root = os.path.join(cls.tmp, "repo")
        git(cls.tmp, "init", "-q", cls.root)
        write(os.path.join(cls.root, "design", "README.md"), "\n".join([
            "# Sample design", "", "## P: Platform", "", "| Prefix | Name | Folder |", "|---|---|---|",
            "| `PA-` | Alpha | `platform/alpha/` |", ""]))
        write(os.path.join(cls.root, "design", "platform", "alpha", "design.md"), "\n".join([
            "# Alpha", "", "## Decisions", "",
            "- **PA-D1** *(approved; modified by PA-D4)* First decision, which goes on",
            "  over a second line.",
            "- **PA-D2** *(superseded; by PA-D3)* Old decision, which goes on",
            "  over a second line.",
            "- **PA-D3** *(approved; supersedes PA-D2)* Replacement decision.",
            "- **PA-D4** *(approved; modifies PA-D1)* Change to the first one.",
            "- **PA-D5** *(superseded; by PA-D6)* Loop one.",
            "- **PA-D6** *(superseded; by PA-D5)* Loop two.",
            "- **PA-D7** *(approved; modifies PA-D8)* Top of a chain, written as a change.",
            "- **PA-D8** *(approved; modifies PA-D10; modified by PA-D7)* Middle of the chain.",
            "- **PA-D10** *(approved; modified by PA-D8)* End of the chain.",
            "- **PA-D11** *(approved)* Only cites PA-D1 in its text.",
            "- **PA-D12** *(approved; modifies PA-D13; modified by PA-D13)* Cycle one.",
            "- **PA-D13** *(approved; modifies PA-D12; modified by PA-D12)* Cycle two.",
            "",
            "## Questions", "",
            "- **PA-Q1** *(todo)* Open question one?", "",
            "A paragraph that ends the question.", ""]))
        write(os.path.join(cls.root, "design", "history", "old.md"), "- **PA-D9** *(approved)* Old text.\n")
        write(os.path.join(cls.root, "design", "platform", "alpha", "implementation.md"), "\n".join([
            "# Alpha: implementation", "", "*Status:* in progress", "", "## Items", "",
            "### PA-I1 First item", "",
            "Summary: PA-I1 Status: todo Blocked By: Desc: First.", "",
            "- *Covers:* `PA-D2`, `PA-D1`", "- *Evidence:*", "",
            "### PA-I2 Second item", "",
            "Summary: PA-I2 Status: blocked Blocked By: PA-Q1 Desc: Second.", "",
            "- *Covers:* `PA-D3`", "- *Evidence:*", "",
            "### PA-I3 Third item", "",
            "Summary: PA-I3 Status: todo Blocked By: Desc: Third.", "",
            "- *Covers:* `PA-D7`", "- *Evidence:*", "",
            "## Coverage", "",
            "| Decision | Item | Test names |", "|---|---|---|",
            "| `PA-D1` | `PA-I1` | `pa_d1_*` |", "| `PA-D2` | none | no code: superseded |",
            "| `PA-D3` | `PA-I2` | `pa_d3_*` |", "| `PA-D7` | `PA-I3` | `pa_d7_*` |", ""]))
        write(os.path.join(cls.root, "design", "changes", "2026", "P-C1-one.md"), "\n".join([
            "# P-C1 One", "", "Summary: P-C1 Status: open Scope: project Desc: x.", "",
            "- *Created:* 2026-12-01", "- *Spawned:*", "- *Outcome:*", ""]))
        git(cls.root, "add", "-A")
        git(cls.root, "commit", "-q", "-m", "fixture")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def show(self, *args):
        return cli(self.root, "show", "--root", self.root, *args)

    def heads(self, r):
        return [ln.split(" (")[0][3:] for ln in r.stdout.splitlines() if ln.startswith("== ")]

    def test_tc_d77_a_decision_prints_its_own_lines_under_a_header_and_nothing_after_it(self):
        r = self.show("PA-D3", "--no-follow")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0],
                         "== PA-D3 (decision, approved; supersedes PA-D2); design/platform/alpha/design.md:9-9 ==")
        self.assertIn("Replacement decision.", r.stdout)
        self.assertNotIn("PA-D4", r.stdout.split("\n", 1)[1])

    def test_tc_d77_a_bullet_ends_at_the_next_sibling_and_keeps_its_continuation_line(self):
        r = self.show("PA-D1", "--no-follow")
        self.assertIn("over a second line.", r.stdout)
        self.assertIn("design.md:5-6 ==", r.stdout)
        self.assertNotIn("PA-D2", r.stdout.split("\n", 1)[1])

    def test_tc_d77_a_question_ends_before_the_paragraph_that_follows_it(self):
        r = self.show("PA-Q1")
        self.assertIn("Open question one?", r.stdout)
        self.assertNotIn("A paragraph", r.stdout)

    def test_tc_d77_several_ids_in_one_call_each_print_once(self):
        r = self.show("PA-D4", "PA-D4", "PA-D3", "--no-follow")
        self.assertEqual(self.heads(r), ["PA-D4", "PA-D3"])

    def test_tc_d77_an_item_prints_whole_with_its_coverage_rows_and_follows_covers(self):
        r = self.show("PA-I1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("### PA-I1 First item", r.stdout)
        self.assertIn("- *Covers:* `PA-D2`, `PA-D1`", r.stdout)
        self.assertIn("| `PA-D1` | `PA-I1` | `pa_d1_*` |", r.stdout)
        self.assertNotIn("PA-I2 Second item", r.stdout)
        self.assertEqual(self.heads(r), ["PA-I1", "PA-D2", "PA-D3", "PA-D1", "PA-D4"])
        self.assertIn("covered by PA-I1 ==", r.stdout)
        self.assertIn("supersedes PA-D2 ==", r.stdout)
        self.assertIn("modifies PA-D1 ==", r.stdout)

    def test_tc_d77_a_superseded_decision_that_was_followed_to_keeps_only_its_first_line(self):
        r = self.show("PA-I1")
        old = r.stdout.split("\n== PA-D2", 1)[1].split("\n== PA-D3", 1)[0]
        self.assertIn("Old decision, which goes on", old)
        self.assertNotIn("over a second line", old)
        # TC-D107: one line however it was reached, and --history shows all
        default = self.show("PA-D2", "--no-follow")
        self.assertIn("Old decision, which goes on", default.stdout)
        self.assertNotIn("over a second line", default.stdout)
        full = self.show("PA-D2", "--no-follow", "--history")
        self.assertIn("over a second line", full.stdout)

    def test_tc_d77_no_follow_prints_only_the_ids_asked_for(self):
        self.assertEqual(self.heads(self.show("PA-I1", "--no-follow")), ["PA-I1"])

    def test_tc_d77_a_cycle_of_replacements_stops_where_it_comes_back(self):
        self.assertEqual(self.heads(self.show("PA-D5")), ["PA-D5", "PA-D6"])
        self.assertEqual(self.heads(self.show("PA-D5", "--history")), ["PA-D5", "PA-D6"])

    def test_tc_d77_a_change_prints_its_whole_file_and_follows_nothing(self):
        r = self.show("P-C1")
        self.assertEqual(self.heads(r), ["P-C1"])
        self.assertIn("- *Outcome:*", r.stdout)

    def test_tc_d77_brief_prints_the_heading_and_first_paragraph(self):
        r = self.show("PA-I2", "--brief", "--no-follow")
        self.assertIn("### PA-I2 Second item", r.stdout)
        self.assertIn("Summary: PA-I2 Status: blocked", r.stdout)
        self.assertNotIn("Covers", r.stdout)
        self.assertIn("blocked by PA-Q1;", r.stdout)

    def test_tc_d77_json_gives_the_same_records(self):
        data = json.loads(self.show("PA-I2", "PA-D77", "--json").stdout)
        self.assertEqual([i["id"] for i in data["items"]], ["PA-I2", "PA-D3"])
        self.assertEqual(data["missing"], ["PA-D77"])
        first = data["items"][0]
        self.assertEqual((first["kind"], first["status"], first["blocked_by"]), ("item", "blocked", ["PA-Q1"]))
        self.assertEqual(data["items"][1]["why"], "covered by PA-I2")

    def test_tc_d77_an_unknown_id_is_an_error_and_the_others_still_print(self):
        r = self.show("PA-D77", "PA-D4", "--no-follow")
        self.assertEqual(r.returncode, 1)
        self.assertIn("error: PA-D77 is not defined in any file", r.stderr)
        self.assertEqual(self.heads(r), ["PA-D4"])

    def test_tc_d77_an_id_found_only_in_history_prints_headed_as_history(self):
        r = self.show("PA-D9")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("history, not counted", r.stdout.splitlines()[0])
        self.assertIn("Old text.", r.stdout)

    def test_tc_d77_a_retired_id_prints_with_its_status_and_follows_its_successor(self):
        r = self.show("PA-D2")
        self.assertIn("== PA-D2 (decision, superseded; by PA-D3);", r.stdout)
        self.assertEqual(self.heads(r), ["PA-D2", "PA-D3"])

    def test_tc_d82_a_decision_prints_the_decisions_it_modifies_after_it_to_the_end_of_the_chain(self):
        r = self.show("PA-D7")
        self.assertEqual(self.heads(r), ["PA-D7", "PA-D8", "PA-D10"])
        self.assertIn("modified by PA-D7 ==", r.stdout)
        self.assertIn("modified by PA-D8 ==", r.stdout)
        self.assertIn("End of the chain.", r.stdout)

    def test_tc_d82_an_item_prints_item_then_decision_then_bases(self):
        self.assertEqual(self.heads(self.show("PA-I3")), ["PA-I3", "PA-D7", "PA-D8", "PA-D10"])

    def test_tc_d82_a_cycle_of_modifications_stops_where_it_comes_back(self):
        self.assertEqual(self.heads(self.show("PA-D12")), ["PA-D12", "PA-D13"])

    def test_tc_d82_no_follow_prints_none_of_the_bases_and_brief_prints_them_briefly(self):
        self.assertEqual(self.heads(self.show("PA-D7", "--no-follow")), ["PA-D7"])
        r = self.show("PA-D7", "--brief")
        self.assertEqual(self.heads(r), ["PA-D7", "PA-D8", "PA-D10"])
        self.assertEqual(len(r.stdout.strip().splitlines()), 3 * 3 - 1)

    def test_tc_d82_json_carries_the_bases_with_the_new_why(self):
        data = json.loads(self.show("PA-D7", "--json").stdout)
        self.assertEqual([(i["id"], i["why"]) for i in data["items"]],
                         [("PA-D7", None), ("PA-D8", "modified by PA-D7"), ("PA-D10", "modified by PA-D8")])

    def test_tc_d82_a_plain_citation_in_the_text_is_not_followed(self):
        self.assertEqual(self.heads(self.show("PA-D11")), ["PA-D11"])

    def test_tc_d77_the_next_hint_is_on_ready_next_ai_only(self):
        r = cli(self.root, "ready", "--root", self.root, "--next", "--ai", "--status", "ready-to-start")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[-1], "read it with: dq-design show PA-I1")
        for args in (("--ai",), ("--next",), ("--ready", "--ai")):
            self.assertNotIn("read it with", cli(self.root, "ready", "--root", self.root, *args).stdout)

    def test_tc_d77_show_writes_nothing(self):
        before = sh(self.root, "git", "status", "--porcelain").stdout
        self.show("PA-I1", "PA-D1", "P-C1")
        self.assertEqual(sh(self.root, "git", "status", "--porcelain").stdout, before)


class ListTests(unittest.TestCase):
    """TC-D119: `dq-design list` prints one compact line per record."""

    LONG = ("A long decision whose first sentence runs on and on past the cut, with many words that keep going until "
            "the hundred characters are well behind it. Second sentence.")

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-list-")
        cls.root = os.path.join(cls.tmp, "repo")
        git(cls.tmp, "init", "-q", cls.root)
        write(os.path.join(cls.root, "design", "README.md"), "\n".join([
            "# Sample design", "", "## P: Platform", "", "| Prefix | Name | Folder |", "|---|---|---|",
            "| `PA-` | Alpha | `platform/alpha/` |", "| `PB-` | Beta | `platform/beta/` |", ""]))
        write(os.path.join(cls.root, "design", "platform", "alpha", "design.md"), "\n".join([
            "# Alpha", "", "## Decisions", "",
            "- **PA-D1** *(approved)* First decision. It has a second sentence.",
            "- **PA-D2** *(superseded; by PA-D3)* Old decision, which goes on",
            "  over a second line.",
            "- **PA-D3** *(approved; supersedes PA-D2)* Replacement decision.",
            "- **PA-D10** *(proposed)* " + cls.LONG,
            "- **PA-D9** *(approved)* Nine comes before ten.",
            "",
            "## Questions", "",
            "- **PA-Q1** *(todo)* Open question one?", "",
            "## Research", "",
            "- **PA-R1** *(todo)* A research topic.", ""]))
        write(os.path.join(cls.root, "design", "platform", "beta", "design.md"), "\n".join([
            "# Beta", "", "## Decisions", "", "- **PB-D1** *(approved)* Beta decision.", ""]))
        write(os.path.join(cls.root, "design", "platform", "alpha", "implementation.md"), "\n".join([
            "# Alpha: implementation", "", "*Status:* in progress", "", "## Items", "",
            "### PA-I1 First item", "",
            "Summary: PA-I1 Status: todo Blocked By: Desc: First.", "",
            "- *Covers:* `PA-D1`", "- *Evidence:*", "",
            "### PA-I2 Dropped item", "",
            "Summary: PA-I2 Status: dropped Blocked By: Desc: Second.", "",
            "- *Covers:* `PA-D9`", "- *Evidence:*", "",
            "## Coverage", "",
            "| Decision | Item | Test names |", "|---|---|---|",
            "| `PA-D1` | `PA-I1` | `pa_d1_*` |", "| `PA-D9` | `PA-I2` | `pa_d9_*` |", ""]))
        write(os.path.join(cls.root, "design", "changes", "2026", "P-C1-one.md"), "\n".join([
            "# P-C1 One", "", "Summary: P-C1 Status: open Scope: project Desc: x.", "",
            "- *Created:* 2026-12-01", "- *Spawned:*", "- *Outcome:*", ""]))
        write(os.path.join(cls.root, "design", "changes", "2026", "P-C2-two.md"), "\n".join([
            "# P-C2 Two", "", "Summary: P-C2 Status: open Scope: PA Desc: x.", "",
            "- *Created:* 2026-12-01", "- *Spawned:*", "- *Outcome:*", ""]))
        write(os.path.join(cls.root, "design", "goals", "P-G1-goal.md"), "\n".join([
            "# P-G1 Goal", "", "Summary: P-G1 Status: planned Desc: An outcome.", "",
            "- *Created:* 2026-12-01", "- *Needs:* `PA-I1`", "- *Excludes:*", "- *Done when:* It works.",
            "- *Outcome:*", ""]))
        git(cls.root, "add", "-A")
        git(cls.root, "commit", "-q", "-m", "fixture")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def list(self, *args):
        r = cli(self.root, "list", "--root", self.root, *args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def ids(self, *args):
        return [ln.split(" ")[0] for ln in self.list(*args).splitlines()]

    def test_tc_d119_a_subsystem_lists_its_live_records_sorted_by_id(self):
        self.assertEqual(self.ids("--subsystem", "PA"),
                         ["P-C2", "PA-D1", "PA-D3", "PA-D9", "PA-D10", "PA-I1", "PA-Q1", "PA-R1"])

    def test_tc_d119_the_kind_filter_selects_one_kind(self):
        self.assertEqual(self.ids("--subsystem", "PA", "--kind", "decision"), ["PA-D1", "PA-D3", "PA-D9", "PA-D10"])
        self.assertEqual(self.ids("--kind", "question"), ["PA-Q1"])
        self.assertEqual(self.ids("--kind", "research"), ["PA-R1"])
        self.assertEqual(self.ids("--kind", "item"), ["PA-I1"])

    def test_tc_d119_the_status_filter_selects_one_word(self):
        self.assertEqual(self.ids("--subsystem", "PA", "--status", "proposed"), ["PA-D10"])
        self.assertEqual(self.ids("--kind", "decision", "--status", "approved"), ["PA-D1", "PA-D3", "PA-D9", "PB-D1"])

    def test_tc_d119_a_line_is_the_id_the_status_and_the_first_sentence(self):
        self.assertIn("PA-D1 (approved) First decision.\n", self.list("--subsystem", "PA"))
        self.assertIn("PA-Q1 (todo) Open question one?\n", self.list("--kind", "question"))

    def test_tc_d119_a_sentence_over_100_characters_is_cut_with_dots(self):
        line = [ln for ln in self.list("--subsystem", "PA").splitlines() if ln.startswith("PA-D10 ")][0]
        text = line.split(") ", 1)[1]
        self.assertTrue(text.endswith("..."), text)
        self.assertEqual(len(text), 103)
        self.assertNotIn("Second sentence", text)

    def test_tc_d119_a_superseded_record_is_left_out_and_shown_with_history(self):
        self.assertNotIn("PA-D2", self.ids("--subsystem", "PA"))
        self.assertNotIn("PA-I2", self.ids("--subsystem", "PA"))
        out = self.list("--subsystem", "PA", "--history")
        self.assertIn("PA-D2 (superseded by PA-D3) Old decision, which goes on over a second line.\n", out)
        self.assertIn("PA-I2 (dropped) Dropped item\n", out)
        self.assertEqual(self.ids("--all", "--status", "superseded"), ["PA-D2"])

    def test_tc_d119_no_filter_prints_counts_and_a_hint_and_all_prints_every_record(self):
        out = self.list()
        self.assertIn("PA: 4 decisions, 1 question, 1 research, 1 item, 1 change\n", out)
        self.assertIn("PB: 1 decision\n", out)
        self.assertIn("project: 1 change, 1 goal\n", out)
        self.assertIn("--all", out)
        self.assertNotIn("PA-D1 ", out)
        self.assertEqual(self.ids("--all"), ["P-C1", "P-C2", "P-G1", "PA-D1", "PA-D3", "PA-D9", "PA-D10", "PA-I1",
                                              "PA-Q1", "PA-R1", "PB-D1"])

    def test_tc_d119_goals_and_changes_are_listed(self):
        self.assertEqual(self.ids("--kind", "goal"), ["P-G1"])
        self.assertIn("P-G1 (planned) Goal\n", self.list("--kind", "goal"))
        self.assertEqual(self.ids("--kind", "change"), ["P-C1", "P-C2"])
        self.assertEqual(self.ids("--subsystem", "project"), ["P-C1", "P-G1"])

    def test_tc_d119_json_is_a_flat_list_with_five_keys(self):
        data = json.loads(self.list("--subsystem", "PB", "--json"))
        self.assertEqual(data, [{"id": "PB-D1", "kind": "decision", "subsystem": "PB", "status": "approved",
                                 "summary": "Beta decision."}])

    def test_tc_d119_an_unknown_subsystem_is_an_error(self):
        r = cli(self.root, "list", "--root", self.root, "--subsystem", "ZZ")
        self.assertEqual(r.returncode, 2)

    def test_tc_d119_list_writes_nothing(self):
        before = sh(self.root, "git", "status", "--porcelain").stdout
        self.list("--all", "--history")
        self.list("--subsystem", "PA")
        self.assertEqual(sh(self.root, "git", "status", "--porcelain").stdout, before)

    def test_tc_d119_the_guide_and_the_stub_say_to_run_it_before_writing_a_decision(self):
        for name in ("guide.md", "SKILL.md"):
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "dq_design", "skill", name)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            self.assertRegex(text, r"[Bb]efore you write a decision, run `[^`]*list --subsystem XX`")


class TitlePrintTests(unittest.TestCase):
    """TC-D121: `list`, `show` and `ready` print the title (`MI-D54`), and an untitled record keeps the first sentence."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-title-")
        cls.root = os.path.join(cls.tmp, "repo")
        git(cls.tmp, "init", "-q", cls.root)
        write(os.path.join(cls.root, "design", "README.md"), "\n".join([
            "# Sample design", "", "## P: Platform", "", "| Prefix | Name | Folder |", "|---|---|---|",
            "| `PA-` | Alpha | `platform/alpha/` |", ""]))
        write(os.path.join(cls.root, "dq-design.toml"), "schema = 1\n\n[checks]\ntitles = false\n")
        write(os.path.join(cls.root, "design", "platform", "alpha", "design.md"), "\n".join([
            "# Alpha", "", "## Decisions", "",
            "- **PA-D1** *(approved)* **One instance.** The service refuses to start twice. More text.",
            "- **PA-D2** *(proposed)* **Quiet flag.** A flag is spelled `--quiet`.",
            "- **PA-D3** *(approved)* Untitled decision. It has a second sentence.",
            "- **PA-D4** *(approved)* **Two lines.**", "  The text is on the next line.", "",
            "## Questions", "",
            "- **PA-Q1** *(todo)* **Which flag.** Which one should it be?",
            "- **PA-Q2** *(todo)* Untitled question?", "",
            "## Research", "",
            "- **PA-R1** *(todo)* **Flag facts.** What exists?", ""]))
        git(cls.root, "add", "-A")
        git(cls.root, "commit", "-q", "-m", "fixture")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_cli(self, *args):
        r = cli(self.root, *args, "--root", self.root)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_tc_d121_list_prints_the_title_with_its_full_stop_and_without_the_bold_markers(self):
        out = self.run_cli("list", "--subsystem", "PA")
        self.assertIn("PA-D1 (approved) One instance.\n", out)
        self.assertIn("PA-Q1 (todo) Which flag.\n", out)
        self.assertIn("PA-R1 (todo) Flag facts.\n", out)
        self.assertNotIn("**", out)
        self.assertNotIn("The service refuses", out)

    def test_tc_d121_an_untitled_record_prints_the_cut_first_sentence(self):
        out = self.run_cli("list", "--subsystem", "PA")
        self.assertIn("PA-D3 (approved) Untitled decision.\n", out)
        self.assertIn("PA-Q2 (todo) Untitled question?\n", out)

    def test_tc_d121_the_json_summary_carries_the_title(self):
        data = {r["id"]: r["summary"] for r in json.loads(self.run_cli("list", "--subsystem", "PA", "--json"))}
        self.assertEqual((data["PA-D2"], data["PA-D3"]), ("Quiet flag.", "Untitled decision."))

    def test_tc_d121_show_prints_the_title_in_the_header_and_brief_prints_it_alone(self):
        out = self.run_cli("show", "PA-D1", "--no-follow")
        self.assertIn("== PA-D1 (decision, approved) One instance.;", out)
        brief = self.run_cli("show", "PA-D1", "PA-D3", "--brief")
        self.assertIn("== PA-D1 (decision, approved) One instance.;", brief)
        self.assertEqual(brief.split("\n")[1], "One instance.")
        self.assertNotIn("refuses", brief)
        self.assertIn("Untitled decision.", brief)
        self.assertNotIn("== PA-D3 (decision, approved) ", brief)

    def test_tc_d122_a_one_line_record_and_a_two_line_record_print_the_same(self):
        one = self.run_cli("show", "PA-D1", "--no-follow").split("\n")
        self.assertEqual(one[1:4], ["- **PA-D1** *(approved)* **One instance.**",
                                    "  The service refuses to start twice. More text.", ""])
        two = self.run_cli("show", "PA-D4", "--no-follow").split("\n")
        self.assertEqual(two[1:3], ["- **PA-D4** *(approved)* **Two lines.**", "  The text is on the next line."])
        q = self.run_cli("show", "PA-Q1", "PA-R1", "--no-follow")
        self.assertIn("- **PA-Q1** *(todo)* **Which flag.**\n  Which one should it be?\n", q)
        self.assertIn("- **PA-R1** *(todo)* **Flag facts.**\n  What exists?\n", q)

    def test_tc_d122_brief_prints_the_title_alone_and_json_is_unchanged(self):
        brief = self.run_cli("show", "PA-D1", "--brief").split("\n")
        self.assertEqual(brief[1:3], ["One instance.", ""])
        data = json.loads(self.run_cli("show", "PA-D1", "--no-follow", "--json"))["items"][0]
        self.assertEqual(data["title"], "One instance.")
        self.assertEqual(data["text"], "- **PA-D1** *(approved)* **One instance.** The service refuses to start twice. More text.")

    def test_tc_d121_ready_summarises_a_waiting_record_by_its_title(self):
        out = self.run_cli("ready", "--waiting")
        self.assertIn("Quiet flag.", out)
        self.assertIn("Which flag.", out)
        self.assertNotIn("Which one should it be", out)
        self.assertIn("Untitled question?", out)

    def test_tc_d121_docs_the_guide_the_stub_and_the_references_say_how_to_write_a_title(self):
        skill = os.path.join(os.path.dirname(HERE), "src", "dq_design", "skill")

        def text(*rel):
            with open(os.path.join(skill, *rel), encoding="utf-8") as fh:
                return fh.read()

        guide = text("guide.md")
        self.assertIn("Start the text of a decision, question or research topic with a title", guide)
        self.assertIn("80 characters at most", guide)
        self.assertIn("title of the record", text("SKILL.md"))
        self.assertIn("## Writing a title", text("references", "decisions.md"))
        self.assertIn("`<id> (<status>) <title>`", text("references", "conventions.md"))

    def test_tc_d121_docs_the_guide_text_stays_small(self):
        path = os.path.join(os.path.dirname(HERE), "src", "dq_design", "skill", "guide.md")
        with open(path, encoding="utf-8") as fh:
            before = fh.read()
        start = before.index("Start the text of a decision")
        added = before[start:before.index("\n", start)]
        self.assertLess(len(added), 400)


class TextOnNextLineTests(unittest.TestCase):
    """MI-D55: a new record puts its text on the line after the title, and a one-line record still checks clean."""

    SKILL = os.path.join(os.path.dirname(HERE), "src", "dq_design", "skill")

    def skill_text(self, *rel):
        with open(os.path.join(self.SKILL, *rel), encoding="utf-8") as fh:
            return fh.read()

    def build_clean(self, root):
        git(os.path.dirname(root), "init", "-q", root)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "fixture")
        r = cli(root, "build", "--strict", "--root", root)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 problems; findings: 0 new", r.stdout)

    def test_mi_d55_the_guide_the_references_and_the_stub_show_the_text_on_the_next_line(self):
        guide = self.skill_text("guide.md")
        self.assertIn("**One instance.**`, then `  The service refuses to start twice.`", guide)
        decisions = self.skill_text("references", "decisions.md")
        self.assertIn("- **XX-D5** *(proposed)* **One instance.**\n  The service refuses to start twice.\n", decisions)
        self.assertIn("raises no finding", decisions)
        self.assertIn("from the next line", self.skill_text("references", "conventions.md"))
        self.assertIn("from the next line", self.skill_text("references", "model-files.md"))
        self.assertIn("from the next line", self.skill_text("SKILL.md"))

    def test_mi_d55_the_init_template_uses_the_form_and_checks_clean_beside_a_one_line_record(self):
        from dq_design import cli as cli_mod
        design = cli_mod.INIT_DESIGN.format(sub_name="Alpha", prefix="PA")
        self.assertIn("**An example decision.**\n  Replace", design)
        self.assertIn("**An example question.**\n  Replace", design)
        tmp = tempfile.mkdtemp(prefix="dq-d55-")
        try:
            root = os.path.join(tmp, "repo")
            write(os.path.join(root, "design", "README.md"), "\n".join([
                "# Sample design", "", "## P: Platform", "", "| Prefix | Name | Folder |", "|---|---|---|",
                "| `PA-` | Alpha | `platform/alpha/` |", ""]))
            write(os.path.join(root, "design", "platform", "alpha", "design.md"),
                  design + "\n## Research\n\n- **PA-R1** *(todo)* **One line.** The text follows the title.\n")
            self.build_clean(root)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_mi_d55_the_examples_use_the_form_and_check_clean(self):
        tmp = tempfile.mkdtemp(prefix="dq-d55-")
        try:
            root = os.path.join(tmp, "repo")
            shutil.copytree(os.path.join(os.path.dirname(HERE), "examples", "minimal"), root)
            for rel in (("kinds", "example"), ("platform", "example")):
                with open(os.path.join(root, "design", *rel, "design.md"), encoding="utf-8") as fh:
                    text = fh.read()
                self.assertRegex(text, r"\*\*\n  \S")
                self.assertNotRegex(text, r"\*\*[A-Z][^*\n]*\.\*\* \S")
            self.build_clean(root)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class SearchTests(unittest.TestCase):
    """TC-D120:`dq-design search` finds the live records whose text matches, ranked."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-search-")
        cls.root = os.path.join(cls.tmp, "repo")
        git(cls.tmp, "init", "-q", cls.root)
        write(os.path.join(cls.root, "design", "README.md"), "\n".join([
            "# Sample design", "", "## P: Platform", "", "| Prefix | Name | Folder |", "|---|---|---|",
            "| `PA-` | Alpha | `platform/alpha/` |", "| `PB-` | Beta | `platform/beta/` |", ""]))
        write(os.path.join(cls.root, "design", "platform", "alpha", "design.md"), "\n".join([
            "# Alpha", "", "## Decisions", "",
            "- **PA-D1** *(approved; rationale)* The parser reads the Widget table.",
            "- **PA-D2** *(superseded; by PA-D3)* Old rule about gadgets and widgets.",
            "- **PA-D3** *(approved; supersedes PA-D2)* Replacement rule about gadgets.",
            "- **PA-D10** *(approved)* Ten cites `PA-D1` and gadgets and parser.",
            "- **PA-D100** *(approved)* Hundred is unrelated but cites PA-D10 once.",
            "- **PA-D11** *(approved)* A long line that goes on and on and on, with filler words that keep going well "
            "past the hundred characters limit, before the marker zebra appears.",
            "",
            "## Questions", "",
            "- **PA-Q1** *(todo)* Should the parser cite PA-D1?", "",
            "## Research", "",
            "- **PA-R1** *(todo)* A research topic.", ""]))
        write(os.path.join(cls.root, "design", "platform", "alpha", "rationale", "PA-D1.md"),
              "Why: the pelican table is easy to read.\n")
        write(os.path.join(cls.root, "design", "platform", "alpha", "research", "PA-R1-notes.md"),
              "# Notes\n\nThe findings mention a quokka.\n")
        write(os.path.join(cls.root, "design", "platform", "beta", "design.md"), "\n".join([
            "# Beta", "", "## Decisions", "", "- **PB-D1** *(proposed)* Beta decision about the parser.", ""]))
        write(os.path.join(cls.root, "design", "platform", "alpha", "implementation.md"), "\n".join([
            "# Alpha: implementation", "", "*Status:* in progress", "", "## Items", "",
            "### PA-I1 Build the parser", "",
            "Summary: PA-I1 Status: todo Blocked By: Desc: First.", "",
            "- *Covers:* `PA-D1`", "- *Evidence:*", "",
            "## Coverage", "",
            "| Decision | Item | Test names |", "|---|---|---|", "| `PA-D1` | `PA-I1` | `pa_d1_*` |", ""]))
        write(os.path.join(cls.root, "design", "changes", "2026", "P-C1-one.md"), "\n".join([
            "# P-C1 One", "", "Summary: P-C1 Status: open Scope: project Desc: x.", "",
            "- *Created:* 2026-12-01", "- *Spawned:*", "- *Outcome:* a walrus.", ""]))
        git(cls.root, "add", "-A")
        git(cls.root, "commit", "-q", "-m", "fixture")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def search(self, *args, code=0):
        r = cli(self.root, "search", "--root", self.root, *args)
        self.assertEqual(r.returncode, code, r.stderr)
        return r.stdout

    def ids(self, *args):
        return [ln.split(" ")[0] for ln in self.search(*args).splitlines() if re.match(r"^\S+-[A-Z]\d+ ", ln)]

    def test_tc_d120_a_term_is_a_case_insensitive_substring(self):
        self.assertEqual(self.ids("SUPERSED"), ["PA-D3"])
        self.assertEqual(self.ids("supersed", "--history"), ["PA-D2", "PA-D3"])
        self.assertEqual(self.ids("WIDGET"), ["PA-D1"])
        self.assertEqual(self.ids("widget", "--history"), ["PA-D1", "PA-D2"])

    def test_tc_d120_word_matches_whole_words_only(self):
        self.assertEqual(self.ids("gadgets", "--word"), ["PA-D3", "PA-D10"])
        self.assertEqual(self.ids("gadget", "--word"), [])
        self.assertEqual(self.ids("gadge"), ["PA-D3", "PA-D10"])

    def test_tc_d120_a_quoted_phrase_is_one_term(self):
        self.assertEqual(self.ids("rule about gadgets"), ["PA-D3"])
        self.assertEqual(self.ids("gadgets rule"), [])

    def test_tc_d120_several_terms_match_any_and_rank_by_how_many(self):
        self.assertEqual(self.ids("gadgets", "parser"), ["PA-D10", "PA-D1", "PA-D3", "PA-I1", "PA-Q1", "PB-D1"])

    def test_tc_d120_an_id_is_a_whole_token(self):
        self.assertEqual(self.ids("PA-D10"), ["PA-D10", "PA-D100"])
        self.assertNotIn("PA-D100", self.ids("PA-D1"))
        self.assertEqual(self.ids("PA-D10", "PA-D11"), ["PA-D10", "PA-D11", "PA-D100"])

    def test_tc_d120_the_defining_record_comes_before_the_citing_ones(self):
        self.assertEqual(self.ids("PA-D1"), ["PA-D1", "PA-D10", "PA-Q1", "PA-I1"])
        self.assertEqual(self.ids("PA-D10")[0], "PA-D10")

    def test_tc_d120_a_superseded_record_is_left_out_and_shown_with_history(self):
        self.assertNotIn("PA-D2", self.ids("gadgets"))
        self.assertIn("PA-D2", self.ids("gadgets", "--history"))
        self.assertEqual(self.ids("gadgets", "--status", "superseded"), ["PA-D2"])

    def test_tc_d120_a_rationale_hit_names_the_decision_and_the_file(self):
        out = self.search("pelican")
        self.assertRegex(out, r"^PA-D1 \(approved\) design/platform/alpha/rationale/PA-D1\.md:1-1 Why: the pelican")

    def test_tc_d120_findings_files_are_searched_only_with_findings(self):
        self.assertEqual(self.ids("quokka"), [])
        out = self.search("quokka", "--findings")
        self.assertRegex(out, r"^PA-R1 \(todo\) design/platform/alpha/research/PA-R1-notes\.md:1-3 ")

    def test_tc_d120_each_filter_narrows_the_hits(self):
        self.assertEqual(self.ids("parser", "--kind", "decision"), ["PA-D1", "PA-D10", "PB-D1"])
        self.assertEqual(self.ids("parser", "--subsystem", "PB"), ["PB-D1"])
        self.assertEqual(self.ids("parser", "--status", "proposed"), ["PB-D1"])
        self.assertEqual(self.ids("walrus"), ["P-C1"])
        self.assertEqual(self.ids("walrus", "--subsystem", "project"), ["P-C1"])

    def test_tc_d120_the_limit_cuts_the_hits_and_says_how_many_more(self):
        out = self.search("parser", "--limit", "2")
        self.assertEqual(len(self.ids("parser", "--limit", "2")), 2)
        self.assertIn("more records match", out)
        self.assertNotIn("more records match", self.search("parser", "--limit", "50"))
        self.search("parser", "--limit", "0", code=2)

    def test_tc_d120_a_hit_has_the_status_the_range_and_a_line_cut_at_100_characters(self):
        out = self.search("zebra")
        self.assertRegex(out, r"^PA-D11 \(approved\) design/platform/alpha/design\.md:\d+-\d+ \.\.\.")
        text = out.splitlines()[0].split(" ", 3)[3]
        self.assertIn("zebra", text)
        self.assertLessEqual(len(text), 106)

    def test_tc_d120_json_is_a_flat_list(self):
        data = json.loads(self.search("walrus", "--json"))
        self.assertEqual(len(data), 1)
        self.assertEqual(sorted(data[0]), ["end_line", "file", "id", "kind", "line", "match", "status", "subsystem"])
        self.assertEqual((data[0]["id"], data[0]["kind"], data[0]["subsystem"], data[0]["status"]),
                         ("P-C1", "change", "project", "open"))

    def test_tc_d120_nothing_matching_says_so_and_a_bad_subsystem_is_an_error(self):
        self.assertIn("No record matches.", self.search("nonexistentword"))
        self.search("parser", "--subsystem", "ZZ", code=2)

    def test_tc_d120_search_writes_nothing(self):
        before = sh(self.root, "git", "status", "--porcelain").stdout
        self.search("parser", "--history", "--findings")
        self.assertEqual(sh(self.root, "git", "status", "--porcelain").stdout, before)


class SearchDocsTests(unittest.TestCase):
    """TC-D120: the stub, the guide and the references send an agent to `search`, not to `grep`."""

    ROOT = os.path.dirname(HERE)

    def text(self, *rel):
        with open(os.path.join(self.ROOT, *rel), encoding="utf-8") as fh:
            return fh.read()

    def test_tc_d120_docs_the_guide_names_search_and_no_longer_greps_for_dependents(self):
        guide = self.text("src", "dq_design", "skill", "guide.md")
        self.assertIn("dq-design search <term>...", guide)
        self.assertIn("dq-design search <id>", guide)
        self.assertNotIn("Grep for every implementation item", guide)

    def test_tc_d120_docs_the_stub_and_its_installed_copies_name_search_and_equal_each_other(self):
        bundled = self.text("src", "dq_design", "skill", "SKILL.md")
        self.assertIn("DQ_DESIGN search <term>...", bundled)
        self.assertIn("grep, ls, cat and sed", bundled)
        for rel in (("skills", "dq-design"), (".agents", "skills", "dq-design"), (".claude", "skills", "dq-design")):
            copy = self.text(*rel, "SKILL.md")
            self.assertIn("DQ_DESIGN search <term>...", copy, rel)
            # the one line that differs is the command that runs the tool
            body = lambda t: [ln for ln in t.splitlines() if not ln.startswith("Use `DQ_DESIGN` =")]
            self.assertEqual(body(copy), body(bundled), rel)

    def test_tc_d120_docs_the_references_name_search_and_the_bundled_section_equals_docs(self):
        decisions = self.text("src", "dq_design", "skill", "references", "decisions.md")
        self.assertIn("`dq-design search <id>` lists the citers", decisions)
        self.assertIn("Search first (`dq-design search", decisions)
        self.assertIn("Before step 3, run `dq-design search", decisions)

        def section(t):
            start = t.index("## Searching records (`search`)")
            return t[start:t.index("\n## ", start + 3)]

        self.assertEqual(section(self.text("docs", "conventions.md")),
                         section(self.text("src", "dq_design", "skill", "references", "conventions.md")))

    def test_tc_d120_docs_session_greps_counts_the_hand_written_searches_by_kind(self):
        tmp = tempfile.mkdtemp(prefix="dq-sessions-")
        try:
            def call(name, **args):
                return {"type": "tool_use", "name": name, "input": args}

            calls = [call("Grep", pattern="TC-D10", path="C:\\r\\design"),
                     call("Grep", pattern="^### ", path="C:\\r\\design\\a\\implementation.md"),
                     call("Grep", pattern="Status: todo", path="C:\\r\\design"),
                     call("Grep", pattern="supersed|archive", path="C:\\r\\design"),
                     call("Grep", pattern="supersed|archive", path="C:\\r\\design"),
                     call("Grep", pattern="def main", path="C:\\r\\src"),
                     call("Bash", command="grep -rn \"notify\" design/tool/")]
            lines = [json.dumps({"message": {"content": [c]}}) for c in calls]
            write(os.path.join(tmp, "sub", "abcdef123.jsonl"), "\n".join(["not json"] + lines) + "\n")
            r = sh(tmp, PY, "-I", os.path.join(self.ROOT, "tools", "session_greps.py"), tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            counts = {ln.split()[0]: int(ln.split()[1]) for ln in r.stdout.splitlines()[1:]}
            self.assertEqual(counts, {"id": 1, "outline": 1, "status": 1, "topic": 2})
            self.assertIn("5 in 1 sessions", r.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TimingTests(unittest.TestCase):
    """TC-D85 (1), (2), TC-I73: the timing report of `build`, `check` and `ready`: off by default, on by the variable
    `DQ_DESIGN_TIMINGS` or `[perf] timings`, on stderr, with the git calls counted."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-timing-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def copy(cls, settings=None):
        cls.n += 1
        top = os.path.join(cls.tmp, "case%d" % cls.n)
        shutil.copytree(os.path.join(cls.tmp, "base"), top)
        root = os.path.join(top, "repo")
        if settings is not None:
            write(os.path.join(root, "dq-design.toml"), "schema = 1\n\n" + settings)
        return root

    def tool(self, root, *args, timings=""):
        return sh(root, PY, "-m", "dq_design", *args, "--root", root, env=dict(PKG_ENV, DQ_DESIGN_TIMINGS=timings))

    def read_json(self, path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    def test_tc_d85_the_report_is_on_stderr_with_the_switch_on_and_stdout_is_unchanged(self):
        root = self.copy()
        off = self.tool(root, "ready", "--json")
        on = self.tool(root, "ready", "--json", timings="1")
        self.assertEqual((off.returncode, on.returncode), (0, 0), on.stderr)
        self.assertEqual(on.stdout, off.stdout)
        json.loads(on.stdout)  # still the JSON of ready alone
        self.assertIn("dq-design timings: ready", on.stderr)
        for phase in ("model", "parse docs", "ready analysis", "render ready", "all git calls", "blame_times",
                      "last_change", "counts:"):
            self.assertIn(phase, on.stderr)
        self.assertNotIn("timings", on.stdout)

    def test_tc_d85_with_the_switch_off_nothing_is_printed_or_written(self):
        root = self.copy()
        for command in ("check", "build", "ready"):
            r = self.tool(root, command)
            self.assertNotIn("timings", r.stdout + r.stderr, command)
        self.assertEqual([n for n in os.listdir(root) if "timing" in n.lower()], [])

    def test_tc_d85_check_writes_nothing_to_the_repository_with_the_switch_on(self):
        root = self.copy()
        before = sh(root, "git", "status", "--porcelain", "--ignored").stdout

        def tree():
            return sorted((os.path.join(d, n), os.path.getmtime(os.path.join(d, n)))
                          for d, _, names in os.walk(root) if ".git" not in d.split(os.sep) for n in names)
        files = tree()
        r = self.tool(root, "check", timings="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("dq-design timings: check", r.stderr)
        self.assertEqual(sh(root, "git", "status", "--porcelain", "--ignored").stdout, before)
        self.assertEqual(tree(), files)

    def test_tc_d85_a_path_in_the_variable_also_receives_the_report_as_json(self):
        root = self.copy()
        out = os.path.join(self.tmp, "report-%d.json" % self.n)
        r = self.tool(root, "check", timings=out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("dq-design timings: check", r.stderr)
        data = self.read_json(out)
        self.assertEqual(data["command"], "check")
        paths = [tuple(p["path"]) for p in data["phases"]]
        for path in (("model",), ("model", "parse docs"), ("cross-file checks",), ("cross-file checks", "source scan"),
                     ("approval guard",)):
            self.assertIn(path, paths)
        git_info = data["git"]
        self.assertGreater(git_info["calls"], 0)
        self.assertEqual(sorted(git_info["by"]), ["blame_times", "last_change", "other"])
        self.assertEqual(sum(v["calls"] for v in git_info["by"].values()), git_info["calls"])
        self.assertEqual(git_info["by"]["last_change"]["calls"], 0)  # TC-D87 (5): `check` asks for no age
        self.assertEqual(git_info["by"]["blame_times"]["calls"], 0)
        self.assertGreater(git_info["by"]["other"]["calls"], 0)
        for key in ("decisions", "questions", "research topics", "changes", "implementation items", "design files",
                    "files", "bytes"):
            self.assertIn(key, data["counts"])
        self.assertGreater(data["counts"]["decisions"], 0)
        self.assertGreater(data["counts"]["design files"], 0)
        self.assertGreater(data["total_seconds"], 0)

    def test_tc_d85_a_build_counts_the_html_copies_written_and_skipped(self):
        root = self.copy()
        out = os.path.join(self.tmp, "build-%d.json" % self.n)
        self.tool(root, "build", timings=out)
        cold = self.read_json(out)["counts"]
        self.tool(root, "build", timings=out)
        data = self.read_json(out)
        warm = data["counts"]
        self.assertEqual(cold["html copies skipped"], 0)
        self.assertGreater(cold["html copies written"], 0)
        self.assertEqual(warm["html copies written"], 0)
        self.assertEqual(warm["html copies skipped"], cold["html copies written"])
        paths = [tuple(p["path"]) for p in data["phases"]]
        for path in (("render markdown",), ("render html",), ("html copies",)):
            self.assertIn(path, paths)

    def test_tc_d85_the_setting_turns_the_report_on_and_the_variable_wins(self):
        root = self.copy('[perf]\ntimings = true\njson = "target/timings.json"\n')
        mine = os.path.join(root, "target", "timings.json")
        r = self.tool(root, "check")
        self.assertIn("dq-design timings: check", r.stderr)
        self.assertTrue(os.path.isfile(mine))
        os.remove(mine)
        r = self.tool(root, "check", timings="1")  # `1` prints, and the path of the setting is not used
        self.assertIn("dq-design timings: check", r.stderr)
        self.assertFalse(os.path.exists(mine))
        other = os.path.join(self.tmp, "wins-%d.json" % self.n)  # a path in the variable replaces it
        self.tool(root, "check", timings=other)
        self.assertTrue(os.path.isfile(other))
        self.assertFalse(os.path.exists(mine))

    def test_tc_d85_the_setting_off_prints_nothing_even_with_a_path(self):
        root = self.copy('[perf]\njson = "target/timings.json"\n')
        r = self.tool(root, "check")
        self.assertNotIn("timings", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(os.path.join(root, "target", "timings.json")))

    def test_tc_d85_the_setting_is_validated_and_shown_by_show_config(self):
        shown = self.tool(self.copy(), "--show-config").stdout
        self.assertIn('[perf]\ntimings = false\njson = ""', shown)
        for bad, word in (('[perf]\ntimings = "yes"\n', "true or false"), ('[perf]\njson = 3\n', "a string"),
                          ('[perf]\njson = "/abs/t.json"\n', "relative"), ('[perf]\nother = 1\n', "unknown key")):
            r = self.tool(self.copy(bad), "check")
            self.assertEqual(r.returncode, 2, bad)
            self.assertIn(word, r.stderr, bad)

    def test_tc_d85_only_build_check_and_ready_report(self):
        root = self.copy()
        for args in (("show", "KX-D1"), ("--show-config",)):
            r = self.tool(root, *args, timings="1")
            self.assertNotIn("dq-design timings", r.stderr, args)

    def test_tc_d85_the_recorder_does_nothing_with_the_switch_off(self):
        from dq_design import timing
        self.assertFalse(timing.active())
        self.assertIs(timing.span("a"), timing.span("b"))  # one shared object that does nothing
        with timing.span("a"):
            timing.count("x")
            timing.git_call(["-C", "r", "blame"], 1.0)
        self.assertFalse(timing.active())

    def test_tc_d85_git_calls_are_split_by_what_asked_for_them(self):
        from dq_design import timing
        timing.enable(False)
        try:
            timing.git_call(["-C", "r", "blame", "--", "f"], 0.5)
            timing.git_call(["-c", "safe.directory=*", "-C", "r", "log", "-1"], 0.25)
            timing.git_call(["-C", "r", "ls-files"], 0.125)
            timing.git_call(["rev-parse", "--show-toplevel"], 0.125)
            self.assertEqual(timing._rec.git, {"blame_times": [1, 0.5], "last_change": [1, 0.25], "other": [2, 0.25]})
        finally:
            timing._rec = None


class GitCutTests(unittest.TestCase):
    """TC-D87, TC-I76: the git time of `build`, `check` and `ready` is cut with the same output as before: the calls run
    side by side, one `git log --name-only` pass replaces the `log` per subsystem, `blame -L` reads only the used lines,
    and `check` asks git for no age that no result needs."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-gitcut-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        return os.path.join(top, "repo")

    def commit(self, root, name, text, when):
        write(os.path.join(root, name), text)
        git(root, "add", "-A")
        env = {"GIT_AUTHOR_DATE": "%d +0000" % when, "GIT_COMMITTER_DATE": "%d +0000" % when}
        r = sh(root, "git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
               "commit", "-q", "-m", name, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)

    def tool(self, root, *args, timings=""):
        return sh(root, PY, "-m", "dq_design", *args, "--root", root, env=dict(PKG_ENV, DQ_DESIGN_TIMINGS=timings))

    def test_tc_d87_one_log_pass_names_the_same_commit_as_a_log_per_group(self):
        from dq_design import git as git_mod
        root = self.copy()
        self.commit(root, "a/one.md", "1\n", 1_700_000_100)
        self.commit(root, "a/two words.md", "2\n", 1_700_000_200)
        self.commit(root, "b/été.md", "3\n", 1_700_000_300)
        self.commit(root, "a/one.md", "1b\n", 1_700_000_400)
        groups = [["a/one.md"], ["a/two words.md"], ["b/été.md"], ["a/one.md", "b/été.md"],
                  ["a/none.md"], [], ["a/two words.md", "a/one.md"]]
        self.assertEqual(git_mod.last_changes(root, groups), [git_mod.last_change(root, g) for g in groups])
        self.assertEqual(git_mod.last_changes(root, groups)[0:3], [1_700_000_400, 1_700_000_200, 1_700_000_300])

    def test_tc_d87_a_path_that_git_would_quote_and_a_failed_pass_use_the_log_per_group(self):
        from dq_design import git as git_mod
        root = self.copy()
        self.commit(root, "a/it's.md", "1\n", 1_700_000_100)
        groups = [["a/it's.md"], ["a/other.md"]]
        self.assertEqual(git_mod.last_changes(root, groups), [git_mod.last_change(root, g) for g in groups])
        notrepo = os.path.join(self.tmp, "notrepo")
        os.makedirs(notrepo, exist_ok=True)
        self.assertEqual(git_mod.last_changes(notrepo, [["a/one.md"]]), [None])

    def test_tc_d87_blame_lines_gives_the_times_blame_times_gives_for_those_lines(self):
        from dq_design import git as git_mod
        root = self.copy()
        self.commit(root, "f.md", "".join("line %d\n" % i for i in range(1, 9)), 1_700_000_100)
        self.commit(root, "f.md", "".join("line %d\n" % i if i not in (3, 4, 7) else "new %d\n" % i
                                          for i in range(1, 9)), 1_700_000_200)
        self.commit(root, "g.md", "one\ntwo", 1_700_000_300)  # no newline at the end
        full = git_mod.blame_times(root, "f.md")
        self.assertEqual(len(full), 8)
        got = git_mod.blame_lines(root, "f.md", {1, 3, 4, 5, 7, 8, 99, 0})
        self.assertEqual(got, {n: full[n - 1] for n in (1, 3, 4, 5, 7, 8)})
        self.assertEqual({got[3], got[4], got[7]}, {1_700_000_200})
        self.assertEqual(git_mod.blame_lines(root, "g.md", {2}), {2: 1_700_000_300})
        self.assertEqual(git_mod.blame_lines(root, "g.md", {3}), {})
        self.assertEqual(git_mod.blame_lines(root, "missing.md", {1}), {})
        self.assertEqual(git_mod.blame_lines(root, "f.md", set()), {})

    def test_tc_d87_blame_lines_skips_the_commits_of_the_ignore_file(self):
        from dq_design import git as git_mod
        root = self.copy()
        self.commit(root, "f.md", "a\nb\n", 1_700_000_100)
        self.commit(root, "f.md", "a\nB\n", 1_700_000_200)
        bulk = sh(root, "git", "rev-parse", "HEAD").stdout.strip()
        write(os.path.join(root, ".git-blame-ignore-revs"), bulk + "\n")
        self.assertEqual(git_mod.blame_lines(root, "f.md", {2}), {2: git_mod.blame_times(root, "f.md")[1]})
        self.assertEqual(git_mod.blame_lines(root, "f.md", {2}), {2: 1_700_000_100})

    def test_tc_d87_parallel_gives_the_results_in_the_order_of_the_calls(self):
        from dq_design import git as git_mod
        calls = [(lambda n: n * 2, (n,)) for n in range(20)]
        self.assertEqual(git_mod.parallel(calls), [n * 2 for n in range(20)])
        self.assertEqual(git_mod.parallel([]), [])
        self.assertEqual(git_mod.parallel(calls[:1]), [0])

    def test_tc_d87_the_ages_of_the_model_are_the_ones_of_a_blame_and_a_log_per_file(self):
        from dq_design import git as git_mod
        from dq_design.model.build import build
        root = self.copy()
        grammar = Grammar(config.load(root), root)
        model = build(grammar)
        seen = 0
        for layer in model["layers"]:
            for s in layer["subsystems"]:
                self.assertEqual(s["stale"]["last"], git_mod.last_change(root, s["files"]), s["prefix"])
                dated = []
                for w in s["waiting"]:
                    times = git_mod.blame_times(root, w["path"])
                    if w["line"] <= len(times):
                        dated.append((times[w["line"] - 1], w["ident"]))
                self.assertEqual(s["stale"]["oldest"], min(dated) if dated else None, s["prefix"])
                seen += len(s["waiting"])
        self.assertGreater(seen, 0)  # the fixture has something waiting on a person
        self.assertIsNotNone(model["root_stale"]["last"])
        self.assertIsNone(build(grammar, git_age=False)["root_stale"]["last"])

    def test_tc_d87_check_makes_no_blame_or_log_call_and_writes_the_same_output(self):
        root = self.copy()
        report = os.path.join(self.tmp, "report-%d.json" % self.n)
        r = self.tool(root, "check", timings=report)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(report, encoding="utf-8") as fh:
            by = json.load(fh)["git"]["by"]
        self.assertEqual((by["blame_times"]["calls"], by["last_change"]["calls"]), (0, 0))
        self.assertEqual(sh(root, "git", "status", "--porcelain").stdout, "")
        # the same stdout as `build`, whose Next: line asks the same question with the ages
        b = self.tool(self.copy(), "build")
        self.assertEqual(r.stdout.splitlines()[-2:], b.stdout.splitlines()[-2:])

    def test_tc_d87_check_json_still_writes_the_columns_and_asks_git_for_them(self):
        root = self.copy()
        out = os.path.join(self.tmp, "check-%d.json" % self.n)
        report = os.path.join(self.tmp, "report-%d.json" % self.n)
        r = sh(root, PY, "-m", "dq_design", "check", "--root", root, "--json", out,
               env=dict(PKG_ENV, DQ_DESIGN_TIMINGS=report))
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(out, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertIn("last_change", data["root"])
        with open(report, encoding="utf-8") as fh:
            self.assertGreater(json.load(fh)["git"]["by"]["last_change"]["calls"], 0)

    def test_tc_d87_build_and_ready_keep_their_git_calls_but_far_fewer_of_them(self):
        root = self.copy()
        report = os.path.join(self.tmp, "report-%d.json" % self.n)
        self.assertEqual(self.tool(root, "build", timings=report).returncode, 0)
        with open(report, encoding="utf-8") as fh:
            by = json.load(fh)["git"]["by"]
        self.assertEqual(by["last_change"]["calls"], 1)  # one pass for every subsystem
        self.assertGreater(by["blame_times"]["calls"], 0)
        self.assertEqual(self.tool(root, "ready", timings=report).returncode, 0)

    def test_tc_d87_the_review_flag_of_ready_is_the_same_when_one_line_is_blamed(self):
        from dq_design.model import ready as ready_model
        from dq_design.model.build import build
        root = self.copy()
        apply(root, [(IMPL, "### PX-I2 Stop\n\nSummary: PX-I2 Status: todo", "### PX-I2 Stop\n\nSummary: PX-I2 Status: in progress")])
        git(root, "add", "-A")
        old = int(time.time()) - 40 * 86400
        r = sh(root, "git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
               "commit", "-q", "-m", "old", env={"GIT_AUTHOR_DATE": "%d +0000" % old, "GIT_COMMITTER_DATE": "%d +0000" % old})
        self.assertEqual(r.returncode, 0, r.stderr)
        grammar = Grammar(config.load(root), root)
        model = build(grammar)
        with_age = ready_model.query(model, grammar, mode="combined", stale_days=14)
        without = ready_model.query(model, grammar, mode="combined", stale_days=14, git_age=False)
        flagged = [x for x in with_age["sections"]["waiting"] if x["id"] == "PX-I2"]
        self.assertEqual(len(flagged), 1)
        self.assertIn("unchanged in git for 40 days", flagged[0]["reason"])
        self.assertEqual([x for x in without["sections"]["waiting"] if x["id"] == "PX-I2"], [])

    def test_tc_d88_the_review_flag_ages_the_summary_line_not_the_line_under_the_heading(self):
        from dq_design.model import ready as ready_model
        from dq_design.model.build import build
        root = self.copy()
        apply(root, [(IMPL, "### PX-I2 Stop\n\nSummary: PX-I2 Status: todo", "### PX-I2 Stop\n\nSummary: PX-I2 Status: in progress")])
        git(root, "add", "-A")
        old = int(time.time()) - 40 * 86400
        r = sh(root, "git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
               "commit", "-q", "-m", "old", env={"GIT_AUTHOR_DATE": "%d +0000" % old, "GIT_COMMITTER_DATE": "%d +0000" % old})
        self.assertEqual(r.returncode, 0, r.stderr)

        def flagged():
            grammar = Grammar(config.load(root), root)
            result = ready_model.query(build(grammar), grammar, mode="combined", stale_days=14)
            return [x for x in result["sections"]["waiting"] if x["id"] == "PX-I2"]

        self.assertEqual(len(flagged()), 1)
        # a recent edit of the blank line under the heading does not renew the flag
        apply(root, [(IMPL, "### PX-I2 Stop\n\nSummary:", "### PX-I2 Stop\n \nSummary:")])
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "blank")
        self.assertEqual(len(flagged()), 1)
        # a recent edit of the Summary line does
        apply(root, [(IMPL, "Summary: PX-I2 Status: in progress", "Summary: PX-I2 Status: in progress Desc: edited")])
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "summary")
        self.assertEqual(flagged(), [])


class TagGrammarTests(unittest.TestCase):
    """MI-I20: the module that reads the first line of a decision, a question and a research topic (MI-D36 to MI-D42)."""

    @staticmethod
    def read(line):
        from dq_design import tag_grammar
        return tag_grammar.read_item_line(line)

    def ok(self, line, **expect):
        from dq_design import tag_grammar
        r = self.read(line)
        self.assertIsInstance(r, tag_grammar.ItemTag, getattr(r, "reasons", None))
        for key, value in expect.items():
            self.assertEqual(getattr(r, key), value)
        return r

    def bad(self, line, rule="tag-malformed", fragment=None):
        from dq_design import tag_grammar
        r = self.read(line)
        self.assertIsInstance(r, tag_grammar.Malformed, "%r was read as %r" % (line, r))
        self.assertEqual(r.rule, rule, r.reasons)
        self.assertTrue(r.reasons)
        if fragment:
            self.assertIn(fragment, " ".join(r.reasons))
        return r

    def test_mi_d36_the_line_pattern_has_its_groups_and_reads_a_clean_line(self):
        r = self.ok("  - **MI-D36** *(approved; modifies MI-D3)* The text (with parentheses) stays.")
        self.assertEqual((r.indent, r.id, r.prefix, r.kind, r.num, r.status), ("  ", "MI-D36", "MI", "D", "36", "approved"))
        self.assertEqual(r.clauses, {"modifies": "MI-D3"})
        self.assertEqual(r.text, "The text (with parentheses) stays.")
        self.assertEqual(r.ids, ("MI-D3",))
        from dq_design import tag_grammar
        self.assertEqual(set(tag_grammar.ITEM.groupindex), {"indent", "id", "prefix", "kind", "num", "status", "clauses", "text"})

    def test_mi_d36_one_space_each_side_of_the_tag_and_a_text(self):
        self.bad("- **XX-Q1***(todo)* text", "item-line-malformed")
        self.bad("- **XX-Q1**  *(todo)* text", "item-line-malformed")
        self.bad("- **XX-Q1** *(todo)*  text", "item-line-malformed")
        self.bad("- **XX-D1** *(proposed)*", "item-line-malformed", "no text")
        self.bad("- **XX-D1** *(proposed)* ", "item-line-malformed")

    def test_mi_d36_a_second_tag_is_rejected_and_other_parentheses_are_text(self):
        self.bad("- **XX-Q1** *(todo)* *(dropped)* text", fragment="second tag")
        self.bad("- **XX-Q1** *(todo)*   (dropped) text", fragment="second tag")
        self.bad("- **XX-Q1** *(todo)* (maybe) text", fragment="second tag")
        self.ok("- **XX-Q1** *(todo)* Text (dropped) and *(todo)* here")

    def test_mi_d36_a_status_word_is_bare(self):
        self.bad("- **XX-Q1** *(todo-ish)* text", fragment="bare word")
        self.bad("- **XX-Q1** *(open-ish)* text")
        self.bad("- **XX-Q1** *(todo asap)* text", fragment="bare word")
        self.bad("- **XX-D1** *(proposed maybe)* text", fragment="bare word")
        self.bad("- **XX-Q1** *( todo )* text")
        self.bad("- **XX-Q1** *(Todo)* text")

    def test_mi_d36_a_line_that_is_not_an_item_returns_nothing_and_an_almost_item_is_told_apart(self):
        self.assertIsNone(self.read("Some prose line"))
        self.assertIsNone(self.read("- see XX-D1 for the rest"))
        self.assertIsNone(self.read("- **XX-I1** *(todo)* an item of work"))
        for line in ("- **xx-q1** *(todo)* text", "- XX-Q1 *(todo)* text", "* **XX-Q1** *(todo)* text",
                     "- **XX-Q1:** *(todo)* text", "- **XX-Q1** text with no tag"):
            r = self.bad(line, "item-line-malformed")
            self.assertEqual(r.id, "XX-Q1")

    def test_mi_d37_the_words_of_each_kind_and_no_other(self):
        for word in ("proposed", "approved", "deferred"):
            self.ok("- **XX-D1** *(%s)* text" % word, status=word)
        self.ok("- **XX-D1** *(superseded; by XX-D2)* text")
        self.ok("- **XX-D1** *(blocked; by XX-I2, XX-R3)* text")
        for word in ("todo", "dropped", "deferred"):
            self.ok("- **XX-Q1** *(%s)* text" % word, status=word)
        self.ok("- **XX-Q1** *(done; by XX-D1)* text")
        self.ok("- **XX-Q1** *(superseded; by XX-Q2)* text")
        self.ok("- **XX-Q1** *(blocked; by XX-D2)* text")
        self.ok("- **XX-R1** *(todo)* text")
        self.ok("- **XX-R1** *(done; findings research/XX-R1-slug.md)* text")
        self.ok("- **XX-R1** *(deferred)* text")
        self.bad("- **XX-R1** *(proposed)* text", fragment="not a status word of a research")
        self.bad("- **XX-D1** *(todo)* text", fragment="not a status word of a decision")
        self.bad("- **XX-D1** *(dropped)* text")
        self.bad("- **XX-Q1** *(approved)* text")
        self.bad("- **XX-R1** *(dropped)* text")

    def test_mi_d37_old_spellings_are_rejected_naming_the_new_one(self):
        cases = [("- **XX-Q1** *(open)* t", "todo"), ("- **XX-Q1** *(open proposed by XX-D1)* t", "todo; proposed by"),
                 ("- **XX-Q1** *(settled by XX-D1)* t", "done; by"), ("- **XX-Q1** *(folded into XX-Q2)* t", "superseded; by"),
                 ("- **XX-D1** *(superseded by XX-D2)* t", "superseded; by"),
                 ("- **XX-D1** *(deferred until XX-D2)* t", "blocked; by"), ("- **XX-D1** *(deferred; until XX-D2)* t", "blocked; by"),
                 ("- **XX-D1** *(blocked by XX-D2)* t", "blocked; by"),
                 ("- **XX-D1** *(approved 2026-12-01)* t", "approved"), ("- **XX-R1** *(done: research/XX-R1-a.md)* t", "findings")]
        for line, fix in cases:
            self.bad(line, fragment=fix)

    def test_mi_d37_todo_and_done_carry_the_clause_of_their_kind(self):
        self.bad("- **XX-Q1** *(done)* t", fragment="needs the clause `by")
        self.bad("- **XX-R1** *(done)* t", fragment="needs the clause `findings")
        self.bad("- **XX-Q1** *(done; findings research/XX-R1-a.md)* t")
        self.bad("- **XX-R1** *(done; by XX-D1)* t")
        self.bad("- **XX-D1** *(superseded)* t", fragment="needs the clause `by")
        self.bad("- **XX-D1** *(blocked)* t", fragment="needs the clause `by")
        self.ok("- **XX-Q1** *(todo; proposed by XX-D1 and XX-D2)* t")
        self.bad("- **XX-R1** *(todo; proposed by XX-D1)* t")
        self.bad("- **XX-Q1** *(dropped; by XX-D1)* t")

    def test_mi_d37_approved_takes_no_date_and_the_clauses_that_follow_it_only(self):
        self.ok("- **XX-D1** *(approved)* t")
        self.bad("- **XX-D1** *(approved 2026-12-01; modifies XX-D2)* t", fragment="takes no date")
        self.ok("- **XX-D1** *(approved; modified by XX-D2; revised 2026-12-14)* t")
        self.bad("- **XX-D1** *(proposed; modified by XX-D2)* t", fragment="`approved` only")
        self.bad("- **XX-D1** *(proposed; revised 2026-12-14)* t", fragment="`approved` only")

    def test_mi_d38_clause_details_are_closed(self):
        self.ok("- **XX-D1** *(proposed; settles XX-Q1)* t")
        self.ok("- **XX-D1** *(approved; settles P-C86)* t")
        self.ok("- **XX-D1** *(approved; settles P-C86 questions 1, 4 and 7)* t", clauses={"settles": "P-C86 questions 1, 4 and 7"})
        self.ok("- **XX-D1** *(approved; supersedes XX-D2; see XX-Q1, P-C3)* t")
        self.ok("- **XX-D1** *(approved; revised 2026-12-14)* t")
        self.bad("- **XX-D1** *(approved; settles)* t", fragment="no detail")
        self.bad("- **XX-D1** *(approved; settles XX-D2)* t")
        self.bad("- **XX-D1** *(approved; modifies XX-Q2)* t")
        self.bad("- **XX-D1** *(approved; revised 2026-13-45)* t")
        self.bad("- **XX-D1** *(approved; revised soon)* t")
        self.bad("- **XX-Q1** *(done; by XX-I1)* t")
        self.bad("- **XX-R1** *(done; findings XX-R1-a.md)* t")
        self.bad("- **XX-D1** *(approved; colour blue)* t", fragment="not a clause")
        self.bad("- **XX-D1** *(approved; P-C66)* t", fragment="not a clause")
        self.bad("- **XX-D1** *(approved;modifies XX-D2)* t")

    def test_mi_d38_a_clause_on_the_wrong_word_or_kind_and_a_pair_of_one_kind(self):
        self.bad("- **XX-Q1** *(todo; settles XX-Q2)* t", fragment="for a decision only")
        self.bad("- **XX-R1** *(todo; modifies XX-D2)* t", fragment="for a decision only")
        self.ok("- **XX-Q1** *(todo; see XX-D2)* t")
        self.ok("- **XX-R1** *(todo; see XX-D2)* t")
        self.bad("- **XX-D1** *(superseded; by XX-Q2)* t")
        self.bad("- **XX-Q1** *(superseded; by XX-D2)* t")
        self.bad("- **XX-D1** *(proposed; by XX-D2)* t", fragment="does not follow")

    def test_mi_d38_each_clause_once_and_in_any_order(self):
        self.bad("- **XX-D1** *(approved; modifies XX-D2; modifies XX-D3)* t", fragment="twice")
        r = self.ok("- **XX-D1** *(approved; supersedes XX-D4; modifies XX-D2; settles XX-Q1)* t")
        self.assertEqual(r.ids, ("XX-D4", "XX-D2", "XX-Q1"))
        self.ok("- **XX-D1** *(approved; settles XX-Q1; modifies XX-D2 and XX-D3)* t")

    def test_mi_d51_supersedes_takes_one_or_several_decisions_each_once(self):
        r = self.ok("- **XX-D1** *(approved; supersedes XX-D2)* t", clauses={"supersedes": "XX-D2"})
        self.assertEqual(r.ids, ("XX-D2",))
        r = self.ok("- **XX-D1** *(approved; supersedes XX-D2, XX-D3)* t")
        self.assertEqual(r.ids, ("XX-D2", "XX-D3"))
        r = self.ok("- **XX-D1** *(approved; supersedes XX-D2, XX-D3 and XX-D4; modifies XX-D5)* t")
        self.assertEqual(r.ids, ("XX-D2", "XX-D3", "XX-D4", "XX-D5"))
        self.bad("- **XX-D1** *(approved; supersedes XX-D2, XX-D2)* t", fragment="more than once")
        self.bad("- **XX-D1** *(approved; supersedes XX-D2 and XX-D3, XX-D2)* t", fragment="more than once")
        self.bad("- **XX-D1** *(approved; supersedes XX-D2,XX-D3)* t")
        self.bad("- **XX-D1** *(approved; supersedes XX-D2, XX-Q3)* t")
        self.bad("- **XX-D1** *(approved; supersedes XX-D2, )* t")
        self.bad("- **XX-D1** *(approved; supersedes XX-D2; supersedes XX-D3)* t", fragment="twice")
        self.bad("- **XX-D1** *(approved; supersedes)* t", fragment="no detail")

    def test_mi_d38_extends_and_adds_to_are_gone(self):
        self.bad("- **XX-D1** *(approved; extends XX-D2)* t", fragment="`modifies`")
        self.bad("- **XX-D1** *(approved; adds to XX-D2)* t", fragment="`modifies`")

    def test_mi_d39_approved_has_no_date(self):
        self.bad("- **XX-D1** *(approved 2026-12-17)* t", fragment="MI-D39")
        self.ok("- **XX-D1** *(approved)* t", clauses={})

    def test_mi_d41_settles_takes_question_ids_or_a_change_with_single_numbers(self):
        self.ok("- **XX-D1** *(approved; settles XX-Q3, XX-Q4)* t")
        self.ok("- **XX-D1** *(approved; settles XX-Q3 and XX-Q4)* t")
        self.ok("- **XX-D1** *(approved; settles P-C34 questions 1, 2, 3, 4 and 7)* t")
        self.ok("- **XX-D1** *(approved; settles P-C34 question 2)* t")
        self.bad("- **XX-D1** *(approved; settles P-C34 questions 1 to 4 and 7)* t")
        self.bad("- **XX-D1** *(approved; settles P-C34 questions 2 to 5)* t")
        self.bad("- **XX-D1** *(approved; settles XX-Q1, P-C34)* t")

    def test_mi_d37_an_old_tag_is_rejected_and_the_rewrite_makes_the_new_one(self):
        from dq_design import tag_grammar
        cases = [
            ("- **XX-D1** *(approved 2026-12-01; extends XX-D2, XX-D3; settles XX-Q1)* t",
             "- **XX-D1** *(approved; modifies XX-D2, XX-D3; settles XX-Q1)* t"),
            ("- **XX-D1** *(approved 2026-12-01; adds to XX-D2)* t", "- **XX-D1** *(approved; modifies XX-D2)* t"),
            ("- **XX-D1** *(approved 2026-12-01; extends XX-D2, which supersedes XX-D3)* t",
             "- **XX-D1** *(approved; modifies XX-D2; supersedes XX-D3)* t"),
            ("- **XX-D1** *(superseded by XX-D2)* t", "- **XX-D1** *(superseded; by XX-D2)* t"),
            ("- **XX-Q1***(open)* t", "- **XX-Q1** *(todo)* t"),
            ("- **XX-Q1**   *(open proposed by XX-D1)* t", "- **XX-Q1** *(todo; proposed by XX-D1)* t"),
            ("- **XX-Q1** *(settled by XX-D1, XX-D2)* t", "- **XX-Q1** *(done; by XX-D1, XX-D2)* t"),
            ("- **XX-Q1** *(superseded by XX-Q2)* t", "- **XX-Q1** *(superseded; by XX-Q2)* t"),
            ("- **XX-Q1** *(folded into XX-Q2)* t", "- **XX-Q1** *(superseded; by XX-Q2)* t"),
            ("- **XX-R1** *(done: research/XX-R1-a.md)* t", "- **XX-R1** *(done; findings research/XX-R1-a.md)* t"),
        ]
        for old, new in cases:
            self.assertEqual(tag_grammar.rewrite_line(old).line, new)
            self.assertIsInstance(self.read(new), tag_grammar.ItemTag, new)
            spacing = "***(" in old or "**   *(" in old  # the id and the tag are not one space apart: a bad shape
            self.bad(old, "item-line-malformed" if spacing else "tag-malformed")  # the old spelling is rejected
        self.assertIsNone(tag_grammar.rewrite_line("- **XX-D1** *(approved)* t"))
        self.assertEqual(tag_grammar.rewrite_line(cases[0][0]).modified_ids, ("XX-D2", "XX-D3"))
        self.assertEqual(tag_grammar.rewrite_line(cases[2][0]).modified_ids, ("XX-D2",))
        # a line that is not mechanical is rejected too, and its reason is kept
        self.bad("- **XX-D1** *(approved 2026-12-01; P-C66)* t", fragment="takes no date")
        self.bad("- **XX-D1** *(deferred until XX-D2)* t", fragment="blocked; by")
        self.bad("- **XX-D1** *(approved; extends XX-D2)* t", fragment="modifies")
        self.bad("- **XX-D1** *(approved; adds to XX-D2)* t", fragment="modifies")
        self.bad("- **XX-D1** *(approved 2026-12-01)* t", fragment="takes no date")
        self.assertEqual(tag_grammar.rewrite_tag("settled by XX-D1", "change-question"), ("done; by XX-D1", ()))

    def test_mi_d42_ranges_of_settles_are_expanded_by_the_rewrite(self):
        from dq_design import tag_grammar
        old = "- **XX-D1** *(approved 2026-12-01; settles P-C77 questions 1 to 5; modifies XX-D2)* t"
        self.assertEqual(tag_grammar.rewrite_line(old).line,
                         "- **XX-D1** *(approved; settles P-C77 questions 1, 2, 3, 4 and 5; modifies XX-D2)* t")
        self.assertEqual(tag_grammar.rewrite_tag("approved; settles P-C34 questions 1 to 4 and 7", "decision"),
                         ("approved; settles P-C34 questions 1, 2, 3, 4 and 7", ()))
        self.assertEqual(tag_grammar.rewrite_tag("approved; settles P-C34 questions 2 to 3", "decision"),
                         ("approved; settles P-C34 questions 2 and 3", ()))
        self.assertIsNone(tag_grammar.rewrite_tag("approved; settles P-C34 questions 1, 4 and 7", "decision"))
        self.bad(old)

    def test_mi_d36_this_repositorys_own_item_lines_read_as_the_new_grammar(self):
        from dq_design import tag_grammar
        root = os.path.dirname(HERE)
        malformed = []
        for dirpath, _, names in os.walk(os.path.join(root, "design")):
            if os.sep + "changes" in dirpath:
                continue
            for name in names:
                if name != "design.md":
                    continue
                with open(os.path.join(dirpath, name), encoding="utf-8") as f:
                    for line in f:
                        r = tag_grammar.read_item_line(line)
                        if isinstance(r, tag_grammar.Malformed):
                            malformed.append(r.id)
        self.assertEqual(malformed, [])


class ClaimRefGitFactTests(unittest.TestCase):
    """The git facts that TC-D84 rests on, checked on a throwaway bare repository (TC-I69).

    Every push goes to a bare repository inside a temporary folder; the guard in `_git` refuses a push to any other
    remote, so no test can leave a ref or a commit in this project's own git.
    """

    EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    REF = "refs/dq-design/claims/probe-item"

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="dq_tc_d84_"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.bare = os.path.join(self.tmp, "remote.git")
        self.work = os.path.join(self.tmp, "work")
        os.makedirs(self.work)
        self._git(self.tmp, "init", "--bare", "-q", self.bare)
        self._git(self.work, "init", "-q")
        self._git(self.work, "remote", "add", "origin", self.bare)

    def _inside_tmp(self, target):
        target = os.path.realpath(target)
        return target == self.tmp or target.startswith(self.tmp + os.sep)

    def _git(self, cwd, *args, check=True, config=()):
        if "push" in args or "ls-remote" in args:
            # TC-I69: no test reaches a remote outside the temporary folder.
            remote = self._git(cwd, "remote", "get-url", "origin", check=False).stdout.strip() \
                if cwd != self.tmp else ""
            self.assertTrue(remote == "" or self._inside_tmp(remote), "refusing a push outside the temporary folder: " + remote)
        cmd = ["git"]
        for item in config:
            cmd += ["-c", item]
        cmd += list(args)
        env = dict(os.environ)
        env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"})
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
        if check:
            self.assertEqual(r.returncode, 0, " ".join(cmd) + "\n" + r.stderr)
        return r

    def _claim_commit(self, message, *, config=()):
        r = self._git(self.work, "commit-tree", self.EMPTY_TREE, "-m", message, config=config)
        return r.stdout.strip()

    def _remote_ref(self):
        r = self._git(self.work, "ls-remote", "origin", self.REF)
        return r.stdout.split()[0] if r.stdout.strip() else None

    def test_tc_d84_a_second_unrelated_commit_pushed_to_an_existing_claim_ref_is_refused(self):
        first = self._claim_commit("claim held by one")
        self._git(self.work, "push", "origin", first + ":" + self.REF)
        self.assertEqual(self._remote_ref(), first)
        # A second, unrelated commit (a different message, so a different hash) with no force is refused.
        second = self._claim_commit("claim held by two")
        self.assertNotEqual(first, second)
        r = self._git(self.work, "push", "origin", second + ":" + self.REF, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self._remote_ref(), first)
        # The same holds when the claim is a branch-like ref pushed with the plain ref name.
        r = self._git(self.work, "push", "origin", second + ":" + self.REF, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self._remote_ref(), first)

    def test_tc_d84_a_push_that_names_the_commit_it_saw_replaces_it_and_a_stale_name_does_not(self):
        first = self._claim_commit("claim v1")
        self._git(self.work, "push", "origin", first + ":" + self.REF)
        second = self._claim_commit("claim v2")
        self._git(self.work, "push", "origin", "--force-with-lease=" + self.REF + ":" + first,
                  second + ":" + self.REF)
        self.assertEqual(self._remote_ref(), second)
        # Someone else took the ref in between: a renewal that still names the old commit is refused.
        third = self._claim_commit("claim v3")
        r = self._git(self.work, "push", "origin", "--force-with-lease=" + self.REF + ":" + first,
                      third + ":" + self.REF, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self._remote_ref(), second)

    def test_tc_d84_release_deletes_the_ref_and_ls_remote_then_lists_none(self):
        first = self._claim_commit("claim to release")
        self._git(self.work, "push", "origin", first + ":" + self.REF)
        self._git(self.work, "push", "origin", "--delete", self.REF)
        self.assertIsNone(self._remote_ref())
        self.assertEqual(self._git(self.work, "ls-remote", "origin", "refs/dq-design/*").stdout.strip(), "")

    def test_tc_d84_commit_tree_with_signing_set_makes_an_unsigned_commit_and_asks_nothing(self):
        # Signing is on and the signing program cannot run; commit-tree must not call it.
        config = ("commit.gpgsign=true", "gpg.program=" + os.path.join(self.tmp, "no-such-gpg"),
                  "user.signingkey=NOSUCHKEY")
        started = time.time()
        sha = self._claim_commit("claim with signing configured", config=config)
        self.assertLess(time.time() - started, 30)
        self.assertRegex(sha, r"^[0-9a-f]{40}$")
        raw = self._git(self.work, "cat-file", "-p", sha).stdout
        self.assertNotIn("gpgsig", raw)
        self.assertTrue(raw.startswith("tree " + self.EMPTY_TREE + "\n"))
        self.assertNotIn("parent", raw)
        # The working tree, the index and the current branch are untouched.
        self.assertEqual(self._git(self.work, "status", "--porcelain").stdout, "")
        self.assertNotEqual(self._git(self.work, "symbolic-ref", "-q", "HEAD", check=False).stdout.strip(), "")

    def test_tc_d84_the_guard_refuses_a_push_to_a_remote_outside_the_temporary_folder(self):
        self._git(self.work, "remote", "set-url", "origin", "https://example.invalid/never.git")
        with self.assertRaises(AssertionError):
            self._git(self.work, "push", "origin", "HEAD:" + self.REF, check=False)


class ClaimFixture(unittest.TestCase):
    """The fixture of the claim tests (TC-D84): worktrees of the fixture repository that share a bare repository in a
    temporary folder. It has no tests of its own.

    `tool` refuses to run a command in a repository whose remote is outside the temporary folder, so no test can reach
    this project's remote."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = os.path.realpath(tempfile.mkdtemp(prefix="dq_tc_d84_cmd_"))
        cls.base = os.path.join(cls.tmp, "base", "repo")
        global IDS_CHECK_ON
        IDS_CHECK_ON = True
        build_base(cls.base, ids_off=False)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        global IDS_CHECK_ON
        IDS_CHECK_ON = False
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.bare = self.new_bare()

    def new_bare(self):
        type(self).n += 1
        bare = os.path.join(self.tmp, "remote%d.git" % self.n)
        sh(self.tmp, "git", "init", "--bare", "-q", bare)
        return bare

    def worktree(self, user, folder, bare="", shared=None):
        """A copy of the fixture repository named `folder`, with git user `user`, whose remote origin is `bare`
        (the repository's own bare one by default; None for no remote)."""
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        if folder != "repo":
            os.rename(root, os.path.join(top, folder))
            root = os.path.join(top, folder)
        if shared is not None:
            write(os.path.join(root, "dq-design.toml"), shared)
        git(root, "config", "user.name", user)
        git(root, "config", "user.email", "%s@secret.example" % user.lower())
        if bare is not None:
            git(root, "remote", "add", "origin", bare or self.bare)
        return root

    def tool(self, root, *args):
        remotes = sh(root, "git", "remote", "get-url", "origin")
        if remotes.returncode == 0:  # TC-I70: no test reaches a remote outside the temporary folder
            target = os.path.realpath(remotes.stdout.strip())
            self.assertTrue(target.startswith(self.tmp + os.sep), "refusing a remote outside the temporary folder: " + target)
        return sh(root, PY, "-m", "dq_design", *args, "--root", root, env=PKG_ENV)

    def remote_ref(self, ident, namespace="dq-design/claims", bare=None):
        r = sh(self.tmp, "git", "-C", bare or self.bare, "for-each-ref", "--format=%(objectname)",
               "refs/%s/%s" % (namespace, ident))
        return r.stdout.strip() or None


class ClaimCommandTests(ClaimFixture):
    """TC-D84, TC-I70: `claim` and `release`, on bare repositories in a temporary folder."""

    def test_tc_d84_claim_takes_the_ref_and_a_second_holder_is_refused_with_who_and_since_when(self):
        alice, bob = self.worktree("Alice", "alice-tree"), self.worktree("Bob", "bob-tree")
        r = self.tool(alice, "claim", "PX-I2")
        self.assertEqual((r.returncode, r.stdout), (0, "claimed PX-I2 as Alice (alice-tree)\n"), r.stderr)
        first = self.remote_ref("PX-I2")
        self.assertIsNotNone(first)
        r = self.tool(bob, "claim", "PX-I2")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("PX-I2 is held by Alice (alice-tree) since %s" % datetime.date.today().isoformat(), r.stderr)
        self.assertEqual(self.remote_ref("PX-I2"), first)

    def test_tc_d84_the_same_holder_claiming_again_renews_it(self):
        alice = self.worktree("Alice", "alice-tree")
        self.assertEqual(self.tool(alice, "claim", "P-C1").returncode, 0)
        r = self.tool(alice, "claim", "P-C1")
        self.assertEqual((r.returncode, r.stdout), (0, "renewed the claim on P-C1 for Alice (alice-tree)\n"), r.stderr)
        self.assertIsNotNone(self.remote_ref("P-C1"))
        # The same user in another worktree folder is another holder.
        other = self.worktree("Alice", "second-tree")
        r = self.tool(other, "claim", "P-C1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("held by Alice (alice-tree)", r.stderr)

    def test_tc_d84_a_claim_taken_in_between_is_not_overwritten_by_a_renewal(self):
        from dq_design import claims as claims_mod
        alice, bob = self.worktree("Alice", "alice-tree"), self.worktree("Bob", "bob-tree")
        self.assertEqual(self.tool(alice, "claim", "PX-I2").returncode, 0)
        stale = claims_mod.read(alice, config.load(alice), "PX-I2", "origin")
        self.assertEqual(self.tool(bob, "release", "PX-I2", "--force").returncode, 0)
        self.assertEqual(self.tool(bob, "claim", "PX-I2").returncode, 0)
        bobs = self.remote_ref("PX-I2")
        self.assertNotEqual(bobs, stale.sha)
        real = claims_mod.read
        calls = []

        def reads(root, cfg, ident, remote, *rest):
            calls.append(ident)
            return stale if len(calls) == 1 else real(root, cfg, ident, remote, *rest)  # Alice's view is out of date once
        with mock.patch.object(claims_mod, "read", reads):
            with self.assertRaises(claims_mod.ClaimError) as held:
                claims_mod.claim(alice, config.load(alice), "PX-I2")
        self.assertIn("held by Bob (bob-tree)", str(held.exception))
        self.assertEqual(self.remote_ref("PX-I2"), bobs)

    def test_tc_d84_release_deletes_the_ref_and_refuses_another_holders_unless_forced(self):
        alice, bob = self.worktree("Alice", "alice-tree"), self.worktree("Bob", "bob-tree")
        self.assertEqual(self.tool(alice, "claim", "PX-I2").returncode, 0)
        r = self.tool(bob, "release", "PX-I2")
        self.assertEqual(r.returncode, 1)
        self.assertIn("held by Alice (alice-tree)", r.stderr)
        self.assertIsNotNone(self.remote_ref("PX-I2"))
        r = self.tool(alice, "release", "PX-I2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("released PX-I2", r.stdout)
        self.assertIsNone(self.remote_ref("PX-I2"))
        self.assertEqual(self.tool(alice, "release", "PX-I2").returncode, 0)  # nothing held: said, not an error
        self.assertEqual(self.tool(alice, "claim", "PX-I2").returncode, 0)
        r = self.tool(bob, "release", "PX-I2", "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIsNone(self.remote_ref("PX-I2"))

    def test_tc_d84_no_email_address_is_in_a_claim(self):
        alice = self.worktree("Alice", "alice-tree")
        self.assertEqual(self.tool(alice, "claim", "PX-I2").returncode, 0)
        sha = self.remote_ref("PX-I2")
        raw = sh(self.tmp, "git", "-C", self.bare, "cat-file", "-p", sha).stdout
        self.assertNotIn("@secret.example", raw)
        self.assertNotIn("alice@", raw)
        self.assertIn("holder: Alice", raw)
        self.assertIn("worktree: alice-tree", raw)
        self.assertNotIn("parent", raw)
        self.assertNotIn("gpgsig", raw)

    def test_tc_d84_the_working_tree_the_index_and_the_branch_are_untouched(self):
        alice = self.worktree("Alice", "alice-tree")
        write(os.path.join(alice, "scratch.txt"), "x\n")
        git(alice, "add", "scratch.txt")
        before = [sh(alice, "git", *a).stdout for a in (("status", "--porcelain"), ("rev-parse", "HEAD"),
                                                        ("symbolic-ref", "HEAD"), ("ls-files", "-s"))]
        self.assertEqual(self.tool(alice, "claim", "PX-I2").returncode, 0)
        self.assertEqual(self.tool(alice, "release", "PX-I2").returncode, 0)
        after = [sh(alice, "git", *a).stdout for a in (("status", "--porcelain"), ("rev-parse", "HEAD"),
                                                       ("symbolic-ref", "HEAD"), ("ls-files", "-s"))]
        self.assertEqual(before, after)

    def test_tc_d84_an_item_a_change_a_research_topic_and_a_goal_that_are_not_finished_can_be_claimed(self):
        alice = self.worktree("Alice", "alice-tree")
        apply(alice, [(DES, "**PX-R1** *(done; findings research/PX-R1-ports.md)*", "**PX-R1** *(todo)*"),
                      goal(1, "planned", "`PX-I2`")])
        for ident in ("PX-I2", "P-C1", "P-C3", "PX-R1", "P-G1"):
            r = self.tool(alice, "claim", ident)
            self.assertEqual(r.returncode, 0, "%s: %s" % (ident, r.stderr))
            self.assertIsNotNone(self.remote_ref(ident), ident)

    def test_tc_d84_a_finished_item_or_something_that_is_not_claimable_is_refused_with_exit_2(self):
        alice = self.worktree("Alice", "alice-tree")
        apply(alice, [goal(1, "done", "`PX-I2`")])
        for ident, word in (("PX-I1", "finished"), ("P-C2", "finished"), ("PX-R1", "finished"), ("P-G1", "finished"),
                            ("PX-D1", "decision"), ("PX-Q1", "question"), ("PX-I99", "not defined"), ("nonsense", "not an id")):
            r = self.tool(alice, "claim", ident)
            self.assertEqual(r.returncode, 2, "%s: %s" % (ident, r.stdout))
            self.assertIn(word, r.stderr, ident)
        self.assertEqual(sh(self.tmp, "git", "-C", self.bare, "for-each-ref").stdout, "")

    def test_tc_d84_with_claims_switched_off_both_commands_say_so_and_exit_2(self):
        alice = self.worktree("Alice", "alice-tree", shared="schema = 1\n[claims]\nenabled = false\n")
        for command in ("claim", "release"):
            r = self.tool(alice, command, "PX-I2")
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertEqual(r.stdout, "claims are switched off in dq-design.toml ([claims] enabled = false)\n")
            self.assertEqual(r.stderr, "")
        self.assertEqual(sh(self.tmp, "git", "-C", self.bare, "for-each-ref").stdout, "")

    def test_tc_d84_the_namespace_names_the_ref_and_a_bad_one_stops_the_run_with_exit_2(self):
        alice = self.worktree("Alice", "alice-tree", shared='schema = 1\n[claims]\nnamespace = "team/work"\n')
        self.assertEqual(self.tool(alice, "claim", "PX-I2").returncode, 0)
        self.assertIsNotNone(self.remote_ref("PX-I2", namespace="team/work"))
        self.assertIsNone(self.remote_ref("PX-I2"))
        for ns in ("heads/x", "tags/x", "heads", "a b", "a..b", "/x", "x/", "", "a//b", "x.lock", "a:b", "a~1"):
            bad = self.worktree("Alice", "bad-tree", shared='schema = 1\n[claims]\nnamespace = "%s"\n' % ns)
            r = self.tool(bad, "claim", "PX-I2")
            self.assertEqual(r.returncode, 2, "%r: %s" % (ns, r.stdout))
            self.assertIn("[claims] namespace", r.stderr, ns)

    def test_tc_d84_with_no_remote_the_claim_is_a_local_ref_that_the_worktrees_share(self):
        alice = self.worktree("Alice", "alice-tree", bare=None)
        r = self.tool(alice, "claim", "PX-I2")
        self.assertEqual((r.returncode, r.stdout), (0, "claimed PX-I2 as Alice (alice-tree)\n"), r.stderr)
        self.assertIn("refs/dq-design/claims/PX-I2", sh(alice, "git", "for-each-ref").stdout)
        linked = os.path.join(os.path.dirname(alice), "linked-tree")
        git(alice, "worktree", "add", "-q", "--detach", linked)
        r = self.tool(linked, "claim", "PX-I2")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("held by Alice (alice-tree)", r.stderr)
        r = self.tool(alice, "claim", "PX-I2")
        self.assertIn("renewed", r.stdout)
        self.assertEqual(self.tool(linked, "release", "PX-I2").returncode, 1)
        self.assertEqual(self.tool(alice, "release", "PX-I2").returncode, 0)
        self.assertEqual(sh(alice, "git", "for-each-ref", "refs/dq-design").stdout, "")

    def test_tc_d84_a_remote_that_is_not_the_configured_one_stops_the_run_with_exit_2(self):
        alice = self.worktree("Alice", "alice-tree", shared='schema = 1\n[claims]\nremote = "upstream"\n')
        r = self.tool(alice, "claim", "PX-I2")
        self.assertEqual(r.returncode, 2)
        self.assertIn("[claims] remote", r.stderr)

    def test_tc_d84_the_claims_settings_default_and_are_validated(self):
        cfg = config.default_config()
        self.assertEqual((cfg.claims_enabled, cfg.claims_remote, cfg.claims_namespace, cfg.claims_stale_days),
                         (True, "origin", "dq-design/claims", 2))
        for body, word in (('enabled = "no"', "true or false"), ("stale_days = 0", "stale_days must be at least 1"),
                           ('stale_days = "2"', "an integer"), ('remote = ""', "[claims] remote"),
                           ('remote = "a b"', "[claims] remote"), ("lease = 1", "unknown key lease in [claims]"),
                           ('namespace = "heads/x"', "heads/ or tags/")):
            with self.assertRaises(config.ConfigError, msg=body) as e:
                config.load_text("schema = 1\n[claims]\n%s\n" % body, "t")
            self.assertIn(word, str(e.exception), body)
        # The other keys are still validated when claims are off, so a typo shows.
        with self.assertRaises(config.ConfigError):
            config.load_text("schema = 1\n[claims]\nenabled = false\nnamespace = \"tags/x\"\n", "t")
        shown = tomllib.loads(config.dump(config.load_text('schema = 1\n[claims]\nstale_days = 5\n', "t")))
        self.assertEqual(shown["claims"], {"enabled": True, "remote": "origin", "namespace": "dq-design/claims",
                                           "stale_days": 5})

    def test_tc_d112_the_ids_settings_default_and_are_validated(self):
        cfg = config.default_config()
        self.assertEqual((cfg.ids_enabled, cfg.ids_remote, cfg.ids_namespace), (True, "origin", "dq-design/ids"))
        for body, word in (('enabled = "no"', "true or false"), ('remote = ""', "[ids] remote"),
                           ('remote = "a b"', "[ids] remote"), ("remote = 3", "a string"),
                           ('namespace = "heads/x"', "heads/ or tags/"), ('namespace = "tags/x"', "heads/ or tags/"),
                           ('namespace = "a..b"', "[ids] namespace"), ('namespace = "dq-design/claims"', "[ids] namespace"),
                           ('namespace = "dq-design/claims/ids"', "not lie inside")):
            with self.assertRaises(config.ConfigError, msg=body) as e:
                config.load_text("schema = 1\n[ids]\n%s\n" % body, "t")
            self.assertIn(word, str(e.exception), body)
        # a namespace that is the claims namespace of a project that moved it
        with self.assertRaises(config.ConfigError):
            config.load_text('schema = 1\n[claims]\nnamespace = "x/y"\n[ids]\nnamespace = "x/y/z"\n', "t")
        self.assertEqual(config.load_text('schema = 1\n[claims]\nnamespace = "x/y"\n[ids]\nnamespace = "x/z"\n',
                                          "t").ids_namespace, "x/z")
        # The keys are still validated when the ids are off, so a typo shows.
        with self.assertRaises(config.ConfigError):
            config.load_text('schema = 1\n[ids]\nenabled = false\nnamespace = "tags/x"\n', "t")
        shown = tomllib.loads(config.dump(config.load_text('schema = 1\n[ids]\nenabled = false\nremote = "up"\n', "t")))
        self.assertEqual(shown["ids"], {"prefix": "[A-Z]{2,3}", "project_prefix": "P", "enabled": False, "remote": "up",
                                        "namespace": "dq-design/ids"})

    def test_tc_d84_the_helper_refuses_a_remote_outside_the_temporary_folder(self):
        alice = self.worktree("Alice", "alice-tree", bare="https://example.invalid/never.git")
        with self.assertRaises(AssertionError):
            self.tool(alice, "claim", "PX-I2")


class NextIdTests(ClaimFixture):
    """TC-D112, TC-I110: `next-id` reserves the next number of a series through a git ref, on bare repositories in a
    temporary folder."""

    NS = "dq-design/ids"

    def next_id(self, root, series):
        return self.tool(root, "next-id", series)

    def model_of(self, root):
        from dq_design.model.build import build as build_model
        cfg = config.load(root, None)
        return cfg, build_model(Grammar(cfg, root), git_age=False)

    def test_tc_d112_a_series_gives_one_more_than_the_highest_number_and_the_number_is_reserved(self):
        alice = self.worktree("Alice", "alice-tree")
        for series, expected in (("PX-D", "PX-D4"), ("PX-I", "PX-I3"), ("PX-Q", "PX-Q3"), ("PX-R", "PX-R2"),
                                 ("P-C", "P-C4"), ("P-G", "P-G1")):
            r = self.next_id(alice, series)
            self.assertEqual((r.returncode, r.stdout), (0, expected + "\n"), r.stderr)
            self.assertIsNotNone(self.remote_ref(expected, self.NS), expected)
        # a second call gives the following one: the reservation is above the tree
        r = self.next_id(alice, "PX-D")
        self.assertEqual((r.returncode, r.stdout), (0, "PX-D5\n"), r.stderr)

    def test_tc_d112_the_archive_entries_and_the_goal_files_count_toward_the_highest_number(self):
        from dq_design import ids as ids_mod
        alice = self.worktree("Alice", "alice-tree")
        _, model = self.model_of(alice)
        self.assertEqual((ids_mod.tree_highest(model, "PX-D"), ids_mod.tree_highest(model, "P-G")), (3, 0))
        model = dict(model, archive={"PX-D9": {}}, defined=dict(model["defined"], **{"P-G7": "design/goals/P-G7-x.md"}))  # CX-D47
        self.assertEqual((ids_mod.tree_highest(model, "PX-D"), ids_mod.tree_highest(model, "P-G")), (9, 7))
        self.assertEqual(ids_mod.tree_highest(model, "PX-D1"), 0)  # a series is not a prefix of another one

    def test_tc_d112_the_command_prints_the_id_only_and_creates_or_edits_no_file(self):
        alice = self.worktree("Alice", "alice-tree")
        before = sh(alice, "git", "status", "--porcelain").stdout
        r = self.next_id(alice, "PX-D")
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "PX-D4\n", ""))
        self.assertEqual(sh(alice, "git", "status", "--porcelain").stdout, before)

    def test_tc_d112_a_reservation_made_from_another_worktree_makes_the_first_worktree_skip_it(self):
        alice, bob = self.worktree("Alice", "alice-tree"), self.worktree("Bob", "bob-tree")
        self.assertEqual(self.next_id(alice, "PX-D").stdout, "PX-D4\n")
        self.assertEqual(self.next_id(bob, "PX-D").stdout, "PX-D5\n")
        self.assertEqual(self.next_id(alice, "PX-D").stdout, "PX-D6\n")

    def test_tc_d112_calls_racing_for_one_number_give_different_ids(self):
        trees = [self.worktree("User%d" % i, "tree%d" % i) for i in range(3)]
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda t: self.next_id(t, "PX-I"), trees * 2))
        for r in results:
            self.assertEqual(r.returncode, 0, r.stderr)
        ids = [r.stdout.strip() for r in results]
        self.assertEqual(len(set(ids)), 6, ids)
        self.assertTrue(all(i.startswith("PX-I") and int(i[4:]) >= 3 for i in ids), ids)

    def test_tc_d112_a_refused_push_is_retried_and_the_twenty_first_refusal_stops_with_an_error(self):
        from dq_design import git as git_mod, ids as ids_mod
        alice = self.worktree("Alice", "alice-tree")
        cfg, model = self.model_of(alice)
        real = git_mod.push_ref
        calls = []

        def refuse_three(*args, **kwargs):
            calls.append(args)
            return "refused" if len(calls) <= 3 else real(*args, **kwargs)
        with mock.patch.object(git_mod, "push_ref", refuse_three):
            self.assertEqual(ids_mod.next_id(alice, cfg, model, "PX-D"), "PX-D7")
        self.assertEqual(len(calls), 4)
        calls.clear()

        def refuse_always(*args, **kwargs):
            calls.append(args)
            return "refused"
        with mock.patch.object(git_mod, "push_ref", refuse_always):
            with self.assertRaises(ids_mod.IdError) as e:
                ids_mod.next_id(alice, cfg, model, "PX-Q")
        self.assertEqual((e.exception.code, len(calls)), (1, 21))
        self.assertIsNone(self.remote_ref("PX-Q3", self.NS))

    def test_tc_d112_with_no_remote_the_reservation_is_a_local_ref_that_the_worktrees_share(self):
        alice = self.worktree("Alice", "alice-tree", bare=None)
        self.assertEqual(self.next_id(alice, "PX-D").stdout, "PX-D4\n")
        self.assertIn("refs/dq-design/ids/PX-D4", sh(alice, "git", "for-each-ref").stdout)
        linked = os.path.join(os.path.dirname(alice), "linked-tree")
        git(alice, "worktree", "add", "-q", "--detach", linked)
        r = self.next_id(linked, "PX-D")
        self.assertEqual((r.returncode, r.stdout), (0, "PX-D5\n"), r.stderr)
        self.assertEqual(self.next_id(alice, "PX-D").stdout, "PX-D6\n")

    def test_tc_d112_a_remote_that_cannot_be_read_gives_exit_1_and_no_id(self):
        alice = self.worktree("Alice", "alice-tree", bare=os.path.join(self.tmp, "missing.git"))
        r = self.next_id(alice, "PX-D")
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        self.assertIn("cannot read the reservations", r.stderr)
        self.assertEqual(sh(alice, "git", "for-each-ref", "refs/dq-design").stdout, "")

    def test_tc_d112_a_remote_that_is_not_the_configured_one_stops_the_run_with_exit_2(self):
        alice = self.worktree("Alice", "alice-tree", shared='schema = 1\n[ids]\nremote = "upstream"\n')
        r = self.next_id(alice, "PX-D")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("[ids] remote", r.stderr)

    def test_tc_d112_a_bad_series_gives_exit_2_and_no_id(self):
        alice = self.worktree("Alice", "alice-tree")
        for series in ("bogus", "PX-", "PX-X", "PX-C", "PX-G", "P-D", "P-I", "ZZ-D", "px-D", "PX-D1", ""):
            r = self.next_id(alice, series)
            self.assertEqual((r.returncode, r.stdout), (2, ""), series)
            self.assertIn("error:", r.stderr, series)
        self.assertEqual(sh(self.tmp, "git", "-C", self.bare, "for-each-ref").stdout, "")

    def in_process(self, root, *argv):
        """(exit code, stdout, stderr) of `cli.main` run here, so that a function can be patched."""
        from dq_design import cli
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["next-id", "--root", root] + list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_tc_d126_several_numbers_of_one_series_and_several_series_come_in_the_order_given(self):
        alice = self.worktree("Alice", "alice-tree")
        r = self.next_id(alice, "PX-D:3")
        self.assertEqual((r.returncode, r.stdout), (0, "PX-D4\nPX-D5\nPX-D6\n"), r.stderr)
        r = self.tool(alice, "next-id", "PX-I:2", "PX-D", "P-C:2")
        self.assertEqual((r.returncode, r.stdout), (0, "PX-I3\nPX-I4\nPX-D7\nP-C4\nP-C5\n"), r.stderr)
        for ident in ("PX-D4", "PX-D5", "PX-D6", "PX-D7", "PX-I3", "PX-I4", "P-C4", "P-C5"):
            self.assertIsNotNone(self.remote_ref(ident, self.NS), ident)

    def test_tc_d126_the_count_defaults_to_one(self):
        alice = self.worktree("Alice", "alice-tree")
        r = self.tool(alice, "next-id", "PX-D", "PX-Q:1")
        self.assertEqual((r.returncode, r.stdout), (0, "PX-D4\nPX-Q3\n"), r.stderr)

    def test_tc_d126_a_bad_count_a_repeated_series_or_a_total_over_100_exits_2_and_reserves_nothing(self):
        alice = self.worktree("Alice", "alice-tree")
        for argv in (("PX-D:0",), ("PX-D:x",), ("PX-D:",), ("PX-D:-1",), ("PX-D:1.5",), ("PX-D", "PX-D:2"),
                     ("PX-D:2", "PX-D:2"), ("PX-D:60", "PX-I:41"), ("PX-D:101",), ("PX-D", "bogus"), ("PX-D:2", "PX-X:2")):
            r = self.tool(alice, "next-id", *argv)
            self.assertEqual((r.returncode, r.stdout), (2, ""), argv)
            self.assertIn("error:", r.stderr, argv)
        self.assertEqual(sh(self.tmp, "git", "-C", self.bare, "for-each-ref").stdout, "")
        r = self.tool(alice, "next-id", "PX-D:60", "PX-I:40")  # exactly 100 is allowed
        self.assertEqual((r.returncode, len(r.stdout.splitlines())), (0, 100), r.stderr)

    def test_tc_d126_a_failure_after_the_first_reservation_prints_the_reserved_ids_and_exits_1(self):
        from dq_design import git as git_mod
        alice = self.worktree("Alice", "alice-tree")
        real = git_mod.make_claim_commit
        calls = []

        def fail_third(*args, **kwargs):
            calls.append(args)
            return (None, "boom") if len(calls) == 3 else real(*args, **kwargs)
        with mock.patch.object(git_mod, "make_claim_commit", fail_third):
            code, out, err = self.in_process(alice, "PX-D:2", "PX-I:2")
        self.assertEqual((code, out), (1, "PX-D4\nPX-D5\n"))
        self.assertIn("boom", err)
        self.assertIsNotNone(self.remote_ref("PX-D5", self.NS))
        self.assertIsNone(self.remote_ref("PX-I3", self.NS))
        # a failure before any reservation prints no id
        calls.clear()
        with mock.patch.object(git_mod, "make_claim_commit", lambda *a, **k: (None, "boom")):
            code, out, err = self.in_process(alice, "PX-Q:2")
        self.assertEqual((code, out), (1, ""))

    def test_tc_d126_the_tree_is_built_once_and_each_series_is_read_once(self):
        from dq_design import cli, ids as ids_mod
        alice = self.worktree("Alice", "alice-tree")
        built, read = [], []
        real_build, real_read = cli.build, ids_mod.reserved_highest

        def counting_build(*args, **kwargs):
            built.append(1)
            return real_build(*args, **kwargs)

        def counting_read(root, cfg, remote, series):
            read.append(series)
            return real_read(root, cfg, remote, series)
        with mock.patch.object(cli, "build", counting_build), mock.patch.object(ids_mod, "reserved_highest", counting_read):
            code, out, err = self.in_process(alice, "PX-D:3", "PX-I:2")
        self.assertEqual((code, len(out.splitlines())), (0, 5), err)
        self.assertEqual(len(built), 1)
        self.assertEqual(read, ["PX-D", "PX-I"])

    def test_tc_d112_with_ids_switched_off_the_command_says_so_in_one_line_and_exits_2(self):
        from dq_design import cli
        alice = self.worktree("Alice", "alice-tree", shared="schema = 1\n[ids]\nenabled = false\n")
        r = self.next_id(alice, "PX-D")
        self.assertEqual((r.returncode, r.stderr), (2, ""))
        self.assertEqual(len(r.stdout.splitlines()), 1)
        self.assertIn("switched off", r.stdout)
        self.assertEqual(sh(self.tmp, "git", "-C", self.bare, "for-each-ref").stdout, "")
        # and the help names no such command
        on, off = cli.build_parser(ids=True), cli.build_parser(ids=False)
        self.assertIn("next-id", on.format_help())
        self.assertNotIn("next-id", off.format_help())
        self.assertEqual(r.stdout.count("next-id"), 1)
        r = self.tool(alice, "--help")
        self.assertNotIn("next-id", r.stdout)
        self.assertIn("next-id", self.tool(self.worktree("Bob", "bob-tree"), "--help").stdout)

    def test_tc_d112_the_ref_and_its_commit_hold_no_email_address(self):
        alice = self.worktree("Alice", "alice-tree")
        self.assertEqual(self.next_id(alice, "PX-D").returncode, 0)
        sha = self.remote_ref("PX-D4", self.NS)
        self.assertIsNotNone(sha)
        commit = sh(self.tmp, "git", "-C", self.bare, "cat-file", "-p", sha).stdout
        self.assertIn("holder: Alice", commit)
        self.assertIn("worktree: alice-tree", commit)
        self.assertNotIn("secret.example", commit)
        self.assertEqual(sh(self.tmp, "git", "-C", self.bare, "ls-tree", sha).stdout, "")
        self.assertNotIn("secret.example", sh(self.tmp, "git", "-C", self.bare, "for-each-ref").stdout)

    def test_tc_d112_release_leaves_a_reservation_alone(self):
        alice = self.worktree("Alice", "alice-tree")
        self.assertEqual(self.next_id(alice, "PX-D").stdout, "PX-D4\n")
        first = self.remote_ref("PX-D4", self.NS)
        for extra in ((), ("--force",)):
            r = self.tool(alice, "release", "PX-D4", *extra)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("no claim", r.stdout)
        self.assertEqual(self.remote_ref("PX-D4", self.NS), first)
        self.assertEqual(self.next_id(alice, "PX-D").stdout, "PX-D5\n")

    def test_tc_d112_the_guides_name_next_id_by_default_and_leave_it_out_when_switched_off(self):
        from dq_design import skill
        cfg_on = config.load_text("schema = 1\n", "t")
        cfg_off = config.load_text("schema = 1\n[ids]\nenabled = false\n", "t")
        flat = lambda t: " ".join(t.split())
        self.assertIn("dq-design next-id <series>", skill.render_guide(cfg_on))
        self.assertIn("Never look through the files for the next number", flat(skill.render_guide(cfg_on)))
        self.assertIn("dq-design next-id <series>", skill.render_implement(cfg_on, worktrees=False))
        trees = flat(skill.render_implement(cfg_on, worktrees=True))
        self.assertIn("only for an id that was numbered by hand", trees)
        self.assertIn("gets the next free number", trees)  # the renumbering step stays
        self.assertIn("dq-design next-id <series>", skill.render_reference("decisions.md", cfg_on))
        self.assertIn("### Numbering a new record", skill.render_reference("conventions.md", cfg_on))
        texts = {"guide": skill.render_guide(cfg_off), "full": skill.render_guide(cfg_off, full=True),
                 "implement": skill.render_implement(cfg_off, worktrees=False),
                 "worktrees": skill.render_implement(cfg_off, worktrees=True), "stub": skill.render_stub(None)}
        for ref in skill.list_references():
            texts[ref] = skill.render_reference(ref, cfg_off)
        for name, text in texts.items():
            self.assertNotIn("next-id", text, name)
        self.assertIn("gets the next free number", flat(texts["worktrees"]))
        self.assertIn("Give a new item the next number in its subsystem", texts["guide"])
        self.assertEqual(texts["decisions.md"].count("\n\n\n"), 0)


class IdReservationCheckTests(ClaimFixture):
    """TC-D116, TC-I115: `check` reports an id added on the branch that `next-id` did not reserve, on bare repositories in
    a temporary folder."""

    HAND = "- **PX-D9** *(proposed)* A decision numbered by hand.\n"

    def check(self, root, *args):
        return self.tool(root, "check", *args)

    def add_decision(self, root, ident):
        with open(os.path.join(root, DES), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\n- **%s** *(proposed)* A decision.\n" % ident)

    def test_tc_d116_an_id_numbered_by_hand_is_reported_and_one_from_next_id_is_not(self):
        alice = self.worktree("Alice", "alice-tree")
        r = self.check(alice)
        self.assertNotIn("id-unreserved", r.stderr)
        self.assertNotIn("ids-unchecked", r.stderr)
        got = self.tool(alice, "next-id", "PX-D")
        self.assertEqual(got.stdout, "PX-D4\n", got.stderr)
        self.add_decision(alice, "PX-D4")
        self.add_decision(alice, "PX-D9")
        r = self.check(alice)
        self.assertIn("check[id-unreserved]: PX-D9 (%s:" % DES, r.stderr)
        self.assertIn("`dq-design next-id PX-D`", r.stderr)
        self.assertEqual(r.stderr.count("check[id-unreserved]"), 1, r.stderr)

    def test_cx_d46_a_gap_is_silent_while_ids_are_enabled_and_reported_when_they_are_off(self):
        alice = self.worktree("Alice", "alice-tree")
        self.add_decision(alice, "PX-D9")  # PX-D4 to PX-D8 are a gap
        r = self.check(alice)
        self.assertIn("check[id-unreserved]", r.stderr)  # the check for a hand-numbered id still fires
        self.assertNotIn("id-gap", r.stderr)
        bob = self.worktree("Bob", "bob-tree", shared="schema = 1\n[ids]\nenabled = false\n")
        self.add_decision(bob, "PX-D9")
        r = self.check(bob)
        self.assertIn("PX-D: numbers 4, 5, 6, 7, 8 are not used", r.stderr)

    def test_tc_d116_an_id_that_was_at_the_merge_base_is_not_checked(self):
        alice = self.worktree("Alice", "alice-tree")
        git(alice, "checkout", "-q", "-b", "topic")
        self.add_decision(alice, "PX-D9")
        git(alice, "add", "-A")
        git(alice, "commit", "-q", "-m", "a decision by hand")
        r = self.check(alice)  # the branch added PX-D9; PX-D1 to PX-D3 and the others were there before
        self.assertEqual(r.stderr.count("check[id-unreserved]"), 1, r.stderr)
        self.assertIn("PX-D9", r.stderr)

    def test_tc_d116_a_new_untracked_change_file_counts_as_added(self):
        alice = self.worktree("Alice", "alice-tree")
        write(os.path.join(alice, "design", "changes", "2026", "P-C9-by-hand.md"),
              "# P-C9 By hand\n\nStatus: open\nCreated: 2026-01-01\nScope: project\n\n## Summary\n\nX.\n")
        r = self.check(alice)
        self.assertIn("P-C9", r.stderr)

    def test_tc_d116_a_run_that_adds_no_id_makes_no_network_call(self):
        alice = self.worktree("Alice", "alice-tree", bare=os.path.join(self.tmp, "missing.git"))
        r = self.check(alice)  # the remote cannot be read, but nothing was added, so nothing was asked of it
        self.assertNotIn("ids-unchecked", r.stderr)
        self.assertNotIn("id-unreserved", r.stderr)

    def test_tc_d116_a_remote_that_cannot_be_read_gives_a_notice_and_no_finding(self):
        alice = self.worktree("Alice", "alice-tree", bare=os.path.join(self.tmp, "missing.git"))
        self.add_decision(alice, "PX-D9")
        r = self.check(alice)
        self.assertIn("notice[ids-unchecked]", r.stderr)
        self.assertIn("cannot read the reservations", r.stderr)
        self.assertNotIn("check[id-unreserved]", r.stderr)

    def test_tc_d116_no_default_branch_gives_a_notice_and_no_finding(self):
        alice = self.worktree("Alice", "alice-tree")
        git(alice, "branch", "-m", "topic")
        self.add_decision(alice, "PX-D9")
        r = self.check(alice)
        self.assertIn("notice[ids-unchecked]", r.stderr)
        self.assertIn("no default branch", r.stderr)
        self.assertNotIn("check[id-unreserved]", r.stderr)

    def test_tc_d116_with_no_remote_the_local_reservations_are_read(self):
        alice = self.worktree("Alice", "alice-tree", bare=None)
        got = self.tool(alice, "next-id", "PX-D")
        self.assertEqual(got.stdout, "PX-D4\n", got.stderr)
        self.add_decision(alice, "PX-D4")
        self.assertNotIn("id-unreserved", self.check(alice).stderr)
        self.add_decision(alice, "PX-D9")
        self.assertEqual(self.check(alice).stderr.count("check[id-unreserved]"), 1)

    def test_tc_d116_switched_off_nothing_is_reported_and_no_notice_is_printed(self):
        alice = self.worktree("Alice", "alice-tree", bare=os.path.join(self.tmp, "missing.git"),
                              shared="schema = 1\n[ids]\nenabled = false\n")
        self.add_decision(alice, "PX-D9")
        r = self.check(alice)
        self.assertNotIn("id-unreserved", r.stderr)
        self.assertNotIn("ids-unchecked", r.stderr)

    def test_tc_d116_disable_kinds_turns_the_finding_off(self):
        alice = self.worktree("Alice", "alice-tree", shared='schema = 1\n[checks]\ndisable_kinds = ["id-unreserved"]\n')
        self.add_decision(alice, "PX-D9")
        self.assertNotIn("id-unreserved", self.check(alice).stderr)

    def test_tc_d116_the_next_id_error_says_to_wait_or_ask_and_not_to_number_by_hand(self):
        alice = self.worktree("Alice", "alice-tree", bare=os.path.join(self.tmp, "missing.git"))
        r = self.tool(alice, "next-id", "PX-D")
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        first = r.stderr.splitlines()[0]  # git's own lines may follow; the hint is on the first one
        self.assertIn("wait until the remote can be reached, or ask the user", first)
        self.assertIn("never number the record by looking at the tree", first)
        r = self.tool(alice, "next-id", "bogus")  # exit 2 is a usage error, not an outage
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("wait until", r.stderr)

    def test_tc_d116_the_guides_name_the_outage_rule_and_the_check_and_leave_them_out_when_switched_off(self):
        from dq_design import skill
        cfg_on = config.load_text("schema = 1\n", "t")
        cfg_off = config.load_text("schema = 1\n[ids]\nenabled = false\n", "t")
        flat = lambda t: " ".join(t.split())
        for name, text in (("guide", skill.render_guide(cfg_on)),
                           ("implement", skill.render_implement(cfg_on, worktrees=False)),
                           ("worktrees", skill.render_implement(cfg_on, worktrees=True)),
                           ("decisions", skill.render_reference("decisions.md", cfg_on)),
                           ("conventions", skill.render_reference("conventions.md", cfg_on))):
            self.assertRegex(flat(text), r"next-id.{0,40} fails|When `next-id` exits 1", name)
        for name in ("guide", "implement", "worktrees"):
            text = {"guide": skill.render_guide(cfg_on), "implement": skill.render_implement(cfg_on, worktrees=False),
                    "worktrees": skill.render_implement(cfg_on, worktrees=True)}[name]
            self.assertIn("id-unreserved", text, name)
        off = [skill.render_guide(cfg_off, full=True), skill.render_implement(cfg_off, worktrees=False),
               skill.render_implement(cfg_off, worktrees=True)]
        for text in off:
            self.assertNotIn("id-unreserved", text)
            self.assertNotIn("never number", text)

    def test_tc_d116_the_finding_is_an_ordinary_one_for_the_baseline(self):
        alice = self.worktree("Alice", "alice-tree")
        self.add_decision(alice, "PX-D9")
        r = self.check(alice, "--strict")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("check[id-unreserved]", r.stderr)


class ClaimReadTests(ClaimFixture):
    """TC-D84, TC-I71: `ready` and `check --claims` read the claims; the switch turns every trace of them off."""

    OFF = "schema = 1\n[claims]\nenabled = false\n"
    OLD = {"GIT_COMMITTER_DATE": "2020-01-01T12:00:00", "GIT_AUTHOR_DATE": "2020-01-01T12:00:00"}

    def pair(self, **kw):
        return self.worktree("Alice", "alice-tree", **kw), self.worktree("Bob", "bob-tree", **kw)

    def claim(self, root, ident, env=None):
        remote = sh(root, "git", "remote", "get-url", "origin").stdout.strip()
        self.assertTrue(os.path.realpath(remote).startswith(self.tmp + os.sep), remote)
        r = sh(root, PY, "-m", "dq_design", "claim", ident, "--root", root, env=dict(PKG_ENV, **(env or {})))
        self.assertEqual(r.returncode, 0, r.stderr)

    def push_claim(self, root, ident, who="Alice", worktree="alice-tree"):
        """A claim on any id, made below `claim` (which refuses a finished item)."""
        from dq_design import claims as claims_mod, git as git_mod
        sha, err = git_mod.make_claim_commit(root, who, claims_mod.message(ident, who, worktree))
        self.assertIsNone(err)
        self.assertIsNone(git_mod.push_ref(root, "origin", sha, "refs/dq-design/claims/" + ident))

    def main(self, root, *args, forbid_reads=False):
        """The command line run in this process: (exit code, stdout, stderr). With `forbid_reads` a read of the claims
        fails the test."""
        import contextlib
        import io
        from dq_design import claims as claims_mod, cli
        out, err = io.StringIO(), io.StringIO()
        reads = mock.patch.object(claims_mod, "read_all", side_effect=AssertionError("the claims were read")) \
            if forbid_reads else contextlib.nullcontext()
        with reads, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = cli.main(list(args) + ["--root", root])
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue(), err.getvalue()

    def ready_json(self, root, *args):
        r = self.tool(root, "ready", "--json", *args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_tc_d84_ready_marks_an_item_held_by_someone_else_in_text_and_json(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2")
        today = datetime.date.today().isoformat()
        r = self.tool(bob, "ready")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PX-I2  [ready to start]  Stop  (wave 0, unblocks 0; held by Alice (alice-tree) since %s)" % today,
                      r.stdout)
        item = self.ready_json(bob)["sections"]["ready"][0]
        self.assertEqual(item["claim"], {"holder": "Alice", "worktree": "alice-tree", "since": today, "mine": False,
                                         "stale": False})
        self.assertNotIn("claims", self.ready_json(bob))  # nothing to note: the claim shows on the item
        # The holder's own claim is in the JSON, and not marked in the text.
        self.assertTrue(self.ready_json(alice)["sections"]["ready"][0]["claim"]["mine"])
        self.assertNotIn("held by", self.tool(alice, "ready").stdout)
        # A claim marks the open change too.
        self.claim(alice, "P-C3")
        self.assertIn("P-C3  [P]  A second platform  (held by Alice (alice-tree) since %s)" % today,
                      self.tool(bob, "ready").stdout)
        self.assertIn("P-C3  [open change]  A second platform  (P; held by Alice (alice-tree) since %s)" % today,
                      self.tool(bob, "ready", "--ai").stdout)

    def test_tc_d84_next_skips_an_item_held_by_someone_else_but_not_one_held_by_the_same_holder(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2")
        r = self.tool(bob, "ready", "--next", "--kind", "item", "--ai")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("- PX-I2", r.stdout)
        self.assertNotIn("Start PX-I2", r.stdout)
        self.assertIn("note: skipped, held by someone else: PX-I2", r.stdout)
        self.assertEqual(self.ready_json(bob, "--next", "--kind", "item")["items"], [])
        self.assertEqual(self.ready_json(bob, "--next", "--kind", "item")["claims"]["skipped"], ["PX-I2"])
        r = self.tool(alice, "ready", "--next", "--kind", "item", "--ai")
        self.assertIn("Start PX-I2", r.stdout)
        self.assertNotIn("skipped", r.stdout)
        # Another holder is not held out by a claim that is released.
        self.assertEqual(self.tool(alice, "release", "PX-I2").returncode, 0)
        self.assertIn("Start PX-I2", self.tool(bob, "ready", "--next", "--kind", "item", "--ai").stdout)

    def test_tc_d93_the_ai_guidance_line_skips_an_item_held_by_someone_else_and_the_lists_keep_it(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2")
        today = datetime.date.today().isoformat()
        r = self.tool(bob, "ready", "--kind", "item", "--ai")
        self.assertEqual(r.returncode, 0, r.stderr)
        guidance = [ln for ln in r.stdout.splitlines() if ln.startswith("AI Guidance:")][0]
        self.assertNotIn("PX-I2", guidance)
        self.assertIn("note: skipped, held by someone else: PX-I2", r.stdout)
        # The list keeps the item and its mark.
        self.assertIn("PX-I2  [ready to start]  Stop  (unblocks 0; held by Alice (alice-tree) since %s)" % today,
                      r.stdout)
        data = json.loads(self.tool(bob, "ready", "--kind", "item", "--json", "--ai").stdout)
        self.assertNotIn("PX-I2", json.dumps(data["ai"]))
        self.assertEqual(data["claims"]["skipped"], ["PX-I2"])
        self.assertEqual([i["id"] for i in data["sections"]["ready"]], [i["id"] for i in self.ready_json(bob)["sections"]["ready"]])
        # The other views of `--ai` do the same.
        r = self.tool(bob, "ready", "--ready", "--kind", "item", "--ai")
        self.assertNotIn("Start PX-I2", r.stdout)
        self.assertIn("note: skipped, held by someone else: PX-I2", r.stdout)
        # The holder is still sent to the item, and the note is not printed.
        r = self.tool(alice, "ready", "--kind", "item", "--ai")
        self.assertIn("Start PX-I2", r.stdout)
        self.assertNotIn("skipped", r.stdout)

    def test_tc_d93_nothing_is_skipped_without_ai_or_without_the_claims(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2")
        self.assertNotIn("skipped", self.tool(bob, "ready").stdout)
        self.assertNotIn("guidance", self.ready_json(bob))
        r = self.tool(bob, "ready", "--kind", "item", "--ai", "--no-claims")
        self.assertIn("Start PX-I2", r.stdout)
        self.assertNotIn("skipped", r.stdout)
        self.assertNotIn("held by", r.stdout)
        # Released, the item is named again.
        self.assertEqual(self.tool(alice, "release", "PX-I2").returncode, 0)
        r = self.tool(bob, "ready", "--kind", "item", "--ai")
        self.assertIn("Start PX-I2", r.stdout)
        self.assertNotIn("skipped", r.stdout)

    def test_tc_d84_the_claim_of_a_research_topic_is_marked_held_in_ready(self):
        alice, bob = self.pair()
        edit = [(DES, "**PX-R1** *(done; findings research/PX-R1-ports.md)*", "**PX-R1** *(todo)*")]
        apply(alice, edit)
        apply(bob, edit)
        self.claim(alice, "PX-R1")
        items = {i["id"]: i for i in self.ready_json(bob)["items"]}
        self.assertEqual(items["PX-R1"]["claim"]["holder"], "Alice")
        self.assertIn("PX-R1  [ready to start]", self.tool(bob, "ready").stdout)
        self.assertIn("held by Alice (alice-tree)", [ln for ln in self.tool(bob, "ready").stdout.splitlines()
                                                     if ln.strip().startswith("PX-R1")][0])

    def test_tc_d84_a_claim_older_than_stale_days_is_marked_stale(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2", env=self.OLD)
        r = self.tool(bob, "ready")
        self.assertIn("held by Alice (alice-tree) since 2020-01-01, stale)", r.stdout)
        self.assertTrue(self.ready_json(bob)["sections"]["ready"][0]["claim"]["stale"])
        self.assertIn("claimed by you since 2020-01-01, stale)", self.tool(alice, "ready").stdout)
        # A claim younger than the setting is not.
        fresh = self.worktree("Bob", "carol-tree", shared="schema = 1\n[claims]\nstale_days = 100000\n")
        self.assertNotIn("stale", self.tool(fresh, "ready").stdout)

    def test_tc_d84_a_claim_on_a_finished_item_is_noted_and_stays_held(self):
        alice, bob = self.pair()
        self.push_claim(alice, "PX-I1")
        r = self.tool(bob, "ready")
        self.assertEqual(r.stdout.count("PX-I1"), 2, r.stdout)  # the note names it and the command that gives it up
        self.assertIn("note: PX-I1 is finished but still claimed by Alice (alice-tree) since", r.stdout)
        self.assertIn("`dq-design release PX-I1` gives it up", r.stdout)
        self.assertEqual(self.ready_json(bob)["claims"]["finished"][0]["id"], "PX-I1")
        self.assertIsNotNone(self.remote_ref("PX-I1"))  # nothing releases it

    def test_tc_d84_an_unreachable_remote_is_said_once_and_ready_works_as_before(self):
        alice, _ = self.pair()
        sh(alice, "git", "remote", "set-url", "origin", os.path.join(self.tmp, "missing.git"))
        r = self.tool(alice, "ready")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("claims were not checked"), 1, r.stdout)
        self.assertIn("PX-I2  [ready to start]  Stop", r.stdout)
        self.assertNotIn("claims", r.stderr)
        data = self.ready_json(alice)
        self.assertFalse(data["claims"]["checked"])
        self.assertIn("cannot read the claims", data["claims"]["reason"])
        # For ids and fields stdout holds only the values, and the note goes to stderr.
        r = self.tool(alice, "ready", "--ids")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PX-I2", r.stdout)
        self.assertNotIn("claims", r.stdout)
        self.assertEqual(r.stderr.count("claims were not checked"), 1)
        # A repository that has remotes but not the configured one is the same.
        other = self.worktree("Bob", "dave-tree", shared='schema = 1\n[claims]\nremote = "upstream"\n')
        r = self.tool(other, "ready")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("claims were not checked"), 1)

    def test_tc_d84_no_claims_turns_the_read_off_and_show_reads_none(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2")
        rc, out, err = self.main(bob, "ready", "--no-claims", forbid_reads=True)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("held by", out)
        self.assertNotIn("claim", out.lower())
        rc, out, err = self.main(bob, "ready", "--no-claims", "--json", forbid_reads=True)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("claim", out)
        rc, out, err = self.main(bob, "--no-claims", "--next", "--kind", "item", "--ai", forbid_reads=True)
        self.assertIn("Start PX-I2", out)  # the top-level form too; nothing is skipped
        rc, out, err = self.main(bob, "show", "PX-I2", forbid_reads=True)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("claim", out.lower())

    def test_tc_d84_check_and_build_make_no_network_call_without_claims(self):
        alice, _ = self.pair()
        for command in ("build", "check"):  # build first: the generated pages of the fixture are stale
            rc, out, err = self.main(alice, command, "--strict", forbid_reads=True)
            self.assertEqual(rc, 0, err)
            self.assertNotIn("claim", (out + err).lower(), command)
        # The remote does not exist, so a network call would show; there is none without --claims.
        sh(alice, "git", "remote", "set-url", "origin", os.path.join(self.tmp, "missing.git"))
        r = self.tool(alice, "check", "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("claims", r.stdout + r.stderr)

    def test_tc_d84_check_claims_reports_stale_and_finished_claims(self):
        alice, bob = self.pair()
        self.claim(alice, "PX-I2", env=self.OLD)
        self.push_claim(alice, "PX-I1")
        for command in ("check", "build"):
            r = self.tool(bob, command, "--claims", "--strict")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("check[claim-stale]: the claim on PX-I2 by Alice (alice-tree) since 2020-01-01", r.stderr)
            self.assertIn("check[claim-finished]: PX-I1 is finished but is still claimed by Alice (alice-tree)", r.stderr)
            self.assertEqual(r.stderr.count("check[claim-"), 2, r.stderr)
        # The holder's own claims name `release` without --force; another holder's name it.
        self.assertIn("`dq-design release PX-I2`", self.tool(alice, "check", "--claims").stderr)
        self.assertIn("`dq-design release PX-I2 --force`", self.tool(bob, "check", "--claims").stderr)
        # Neither command writes a claim, and a fresh claim is no finding.
        self.assertEqual(self.tool(bob, "release", "PX-I2", "--force").returncode, 0)
        self.assertEqual(self.tool(bob, "release", "PX-I1", "--force").returncode, 0)
        r = self.tool(bob, "check", "--claims", "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        # An unreachable remote is said once, and is no finding.
        sh(bob, "git", "remote", "set-url", "origin", os.path.join(self.tmp, "missing.git"))
        r = self.tool(bob, "check", "--claims", "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr.count("claims were not checked"), 1)

    def test_tc_d84_with_claims_switched_off_ready_check_and_build_say_nothing_and_read_nothing(self):
        alice, _ = self.pair(shared=self.OFF)
        for args in (("ready",), ("ready", "--ai"), ("ready", "--json"), ("ready", "--next", "--ai"), ("ready", "--explain"),
                     ("ready", "--no-claims"), ("build", "--strict"), ("check", "--strict"), ("show", "PX-I2")):
            rc, out, err = self.main(alice, *args, forbid_reads=True)
            self.assertEqual(rc, 0, "%s: %s" % (args, err))
            self.assertNotIn("claim", (out + err).lower(), args)
        # `--claims` and the commands say one line and exit 2.
        for args in (("check", "--claims"), ("build", "--claims"), ("claim", "PX-I2"), ("release", "PX-I2")):
            rc, out, err = self.main(alice, *args, forbid_reads=True)
            self.assertEqual((rc, out), (2, "claims are switched off in dq-design.toml ([claims] enabled = false)\n"), args)
            self.assertEqual(err, "", args)

    def test_tc_d84_with_claims_switched_off_the_help_names_no_claim_command_or_option(self):
        from dq_design import cli
        shown = []

        def helps(claims):
            ap = cli.build_parser(claims=claims)
            texts = {"top": ap.format_help()}
            for name, sub in ap._subparsers._group_actions[0].choices.items():
                texts[name] = sub.format_help()
            return texts
        on, off = helps(True), helps(False)
        for name in ("claim", "release", "check", "build", "ready"):
            self.assertIn("claim", on[name].lower(), name)
        self.assertIn("--claims", on["check"])
        self.assertIn("--claims", on["build"])
        self.assertIn("--no-claims", on["ready"])
        for name, text in off.items():
            if name in ("claim", "release"):
                self.assertIn("switched off", text, name)
                continue
            shown.append(name)
            self.assertNotIn("claim", text.lower(), name)
            self.assertNotIn("release", text.lower(), name)
        self.assertIn("top", shown)
        # `--no-claims` and `--claims` are still accepted.
        ap = cli.build_parser(claims=False)
        self.assertTrue(ap.parse_args(["ready", "--no-claims"]).no_claims)
        self.assertTrue(ap.parse_args(["check", "--claims"]).claims)
        # And it is the project's setting that decides, through the command line.
        alice, _ = self.pair(shared=self.OFF)
        r = self.tool(alice, "--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("claim", r.stdout.lower())
        self.assertNotIn("release", r.stdout.lower())
        self.assertIn("claim", self.tool(self.worktree("Bob", "erin-tree"), "--help").stdout)

    def test_tc_d84_the_guides_say_to_claim_and_release_and_leave_it_out_when_switched_off(self):
        from dq_design import skill
        cfg_on = config.load_text("schema = 1\n", "t")
        cfg_off = config.load_text(self.OFF, "t")
        plain = skill.render_implement(cfg_on, worktrees=False)
        trees = skill.render_implement(cfg_on, worktrees=True)
        text = " ".join(plain.split())
        # TC-D97 (8): `start-work` claims and releases; the guide keeps the two commands as lower-level ones.
        self.assertNotIn("## Claiming what you work on", text)
        self.assertIn("`dq-design claim <id>`", text)
        self.assertIn("`dq-design release <id>`", text)
        self.assertIn("`start-work` claims what it starts", text)
        self.assertIn("a refused claim (exit 1) means someone else holds the id", text)
        # The worktrees guide names the claims only for the parent's one release (TC-D125): the child makes the others.
        flat = " ".join(trees.split())
        self.assertNotIn("## Claiming what you work on", flat)
        self.assertIn("leaves its claims held: run `dq-design release <id>` for each id the run was to implement", flat)
        self.assertIn("dq-design claim <id>", skill.render_guide(cfg_on))
        # Switched off: no mention anywhere (a render of each text, with the settings of the project).
        texts = {"guide": skill.render_guide(cfg_off), "full": skill.render_guide(cfg_off, full=True),
                 "implement": skill.render_implement(cfg_off, worktrees=False),
                 "worktrees": skill.render_implement(cfg_off, worktrees=True),
                 "stub": skill.render_stub(None)}
        for ref in skill.list_references():
            texts[ref] = skill.render_reference(ref, cfg_off)
        for name, text in texts.items():
            self.assertNotIn("claim", text.lower(), name)
        self.assertNotIn("dq-design release", texts["full"])
        # The stub says nothing about claims whatever the settings (TC-D84 (9)).
        self.assertNotIn("claim", skill.render_stub(None).lower())
        # With claims on, the section of the manual is there.
        self.assertIn("### Claiming an item", skill.render_reference("conventions.md", cfg_on))

    def test_tc_d84_the_rendered_manual_page_leaves_out_the_claiming_section_when_switched_off(self):
        from dq_design import skill
        off = skill.render_reference("conventions.md", config.load_text(self.OFF, "t"))
        on = skill.render_reference("conventions.md", config.load_text("schema = 1\n", "t"))
        self.assertNotIn("Claiming an item", off)
        self.assertIn("### Leaving the git age out of the overview", off)
        self.assertIn("### Leaving the git age out of the overview", on)
        self.assertIn("claim-stale", on)
        self.assertEqual(off.count("\n\n\n"), 0)


class RenderIfSectionTests(unittest.TestCase):
    """TC-D84 (10): `{{if.<key>}}` before a heading governs the whole section (TC-D79)."""

    TEXT = ("intro\n\n{{if.x}}\n## Mine\n\nbody\n\n```\n## not a heading\n```\n\n### Sub\n\nsub\n\n## Next\n\nrest\n")

    def render(self, value, text=None):
        from dq_design.skill import render as render_mod
        return render_mod.render(text or self.TEXT, {}, conditions={"x": value})

    def test_tc_d84_the_section_is_kept_when_the_condition_holds(self):
        self.assertEqual(self.render(True), self.TEXT.replace("{{if.x}}\n", ""))

    def test_tc_d84_the_section_goes_with_its_subsections_up_to_the_next_heading_of_its_level(self):
        self.assertEqual(self.render(False), "intro\n\n## Next\n\nrest\n")

    def test_tc_d84_a_section_ends_at_a_shared_placeholder_or_the_end_of_the_text(self):
        text = "a\n\n{{if.x}}\n## Mine\n\nbody\n\n{{shared.Other}}\n\nz\n"
        from dq_design.skill import render as render_mod
        out = render_mod.render(text, {}, sections={"Other": "other\n"}, conditions={"x": False})
        self.assertEqual(out, "a\n\nother\n\nz\n")
        self.assertEqual(self.render(False, "a\n\n{{if.x}}\n## Mine\n\nbody\n"), "a\n\n")

    def test_tc_d84_a_marker_with_neither_a_bullet_nor_a_heading_is_an_error(self):
        from dq_design.skill import render as render_mod
        with self.assertRaises(render_mod.RenderError):
            self.render(True, "{{if.x}}\nplain text\n")

    def test_tc_d84_an_indented_bullet_is_governed_with_its_continuation_lines(self):
        text = "1. item\n   - one\n{{if.x}}\n   - two\n     more\n   - three\n"
        self.assertEqual(self.render(False, text), "1. item\n   - one\n   - three\n")
        self.assertEqual(self.render(True, text), "1. item\n   - one\n   - two\n     more\n   - three\n")


class WorkflowPinTests(unittest.TestCase):
    def test_tr_d22_a_release_version_gives_the_pin_line(self):
        from dq_design import workflow_pin
        self.assertEqual(workflow_pin.pin_line("0.3.9"),
                         "dq-design @ git+https://github.com/diamondq/dq-design.git@v0.3.9")

    def test_tr_d22_a_version_that_is_not_a_release_is_refused_with_a_message(self):
        from dq_design import workflow_pin
        for version in ("0.3.10.dev1", "0.3.9+dirty", "dev", "1.2", "v1.2.3", "1.2.3rc1", ""):
            with self.assertRaises(workflow_pin.PinError, msg=version) as caught:
                workflow_pin.pin_line(version)
            self.assertIn(repr(version), str(caught.exception))
            self.assertIn("not a tagged release", str(caught.exception))

    def test_tr_d22_the_default_is_the_installed_version(self):
        from dq_design import package_version, workflow_pin
        with mock.patch("dq_design.workflow_pin.package_version", return_value="2.0.1"):
            self.assertTrue(workflow_pin.pin_line().endswith("@v2.0.1"))
        self.assertIsInstance(package_version(), str)

    def test_tr_d22_the_reader_returns_the_version_of_every_line_the_writer_makes(self):
        from dq_design import workflow_pin
        for version in ("0.3.9", "10.20.30", "0.0.0"):
            line = workflow_pin.pin_line(version)
            self.assertEqual(workflow_pin.read_pin(line), version)
            self.assertEqual(workflow_pin.read_pin("      - run: pip install '%s'\n" % line), version)

    def test_tr_d22_the_reader_returns_nothing_for_text_without_a_pin(self):
        from dq_design import workflow_pin
        for text in ("", "pip install dq-design", "dq-design @ git+https://github.com/diamondq/dq-design.git@main",
                     "dq-design @ git+https://github.com/other/dq-design.git@v0.3.9",
                     "dq-design @ git+https://github.com/diamondq/dq-design.git@v0.3.9.dev1"):
            self.assertIsNone(workflow_pin.read_pin(text), text)


class WorkflowPinNoticeTests(unittest.TestCase):
    """CX-D32: a generated workflow whose pin is older than the installed tool is a notice."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="cx-d32-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def copy(cls, files):
        cls.n += 1
        root = os.path.join(cls.tmp, "case%d" % cls.n, "repo")
        shutil.copytree(os.path.join(cls.tmp, "base", "repo"), root)
        for name, text in files.items():
            write(os.path.join(root, ".github", "workflows", name), text)
        return root

    @staticmethod
    def flow(version):
        return "steps:\n  - run: pip install 'dq-design @ git+https://github.com/diamondq/dq-design.git@v%s'\n" % version

    def installed(self):
        from dq_design import package_version
        version = package_version()
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            self.skipTest("the installed version %r is not a release" % version)
        return version

    def test_cx_d32_an_older_pin_prints_the_note_once_per_file_and_changes_nothing_else(self):
        installed = self.installed()
        clean = run(self.base, "--strict")
        root = self.copy({"a.yml": self.flow("0.0.1"), "b.yaml": self.flow("0.0.2")})
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, kinds, messages, problems), (clean[0], clean[1], clean[2], clean[3]), err)
        self.assertEqual(err.count("notice[workflow-pin-old]"), 2, err)
        self.assertIn(".github/workflows/a.yml pins dq-design 0.0.1, older than the installed %s" % installed, err)
        self.assertIn(".github/workflows/b.yaml pins dq-design 0.0.2", err)
        self.assertIn("init --ci github --force", err)

    def test_cx_d32_an_equal_or_newer_pin_a_missing_pin_and_no_workflows_print_nothing(self):
        installed = self.installed()
        root = self.copy({"eq.yml": self.flow(installed), "new.yml": self.flow("999.0.0"),
                          "none.yml": "steps:\n  - run: pip install dq-design\n",
                          "other.txt": self.flow("0.0.1")})
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("workflow-pin-old", err)
        rc, kinds, messages, problems, err = run(self.base, "--strict")
        self.assertNotIn("workflow-pin-old", err)

    def test_cx_d32_it_is_not_a_finding_and_the_baseline_does_not_hold_it(self):
        self.installed()
        root = self.copy({"a.yml": self.flow("0.0.1")})
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, kinds), (0, set()), err)
        rc, _, _, _, err = run(root, "--update-baseline")
        self.assertEqual(rc, 0, err)
        path = os.path.join(root, "design-baseline.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                self.assertNotIn("workflow-pin", fh.read())

    def test_cx_d32_the_function_compares_numbers_not_text(self):
        from dq_design.checks import cross
        root = self.copy({"a.yml": self.flow("0.3.9")})
        self.assertEqual(len(cross.workflow_pin_notices(root, "0.3.10")), 1)
        self.assertEqual(cross.workflow_pin_notices(root, "0.3.9"), [])
        self.assertEqual(cross.workflow_pin_notices(root, "0.3.8"), [])
        self.assertEqual(cross.workflow_pin_notices(root, "dev"), [])


class CiWorkflowTests(unittest.TestCase):
    """`init --ci github` (TC-D92)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))

    def fresh(self):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n)
        os.makedirs(root)
        return root

    def generate(self, *flags):
        root = self.fresh()
        if "--from-source" in flags:
            write(os.path.join(root, "pyproject.toml"), "[project]\nname = 'x'\n")
        r = cli(self.tmp, "init", "--ci", "github", "--root", root, *flags)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, ".github", "workflows", "design-site.yml"), encoding="utf-8", newline="") as fh:
            return root, fh.read()

    def test_tc_d92_the_file_holds_the_steps_of_the_decision(self):
        from dq_design import package_version, workflow_pin
        _, text = self.generate()
        self.assertNotIn("\r", text)
        self.assertIn("fetch-depth: 0", text)
        self.assertIn(workflow_pin.pin_line(package_version()), text)
        self.assertEqual(workflow_pin.read_pin(text), package_version())
        self.assertIn("dq-design check --strict", text)
        self.assertIn("dq-design build --site _site", text)
        self.assertIn("actions/upload-artifact@", text)
        self.assertIn("pull_request:", text)
        self.assertLess(text.index("check --strict"), text.index("build --site"))

    def test_tc_d92_without_public_there_is_no_pages_job_or_permission(self):
        _, text = self.generate()
        for word in ("pages", "deploy", "id-token", "github-pages"):
            self.assertNotIn(word, text)

    def test_tc_d92_public_adds_a_deploy_job_on_the_default_branch_only(self):
        _, text = self.generate("--public")
        self.assertIn("actions/upload-pages-artifact@", text)
        self.assertIn("actions/deploy-pages@", text)
        self.assertIn("pages: write", text)
        self.assertIn("id-token: write", text)
        self.assertIn("needs: build", text)
        self.assertIn("github.event.repository.default_branch", text)
        self.assertIn("github.event_name == 'push'", text)
        self.assertNotIn("pull_request' &&", text)

    def test_tc_d92_the_file_parses_as_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML is not installed")
        for flags in ((), ("--public",)):
            _, text = self.generate(*flags)
            doc = yaml.safe_load(text)
            self.assertEqual(doc["name"], "design-site")
            self.assertIn("build", doc["jobs"])
            self.assertEqual("deploy" in doc["jobs"], bool(flags))
            if flags:
                self.assertEqual(doc["jobs"]["deploy"]["permissions"], {"pages": "write", "id-token": "write"})
                self.assertEqual(doc["jobs"]["deploy"]["needs"], "build")

    def test_tc_d92_an_existing_file_is_kept_without_force(self):
        root, text = self.generate()
        path = os.path.join(root, ".github", "workflows", "design-site.yml")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("mine\n")
        r = cli(self.tmp, "init", "--ci", "github", "--root", root, "--public")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--force", r.stderr)
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "mine\n")
        r = cli(self.tmp, "init", "--ci", "github", "--root", root, "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(path, encoding="utf-8", newline="") as fh:
            self.assertEqual(fh.read(), text)

    def test_tc_d92_an_untagged_tool_is_refused_and_writes_nothing(self):
        from dq_design import ci_workflow
        root = self.fresh()
        with mock.patch("dq_design.workflow_pin.package_version", return_value="0.3.10.dev1"):
            code, message = ci_workflow.write(root)
        self.assertEqual(code, 1)
        self.assertIn("not a tagged release", message)
        self.assertFalse(os.path.exists(os.path.join(root, ".github")))

    def test_tc_d92_the_command_writes_only_the_workflow_and_needs_no_setting(self):
        root, _ = self.generate("--public")
        found = [os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
                 for d, _, files in os.walk(root) for f in files]
        self.assertEqual(found, [".github/workflows/design-site.yml"])

    def test_tc_d92_public_and_force_need_ci(self):
        root = self.fresh()
        for flag in ("--public", "--force"):
            r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root, flag)
            self.assertEqual(r.returncode, 1)
            self.assertIn("needs --ci", r.stderr)

    def test_tc_d96_from_source_changes_only_the_install_step_and_the_comment(self):
        for public in ((), ("--public",)):
            _, plain = self.generate(*public)
            _, source = self.generate("--from-source", *public)
            self.assertIn("      - name: Install dq-design\n        run: pip install .\n", source)
            self.assertNotIn("git+https", source)
            lines = [ln for ln in source.split("\n") if not ln.startswith("#")]
            plain_lines = [ln for ln in plain.split("\n") if not ln.startswith("#")]
            diff = [(a, b) for a, b in zip(plain_lines, lines) if a != b]
            self.assertEqual(len(plain_lines), len(lines))
            self.assertEqual(len(diff), 1, diff)
            self.assertIn("pip install .", diff[0][1])
            self.assertEqual(("actions/deploy-pages@" in source), bool(public))
            self.assertIn("fetch-depth: 0", source)
            self.assertIn("dq-design check --strict", source)
            self.assertIn("dq-design build --site _site", source)

    def test_tc_d96_the_file_says_it_installs_the_checkout_and_holds_no_pin(self):
        from dq_design import workflow_pin
        _, source = self.generate("--from-source")
        self.assertTrue(source.startswith("# Written by"))
        self.assertIn("installs the checkout", source)
        self.assertIn("not the tool itself", source)
        self.assertIsNone(workflow_pin.read_pin(source))
        _, plain = self.generate()
        self.assertNotIn("installs the checkout", plain)

    def test_tc_d96_an_untagged_tool_writes_the_file_and_check_prints_no_note(self):
        from dq_design import ci_workflow
        from dq_design.checks import cross
        root = self.fresh()
        with mock.patch("dq_design.workflow_pin.package_version", return_value="0.3.10.dev1"):
            write(os.path.join(root, "pyproject.toml"), "[project]\nname = 'x'\n")
            code, message = ci_workflow.write(root, from_source=True)
        self.assertEqual(code, 0, message)
        self.assertTrue(os.path.exists(os.path.join(root, ".github", "workflows", "design-site.yml")))
        self.assertEqual(cross.workflow_pin_notices(root, "99.0.0"), [])

    def test_tc_d96_no_pyproject_is_refused_and_writes_nothing(self):
        root = self.fresh()
        r = cli(self.tmp, "init", "--ci", "github", "--from-source", "--root", root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("pyproject.toml", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(root, ".github")))

    def test_tc_d96_the_option_through_the_command_with_a_pyproject(self):
        root = self.fresh()
        write(os.path.join(root, "pyproject.toml"), "[project]\nname = 'x'\n")
        r = cli(self.tmp, "init", "--ci", "github", "--from-source", "--root", root)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(root, ".github", "workflows", "design-site.yml"), encoding="utf-8") as fh:
            self.assertIn("pip install .", fh.read())

    def test_tc_d96_from_source_needs_ci(self):
        root = self.fresh()
        r = cli(self.tmp, "init", "--yes", "--force-human", "--root", root, "--from-source")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--from-source needs --ci", r.stderr)

    def test_tc_d96_the_manual_page_and_help_describe_the_option(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "docs", "ci-publishing.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("--from-source", text)
        self.assertIn("pip install .", text)
        self.assertIn("TC-D96", text)
        self.assertIn("--from-source", cli(root, "init", "--help").stdout)

    def test_tc_d92_the_manual_page_exists_and_is_covered(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "docs", "ci-publishing.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("<!-- covers: "))
        for word in ("GitLab Pages", "Azure DevOps", "Jenkins", "public", "build --site", "init --ci github",
                     "workflow-pin-old"):
            self.assertIn(word, text)
        r = cli(root, "check", "--root", root)
        self.assertNotIn("ci-publishing", r.stdout + r.stderr)

    def test_tc_d92_the_guide_and_help_name_the_site_flag_and_the_ci_command(self):
        root = os.path.dirname(HERE)
        guide = cli(root, "skill").stdout
        for word in ("build --site", "init --ci github", "ci-publishing.md"):
            self.assertIn(word, guide)
        self.assertIn("--site", cli(root, "build", "--help").stdout)
        helped = cli(root, "init", "--help").stdout
        for word in ("--ci", "--public", "--force"):
            self.assertIn(word, helped)


def _run_item(number, title, status="todo", blocked=""):
    return (
        "### PX-I%d %s\n\nSummary: PX-I%d Status: %s Blocked By:%s Desc: The service %s.\n\n- *Covers:* `PX-D2`\n"
        "- *Deliverables:*\n  - Code: `core/src/run%d.rs`\n  - Unit tests: `core/tests/px_i%d.rs` (`px_d2_*`)\n"
        "  - Api: rustdoc.\n  - End-to-end: none, pure logic.\n  - Manual: none: internal\n- *Done when:*\n  - It works.\n"
        "- *Implementation Item Dependencies:* `PX-I1`\n- *Evidence:*\n\n" % (
            number, title, number, status, (" " + blocked) if blocked else "", title.lower(), number, number))


def _run_change(number, status, spawned, outcome="", desc=None):
    return ("design/changes/2026/P-C%d-run-%d.md" % (number, number), None,
            "# P-C%d Run change %d\n\nSummary: P-C%d Status: %s Scope: PX Desc: %s\n\n- *Created:* 2026-12-01\n"
            "- *Spawned:* %s\n- *Outcome:* %s\n\n## Questions to settle when accepted\n\nNone.\n" % (
                number, number, number, status, desc or "The service runs %d." % number, spawned, outcome))


RUN_EDITS = [
    (IMPL, "## Coverage\n", _run_item(3, "Pauses") + _run_item(4, "Resumes") + "## Coverage\n"),
    (IMPL, "| `PX-D2` | `PX-I2` |", "| `PX-D2` | `PX-I2`, `PX-I3`, `PX-I4` |"),
    (DES, "Port survey, asked for by P-C1.\n", "Port survey, asked for by P-C1.\n- **PX-R2** *(todo)* A second survey.\n"),
    _run_change(4, "accepted", "`PX-I2`, `PX-I3`"),
    _run_change(5, "accepted", "`PX-I4`"),
    goal(1, "planned", "P-C4, P-C5"),
    (".gitignore", None, "target/\n"),
]


class RunCase(unittest.TestCase):
    """The fixture and the helpers of the tests of `start-work` and `end-work` (TC-D97): a throwaway repository with
    changes, items and a goal, and the tool run as an agent session."""

    NO_AGENT = StateCommandTests.NO_AGENT

    @classmethod
    def setUpClass(cls):
        cls.tmp = os.path.realpath(tempfile.mkdtemp(prefix="dq_tc_d97_"))
        cls.base = os.path.join(cls.tmp, "base")
        build_base(cls.base)
        apply(cls.base, RUN_EDITS)
        cls.commit_all(cls.base, "run fixture")
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @staticmethod
    def commit_all(root, message="settle"):
        r = sh(root, PY, "-m", "dq_design", "build", "--root", root, "-o", os.path.join(root, "..", "out.html"),
               env=PKG_ENV)
        assert r.returncode == 0, r.stderr
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", message)

    def repo(self, extra=None):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(self.base, root)
        if extra:
            apply(root, extra)
            self.commit_all(root)
        return root

    def tool(self, root, *args, session="s1", **env):
        e = dict(PKG_ENV, **self.NO_AGENT)
        if session:
            e.update({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": session})
        e.update(env)
        return sh(root, PY, "-m", "dq_design", *args, "--root", root, env=e)

    def start(self, root, *args, **kw):
        return self.tool(root, "start-work", *args, **kw)

    @staticmethod
    def claim_refs(root):
        return sh(root, "git", "for-each-ref", "--format=%(refname)", "refs/dq-design/claims").stdout

    def state(self, root, key, **kw):
        r = self.tool(root, "state", key, **kw)
        return r.stdout.strip() if r.returncode == 0 else None

    def finish(self, root, number, commit=True):
        """Mark PX-I<number> done, with the files its checks look for."""
        ident = "PX-I%d" % number
        path = os.path.join(root, *IMPL.split("/"))
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        text = re.sub(r"Summary: %s Status: \w+ Blocked By: [^D]*Desc" % ident, "Summary: %s Status: done Blocked By: Desc" % ident, text)
        head = text.index("### %s " % ident)
        end = text.index("\n### ", head) if "\n### " in text[head:] else text.index("\n## Coverage", head)
        code = re.search(r"- Code: `([^`]+)`", text[head:end]).group(1)
        tests = "core/tests/px_i%d.rs" % number
        block = text[head:end].replace("- *Evidence:*\n", "- *Evidence:* `%s`, `%s`\n" % (code, tests))
        text = text[:head] + block + text[end:]
        if "Status: todo" not in text:  # the last item done: the header of the file follows (header-status)
            text = text.replace("*Status:* in progress  (as of 2026-12-01)", "*Status:* done")
        write(path, text)
        write(os.path.join(root, *code.split("/")), "// PX-D2\n")
        write(os.path.join(root, *tests.split("/")), "// PX-D2\n#[test]\nfn px_d2_run() {}\n")
        if commit:
            self.commit_all(root, "finish %d" % number)


class StartWorkTests(RunCase):
    """TC-D97, TC-I88: `start-work` records the run, starts each kind of target and continues it with the move-on checks."""

    def test_tc_d97_a_change_start_records_the_run_prints_the_line_and_asks_about_committing(self):
        root = self.repo()
        r = self.start(root, "P-C4")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], "Implementing P-C4: The service runs 4.")
        self.assertEqual(len(lines), 2, r.stdout)  # no hand-off line yet: no instruction and no block (TC-D100 (4))
        self.assertTrue(lines[1].startswith("Next action:"), r.stdout)
        self.assertIn("ask the user once whether to commit", lines[1])
        self.assertIn("start-work --commit yes", lines[1])
        head =sh(root, "git", "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(self.state(root, "work-target"), "P-C4")
        self.assertEqual(self.state(root, "work-kind"), "change")
        self.assertEqual(self.state(root, "work-commit"), "ask")
        self.assertEqual(self.state(root, "work-head"), head)
        self.assertEqual(json.loads(self.state(root, "work-status")), [])
        self.assertEqual(self.state(root, "implementing-change"), "P-C4")
        self.assertIsNone(self.state(root, "implementing"))  # nothing is handed off before the answer
        self.assertIsNone(self.state(root, "work-item"))

    def test_tc_d99_the_block_is_built_from_the_leading_status_lines_only(self):
        from dq_design import workrun
        goal, change = "Implementing goal P-G1: An outcome.", "Implementing P-C4: The service runs 4."
        hand = "P-C4 stands at 0 of 2 items done. Handing off PX-I2 to a subagent: The `service` stops."
        out = workrun.report_block([goal, change, hand, "task"])
        self.assertEqual(out, [goal, change, workrun.REPORT_INSTRUCTION, "```text", "P-C4 stands at 0 of 2 items done.",
                               "Handing off PX-I2 to a subagent:", "The service stops.", "```", workrun.FOR_SUBAGENT,
                               "task"])
        self.assertEqual(out.count("```"), 1)
        self.assertEqual(workrun.report_block([change, "Next action: x"]), [change, "Next action: x"])
        self.assertEqual(workrun.report_block(["Next action: x", hand]), ["Next action: x", hand])
        self.assertEqual(workrun.report_block([]), [])
        self.assertEqual(workrun.report_block(["Handing off PX-R2 to a subagent: A `b`.", "t"])[2:5],
                         ["Handing off PX-R2 to a subagent:", "A b.", "```"])

    def test_tc_d99_the_hand_off_is_one_fenced_block_after_the_instruction_and_before_the_task(self):
        root = self.repo()
        self.start(root, "P-C4")
        r = self.start(root, "--commit", "yes")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertIn("before any tool call", lines[0])
        self.assertEqual(lines[1], "```text")
        self.assertRegex(lines[2], r"^P-C4 stands at 0 of 2 items done\.$")
        self.assertRegex(lines[3], r"^Handing off PX-I[23] to a subagent:$")
        self.assertRegex(lines[4], r"^The service (stops|pauses)\.$")
        self.assertEqual(lines[5], "```")
        self.assertIn("for the subagent", lines[6])
        self.assertEqual(sum(line.startswith("```") for line in lines), 2, r.stdout)
        self.assertIn("Task for the subagent", r.stdout)
        end = self.tool(root, "end-work", "--abort")
        self.assertNotIn("```", end.stdout)
        self.assertNotIn("before any tool call", end.stdout)

    def test_tc_d97_the_commit_answer_then_starts_the_first_item_with_the_progress_prefix(self):
        root = self.repo()
        self.start(root, "P-C4")
        r = self.start(root, "--commit", "yes")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"```text\nP-C4 stands at 0 of 2 items done\.\nHanding off PX-I[23] to a subagent:\n"
                                   r"The service (stops|pauses)\.\n```\n")
        item = re.search(r"PX-I[23]", r.stdout).group(0)
        self.assertEqual(self.state(root, "work-commit"), "yes")
        self.assertEqual(self.state(root, "work-item"), item)
        self.assertEqual(self.state(root, "implementing"), item)
        claimed = json.loads(self.state(root, "work-claimed"))
        self.assertEqual(sorted(claimed), sorted(["P-C4", item]))
        refs = self.claim_refs(root)
        self.assertIn("/P-C4", refs)
        self.assertIn("/" + item, refs)

    def test_tc_d97_the_line_for_each_target_type(self):
        for ident, expected in (
            ("PX-I2", r"```text\nP-C4 stands at 0 of 2 items done\.\nHanding off PX-I2 to a subagent:\nThe service stops\.\n```\n"),
            ("PX-R2", r"```text\nHanding off PX-R2 to a subagent:\n.+\n```\n"),
            ("P-C5", r"^Implementing P-C5: The service runs 5\.\n.*\n```text\nP-C5 stands at 0 of 1 items done\.\n"
                     r"Handing off PX-I4 to a subagent:\nThe service resumes\.\n```\n"),
            ("P-G1", r"^Implementing goal P-G1: An outcome\.\nImplementing P-C[45]: The service runs [45]\.\n.*\n```text\n"
                     r"P-C[45] stands at 0 of \d items done\.\nHanding off PX-I\d to a subagent:\n.+\n```\n"),
        ):
            with self.subTest(ident):
                root = self.repo()
                r = self.start(root, ident, "--commit", "no")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertRegex(r.stdout, expected)
        root = self.repo()
        self.start(root, "P-G1", "--commit", "no")
        self.assertEqual(self.state(root, "work-kind"), "goal")
        self.assertEqual(self.state(root, "implementing-goal"), "P-G1")
        self.assertRegex(self.state(root, "implementing-change"), r"^P-C[45]$")

    def task(self, root, *extra, **env):
        r = self.start(root, "PX-I2", "--commit", "no", *extra, **env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_tc_d97_the_task_text_names_the_item_the_target_and_the_rules(self):
        out = self.task(self.repo())
        self.assertIn("Task for the subagent", out)
        self.assertIn("You are implementing implementation item PX-I2, for the target PX-I2.", out)
        out = self.start(self.repo(), "P-C4", "--commit", "no").stdout
        self.assertIn("You are implementing implementation item PX-I", out)
        self.assertIn(", for the target P-C4.", out)
        self.assertIn("Read `dq-design skill` first and nothing else from the guide (never `dq-design skill --implement`", out)
        self.assertIn("full test suite once, at the end of your work, and `dq-design build --strict`", out)
        self.assertIn("Never commit or stage anything.", out)
        self.assertIn("record one of a `*(proposed)*` decision", out)
        self.assertIn("is an observation: record no change for it", out)
        self.assertIn("Return what you did, the test result (the command you ran and the outcome)", out)
        self.assertNotIn("worktree", out)

    def test_tc_d124_the_task_says_to_run_the_suite_in_the_foreground(self):
        out = self.task(self.repo())
        self.assertIn("Run the suite in the foreground with a long timeout and write its output to a file; "
                      "start no background command and no monitor.", out)
        self.assertIn("If a run cannot finish in the longest foreground time, start it in the background, wait for it "
                      "and make sure none of it still runs before you return.", out)

    def test_tc_d97_the_task_says_only_the_parent_runs_start_work_and_end_work(self):
        out = self.task(self.repo())
        self.assertIn("Only the parent runs `dq-design start-work` and `dq-design end-work`. You must not run either.", out)

    def test_tc_d97_the_task_claim_line_follows_the_claims_setting(self):
        self.assertIn("Claim and release nothing: the parent claimed PX-I2 before handing it over.", self.task(self.repo()))
        off = self.repo([("dq-design.toml", None, "schema = 1\n[claims]\nenabled = false\n")])
        out = self.task(off)
        self.assertNotIn("Claim and release nothing", out)
        self.assertIn("Never commit or stage anything.", out)

    def test_tc_d97_the_task_state_line_follows_the_agent(self):
        out = self.task(self.repo())  # the helper runs as Claude
        self.assertIn("Add `--scope px-i2` to every `dq-design state` and `dq-design ready` call.", out)
        self.assertIn("Set no `implementing` key yourself", out)
        self.assertNotIn("parent-session", out)
        out = self.task(self.repo(), session=None, OPENCODE="1", OPENCODE_SESSION_ID="o1")
        self.assertIn("Add `--scope px-i2` to every `dq-design state` and `dq-design ready` call, and add `--parent-session", out)
        out = self.task(self.repo(), session=None, ANTIGRAVITY_AGENT="1", ANTIGRAVITY_CONVERSATION_ID="a1")
        self.assertIn("Task for the subagent", out)
        self.assertNotIn("--scope", out)
        self.assertNotIn("Set no `implementing` key", out)

    def test_tc_d125_a_session_that_loaded_the_worktrees_guide_gets_the_plain_task_and_hand_off(self):
        # The parent of a worktree run runs no `start-work`; a child runs the plain guide (TC-D125). Nothing in the tool
        # words a task or a hand-off for a child any more.
        root = self.repo()
        self.tool(root, "state", "implement-worktrees", "loaded")
        r = self.start(root, "PX-I2", "--commit", "no")
        self.assertIn("Handing off PX-I2 to a subagent:\nThe service stops.\n```", r.stdout)
        self.assertIn("Task for the subagent", r.stdout)
        for gone in ("child", "worktree", "ORCA", "Commit the finished item on its own branch"):
            self.assertNotIn(gone, r.stdout)

    def test_tc_d97_a_research_topic_task_says_research_topic(self):
        out = self.start(self.repo(), "PX-R2", "--commit", "no").stdout
        self.assertIn("You are implementing research topic PX-R2, for the target PX-R2.", out)

    def test_tc_d97_what_waits_on_the_user_comes_before_the_question_about_committing(self):
        root = self.repo()
        r = self.start(root, "P-C1")  # its spawned decision PX-D3 is proposed
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Implementing P-C1: The service can run without output.", r.stdout)
        self.assertIn("PX-D3", r.stdout.splitlines()[-1])
        self.assertIn("waits on the user to be approved", r.stdout)
        self.assertNotIn("whether to commit", r.stdout)

    def test_tc_d97_the_progress_count_goes_up_per_change_and_a_goal_moves_to_the_next_change(self):
        root = self.repo()
        self.start(root, "P-C4", "--commit", "yes")
        item = self.state(root, "work-item")
        other = "PX-I3" if item == "PX-I2" else "PX-I2"
        self.finish(root, int(item[-1]))
        r = self.start(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[1:5], ["```text", "P-C4 stands at 1 of 2 items done.",
                                                      "Handing off %s to a subagent:" % other,
                                                      "The service %s." % ("stops" if other == "PX-I2" else "pauses")])
        self.assertEqual(self.state(root, "work-item"), other)
        self.assertNotIn("/" + item, self.claim_refs(root))  # released
        self.finish(root, int(other[-1]))
        r = self.start(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("every item of P-C4 is done", r.stdout)
        self.assertIn("end-work", r.stdout)
        self.assertIsNone(self.state(root, "work-item"))
        self.assertIsNone(self.state(root, "implementing"))
        # inside a goal: the closed change gives way to the next one, and the count is per change
        root = self.repo()
        r = self.start(root, "P-G1", "--commit", "yes")
        seen = []
        for _ in range(12):
            current = self.state(root, "work-item")
            if current is None:
                break
            seen.append(r.stdout)
            self.finish(root, int(current[-1]))
            r = self.start(root)
            self.assertEqual(r.returncode, 0, r.stderr)
            closing = re.search(r"every item of (P-C\d) is done", r.stdout)
            if closing:  # the parent closes the change with an Outcome, then goes on
                path = "design/changes/2026/%s-run-%s.md" % (closing.group(1), closing.group(1)[-1])
                apply(root, [(path, "Status: accepted", "Status: done"), (path, "- *Outcome:*", "- *Outcome:* Done.")])
                self.commit_all(root, "close")
                r = self.start(root)
                self.assertEqual(r.returncode, 0, r.stderr)
        text = "".join(seen)
        self.assertIn("P-C4 stands at 0 of 2 items done.", text)
        self.assertIn("P-C4 stands at 1 of 2 items done.", text)
        self.assertIn("Implementing P-C5: The service runs 5.", text)
        self.assertIn("P-C5 stands at 0 of 1 items done.\nHanding off PX-I4", text)
        self.assertIn("nothing is left of goal P-G1", r.stdout)

    def close_prompt(self, root, blocked_item=False):
        """Runs P-C4 to the end of its items and returns the output of the last `start-work`. With `blocked_item`,
        PX-I4 waits on P-C4, so the header of the file stays `in progress`."""
        self.start(root, "P-C4", "--commit", "yes")
        for n in range(2):
            self.finish(root, int(self.state(root, "work-item")[-1]))
            if blocked_item and n == 1:
                apply(root, [(IMPL, "*Status:* done", "*Status:* in progress  (as of 2026-12-01)")])
                self.commit_all(root, "header")
            r = self.start(root)
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_tc_d123_the_last_prompt_of_a_change_names_the_records_that_wait_on_it(self):
        root = self.repo([(C3, "Status: open", "Status: blocked; by P-C4"),
                          (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(blocked; by P-C4)*")])
        out = self.close_prompt(root)
        self.assertIn("every item of P-C4 is done", out)
        self.assertIn("mark it done, then unblock P-C3, PX-D3, which wait on P-C4, run", out)
        root = self.repo([(C3, "Status: open", "Status: blocked; by P-C4")])
        self.assertIn("mark it done, then unblock P-C3, which waits on P-C4, run", self.close_prompt(root))
        root = self.repo([(IMPL, "Summary: PX-I4 Status: todo Blocked By: Desc", "Summary: PX-I4 Status: blocked Blocked By: P-C4 Desc")])
        self.assertIn("mark it done, then unblock PX-I4, which waits on P-C4, run", self.close_prompt(root, blocked_item=True))

    def test_tc_d123_the_last_prompt_names_nothing_when_nothing_waits(self):
        out = self.close_prompt(self.repo())
        self.assertIn("every item of P-C4 is done", out)
        self.assertNotIn("unblock", out)

    def test_tc_d123_end_work_lists_a_record_still_blocked_by_the_finished_target(self):
        root = self.repo([(C3, "Status: open", "Status: blocked; by P-C4")])
        self.close_prompt(root)
        path = "design/changes/2026/P-C4-run-4.md"
        apply(root, [(path, "Status: accepted", "Status: done"), (path, "- *Outcome:*", "- *Outcome:* Done.")])
        end = self.tool(root, "end-work")
        self.assertEqual(end.returncode, 0, end.stderr)
        self.assertIn("Still blocked by P-C4 (1):\n  P-C3\n", end.stdout)
        self.assertIn("a change `open`", end.stdout)
        root = self.repo()
        self.close_prompt(root)
        self.assertNotIn("Still blocked", self.tool(root, "end-work").stdout)

    def test_tc_d97_a_refused_move_on_exits_non_zero_and_names_why(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        r = self.start(root)  # PX-I2 has not been done
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("PX-I2 is todo, not done", r.stderr)
        self.assertEqual(self.state(root, "work-item"), "PX-I2")  # the run stays where it was
        # a blocked item names what blocks it
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        path = os.path.join(root, *IMPL.split("/"))
        text = open(path, encoding="utf-8", newline="").read()
        write(path, text.replace("Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-Q2 Desc"))
        r = self.start(root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("PX-I2 is blocked (blocked by PX-Q2), not done", r.stderr)

    def test_tc_d97_a_failed_build_stops_the_run(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        self.finish(root, 2, commit=False)
        apply(root, [(DES, BOTH, BOTH + " (see PX-D99).")])  # a reference to nothing: build --strict fails
        r = self.start(root)
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("`build --strict` fails after PX-I2", r.stderr)
        self.assertIn("PX-D99", r.stderr)
        self.assertEqual(self.state(root, "work-item"), "PX-I2")

    def test_tc_d97_an_uncommitted_change_stops_the_run_only_when_the_user_chose_to_commit(self):
        root = self.repo()
        write(os.path.join(root, "before.txt"), "there at the start\n")  # part of the starting git status
        self.start(root, "PX-I2", "--commit", "yes")
        self.finish(root, 2, commit=False)
        r = self.start(root)
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("not committed", r.stderr)
        self.assertIn("core/src/stop.rs", r.stderr)
        self.assertNotIn("before.txt", r.stderr)
        git(root, "add", "-A")
        git(root, "reset", "-q", "before.txt")
        git(root, "commit", "-q", "-m", "item")
        r = self.start(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nothing is left of PX-I2", r.stdout)
        # the answer no: the same tree moves on
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        self.finish(root, 2, commit=False)
        r = self.start(root)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_tc_d97_the_settled_design_is_committed_before_the_first_item_when_the_user_chose_to_commit(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        root = self.repo()
        self.start(root, "P-C4")
        write(os.path.join(root, "settled.txt"), "the design settled with the user\n")
        r = self.start(root, "--commit", "yes")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("commit the settled design now", r.stdout)
        self.assertIn("settled.txt", r.stdout)
        self.assertIsNone(self.state(root, "work-item"))
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "design")
        r = self.start(root)
        self.assertRegex(r.stdout, r"Handing off PX-I[23] to a subagent")

    def test_tc_d97_a_recorded_run_refuses_a_second_start_and_restart_clears_it(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        r = self.start(root, "P-C5")
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("a run for PX-I2 is already recorded", r.stderr)
        self.assertIn("--restart", r.stderr)
        self.assertEqual(self.state(root, "work-target"), "PX-I2")
        r = self.start(root, "P-C5", "--restart", "--commit", "no")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.state(root, "work-target"), "P-C5")
        self.assertEqual(self.state(root, "work-kind"), "change")
        refs = self.claim_refs(root)
        self.assertNotIn("/PX-I2", refs)  # the earlier run's claim is given up
        self.assertIn("/PX-I4", refs)
        r = self.start(root, "--restart")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--restart needs an id", r.stderr)

    def test_tc_d97_no_run_no_session_a_subagent_and_a_wrong_id_are_refused_with_exit_2(self):
        root = self.repo()
        r = self.start(root)
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("no run is recorded", r.stderr)
        r = self.start(root, "P-C4", session=None)
        self.assertEqual(r.returncode, 2)
        self.assertIn("no session identifier", r.stderr)
        r = self.start(root, "P-C4", DQ_DESIGN_SCOPE="sub")
        self.assertEqual(r.returncode, 2)
        self.assertIn("parent only", r.stderr)
        for ident, word in (("PX-D2", "decision"), ("PX-I1", "finished"), ("PX-I99", "not defined"), ("nonsense", "not an id")):
            r = self.start(root, ident)
            self.assertEqual(r.returncode, 2, ident)
            self.assertIn(word, r.stderr)
        self.assertIsNone(self.state(root, "work-target"))  # nothing was recorded
        self.assertEqual(self.start(root, "P-C4", "--commit", "maybe").returncode, 2)

    def test_tc_d97_a_refused_claim_stops_the_start_and_records_nothing(self):
        root = self.repo()
        git(root, "config", "user.name", "Alice")
        self.assertEqual(self.tool(root, "claim", "P-C4").returncode, 0)
        git(root, "config", "user.name", "Bob")
        r = self.start(root, "P-C4")
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("P-C4 is held by Alice", r.stderr)
        self.assertIsNone(self.state(root, "work-target"))

    def test_tc_d97_with_claims_switched_off_nothing_is_claimed(self):
        root = self.repo([("dq-design.toml", None, "schema = 1\n\n[claims]\nenabled = false\n")])
        r = self.start(root, "PX-I2", "--commit", "no")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.claim_refs(root).strip(), "")
        self.assertIsNone(self.state(root, "work-claimed"))

    def test_tc_d97_help_lists_the_command_and_its_options(self):
        root = self.repo()
        self.assertRegex(cli(root, "--help").stdout, r"\n\s+start-work\s+start an implement run")
        helped = cli(root, "start-work", "--help").stdout
        for word in ("--commit", "--restart", "ID"):
            self.assertIn(word, helped)


class CommitPerItemTests(RunCase):
    """TC-D106, TC-I102: `[work] commit_per_implementation_item` makes an implement run commit before and after each item."""

    ON = [("dq-design.toml", None, "schema = 1\n\n[work]\ncommit_per_implementation_item = true\n")]
    NOTE = "Note for the parent:"

    def test_tc_d106_the_setting_is_off_by_default_and_the_run_asks(self):
        self.assertIs(config.default_config().work_commit_per_item, False)
        root = self.repo()
        r = self.start(root, "P-C4")
        self.assertIn("ask the user once whether to commit", r.stdout)
        self.assertEqual(self.state(root, "work-commit"), "ask")
        self.assertNotIn(self.NOTE, self.start(root, "--commit", "yes").stdout)

    def test_tc_d106_on_the_run_starts_with_yes_and_asks_nothing(self):
        root = self.repo(self.ON)
        r = self.start(root, "P-C4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("ask the user once", r.stdout)
        self.assertEqual(self.state(root, "work-commit"), "yes")
        self.assertRegex(r.stdout, r"Handing off PX-I[23] to a subagent")
        self.assertIn(self.NOTE, r.stdout)
        flat = " ".join(r.stdout.split())
        self.assertLess(flat.index(self.NOTE), flat.index("The rest of this output is for the subagent"))
        self.assertIn("Task for the subagent", r.stdout)

    def test_tc_d106_an_explicit_no_wins_for_that_run(self):
        root = self.repo(self.ON)
        write(os.path.join(root, "stray.txt"), "not related\n")
        r = self.start(root, "PX-I3", "--commit", "no")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.state(root, "work-commit"), "no")
        self.assertIn("Handing off PX-I3", r.stdout)
        self.assertNotIn(self.NOTE, r.stdout)

    def test_tc_d106_a_related_changed_file_is_to_be_committed_before_the_item(self):
        root = self.repo(self.ON)
        write(os.path.join(root, "design", "notes.txt"), "under the design folder\n")
        write(os.path.join(root, "core", "src", "run3.rs"), "// named in the Deliverables of PX-I3\n")
        r = self.start(root, "PX-I3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Next action: commit these changed files now", r.stdout)
        self.assertIn("design/notes.txt", r.stdout)
        self.assertIn("core/src/run3.rs", r.stdout)
        self.assertIn("before PX-I3 starts", r.stdout)
        self.assertNotIn("Handing off", r.stdout)
        self.assertIsNone(self.state(root, "work-item"))
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "related")
        r = self.start(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Handing off PX-I3", r.stdout)

    def test_tc_d106_an_unrelated_changed_file_stops_the_run(self):
        root = self.repo(self.ON)
        write(os.path.join(root, "core", "src", "run3.rs"), "// related\n")
        write(os.path.join(root, "stray.txt"), "not related\n")
        r = self.start(root, "PX-I3")
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("stray.txt", r.stderr)
        self.assertNotIn("run3.rs", r.stderr)
        self.assertIn("Ask the user", r.stderr)
        self.assertIsNone(self.state(root, "work-item"))
        os.remove(os.path.join(root, "stray.txt"))
        r = self.start(root)  # the user dealt with it; the related file is still to commit
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Next action: commit these changed files now", r.stdout)

    def test_tc_d106_a_clean_tree_hands_the_item_off_and_a_finished_item_must_be_committed(self):
        root = self.repo(self.ON)
        r = self.start(root, "PX-I2")
        self.assertIn("Handing off PX-I2", r.stdout)
        self.finish(root, 2, commit=False)
        r = self.start(root)
        self.assertEqual(r.returncode, 1)
        self.assertIn("not committed", r.stderr)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "item")
        self.assertEqual(self.start(root).returncode, 0)

    def test_tc_d106_end_work_says_the_pattern_was_on_only_when_it_was(self):
        root = self.repo(self.ON)
        self.start(root, "PX-I2")
        r = self.tool(root, "end-work", "--abort")
        self.assertIn("commit_per_implementation_item` was on", r.stdout)
        root = self.repo(self.ON)
        self.start(root, "PX-I2", "--commit", "no")
        self.assertNotIn("commit_per_implementation_item", self.tool(root, "end-work", "--abort").stdout)
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "yes")
        self.assertNotIn("commit_per_implementation_item", self.tool(root, "end-work", "--abort").stdout)

    def test_tc_d106_the_guides_differ_with_the_setting(self):
        off, on = self.repo(), self.repo(self.ON)
        plain = cli(off, "skill", "--implement", "--root", off).stdout
        sets = cli(on, "skill", "--implement", "--root", on).stdout
        self.assertIn("## 2. Ask once about committing", plain)
        self.assertNotIn("commit_per_implementation_item", plain)
        self.assertNotIn("## 2. Commit before", plain)
        self.assertIn("## 2. Commit before", sets)
        self.assertNotIn("## 2. Ask once about committing", sets)
        self.assertIn("commit_per_implementation_item", sets)
        self.assertIn("(\"Ask whether to commit the acceptance\") is unchanged", " ".join(sets.split()))
        self.assertIn("## 3. Implement", sets)
        # The worktrees guide has one kick-off section whose answer about committing follows the setting (TC-D125).
        wt_off = cli(off, "skill", "--implement", "--worktrees", "--root", off).stdout
        wt_on = cli(on, "skill", "--implement", "--worktrees", "--root", on).stdout
        for text in (wt_off, wt_on):
            self.assertIn("## 2. Make the worktree and kick off the child", text)
        self.assertNotIn("commit_per_implementation_item", wt_off)
        self.assertIn("commit_per_implementation_item", wt_on)
        guide_off, guide_on = cli(off, "skill", "--root", off).stdout, cli(on, "skill", "--root", on).stdout
        self.assertNotIn("commit_per_implementation_item", guide_off)
        self.assertIn("commit_per_implementation_item", guide_on)
        self.assertIn("**Keep implementing**", guide_on)

    def test_tc_d106_a_conditional_heading_section_ends_at_the_next_condition(self):
        from dq_design.skill import render
        text = "{{if.a}}\n## One\n\nx\n\n{{if.b}}\n## Two\n\ny\n\n## Three\n\nz\n"
        self.assertEqual(render.render(text, {}, conditions={"a": True, "b": False}), "## One\n\nx\n\n## Three\n\nz\n")
        self.assertEqual(render.render(text, {}, conditions={"a": False, "b": True}), "## Two\n\ny\n\n## Three\n\nz\n")


class EndWorkTests(RunCase):
    """TC-D97 (5), TC-I89: `end-work` and `end-work --abort` end the recorded run and leave no key and no claim."""

    RUN_KEYS = ("work-target", "work-kind", "work-commit", "work-head", "work-status", "work-change", "work-item",
                "work-claimed", "implementing-goal", "implementing-change", "implementing")

    def end(self, root, *args, **kw):
        return self.tool(root, "end-work", *args, **kw)

    def assert_nothing_left(self, root):
        for key in self.RUN_KEYS:
            self.assertIsNone(self.state(root, key), key)
        self.assertEqual(self.claim_refs(root).strip(), "")

    def notify_env(self, root, module="fake"):
        """The fake Apprise (or one that is missing) on the path, one URL in the local settings, and the log it writes."""
        write(os.path.join(self.tmp, module, "apprise.py"),
              FAKE_APPRISE if module == "fake" else "raise ImportError('no apprise here')\n")
        if not os.path.exists(os.path.join(root, "dq-design.toml")):  # the local file is read next to a shared one
            write(os.path.join(root, "dq-design.toml"), "schema = 1\n")
        write(os.path.join(root, "dq-design.local.toml"), 'schema = 1\n[notify]\nurls = ["discord://123/s3cret"]\n')
        log = os.path.join(root, "sent.jsonl")
        return log, {"PYTHONPATH": os.path.join(self.tmp, module) + os.pathsep + SRC, "FAKE_APPRISE_LOG": log}

    def test_tc_d97_end_work_refuses_while_items_remain_and_changes_nothing(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        r = self.end(root)
        self.assertEqual((r.returncode, r.stdout), (1, ""))
        self.assertIn("PX-I2 still has 1 item(s) to do (PX-I2)", r.stderr)
        self.assertIn("end-work --abort", r.stderr)
        self.assertEqual(self.state(root, "work-target"), "PX-I2")
        self.assertIn("/PX-I2", self.claim_refs(root))
        for ident, expected in (("P-C4", ("PX-I2", "PX-I3")), ("P-G1", ("PX-I2", "PX-I3", "PX-I4"))):
            root = self.repo()
            self.start(root, ident, "--commit", "no")
            r = self.end(root)
            self.assertEqual(r.returncode, 1, ident)
            for item in expected:
                self.assertIn(item, r.stderr)
            self.assertEqual(self.state(root, "work-target"), ident)

    def test_tc_d97_end_work_deletes_every_key_releases_the_claims_and_lists_the_commits(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        self.finish(root, 2)
        r = self.end(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], "Finished the run for PX-I2.")
        self.assertIn("Released: PX-I2.", lines)
        self.assertIn("Commits since the start (1):", lines)
        self.assertRegex(r.stdout, r"\n  [0-9a-f]+ finish 2\n")
        self.assertIn("No changes recorded during the run.", lines)
        self.assert_nothing_left(root)
        self.assertEqual(self.start(root).returncode, 2)  # no run is recorded any more

    def test_tc_d97_end_work_for_a_change_releases_the_item_and_the_change_it_still_holds(self):
        root = self.repo()
        self.start(root, "P-C4", "--commit", "yes")
        for _ in range(2):
            self.finish(root, int(self.state(root, "work-item")[-1]))
            self.assertEqual(self.start(root).returncode, 0)
        self.assertEqual(self.end(root).returncode, 0)
        self.assert_nothing_left(root)

    def test_tc_d97_end_work_lists_the_changes_recorded_during_the_run(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        apply(root, [_run_change(6, "open", "", desc="A change found on the way.")])
        self.commit_all(root, "record P-C6")
        write(os.path.join(root, *_run_change(7, "open", "")[0].split("/")), _run_change(7, "open", "", desc="Not added yet.")[2])
        self.finish(root, 2)
        r = self.end(root)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Changes recorded during the run (2):", r.stdout)
        self.assertIn("  P-C6: A change found on the way.", r.stdout)
        self.assertIn("  P-C7: Not added yet.", r.stdout)
        self.assertIn("Commits since the start (2):", r.stdout)
        self.assertNotIn("P-C4", r.stdout.split("Changes recorded")[1])  # a change that was there already is not new

    def test_tc_d97_abort_ends_a_run_with_items_left_and_gives_everything_back(self):
        for ident in ("PX-I2", "P-C4", "P-G1"):
            with self.subTest(ident):
                root = self.repo()
                self.start(root, ident, "--commit", "yes")
                self.assertNotEqual(self.claim_refs(root).strip(), "")
                r = self.end(root, "--abort")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(r.stdout.splitlines()[0], "Aborted the run for %s." % ident)
                self.assertIn("Released: ", r.stdout)
                self.assert_nothing_left(root)

    def test_tc_d97_end_work_without_a_run_a_session_or_as_a_subagent_is_refused_with_exit_2(self):
        root = self.repo()
        r = self.end(root)
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("no run is recorded", r.stderr)
        r = self.end(root, session=None)
        self.assertEqual(r.returncode, 2)
        self.assertIn("no session identifier", r.stderr)
        self.start(root, "PX-I2", "--commit", "no")
        r = self.end(root, "--abort", DQ_DESIGN_SCOPE="sub")
        self.assertEqual(r.returncode, 2)
        self.assertIn("parent only", r.stderr)
        self.assertEqual(self.state(root, "work-target"), "PX-I2")  # the subagent changed nothing
        self.assertIn("/PX-I2", self.claim_refs(root))

    def test_tc_d97_end_work_sends_the_finish_notification_and_abort_says_so(self):
        root = self.repo()
        log, env = self.notify_env(root)
        self.start(root, "PX-I2", "--commit", "no")
        self.finish(root, 2)
        r = self.end(root, **env)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(log, encoding="utf-8") as fh:
            sent = [json.loads(line) for line in fh]
        # TC-D103: the lead line, the item's text as a quote, a blank line and the comment; markdown for Apprise
        self.assertEqual([m["body"] for m in sent],
                         ["✅ Finished PX-I2\n> The service stops.\n\n1 commit(s), 0 change(s) recorded"])
        self.assertEqual(sent[0]["format"], "markdown")
        self.assertTrue(sent[0]["title"])
        self.assertNotIn("s3cret", r.stdout + r.stderr)
        self.start(root, "PX-I3", "--commit", "no")
        self.assertEqual(self.end(root, "--abort", **env).returncode, 0)
        with open(log, encoding="utf-8") as fh:
            self.assertEqual(json.loads(fh.readlines()[-1])["body"],
                             "\U0001F6D1 Aborted PX-I3\n> The service pauses.\n\n"
                             "0 commit(s), 0 change(s) recorded")

    def test_tc_d97_a_refused_end_work_sends_nothing_and_a_failed_send_does_not_undo_the_end(self):
        root = self.repo()
        log, env = self.notify_env(root)
        self.start(root, "PX-I2", "--commit", "no")
        self.assertEqual(self.end(root, **env).returncode, 1)
        self.assertFalse(os.path.exists(log))
        _, missing = self.notify_env(root, module="none")
        r = self.end(root, "--abort", **missing)
        self.assertEqual(r.returncode, 0)
        self.assertIn("warning: finish notification", r.stderr)
        self.assert_nothing_left(root)

    def test_tc_d97_end_work_without_a_notify_url_sends_nothing_and_is_quiet_about_it(self):
        root = self.repo()
        self.start(root, "PX-I2", "--commit", "no")
        r = self.end(root, "--abort")
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_tc_d97_help_lists_end_work_and_its_option(self):
        root = self.repo()
        self.assertRegex(cli(root, "--help").stdout, r"\n\s+end-work\s+end the recorded implement run")
        self.assertIn("--abort", cli(root, "end-work", "--help").stdout)


class ChangeGrammarTests(unittest.TestCase):
    """MI-D43, MI-I23: the grammar module of the Summary line, the fields and the heading of a change and a goal. One
    case per row of the probe of P-C90, and the clean cases."""

    CHANGE = "Summary: P-C5 Status: %s Scope: project Desc: Something."

    def line(self, status, kind="change"):
        from dq_design import change_grammar as cg
        return cg.read_summary(kind, "Summary: P-%s5 Status: %s %sDesc: Something." % (
            "C" if kind == "change" else "G", status, "Scope: project " if kind == "change" else ""))

    def bad(self, line, kind="change", *fragments):
        from dq_design import change_grammar as cg
        got = cg.read_summary(kind, line)
        self.assertIsInstance(got, cg.Malformed, line)
        text = " ".join(got.reasons)
        for f in fragments:
            self.assertIn(f, text, line)
        return got

    def test_mi_d43_the_clean_lines_are_read(self):
        from dq_design import change_grammar as cg
        for word in ("open", "accepted", "deferred", "done", "rejected"):
            self.assertEqual(self.line(word).status, word)
        got = self.line("blocked; by PX-I1, PX-Q2 and P-C3")
        self.assertEqual((got.status, got.by), ("blocked", ("PX-I1", "PX-Q2", "P-C3")))
        got = self.line("superseded; by P-C12")
        self.assertEqual((got.status, got.by, got.scope), ("superseded", ("P-C12",), "project"))
        for word in ("planned", "active", "done", "dropped"):
            self.assertEqual(self.line(word, "goal").status, word)
        self.assertEqual(cg.read_summary("change", "Summary: P-C5 Status: open Scope: PX Desc: d").scope, "PX")
        self.assertEqual(cg.read_summary("change", "Summary: P-C5 Status: open Scope: K Desc: d").scope, "K")
        self.assertIsNone(cg.read_summary("change", "Some other line"))

    def test_mi_d43_text_after_the_status_word_is_malformed(self):
        for status in ("open whatever junk", "open-ish", "accepted by bob"):
            self.bad(self.CHANGE % status, "change", "followed by")

    def test_mi_d43_the_old_spellings_are_rejected_and_the_new_one_is_named(self):
        self.bad(self.CHANGE % "deferred until P-C3", "change", "blocked; by <ids>")
        self.bad(self.CHANGE % "deferred; until P-C3", "change", "takes no clause")
        self.bad(self.CHANGE % "blocked by PX-I1", "change", "blocked; by <ids>")
        self.bad(self.CHANGE % "folded into P-C3", "change", "superseded; by <id>")
        self.bad(self.CHANGE % "blocked by", "change", "blocked; by <ids>")
        self.bad(self.CHANGE % "folded into", "change", "superseded; by <id>")

    def test_mi_d43_a_clause_that_is_missing_or_not_taken_is_malformed(self):
        self.bad(self.CHANGE % "blocked", "change", "needs exactly the clause")
        self.bad(self.CHANGE % "blocked; by nothing", "change", "one or more ids")
        self.bad(self.CHANGE % "superseded", "change", "needs exactly the clause")
        self.bad(self.CHANGE % "superseded; by P-C1, P-C2", "change", "exactly one change id")
        self.bad(self.CHANGE % "superseded; by PX-D1", "change", "exactly one change id")
        self.bad(self.CHANGE % "open; by P-C1", "change", "takes no clause")
        self.bad(self.CHANGE % "blocked; by PX-I1;  by PX-I2", "change", "one space")

    def test_mi_d43_an_empty_scope_or_desc_and_wrong_spacing_are_malformed(self):
        self.bad("Summary: P-C5 Status: open Scope: Desc: d", "change", "scope")
        self.bad("Summary: P-C5 Status: open Scope: project Desc:", "change", "`Desc:` is empty")
        self.bad("Summary: P-C5 Status: open Scope: nowhere Desc: d", "change", "scope")
        self.bad("Summary: P-C5  Status: open Scope: project Desc: d", "change", "one space")
        self.bad("Summary: P-C5 Status: open Scope: project  Desc: d", "change", "one space")
        self.bad("Summary: P-G5 Status: planned Desc:", "goal", "`Desc:` is empty")
        self.bad("Summary: P-G5 Status: planned  Desc: d", "goal", "one space")

    def test_mi_d43_another_order_a_wrong_case_and_a_wrong_word_are_malformed(self):
        self.bad("Summary: P-C5 Scope: project Status: open Desc: d", "change", "another order")
        self.bad("Summary: P-C5 Status: Open Scope: project Desc: d", "change", "lower case")
        self.bad("Summary: P-C5 Status: wip Scope: project Desc: d", "change", "not a status word")
        self.bad("summary: P-C5 Status: open Scope: project Desc: d", "change", "Summary:")
        self.bad("Summary: P-G5 Status: blocked; by P-C1 Desc: d", "goal", "never `blocked`")
        self.bad("Summary: P-G5 Status: planned; by P-C1 Desc: d", "goal", "takes no clause")
        self.bad("Summary: P-C5 Status: planned Scope: project Desc: d", "change", "not a status word")
        self.bad("Summary: P-G5 Status: open Desc: d", "goal", "not a status word")
        got = self.bad("Summary: P-C5 Status: wip Scope: project Desc: d", "change")
        self.assertEqual(got.id, "P-C5")

    def test_mi_d43_every_reason_is_returned_together(self):
        got = self.bad("Summary: P-C5 Status: open-ish Scope: Desc:", "change")
        self.assertGreaterEqual(len(got.reasons), 3)
        self.assertTrue(all(r.startswith("MI-D43 (") for r in got.reasons))

    def test_mi_d43_the_heading_is_one_space_each_side_and_has_a_title(self):
        from dq_design import change_grammar as cg
        self.assertEqual(cg.read_heading("change", "# P-C5 A title"), cg.Heading("P-C5", "A title"))
        for line, fragment in (("# P-C5", "no title"), ("# P-C5   ", "no title"), ("#  P-C5 T", "one space"),
                               ("# P-C5  T", "one space"), ("#P-C5 T", "one space")):
            got = cg.read_heading("change", line)
            self.assertIsInstance(got, cg.Malformed, line)
            self.assertEqual(got.id, "P-C5")
            self.assertIn(fragment, got.reasons[0])
        self.assertIsNone(cg.read_heading("change", "## P-C5 T"))
        self.assertIsNone(cg.read_heading("change", "# Not an id"))

    def fields(self, kind, *lines):
        from dq_design import change_grammar as cg
        return cg.read_fields(kind, list(lines))

    def test_mi_d43_the_fields_are_closed_by_name_and_once(self):
        fields, problems = self.fields("change", "- *Created:* 2026-12-17", "- *Source:* none",
                                       "- *Spawned:* MI-D43, `CX-D33` and P-C1", "- *Outcome:*")
        self.assertEqual(problems, [])
        self.assertEqual(fields["Spawned"].ids, ("MI-D43", "CX-D33", "P-C1"))
        self.assertEqual(fields["Outcome"].text, "")
        _, problems = self.fields("change", "- *Created:* 2026-12-17", "- *Created:* 2026-12-18")
        self.assertIn("written twice", problems[0].reasons[0])
        _, problems = self.fields("change", "- *Needs:* P-C1")  # a goal's name in a change
        self.assertIn("not a field of a change", problems[0].reasons[0])
        _, problems = self.fields("goal", "- *Spawned:* P-C1")
        self.assertIn("not a field of a goal", problems[0].reasons[0])
        _, problems = self.fields("change", "- *created:* 2026-12-17")
        self.assertIn("write `Created`", problems[0].reasons[0])

    def test_mi_d43_a_bullet_that_looks_like_a_field_and_is_not_one_is_found(self):
        for line in ("- *Created*: 2026-12-17", "* *Spawned:* MI-D43", "- *Created:*2026-12-17",
                     "- *Created:*  2026-12-17", "- _Outcome:_ x"):
            fields, problems = self.fields("change", line)
            self.assertEqual(len(problems), 1, line)
            self.assertEqual(dict(fields), {}, line)
        # Emphasis in prose and a bold lead-in are not fields.
        _, problems = self.fields("change", "- *emphasised* text", "- **Note:** text", "- plain")
        self.assertEqual(problems, [])
        # Nothing after the first `## ` heading or inside a fence is a field.
        _, problems = self.fields("change", "## Body", "- *Created*: x")
        self.assertEqual(problems, [])
        _, problems = self.fields("change", "```", "- *Created*: x", "```")
        self.assertEqual(problems, [])

    def test_mi_d43_the_ids_fields_hold_ids_only(self):
        for kind, name in (("change", "Spawned"), ("goal", "Needs"), ("goal", "Excludes")):
            for text in ("MI-I1 to MI-I5", "the parser", "MI-D43; CX-D33", "MI-D43 (and more)", "MI-D43,CX-D33"):
                _, problems = self.fields(kind, "- *%s:* %s" % (name, text))
                self.assertEqual(len(problems), 1, text)
                self.assertIn("ids only", problems[0].reasons[0])
            fields, problems = self.fields(kind, "- *%s:*" % name)
            self.assertEqual((problems, fields[name].ids), ([], ()))
        fields, _ = self.fields("goal", "- *Needs:* `MI-I1`, `P-G2` and P-C3")
        self.assertEqual(fields["Needs"].ids, ("MI-I1", "P-G2", "P-C3"))

    def test_mi_d43_created_and_source_have_a_form_and_the_free_fields_stay_free(self):
        for line in ("- *Created:* 17 Dec", "- *Created:* 2026-13-01", "- *Created:*", "- *Source:* github", "- *Source:*"):
            _, problems = self.fields("change", line)
            self.assertEqual(len(problems), 1, line)
        _, problems = self.fields("change", "- *Source:* github:dq/dq-design#12")
        self.assertEqual(problems, [])
        fields, problems = self.fields("goal", "- *Done when:* 1. a (3a) b; prose, with any text",
                                       "  continued here", "- *Outcome:* free text")
        self.assertEqual(problems, [])
        self.assertIn("continued here", fields["Done when"].text)

    def test_mi_d43_outcome_is_required_on_a_finished_file_only(self):
        from dq_design import change_grammar as cg

        def read(kind, status, outcome):
            letter = "C" if kind == "change" else "G"
            scope = "Scope: project " if kind == "change" else ""
            text = ["# P-%s5 T" % letter, "", "Summary: P-%s5 Status: %s %sDesc: d" % (letter, status, scope), "",
                    "- *Created:* 2026-12-17", "- *Outcome:*%s" % outcome]
            return cg.read_file(kind, text).problems
        for status in ("done", "rejected", "superseded; by P-C1"):
            self.assertEqual(len(read("change", status, "")), 1, status)
            self.assertEqual(read("change", status, " Done."), [], status)
        for status in ("open", "accepted", "deferred", "blocked; by PX-I1"):
            self.assertEqual(read("change", status, ""), [], status)
        for status in ("done", "dropped"):
            self.assertEqual(len(read("goal", status, "")), 1, status)
            self.assertEqual(read("goal", status, " Done."), [], status)
        for status in ("planned", "active"):
            self.assertEqual(read("goal", status, ""), [], status)

    def test_mi_d43_a_file_is_read_whole_and_a_summary_line_that_is_not_read_is_reported(self):
        from dq_design import change_grammar as cg
        ok = ["# P-C5 Title", "", "Summary: P-C5 Status: open Scope: project Desc: d", "",
              "- *Created:* 2026-12-17", "- *Spawned:*", "- *Outcome:*", "", "Body."]
        got = cg.read_file("change", ok)
        self.assertEqual((got.id, got.title, got.problems, got.summary_first), ("P-C5", "Title", [], True))
        self.assertEqual(got.summary.status, "open")
        late = ["# P-C5 Title", "", "Prose first.", "Summary: P-C5 Status: open Scope: project Desc: d"]
        got = cg.read_file("change", late)
        self.assertFalse(got.summary_first)
        self.assertIn("directly followed", got.problems[0].reasons[0])
        stray = ok + ["Summary: P-C5 Status: whatever Scope: project Desc: d"]
        got = cg.read_file("change", stray)
        self.assertEqual([p.line for p in got.problems], [10])
        self.assertEqual(got.summary.status, "open")  # the first line read stands
        got = cg.read_file("change", ["# P-C5", "Summary: P-C5 Status: open Scope: project Desc: d"])
        self.assertEqual(got.id, "P-C5")  # a heading with no title still registers its id
        self.assertEqual(len(got.problems), 1)
        self.assertIsNone(cg.read_file("change", ["no heading"]).id)

    def test_mi_d43_the_model_reads_a_change_and_a_goal_through_the_module(self):
        from dq_design import config as cfg_mod
        from dq_design.model.docs import parse_change, parse_goal
        tmp = tempfile.mkdtemp(prefix="dq-cg-")
        try:
            os.makedirs(os.path.join(tmp, "design", "changes", "2026"))
            os.makedirs(os.path.join(tmp, "design", "goals"))
            grammar = Grammar(cfg_mod.default_config(), tmp)
            c = os.path.join(tmp, "design", "changes", "2026", "P-C5-x.md")
            with open(c, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("# P-C5 Title\n\nSummary: P-C5 Status: blocked; by PX-I1 and PX-Q2 Scope: PX Desc: d\n\n"
                         "- *Created:* 2026-12-17\n- *Spawned:* MI-D43, CX-D33\n- *Outcome:*\n")
            got = parse_change(c, grammar)
            self.assertEqual((got["status"], got["by"], got["detail"], got["scope"], got["spawned"], got["problems"]),
                             ("blocked", ["PX-I1", "PX-Q2"], "PX-I1, PX-Q2", "PX", ["MI-D43", "CX-D33"], []))
            g = os.path.join(tmp, "design", "goals", "P-G1-x.md")
            with open(g, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("# P-G1 Title\n\nSummary: P-G1 Status: active Desc: d\n\n- *Created:* 2026-12-17\n"
                         "- *Needs:* `PX-I1`, P-G2\n- *Excludes:* PX-I2\n- *Done when:* all of it\n")
            got = parse_goal(g, grammar)
            self.assertEqual((got["status"], got["needs"], got["excludes"], got["done_when"], got["problems"]),
                             ("active", ["PX-I1", "P-G2"], ["PX-I2"], "all of it", []))
            with open(c, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("# P-C5 Title\n\nSummary: P-C5 Status: deferred until PX-Q2 Scope: PX Desc: d\n")
            got = parse_change(c, grammar)
            self.assertEqual((got["id"], got["status"], len(got["unreadable"]), len(got["problems"])),
                             ("P-C5", None, 1, 1))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ItemGrammarTests(unittest.TestCase):
    """MI-D44, MI-I24: the grammar module of the heading, the Summary line and the fields of an implementation item. One
    case per row of the probe of P-C93, and the clean cases."""

    PREFIX = "[A-Z]{2,3}"

    def read(self, line):
        from dq_design import item_grammar as ig
        return ig.read_summary(line, self.PREFIX)

    def bad(self, line, *fragments):
        from dq_design import item_grammar as ig
        got = self.read(line)
        self.assertIsInstance(got, ig.Malformed, line)
        text = " ".join(got.reasons)
        for f in fragments:
            self.assertIn(f, text, line)
        return got

    def fields(self, *lines):
        from dq_design import item_grammar as ig
        return ig.read_fields(list(lines), self.PREFIX)

    def test_mi_d44_the_clean_lines_are_read(self):
        from dq_design import item_grammar as ig
        for word in ("todo", "in progress", "done", "dropped"):
            got = self.read("Summary: PX-I3 Status: %s Blocked By: Desc: Something." % word)
            self.assertEqual((got.id, got.status, got.blocked_by, got.desc), ("PX-I3", word, (), "Something."))
        got = self.read("Summary: PX-I3 Status: blocked Blocked By: PX-I1, `PX-Q2` and P-C4 Desc: A: b.")
        self.assertEqual((got.status, got.blocked_by, got.desc), ("blocked", ("PX-I1", "PX-Q2", "P-C4"), "A: b."))
        self.assertEqual(self.read("Summary: PX-I3 Status: blocked Blocked By: PX, PY Desc: d").blocked_by, ("PX", "PY"))
        self.assertIsNone(self.read("Some other line"))
        self.assertEqual(ig.WORDS, ("todo", "blocked", "in progress", "done", "dropped"))  # TC-D81

    def test_mi_d44_the_status_is_one_of_the_five_words_and_bare(self):
        for status in ("blocked-ish", "done by bob", "in  progress", "wip", "", "in-progress"):
            self.bad("Summary: PX-I3 Status: %s Blocked By: Desc: d" % status, "not a status word")
        self.bad("Summary: PX-I3 Status: Done Blocked By: Desc: d", "lower case")

    def test_mi_d44_blocked_by_is_an_ids_list_empty_unless_blocked(self):
        self.bad("Summary: PX-I3 Status: blocked Blocked By: Desc: d", "names nothing")
        self.bad("Summary: PX-I3 Status: todo Blocked By: PX-I1 Desc: d", "empty unless")
        for text in ("PX-I1.", "PX-I1; PX-I2", "PX-I1,PX-I2", "waiting for PX-I1", "PX-I1 to PX-I3", "nothing", "PX-I1 (soon)"):
            self.bad("Summary: PX-I3 Status: blocked Blocked By: %s Desc: d" % text, "ids")

    def test_mi_d44_one_space_between_the_parts_and_a_desc_and_the_order(self):
        self.bad("Summary: PX-I3  Status: todo Blocked By: Desc: d", "one space")
        self.bad("Summary: PX-I3 Status: todo  Blocked By: Desc: d", "one space")
        self.bad("Summary: PX-I3 Status: todo Blocked By:  Desc: d", "one space")
        self.bad("Summary: PX-I3 Status: todo Blocked By: Desc:  d", "one space")
        self.bad("Summary: PX-I3 Status: todo Blocked By: Desc:", "`Desc:` is empty")
        self.bad("Summary: PX-I3 Blocked By: Status: todo Desc: d", "another order")
        self.bad("Summary: PX-I3 Status: todo Desc: d", "missing")
        self.bad("Summary: PX-I3 Status: todo Blocked by: Desc: d", "missing")
        self.bad("summary: PX-I3 Status: todo Blocked By: Desc: d", "write `Summary:`")
        self.bad("Summary: PX-C3 Status: todo Blocked By: Desc: d", "not the id of an implementation item")

    def test_mi_d44_every_reason_is_returned_together(self):
        got = self.bad("Summary: PX-I3  Status: wip Blocked By: PX-I1. Desc:")
        self.assertGreaterEqual(len(got.reasons), 3)
        self.assertTrue(all(r.startswith("MI-D44 (") for r in got.reasons))
        self.assertEqual(got.id, "PX-I3")

    def test_mi_d44_the_heading_is_one_space_each_side_and_has_a_title(self):
        from dq_design import item_grammar as ig
        self.assertEqual(ig.read_heading("### PX-I3 A title", self.PREFIX), ig.Heading("PX-I3", "A title"))
        for line, fragment in (("### PX-I3", "no title"), ("### PX-I3   ", "no title"), ("###  PX-I3 T", "one space"),
                               ("### PX-I3  T", "one space"), ("###PX-I3 T", "one space")):
            got = ig.read_heading(line, self.PREFIX)
            self.assertIsInstance(got, ig.Malformed, line)
            self.assertEqual(got.id, "PX-I3")
            self.assertIn(fragment, got.reasons[0])
        self.assertIsNone(ig.read_heading("## PX-I3 T", self.PREFIX))
        self.assertIsNone(ig.read_heading("#### PX-I3 T", self.PREFIX))
        self.assertIsNone(ig.read_heading("### Not an id", self.PREFIX))

    def test_mi_d44_the_fields_are_closed_by_name_and_once(self):
        lines = ["- *%s:* x" % n for n in ("Covers", "Deliverables", "Done when", "Implementation Item Dependencies",
                                          "Builds On", "Evidence", "Known gaps", "Manual")]
        lines[0] = "- *Covers:* `PX-D1`"
        lines[3] = "- *Implementation Item Dependencies:* PX-I1"
        lines[4] = "- *Builds On:* PX-D2"
        fields, problems = self.fields(*lines)
        self.assertEqual(problems, [])
        self.assertEqual(len(fields), 8)
        for name in ("Dropped", "Seam change", "Status"):
            _, problems = self.fields("- *%s:* x" % name)
            self.assertIn("not a field of an item", problems[0].reasons[0])
        _, problems = self.fields("- *Evidence:* a", "- *Evidence:* b")
        self.assertIn("written twice", problems[0].reasons[0])
        _, problems = self.fields("- *evidence:* a")
        self.assertIn("write `Evidence`", problems[0].reasons[0])

    def test_mi_d44_a_bullet_that_looks_like_a_field_and_is_not_one_is_found(self):
        for line in ("- *Covers*: `PX-D1`", "* *Covers:* `PX-D1`", "- *Evidence:*x", "- *Evidence:*  x", "- _Evidence:_ x"):
            fields, problems = self.fields(line)
            self.assertEqual(len(problems), 1, line)
            self.assertEqual(dict(fields), {}, line)
        # Emphasis in prose, a bold lead-in, a nested bullet and a fence are not fields.
        _, problems = self.fields("- *emphasised* text", "- **Note:** text", "- plain", "  - *Mood:* nested",
                                  "```", "- *Mood*: x", "```")
        self.assertEqual(problems, [])

    def test_mi_d44_the_ids_fields_hold_ids_only(self):
        for name in ("Implementation Item Dependencies", "Builds On"):
            for text in ("PX-I1 to PX-I5", "the parser", "none", "nothing", "PX-I1.", "PX-I1; PX-I2", "PX-I1,PX-I2",
                         "PX-I1 (and more)"):
                _, problems = self.fields("- *%s:* %s" % (name, text))
                self.assertEqual(len(problems), 1, text)
                self.assertIn("ids only", problems[0].reasons[0])
            fields, problems = self.fields("- *%s:*" % name)
            self.assertEqual((problems, fields[name].ids), ([], ()))
        fields, _ = self.fields("- *Builds On:* `PX-I1`, `P-G2` and P-C3, PX-D4")
        self.assertEqual(fields["Builds On"].ids, ("PX-I1", "P-G2", "P-C3", "PX-D4"))
        fields, problems = self.fields("- *Implementation Item Dependencies:* PX-I1,", "  PX-I2")  # a continuation is joined
        self.assertEqual((problems, fields["Implementation Item Dependencies"].ids), ([], ("PX-I1", "PX-I2")))

    def test_mi_d44_covers_takes_decision_ids_each_with_one_balanced_parenthetical(self):
        fields, problems = self.fields("- *Covers:* `PX-D1` (a plan, with (nested) text; anything), `PX-D2` and PX-D3 (x)")
        self.assertEqual(problems, [])
        self.assertEqual(fields["Covers"].ids, ("PX-D1", "PX-D2", "PX-D3"))
        fields, problems = self.fields("- *Covers:* `PX-D1` (a long note that", "  goes on), `PX-D2`")  # joined lines
        self.assertEqual((problems, fields["Covers"].ids), ([], ("PX-D1", "PX-D2")))
        for text in ("`PX-D1` (unbalanced", "`PX-D1` (a) (b)", "`PX-D1` (a).", "`PX-D1`.", "`PX-I1`", "`PX-D1` prose",
                     "none", "`PX-D1` to `PX-D3`", "`PX-D1` (a)(b)", "`PX-D1`, "):
            _, problems = self.fields("- *Covers:* %s" % text)
            self.assertEqual(len(problems), 1, text)
            self.assertIn("`Covers:` holds decision ids", problems[0].reasons[0])
        # An id inside the parenthetical is a note, not a covered decision.
        fields, _ = self.fields("- *Covers:* `PX-D1` (see PX-D9)")
        self.assertEqual(fields["Covers"].ids, ("PX-D1",))

    def test_mi_d47_covers_none_with_a_reason_is_read_and_the_other_forms_are_not(self):
        for text in ("none (a cleanup)", "none (a cleanup (of the layout), twice)"):
            fields, problems = self.fields("- *Covers:* %s" % text)
            self.assertEqual((problems, fields["Covers"].ids), ([], ()), text)
        for text in ("none", "nothing", "none ()", "none (  )", "none (a) b", "none (a)(b)", "none (unbalanced", "none(a)",
                     "None (a)", "`PX-D1`, none (a)", "none (a), `PX-D1`", "none: why", "none (a)."):
            _, problems = self.fields("- *Covers:* %s" % text)
            self.assertEqual(len(problems), 1, text)
            self.assertIn("`Covers:` holds decision ids", problems[0].reasons[0])

    def test_mi_d44_free_text_fields_keep_their_text_and_nested_bullets(self):
        fields, problems = self.fields("- *Deliverables:*", "  - Code: `a.py`", "  - Manual: none: why",
                                       "- *Done when:*", "  - it works: yes (really)", "- *Known gaps:* one [tracked: P-C1]")
        self.assertEqual(problems, [])
        self.assertIn("Code: `a.py`", fields["Deliverables"].text)
        self.assertIn("it works", fields["Done when"].text)

    def test_mi_d44_a_summary_line_outside_an_item_or_not_directly_under_its_heading_is_reported(self):
        from dq_design import item_grammar as ig
        text = ["# T", "", "Summary: PX-I9 Status: todo Blocked By: Desc: stray", "", "## Items", "",
                "### PX-I1 One", "", "Intro line.", "Summary: PX-I1 Status: todo Blocked By: Desc: d", "",
                "### PX-I2 Two", "", "Summary: PX-I2 Status: todo Blocked By: Desc: d",
                "Summary: PX-I2 Status: todo Blocked By: Desc: again", "", "## Coverage", "",
                "Summary: PX-I3 Status: todo Blocked By: Desc: after"]
        read = ig.read_file(text, self.PREFIX)
        self.assertEqual([s.line for s in read.strays], [3, 19])
        self.assertTrue(all("outside every item" in s.reasons[0] for s in read.strays))
        one, two = read.items
        self.assertFalse(one.summary_first)
        self.assertTrue(any("not directly followed" in r for p in one.problems for r in p.reasons))
        self.assertEqual(len(two.summaries), 2)
        self.assertTrue(two.summary_first)
        self.assertEqual(two.summary.id, "PX-I2")

    def test_mi_d44_a_clean_file_is_read_with_no_problem(self):
        from dq_design import item_grammar as ig
        text = ["### PX-I1 One", "", "Summary: PX-I1 Status: blocked Blocked By: PX-I2 Desc: d", "",
                "- *Covers:* `PX-D1` (why)", "- *Deliverables:*", "  - Code: `x`", "- *Done when:*", "  - ok",
                "- *Implementation Item Dependencies:*", "- *Evidence:*", ""]
        read = ig.read_file(text, self.PREFIX)
        self.assertEqual((read.strays, read.items[0].problems), ([], []))
        self.assertEqual(read.items[0].summary.blocked_by, ("PX-I2",))

    def test_mi_d44_the_module_imports_nothing_of_the_model(self):
        with open(os.path.join(SRC, "dq_design", "item_grammar.py"), encoding="utf-8") as fh:
            imports = [l for l in fh.read().splitlines() if re.match(r"^(from|import) ", l)]
        self.assertEqual(sorted(imports), ["from collections import OrderedDict", "from dataclasses import dataclass, field",
                                           "import re"])


class TcD107Tests(unittest.TestCase):
    """TC-I103: a superseded decision prints as its first line only unless `--history` is given (TC-D107)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-tcd107-")
        cls.base = os.path.join(cls.tmp, "base", "repo")
        build_base(cls.base)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, edits)
        return root

    LIVE = [(DES, D3_FIRST, D3_LIVE + "\n" + D3_BODY)]
    ARCHIVED = [(DES, D3_FIRST, D3_STUB), (ARCHIVE, None, D3_ENTRY)]
    COVERED = [(IMPL, "- *Covers:* `PX-D1`\n", "- *Covers:* `PX-D1`, `PX-D3`\n")]

    def show(self, edits, *args):
        root = self.case(edits)
        return cli(root, "show", "--root", root, *args)

    def test_tc_d107_the_default_prints_one_line_for_a_superseded_decision_archived_or_not(self):
        for edits, line in ((self.LIVE, "- " + D3_LIVE), (self.ARCHIVED, "- " + D3_STUB)):
            r = self.show(edits, "PX-D3", "--no-follow")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.splitlines()[1:], [line])
            self.assertNotIn("documented in the manual", r.stdout)

    def test_tc_d107_history_prints_the_whole_text_from_either_place(self):
        for edits in (self.LIVE, self.ARCHIVED):
            r = self.show(edits, "PX-D3", "--no-follow", "--history")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.splitlines()[1:], ["- " + D3_LIVE, D3_BODY])

    def test_tc_d107_the_archived_default_does_not_read_archive_md(self):
        r = self.show(self.ARCHIVED, "PX-D3", "--no-follow")
        self.assertIn("design/platform/example/design.md:", r.stdout.splitlines()[0])
        r = self.show(self.ARCHIVED, "PX-D3", "--no-follow", "--history")
        self.assertIn("archive.md:", r.stdout.splitlines()[0])

    def test_tc_d109_a_hidden_decision_reached_by_following_prints_one_line_and_its_successor_follows(self):
        r = self.show(self.ARCHIVED + self.COVERED, "PX-I1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("== PX-D3 (decision, superseded; by PX-D1);", r.stdout)
        self.assertIn("covered by PX-I1 ==", r.stdout)
        self.assertIn("- " + D3_STUB, r.stdout)
        self.assertNotIn(D3_BODY.strip(), r.stdout)
        r = self.show(self.ARCHIVED + self.COVERED, "PX-I1", "--history")
        self.assertIn(D3_BODY.strip(), r.stdout)
        r = self.show(self.ARCHIVED + self.COVERED, "PX-I1", "--no-follow")
        self.assertNotIn("== PX-D3", r.stdout)

    def test_tc_d109_a_chain_through_two_superseded_decisions_reaches_the_live_one(self):
        # PX-D3 superseded by PX-D2, PX-D2 superseded by PX-D1 (live); the item covers PX-D3
        chain = [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(superseded; by PX-D2)*"),
                 (DES, "**PX-D2** *(approved)* The service stops cleanly.",
                  "**PX-D2** *(superseded; by PX-D1)* The service stops cleanly.\n  Second line.")]
        root = self.case(self.COVERED + chain)
        r = cli(root, "show", "--root", root, "PX-I1")
        self.assertEqual(r.returncode, 0, r.stderr)
        heads = [ln.split(" (")[0][3:] for ln in r.stdout.splitlines() if ln.startswith("== ")]
        self.assertEqual(heads, ["PX-I1", "PX-D1", "PX-D3", "PX-D2"])
        self.assertIn("supersedes PX-D3 ==", r.stdout)
        self.assertNotIn("Second line.", r.stdout)
        r = cli(root, "show", "--root", root, "PX-D3", "--history")
        heads = [ln.split(" (")[0][3:] for ln in r.stdout.splitlines() if ln.startswith("== ")]
        self.assertEqual(heads, ["PX-D3", "PX-D2", "PX-D1"])
        self.assertIn("Second line.", r.stdout)

    def test_tc_d109_a_cycle_of_superseded_decisions_stops_where_it_comes_back(self):
        cycle = [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(superseded; by PX-D2)*"),
                 (DES, "**PX-D2** *(approved)*", "**PX-D2** *(superseded; by PX-D3)*")]
        root = self.case(cycle)
        r = cli(root, "show", "--root", root, "PX-D3")
        heads = [ln.split(" (")[0][3:] for ln in r.stdout.splitlines() if ln.startswith("== ")]
        self.assertEqual(heads, ["PX-D3", "PX-D2"])

    def test_tc_d107_the_json_form_follows_the_same_rule(self):
        import json
        r = self.show(self.ARCHIVED, "PX-D3", "--no-follow", "--json")
        self.assertEqual(json.loads(r.stdout)["items"][0]["text"], "- " + D3_STUB)
        r = self.show(self.ARCHIVED, "PX-D3", "--no-follow", "--json", "--history")
        self.assertEqual(json.loads(r.stdout)["items"][0]["text"], "- " + D3_LIVE + "\n" + D3_BODY)

    def test_tc_d107_every_view_of_ready_takes_the_flag_and_a_command_with_no_decision_text_does_not(self):
        root = self.case(self.ARCHIVED)
        for extra in ((), ("--ai",), ("--json",), ("--next", "--ai"), ("--blocked",), ("--waiting",)):
            r = cli(root, "ready", "--root", root, "--history", *extra)
            self.assertEqual(r.returncode, 0, (extra, r.stderr))
            self.assertNotIn("documented in the manual", r.stdout)
            plain = cli(root, "ready", "--root", root, *extra)
            self.assertEqual(r.stdout, plain.stdout)
        for command in ("check", "claim", "release"):
            r = cli(root, command, "--root", root, "--history", "PX-I1")
            self.assertEqual(r.returncode, 2, command)
            self.assertIn("unrecognized arguments: --history", r.stderr)


RATIONALE = "design/platform/example/rationale/PX-D3.md"
D3_RATIONALE = "- **PX-D3** *(approved; rationale)* A flag is spelled `--quiet`.\n" + D3_BODY


class MiD52Tests(unittest.TestCase):
    """MI-I30: the tag takes the `rationale` clause, the model records `rationale/<id>.md` for it and registers the
    folder without counting it, and the approval guard allows adding or removing the clause (MI-D52, MI-D53)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-mid52-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, at_head, in_tree=()):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, at_head)
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        apply(root, in_tree)
        return root

    def model(self, edits=()):
        from dq_design.model.build import build
        root = self.case(edits)
        return build(Grammar(config.default_config(), root), git_age=False), root

    WITH = [(DES, "- " + D3_FIRST, "- **PX-D3** *(proposed; rationale)* A flag is spelled `--quiet`."),
            (RATIONALE, None, "# PX-D3\n\nWhy.\n")]

    def test_mi_d52_the_clause_is_accepted_with_other_clauses(self):
        for tag in ("approved; rationale", "approved; modifies PX-D1; rationale", "superseded; by PX-D1; rationale",
                    "approved; rationale; modified by PX-D2"):
            read = tag_grammar_mod.read_item_line("- **PX-D3** *(%s)* Text." % tag)
            self.assertIsInstance(read, tag_grammar_mod.ItemTag, tag)
            self.assertIn("rationale", read.clauses)

    def test_mi_d52_the_clause_takes_no_detail_and_only_a_decision_takes_it(self):
        for line in ("- **PX-D3** *(approved; rationale yes)* Text.", "- **PX-Q1** *(todo; rationale)* Text.",
                     "- **PX-D3** *(approved; rationale; rationale)* Text."):
            self.assertNotIsInstance(tag_grammar_mod.read_item_line(line), tag_grammar_mod.ItemTag, line)

    def test_mi_d52_a_decision_that_says_rationale_has_its_file_in_the_model_and_no_file_means_no_entry(self):
        m, _ = self.model(self.WITH)
        self.assertEqual(m["problems"], [])
        self.assertEqual(m["rationale"], {"PX-D3": RATIONALE})
        self.assertTrue(m["tags"]["PX-D3"]["rationale"])
        m, _ = self.model([self.WITH[0]])  # the clause, no file
        self.assertEqual(m["rationale"], {})
        m, _ = self.model([self.WITH[1]])  # a file, no clause
        self.assertEqual(m["rationale"], {})
        self.assertEqual(m["rationale_files"], [RATIONALE])

    def test_mi_d52_the_folder_is_registered_and_not_counted_and_holds_no_definition(self):
        before, _ = self.model()
        text = "# PX-D3\n\n- **PX-D9** *(proposed)* A line that looks like a definition.\n"
        after, _ = self.model([self.WITH[0], (RATIONALE, None, text)])
        self.assertEqual(after["rationale_files"], [RATIONALE])
        self.assertEqual(before["root"], after["root"])
        self.assertNotIn("PX-D9", after["seen"])
        subs = {s["prefix"]: s for layer in after["layers"] for s in layer["subsystems"]}
        self.assertIn(RATIONALE, subs["PX"]["files"])

    def test_mi_d52_archive_leaves_the_rationale_file_in_place(self):
        head = [(DES, "- " + D3_FIRST, D3_HEAD.replace("(approved)", "(approved; rationale)")), self.WITH[1]]
        root = self.case(head, [(DES, "*(approved; rationale)*", "*(superseded; by PX-D1; rationale)*")])
        r = sh(root, PY, "-m", "dq_design", "archive", "--root", root, env=PKG_ENV)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(root, RATIONALE)))
        self.assertTrue(os.path.exists(os.path.join(root, ARCHIVE)))
        from dq_design.model.build import build
        m = build(Grammar(config.default_config(), root), git_age=False)
        self.assertEqual(m["rationale"], {"PX-D3": RATIONALE})

    def test_mi_d53_adding_or_removing_the_clause_on_an_approved_decision_passes_the_guard(self):
        guard = {"approved-text-changed", "approved-removed", "approved-reopened"}
        _, kinds, messages, _, _ = run(self.case(
            [(DES, "- " + D3_FIRST, D3_HEAD)], [(DES, D3_HEAD, D3_RATIONALE), (RATIONALE, None, "# PX-D3\n")]))
        self.assertEqual(kinds & guard, set(), messages)
        _, kinds, messages, _, _ = run(self.case(
            [(DES, "- " + D3_FIRST, D3_RATIONALE), (RATIONALE, None, "# PX-D3\n")], [(DES, D3_RATIONALE, D3_HEAD)]))
        self.assertEqual(kinds & guard, set(), messages)

    def test_mi_d53_any_other_edit_of_an_approved_decision_is_still_refused(self):
        _, kinds, messages, _, _ = run(self.case(
            [(DES, "- " + D3_FIRST, D3_HEAD)], [(DES, D3_HEAD, D3_RATIONALE.replace("quiet", "quiet."))]))
        self.assertIn("approved-text-changed", kinds, messages)
        _, kinds, messages, _, _ = run(self.case(
            [(DES, "- " + D3_FIRST, D3_HEAD)], [(DES, D3_HEAD, D3_RATIONALE.replace("approved;", "approved; revised 2026-01-01;"))]))
        self.assertIn("approved-text-changed", kinds, messages)
        _, kinds, messages, _, _ = run(self.case(
            [(DES, "- " + D3_FIRST, D3_RATIONALE)], [(DES, D3_RATIONALE, D3_RATIONALE.replace("approved", "proposed"))]))
        self.assertIn("approved-reopened", kinds, messages)


class CxI41Tests(unittest.TestCase):
    """CX-I41: `title-missing`, `title-too-long` and the length limit counted after the title (CX-D52, CX-D53). Each case
    is a throwaway fixture repo; the fixture records are untitled, so the cases switch the group on themselves."""

    ON = ("dq-design.toml", None, "schema = 1\n[checks]\ntitles = true\n")
    FIRST = "- " + D3_FIRST

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-cxi41-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def case(self, edits=()):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, list(edits))
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        return root

    def check(self, edits=()):
        return run(self.case(edits))[2]

    def of(self, messages, kind):
        return [m for m in messages if m.startswith(kind + ":")]

    def titled(self, title_chars):
        """PX-D3 with a bold title of `title_chars` characters, the full stop included."""
        return (DES, self.FIRST, "- **PX-D3** *(proposed)* **" + "t" * (title_chars - 1) + ".** A flag is spelled `--quiet`.")

    def test_cx_d52_an_untitled_record_is_reported_with_a_message_that_names_the_fix(self):
        messages = self.check([self.ON])
        found = self.of(messages, "title-missing")
        self.assertTrue([m for m in found if "PX-D3" in m], messages)
        self.assertIn("bold lead-in", found[0])
        self.assertIn("full stop", found[0])
        self.assertTrue([m for m in found if "PX-Q" in m or "PX-R" in m], messages)  # questions and research topics too

    def test_cx_d52_a_titled_record_is_not_reported(self):
        messages = self.check([self.ON, self.titled(20)])
        self.assertEqual([m for m in self.of(messages, "title-missing") if "PX-D3" in m], [], messages)

    def test_cx_d52_a_title_of_80_characters_is_fine_and_one_of_81_is_too_long(self):
        messages = self.check([self.ON, self.titled(80)])
        self.assertEqual(self.of(messages, "title-too-long"), [], messages)
        found = self.of(self.check([self.ON, self.titled(81)]), "title-too-long")
        self.assertEqual(len(found), 1, found)
        self.assertIn("PX-D3", found[0])
        self.assertIn("81", found[0])
        self.assertIn("shorten", found[0])

    def test_cx_d52_a_superseded_stub_is_not_over_the_limit_because_of_its_stub_words(self):
        stub = (DES, self.FIRST, "- **PX-D3** *(superseded; by PX-D1)* **" + "t" * 70 + ".** Archived: see archive.md.")
        messages = self.check([self.ON, stub])
        self.assertEqual(self.of(messages, "title-too-long"), [], messages)
        self.assertEqual([m for m in self.of(messages, "title-missing") if "PX-D3" in m], [], messages)

    def test_cx_d52_the_length_limit_is_counted_after_the_title(self):
        body = ("w" * 9 + " ") * 139 + "w" * 9  # 1399 characters
        plain = (DES, self.FIRST, "- **PX-D3** *(proposed)* " + body + "xx")  # 1401: over the limit
        self.assertEqual(len(self.of(self.check([self.ON, plain]), "decision-too-long")), 1)
        title = "**" + "t" * 59 + ".**"
        titled = (DES, self.FIRST, "- **PX-D3** *(proposed)* " + title + " " + body + "x")  # 1400 after the title
        messages = self.check([self.ON, titled])
        self.assertEqual(self.of(messages, "decision-too-long"), [], messages)
        over = (DES, self.FIRST, "- **PX-D3** *(proposed)* " + title + " " + body + "xx")  # 1401 after the title
        self.assertEqual(len(self.of(self.check([self.ON, over]), "decision-too-long")), 1)

    def test_cx_d53_the_group_is_on_by_default_and_a_project_switches_it_off(self):
        root = self.case()
        os.remove(os.path.join(root, "dq-design.toml"))  # no setting at all: the default
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "no toml")
        messages = run(root)[2]
        self.assertTrue(self.of(messages, "title-missing"), messages)
        off = self.check([("dq-design.toml", None, "schema = 1\n[checks]\ntitles = false\n")])
        self.assertEqual(self.of(off, "title-missing") + self.of(off, "title-too-long"), [], off)

    def test_cx_d52_an_item_a_goal_and_a_change_get_no_title_finding(self):
        messages = self.check([self.ON])
        for m in self.of(messages, "title-missing"):
            self.assertRegex(m, r"^title-missing: [A-Z]{2}-[DQR]\d+ ", m)


class CxI40Tests(unittest.TestCase):
    """CX-I40: `rationale-orphan`, `rationale-missing`, `decision-too-long`, `decision-multiple-lists`, and a rationale
    file left alone by `cites-superseded` and `consolidate` (CX-D48 to CX-D51). Each case is a throwaway fixture repo."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-cxi40-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    FIRST = "- " + D3_FIRST
    RAT1 = "design/platform/example/rationale/PX-D1.md"
    RAT3 = "design/platform/example/rationale/PX-D3.md"
    TAG1 = (DES, "**PX-D1** *(approved)*", "**PX-D1** *(approved; rationale)*")
    TAG3 = (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(proposed; rationale)*")

    def case(self, edits=()):
        type(self).n += 1
        top = os.path.join(self.tmp, "case%d" % self.n)
        shutil.copytree(os.path.join(self.tmp, "base"), top)
        root = os.path.join(top, "repo")
        apply(root, list(edits))
        git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", "head")
        return root

    def check(self, edits=(), *args):
        _, kinds, messages, _, _ = run(self.case(edits), *args)
        return kinds, messages

    def of(self, messages, kind):
        return [m for m in messages if m.startswith(kind + ":")]

    def long_edit(self, chars, ident="PX-D3", wrapped=False, blanks=False):
        """The PX-D3 decision with a body of `chars` characters, on one line or wrapped (CX-D49 (1))."""
        words = ["w" * 9] * (chars // 10)
        body = " ".join(words)
        body += "x" * (chars - len(body))
        assert len(body) == chars
        if not wrapped:
            return (DES, self.FIRST, "- **PX-D3** *(proposed)* " + body)
        sep = "\n\n  " if blanks else "\n  "
        return (DES, self.FIRST, "- **PX-D3** *(proposed)* " + body.replace(" ", sep))

    # ---- CX-D48: the two rationale checks
    def test_cx_d48_a_clean_pair_and_a_project_with_no_folder_and_no_clause_report_nothing(self):
        kinds, messages = self.check([])
        self.assertEqual(kinds & {"rationale-orphan", "rationale-missing"}, set(), messages)
        kinds, messages = self.check([self.TAG3, (self.RAT3, None, "# PX-D3\n\nWhy.\n")])
        self.assertEqual(kinds & {"rationale-orphan", "rationale-missing"}, set(), messages)

    def test_cx_d48_a_file_whose_name_is_no_decision_is_an_orphan_and_the_message_names_the_fix(self):
        stray = "design/platform/example/rationale/notes.md"
        _, messages = self.check([(stray, None, "# Notes\n")])
        found = self.of(messages, "rationale-orphan")
        self.assertEqual(len(found), 1, messages)
        self.assertIn(stray, found[0])
        self.assertIn("git mv", found[0])
        _, messages = self.check([(stray.replace("notes", "PX-D77"), None, "# x\n")])
        self.assertEqual(len(self.of(messages, "rationale-orphan")), 1, messages)  # an id that does not exist

    def test_cx_d48_a_file_of_a_decision_without_the_clause_is_an_orphan_and_the_message_says_to_add_it(self):
        _, messages = self.check([(self.RAT3, None, "# PX-D3\n\nWhy.\n")])
        found = self.of(messages, "rationale-orphan")
        self.assertEqual(len(found), 1, messages)
        self.assertIn("PX-D3", found[0])
        self.assertIn("add the clause 'rationale'", found[0])
        self.assertEqual(self.of(messages, "rationale-missing"), [], messages)

    def test_cx_d48_a_file_in_the_folder_of_another_subsystem_is_an_orphan_with_the_git_mv_target(self):
        other = "design/platform/other/rationale/PX-D3.md"
        _, messages = self.check([self.TAG3, (other, None, "# PX-D3\n")])
        found = self.of(messages, "rationale-orphan")
        self.assertEqual(len(found), 1, messages)
        self.assertIn("git mv", found[0])
        self.assertIn(self.RAT3, found[0])
        self.assertEqual(len(self.of(messages, "rationale-missing")), 1, messages)  # PX-D3 still has no file of its own

    def test_cx_d48_a_clause_without_a_file_is_missing_and_the_message_names_the_file_to_write(self):
        _, messages = self.check([self.TAG3])
        found = self.of(messages, "rationale-missing")
        self.assertEqual(len(found), 1, messages)
        self.assertIn("PX-D3", found[0])
        self.assertIn(self.RAT3, found[0])
        self.assertEqual(self.of(messages, "rationale-orphan"), [], messages)

    def test_cx_d48_the_group_switches_both_kinds_off(self):
        edits = [self.TAG3, (self.RAT1, None, "# PX-D1\n"), ("dq-design.toml", None, "schema = 1\n[ids]\nenabled = false\n[checks]\nrationale = false\n")]
        kinds, messages = self.check(edits)
        self.assertEqual(kinds & {"rationale-orphan", "rationale-missing"}, set(), messages)

    # ---- CX-D49: decision-too-long
    def test_cx_d49_a_decision_over_the_limit_is_reported_with_and_without_a_file_and_the_message_names_the_fix(self):
        _, messages = self.check([self.long_edit(1401)])
        found = self.of(messages, "decision-too-long")
        self.assertEqual(len(found), 1, messages)
        self.assertIn("PX-D3", found[0])
        self.assertIn("rationale/PX-D3.md", found[0])
        long_tagged = (DES, self.FIRST, self.long_edit(1401)[2].replace("(proposed)", "(proposed; rationale)"))
        _, messages = self.check([long_tagged, (self.RAT3, None, "# PX-D3\n")])
        self.assertEqual(len(self.of(messages, "decision-too-long")), 1, messages)  # a file does not excuse it
        _, messages = self.check([self.long_edit(1400)])
        self.assertEqual(self.of(messages, "decision-too-long"), [], messages)  # at the limit is fine

    def test_cx_d49_a_long_line_and_the_same_text_wrapped_count_alike_and_blank_lines_add_nothing(self):
        for kwargs in ({}, {"wrapped": True}, {"wrapped": True, "blanks": True}):
            _, messages = self.check([self.long_edit(1400, **kwargs)])
            self.assertEqual(self.of(messages, "decision-too-long"), [], (kwargs, messages))
            _, messages = self.check([self.long_edit(1401, **kwargs)])
            self.assertEqual(len(self.of(messages, "decision-too-long")), 1, (kwargs, messages))

    def test_cx_d49_an_approved_decision_is_counted_and_a_superseded_stub_never_fires(self):
        long_approved = self.long_edit(1500)
        long_approved = (DES, self.FIRST, long_approved[2].replace("(proposed)", "(approved)"))
        _, messages = self.check([long_approved])
        self.assertEqual(len(self.of(messages, "decision-too-long")), 1, messages)
        stub = (DES, self.FIRST, "- **PX-D3** *(superseded; by PX-D1)* " + "stub " * 400)
        _, messages = self.check([stub])
        self.assertEqual(self.of(messages, "decision-too-long"), [], messages)

    def test_cx_d49_the_setting_changes_the_limit_and_is_validated(self):
        toml = "schema = 1\n[ids]\nenabled = false\n[checks]\ndecision_max_chars = 20\n"
        _, messages = self.check([("dq-design.toml", None, toml)])
        self.assertTrue([m for m in self.of(messages, "decision-too-long") if "PX-D1" in m], messages)
        self.assertEqual(self.of(self.check([("dq-design.toml", None, toml.replace("20", "5000"))])[1], "decision-too-long"), [])
        root = self.case([("dq-design.toml", None, toml.replace("20", "0"))])
        r = sh(root, PY, "-m", "dq_design", "check", "--root", root, env=PKG_ENV)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("decision_max_chars", r.stderr + r.stdout)

    def test_cx_d49_a_new_long_decision_fails_and_a_baselined_one_stays_known(self):
        root = self.case([self.long_edit(1500)])
        rc, _, _, _, err = run(root, "--markdown", "--strict")
        self.assertEqual(rc, 1, err)  # new: not in the baseline
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        rc, _, _, _, err = run(root, "--markdown", "--strict")
        self.assertEqual(rc, 0, err)
        apply(root, [(DES, self.long_edit(1500)[2], self.long_edit(1600)[2])])  # grows: still the same entry
        self.assertEqual(run(root, "--markdown", "--strict")[0], 0)
        apply(root, [(DES, self.long_edit(1600)[2], self.FIRST)])  # trimmed: reported as fixed until the baseline shrinks
        rc, _, _, _, err = run(root, "--markdown", "--strict")
        self.assertEqual(rc, 1)
        self.assertIn("baseline-fixed", err)

    # ---- CX-D50: decision-multiple-lists
    LIST1 = "\n  1. First.\n  2. Second."

    def lists(self, text):
        return self.of(self.check([(DES, self.FIRST, "- **PX-D3** *(proposed)* A flag." + text)])[1], "decision-multiple-lists")

    def test_cx_d50_no_list_and_one_list_are_fine_and_two_lists_are_reported_with_the_fix(self):
        self.assertEqual(self.lists(""), [])
        self.assertEqual(self.lists(self.LIST1), [])
        found = self.lists(self.LIST1 + "\n  Then more.\n  1. Again.\n  2. Twice.")
        self.assertEqual(len(found), 1, found)
        self.assertIn("PX-D3", found[0])
        self.assertIn("merge the points into one list", found[0])

    def test_cx_d50_a_list_nested_in_an_item_counts_as_a_second_list(self):
        self.assertEqual(len(self.lists(self.LIST1 + "\n     1. Nested.")), 1)

    def test_cx_d50_a_list_starting_at_two_and_a_mid_line_one_are_not_counted(self):
        self.assertEqual(self.lists(self.LIST1 + "\n  2. Other.\n  3. Items.\n  See item 1. of the manual."), [])
        self.assertEqual(self.lists(self.LIST1 + "\n  Mentions 1. and then 1. again."), [])

    def test_cx_d50_a_superseded_stub_never_fires(self):
        stub = "- **PX-D3** *(superseded; by PX-D1)* Archived." + self.LIST1 + "\n  1. Again."
        _, messages = self.check([(DES, self.FIRST, stub)])
        self.assertEqual(self.of(messages, "decision-multiple-lists"), [], messages)

    # ---- CX-D51: a rationale file is exempt from cites-superseded and left alone by consolidate
    def test_cx_d51_a_rationale_file_citing_a_superseded_decision_is_not_reported_but_a_design_md_is(self):
        gone = (DES, self.FIRST, "- **PX-D3** *(superseded; by PX-D1)* Archived: see archive.md.")
        archive = (ARCHIVE, None, "# Archive\n\n## PX-D3\n\n- " + D3_LIVE + "\n")
        base = [gone, archive, self.TAG1, (self.RAT1, None, "# PX-D1\n\nChosen over the flag of PX-D3.\n")]
        _, messages = self.check(base)
        self.assertEqual([m for m in self.of(messages, "cites-superseded") if "rationale/" in m], [], messages)
        _, messages = self.check(base + [(DES, "The service stops cleanly.", "The service stops cleanly, like PX-D3 says.")])
        found = [m for m in self.of(messages, "cites-superseded") if "/design.md:" in m]
        self.assertEqual(len(found), 1, messages)

    def test_cx_d51_consolidate_leaves_a_rationale_file_alone(self):
        rat = "design/platform/example/rationale/PX-D6.md"
        text = "# PX-D6\n\nThe flag of PX-D3 was chosen because of the old tools.\n"
        tree = list(TcD110Tests.TREE) + [(rat, None, text)]
        tree.append((DES, "supersedes PX-D3)*", "supersedes PX-D3; rationale)*"))
        root = self.case(TcD110Tests.HEAD)
        apply(root, tree)
        env = dict({k: v for k, v in os.environ.items() if k != "DQ_DESIGN_ALLOW_APPROVED_EDIT"}, **PKG_ENV)
        self.assertEqual(sh(root, PY, "-m", "dq_design", "archive", "--root", root, env=env).returncode, 0)
        r = sh(root, PY, "-m", "dq_design", "consolidate", "PX-D6", "--root", root, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(root, rat), encoding="utf-8", newline="") as fh:
            self.assertEqual(fh.read(), text)
        self.assertNotIn("rationale/", r.stdout)


class TcD117Tests(unittest.TestCase):
    """TC-I117: `show` prints the rationale pointer line and, with `--rationale`, the file (TC-D117); the guide, the stub
    and the references carry the rules of a short decision as TC-D118 says."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dq-tcd117-")
        build_base(os.path.join(cls.tmp, "base", "repo"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    ROOT = os.path.dirname(SRC)
    CLAUSE = (DES, "- " + D3_FIRST, "- **PX-D3** *(proposed; rationale)* A flag is spelled `--quiet`.")
    FILE = (RATIONALE, None, "# PX-D3\n\nWhy the flag is spelled so.\n")
    POINTER = "Rationale: " + RATIONALE

    def case(self, edits):
        type(self).n += 1
        root = os.path.join(self.tmp, "case%d" % self.n, "repo")
        shutil.copytree(os.path.join(self.tmp, "base"), os.path.dirname(root))
        apply(root, list(edits))
        return root

    def show(self, edits, *args):
        root = self.case(edits)
        return cli(root, "show", "--root", root, "PX-D3", "--no-follow", *args)

    def read(self, *parts):
        with open(os.path.join(self.ROOT, *parts), encoding="utf-8") as fh:
            return fh.read()

    def test_tc_d117_show_prints_the_pointer_line_with_the_path_from_the_root_and_not_the_file(self):
        r = self.show([self.CLAUSE, self.FILE])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n" + self.POINTER + "\n", r.stdout)
        self.assertIn("; design/platform/example/design.md:", r.stdout.splitlines()[0])
        self.assertNotIn("Why the flag", r.stdout)
        self.assertTrue(r.stdout.index(self.POINTER) > r.stdout.index("A flag is spelled"))

    def test_tc_d117_the_flag_prints_the_file_after_the_pointer_line(self):
        r = self.show([self.CLAUSE, self.FILE], "--rationale")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(self.POINTER + "\n\n# PX-D3\n\nWhy the flag is spelled so.", r.stdout)

    def test_tc_d117_no_clause_or_no_file_means_no_pointer_and_no_error(self):
        for edits in ([self.CLAUSE], [self.FILE], []):
            r = self.show(edits, "--rationale")
            self.assertEqual(r.returncode, 0, (edits, r.stderr))
            self.assertNotIn("Rationale:", r.stdout)
            self.assertNotIn("Why the flag", r.stdout)

    def test_tc_d117_the_json_entry_gains_a_rationale_key_and_the_text_only_with_the_flag(self):
        item = json.loads(self.show([self.CLAUSE, self.FILE], "--json").stdout)["items"][0]
        self.assertEqual(item["rationale"], RATIONALE)
        self.assertNotIn("rationale_text", item)
        self.assertNotIn("Why the flag", item["text"])
        item = json.loads(self.show([self.CLAUSE, self.FILE], "--json", "--rationale").stdout)["items"][0]
        self.assertEqual(item["rationale"], RATIONALE)
        self.assertIn("Why the flag is spelled so.", item["rationale_text"])
        item = json.loads(self.show([], "--json").stdout)["items"][0]
        self.assertNotIn("rationale", item)

    def test_tc_d117_ready_prints_no_rationale(self):
        root = self.case([self.CLAUSE, self.FILE])
        for extra in ((), ("--ai",), ("--json",)):
            r = cli(root, "ready", "--root", root, *extra)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("Why the flag", r.stdout)
            self.assertNotIn("Rationale:", r.stdout)

    def test_tc_d117_a_decision_with_an_indented_numbered_list_is_one_decision_and_its_copy_shows_a_list(self):
        from dq_design.output import copies
        lines = ["- **PX-D3** *(proposed)* A flag is spelled `--quiet`:", "  1. first point", "  2. second point"]
        edit = (DES, "- " + D3_FIRST, "\n".join(lines))
        item = json.loads(self.show([edit], "--json").stdout)["items"][0]
        self.assertEqual(item["end_line"] - item["line"], 2)
        self.assertIn("1. first point", item["text"])
        self.assertIn("2. second point", item["text"])
        html_text = copies.renderer().render("\n".join(lines) + "\n")
        self.assertIn("<ol>", html_text)
        self.assertEqual(html_text.count("<li>"), 3)

    ADDED = "It holds the rule and may wrap over several lines"
    DETAIL = ("decision_max_chars", "decision-too-long", "decision-multiple-lists", "rationale-orphan",
              "rationale-missing", "120 columns", "1400", "baseline", "[approval]")

    def test_tc_d118_the_guide_carries_the_core_and_none_of_the_detail(self):
        from dq_design import skill as skill_mod
        guide = skill_mod.render_guide(config.load_text("schema = 1\n", "t"))
        flat = " ".join(guide.split())
        start = flat.index(self.ADDED)
        added = flat[start:flat.index("`decisions.md`.", start) + len("`decisions.md`.")]
        for core in ("one numbered list", "rationale/<id>.md", "you do not open unless asked", "`decisions.md`"):
            self.assertIn(core, added)
        for detail in self.DETAIL + ("bypass", "ALLOW", "--rationale"):
            self.assertNotIn(detail, added)
        self.assertLess(len(added), 400)  # TC-D118 (5): small

    def test_tc_d118_the_stub_names_the_flag_and_nothing_else_of_the_change_and_the_copies_follow(self):
        added = "`--rationale` also the rationale file of a decision that has one"
        pkg = self.read("src", "dq_design", "skill", "SKILL.md")
        self.assertIn(added, pkg)
        self.assertLess(len(added), 100)
        for detail in self.DETAIL + ("rationale/", "bypass"):
            self.assertNotIn(detail, pkg)
        for rel in (("skills", "dq-design"), (".agents", "skills", "dq-design"), (".claude", "skills", "dq-design")):
            self.assertIn(added, self.read(*rel, "SKILL.md"), rel)

    def test_tc_d118_decisions_md_holds_the_detail_and_the_shortening_workflow_only_there(self):
        from dq_design import skill as skill_mod
        cfg = config.load_text("schema = 1\n", "t")
        decisions = " ".join(skill_mod.render_reference("decisions.md", cfg).split())
        for detail in ("about 120 columns", "indented by two spaces", "at most one list", "`1. `, `2. `",
                       "never `(1) ... (2) ...`", "rationale/<id>.md", "`rationale` (`*(approved; rationale)*`)",
                       "show <id> --rationale", "[checks] decision_max_chars", "default 1400", "decision-too-long",
                       "decision-multiple-lists", "fails the build unless the finding is in the baseline",
                       "Shortening an existing decision", "Do it in place, an approved decision too",
                       "approval guard refuses the edit", "[approval] bypass_env", "Never set the variable"):
            self.assertIn(detail, decisions)
        self.assertNotIn("DQ_DESIGN_ALLOW_APPROVED_EDIT", decisions)
        for name in ("conventions.md", "model-files.md"):
            text = " ".join(skill_mod.render_reference(name, cfg).split())
            self.assertNotIn("Shortening an existing decision", text, name)
            self.assertIn("rationale/<decision id>.md", text, name)
        conventions = " ".join(skill_mod.render_reference("conventions.md", cfg).split())
        for detail in ("decision_max_chars", "rationale-orphan", "rationale-missing", "decision-too-long",
                       "decision-multiple-lists", "`--rationale` prints the file"):
            self.assertIn(detail, conventions)
        self.assertIn("show <id> --rationale", " ".join(skill_mod.load_reference("model-files.md").split()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
