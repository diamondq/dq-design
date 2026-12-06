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
"""Self-tests of the design checks (docs/build-overview.py and docs/impl_checks.py).

Run:  python docs/test_checks.py            (stdlib unittest only; about a minute)

A small fixture repository (a design, an implementation file, sources, a manual page and a git history) passes every
check. Each test then breaks it in one way and asserts that the check meant for that fault reports it. A second table (QUIET) holds harmless changes that must not be reported, which
pins what each check deliberately ignores. A check whose
regex or logic stops working fails here instead of going quiet. test_every_kind_has_a_test fails when impl_checks.py can
report a kind that no test breaks the fixture for, so a new check brings its test with it.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
sys.path.insert(0, SRC)  # the fingerprint functions are tested directly, from this checkout
from dq_design.build_overview import fingerprint, subjects  # noqa: E402
PY = sys.executable
# The package under test is run from this checkout, whatever is installed.
PKG_ENV = {"PYTHONPATH": SRC}

DES = "docs/platform/example/design.md"
IMPL = "docs/platform/example/implementation.md"
KX_DES = "docs/kinds/example/design.md"

FIXTURE = {
    "docs/README.md": """# Fixture docs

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

- **KX-D1** *(approved 2026-12-01)* A kind exists.
""",
    "docs/platform/other/design.md": """# Other

*Depends on:* `PX`.
*Used by:* nothing.

## Decisions

- **PY-D1** *(approved 2026-12-01)* Another thing exists.
""",
    DES: """# Example

*Depends on:* `KX`.
*Used by:* `PY`.

## Decisions

- **PX-D1** *(approved 2026-12-01)* The service starts and says so.
- **PX-D2** *(approved 2026-12-01)* The service stops cleanly.
- **PX-D3** *(proposed)* A flag is spelled `--quiet`.

## Questions

- **PX-Q1** *(settled by PX-D2)* How does the service stop?
- **PX-Q2** *(open)* Which port does it use?

## Research

- **PX-R1** *(done: research/ports.md)* Port survey.
""",
    "docs/platform/example/research/ports.md": "# Ports\n",
    IMPL: """# Example: implementation

*Subsystem `PX` (example). Design: `design.md`. Implementation item IDs are `PX-I<n>`.*

*Status:* in progress  (as of 2026-12-01)

## Reading list

The decisions an implementer must read: `PX-D1`, `PX-D2`.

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
- *Depends on items:* none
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
- *Depends on items:* `PX-I1`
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

D3_SUPERSEDED = (DES, "**PX-D3** *(proposed)*", "**PX-D3** *(superseded by PX-D1)*")


def gap(text):
    """An edit that gives PX-I2 a Known gaps line."""
    return (IMPL, "- *Depends on items:* `PX-I1`\n- *Evidence:*\n",
            "- *Depends on items:* `PX-I1`\n- *Evidence:*\n- *Known gaps:* %s\n" % text)


READING = "The decisions an implementer must read: `PX-D1`, `PX-D2`."
BOTH = "The service stops cleanly."

# kinds -> edits that must make them appear. An edit is (path, old, new); old must occur exactly once. ("CRLF") rewrites
# the file with CRLF line endings; old None creates the file.
CASES = {
    "coverage-missing": [(IMPL, "| `PX-D3` | none | no code: spelling, proposed |\n", "")],
    "coverage-unknown": [(IMPL, "| `PX-D3` | none |", "| `PX-D77` | none | x |\n| `PX-D3` | none |")],
    "coverage-unknown-item": [(IMPL, "| `PX-D3` | none | no code", "| `PX-D3` | `PX-I77` | no code")],
    "coverage-row": [(IMPL, "| `PX-D3` | none | no code", "| `PX-D3` | soon | no code")],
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
    "depends-unknown": [(IMPL, "- *Depends on items:* `PX-I1`", "- *Depends on items:* `PX-I55`")],
    "depends-unfinished": [(IMPL, "Summary: PX-I1 Status: done", "Summary: PX-I1 Status: todo")],
    "depends-cycle": [(IMPL, "- *Depends on items:* none", "- *Depends on items:* `PX-I2`")],
    "blocked-by-finished": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-I1 Desc")],
    "blocked-by-unknown": [(IMPL, "Summary: PX-I2 Status: todo Blocked By: Desc", "Summary: PX-I2 Status: blocked Blocked By: PX-I66 Desc")],
    "header-status": [(IMPL, "*Status:* in progress", "*Status:* done")],
    "gap-untracked": [gap("an unfinished stand-in")],
    "gap-target-unknown": [gap("an unfinished stand-in [tracked: PX-I44]")],
    "gap-target-finished": [gap("an unfinished stand-in [tracked: PX-I1]")],
    "gap-target-self": [gap("an unfinished stand-in [tracked: PX-I2]")],
    "dangling-ref": [(DES, BOTH, BOTH + " (see PX-D99).")],
    "cites-superseded": [D3_SUPERSEDED, (DES, BOTH, "The service stops cleanly, like PX-D3 says.")],
    "cites-closed": [(DES, "**PX-Q2** *(open)*", "**PX-Q2** *(dropped)*"), (DES, BOTH, "The service stops cleanly, see PX-Q2.")],
    "reading-unknown": [(IMPL, READING, READING[:-1] + ", `PX-D77`.")],
    "reading-superseded": [D3_SUPERSEDED, (IMPL, READING, READING[:-1] + ", `PX-D3`.")],
    "reading-missing": [(IMPL, READING, "The decisions an implementer must read: `PX-D1`.")],
    "settled-superseded": [D3_SUPERSEDED, (DES, "(settled by PX-D2)", "(settled by PX-D3)")],
    "settled-unapproved": [(DES, "(settled by PX-D2)", "(settled by PX-D3)")],
    "settled-wrong-kind": [(DES, "(settled by PX-D2)", "(settled by PX-Q2)")],
    "settled-no-settler": [(DES, "(settled by PX-D2)", "(settled by)")],
    "open-proposed-stale": [(DES, "**PX-Q2** *(open)*", "**PX-Q2** *(open proposed by PX-D2)*")],
    "manual-no-covers": [("manual/start.md", "<!-- covers: PX-I1 -->\n", "")],
    "manual-covers-missing": [("manual/start.md", "covers: PX-I1", "covers: PX-I2")],
    "manual-early": [("manual/start.md", "covers: PX-I1", "covers: PX-I1, PX-I2")],
    "manual-stub": [("manual/start.md", "# Start", "<!-- stub -->\n# Start")],
    "manual-covers-unknown": [("manual/start.md", "covers: PX-I1", "covers: PX-I1, PX-I9")],
    "folder-unlisted": [("docs/platform/ghost/design.md", None, "# Ghost\n")],
    "id-gap": [(DES, "## Research", "- **PX-D5** *(proposed)* Another flag.\n\n## Research")],
    "line-endings": [(DES, "CRLF")],
    "status-stale": [("docs/STATUS.md", "# repo design status", "# repo design status\n\nstale")],
    "layer-direction": [(KX_DES, "*Depends on:* nothing.", "*Depends on:* `PX`.")],
    "done-open-question": [(DES, "The service starts and says so.", "The service starts and says so, once PX-Q2 is answered.")],
    "source-unknown-ref": [("core/src/start.rs", "// PX-D1", "// PX-D1 and PX-D99")],
    "source-superseded-ref": [D3_SUPERSEDED, ("core/src/start.rs", "// PX-D1", "// PX-D1 and PX-D3")],
    "test-not-a-test": [("core/tests/px_i1.rs", "#[test]", "fn px_d1_helper() {}\n\n#[test]")],
    "test-ignored": [("core/tests/px_i1.rs", "#[test]", "#[test]\n#[ignore]\nfn px_d1_ign() {}\n\n#[test]")],
    "approved-text-changed": [(DES, "The service starts and says so.", "The service starts and maybe says so.")],
    "approved-removed": [(DES, "- **PX-D2** *(approved 2026-12-01)* The service stops cleanly.\n", "")],
    "approved-reopened": [(DES, "**PX-D1** *(approved 2026-12-01)*", "**PX-D1** *(proposed)*")],
    "approved-undated-new": [(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(approved)*")],
    "approved-date-invalid": [(DES, "**PX-D1** *(approved 2026-12-01)*", "**PX-D1** *(approved 2999-01-01)*")],
}

# Harmless changes that every check must let through: each case must leave the strict run clean. They pin the exemptions
# (what a check deliberately ignores), so that tightening a regex cannot start flagging them.
EVIDENCE = "- *Evidence:* `core/src/start.rs`, `core/tests/px_i1.rs` (1 test)."
QUIET = {
    # The path check: what is a file of the repository, and what is not.
    "paths: a bare name, a partial path, a brace set and a folder of the repo all exist": [
        (IMPL, EVIDENCE, "- *Evidence:* `start.rs`, `src/start.rs`, `tests/px_i1.rs`, `core/{src/start,tests/px_i1}.rs`, "
                         "`docs/platform/example/`.")],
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
        D3_SUPERSEDED, (IMPL, "| `PX-D3` | none | no code: spelling, proposed |\n", ""),
        (DES, "Which port does it use?", "Which port does it use? (PX-D3 was replaced by PX-D1.)")],
    "a test ignored with a reason": [
        ("core/tests/px_i1.rs", "#[test]", "#[test]\n#[ignore = \"needs root\"]\nfn px_d1_root() {}\n\n#[test]")],
    "an async test attribute makes a test": [
        ("core/tests/px_i1.rs", "#[test]", "#[tokio::test]\nasync fn px_d1_async() {}\n\n#[test]")],
    "a proposed decision may be cited in code": [("core/src/start.rs", "// PX-D1", "// PX-D1, PX-D3")],
    "a known gap that is accepted with a reason": [gap("an unfinished stand-in [accepted: nobody will close it]")],
    "a known gap tracked by an open question": [gap("an unfinished stand-in [tracked: PX-Q2]")],
    "a range in the reading list": [(IMPL, READING, "The decisions an implementer must read: `PX-D1` to `PX-D2`.")],
}

# Mistakes that are "problems" of build-overview.py itself (not impl_checks kinds): a fragment of the message.
PROBLEMS = {
    "is defined twice": [(DES, "- **PX-Q2** *(open)*", "- **PX-D1** *(approved)* again\n- **PX-Q2** *(open)*")],
    "has no status tag": [(DES, "**PX-Q2** *(open)*", "**PX-Q2**")],
    "which does not exist": [(DES, "(settled by PX-D2)", "(settled by PX-D404)")],
    "says it settles PX-Q2": [(DES, BOTH, "The service stops cleanly and settles PX-Q2.")],
}

# Kinds impl_checks.py can report that no case above breaks the fixture for. Keep this short: a new check brings a case.
UNTESTED = set()


def write(path, text):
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


def build_base(base):
    """The clean fixture repository, committed, with a current STATUS.md."""
    for path, text in FIXTURE.items():
        write(os.path.join(base, path), text)
    git(base, "init", "-q")
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "fixture")
    # STATUS.md is generated after the first commit, so that its "Last change" column holds a date and not "uncommitted".
    r = sh(base, PY, "-m", "dq_design", "--root", base, "-o", os.path.join(base, "..", "status.html"), "--markdown",
           env=PKG_ENV)
    assert r.returncode == 0, r.stderr
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "status")


def run(root, *args, env=None):
    """Runs the build in a copy of the fixture; returns (returncode, kinds, messages, problems, stderr)."""
    out = os.path.join(root, "..", "out.json")
    r = sh(root, PY, "-m", "dq_design", "--root", root, "-o", os.path.join(root, "..", "out.html"), "--json", out, *args,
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

    def test_project_name_defaults_to_the_root_folder_and_can_be_set(self):
        status = os.path.join(self.base, "docs", "STATUS.md")
        with open(status, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("# repo design status", text)  # the fixture's root folder is named "repo"
        self.assertIn("**All of repo**", text)
        root = self.copy()
        rc, _, _, _, err = run(root, "--name", "Acme <1>", "--markdown")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(root, "docs", "STATUS.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("# Acme <1> design status", text)
        self.assertIn("**All of Acme <1>**", text)
        with open(os.path.join(root, "..", "out.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("<h1>Acme &lt;1&gt; design overview</h1>", page)
        self.assertNotIn("healthly", page + text)

    def test_every_check_fires(self):
        specs = [(k, e) for k, e in CASES.items()] + [("problem:" + k, e) for k, e in PROBLEMS.items()]
        roots = [(k, self.copy(e)) for k, e in specs]  # copies are made one after the other (they share a counter)
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda kr: (kr[0], run(kr[1])), roots))
        for key, (rc, kinds, messages, problems, err) in results:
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
        root = self.copy([(DES, "**PX-D3** *(proposed)*", "**PX-D3** *(approved 2026-12-02)*")])
        rc, kinds, _, _, err = run(root, "--strict")
        self.assertIn("notice[newly-approved]", err)
        self.assertNotIn("approved-undated-new", kinds)
        root = self.copy(CASES["approved-text-changed"])
        self.assertEqual(run(root, "--strict")[0], 1)
        rc, kinds, _, _, err = run(root, "--strict", env={"HEALTHLY_ALLOW_APPROVED_EDIT": "1"})
        self.assertEqual(rc, 0, err)
        self.assertIn("notice[approved-text-changed]", err)

    def test_a_proposed_decision_may_be_edited(self):
        root = self.copy([(DES, "A flag is spelled `--quiet`.", "A flag is spelled `--silent`.")])
        # STATUS.md quotes every proposed decision, so the edit makes it stale; regenerate it, as the author would.
        self.assertEqual(run(root, "--markdown")[0], 0)
        rc, kinds, messages, problems, err = run(root, "--strict")
        self.assertEqual((rc, messages), (0, []), err)

    def test_ratchet(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "docs", "checks-baseline.txt")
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

    def test_the_baseline_has_a_format_line_and_survives_rewording(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "docs", "checks-baseline.txt")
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
        for name, edits in CASES.items():
            _, _, messages, _, err = run(self.copy(edits))
            for m in messages:
                kind, _, msg = m.partition(": ")
                if not subjects(msg, kind):
                    bare.append("%s: %r" % (name, m))
        self.assertEqual(bare, [], "findings that name no id, test or path")

    def test_a_format_1_baseline_still_matches_and_is_upgraded(self):
        root = self.copy(CASES["coverage-missing"])
        base = os.path.join(root, "docs", "checks-baseline.txt")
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
        write(os.path.join(root, "docs", "checks-baseline.txt"), "# only comments\n")
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("baseline-format", err)

    def test_a_baseline_from_a_newer_format_is_refused(self):
        root = self.copy()
        write(os.path.join(root, "docs", "checks-baseline.txt"), "# dq-design baseline format: 99\n")
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 2)
        self.assertIn("format 99", err)

    def test_ephemeral_findings_are_never_baselined(self):
        root = self.copy(CASES["approved-text-changed"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        with open(os.path.join(root, "docs", "checks-baseline.txt"), encoding="utf-8") as fh:
            self.assertNotIn("approved-text-changed", fh.read())
        self.assertEqual(run(root, "--strict")[0], 1)

    def test_a_line_shift_does_not_make_a_baselined_finding_new(self):
        root = self.copy(CASES["gap-untracked"])
        self.assertEqual(run(root, "--update-baseline", "--allow-new")[0], 0)
        apply(root, [(IMPL, "## Reading list", "Some added text above.\n\nMore.\n\n## Reading list")])
        rc, _, _, _, err = run(root, "--strict")
        self.assertEqual(rc, 0, err)

    def test_every_kind_has_a_test(self):
        with open(os.path.join(SRC, "dq_design", "impl_checks.py"), encoding="utf-8") as fh:
            src = fh.read()
        emitted = set(re.findall(r'\(\(?"([a-z]+(?:-[a-z]+)+)"\s*,', src))
        emitted -= {"newly-approved"}  # a notice, not a finding; test_newly_approved_is_a_notice... covers it
        tested = {k.split("#")[0] for k in CASES} | {"status-stale"}
        missing = sorted(emitted - tested - UNTESTED)
        self.assertEqual(missing, [], "impl_checks.py reports these kinds and no case in CASES breaks the fixture for them")


if __name__ == "__main__":
    unittest.main(verbosity=2)
