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
"""The configuration of a project: `dq-design.toml` in the project root (or the file named by --config).

Every setting has a default; with no file the tool behaves as the defaults say. A file must start with `schema = 1`. An
unknown table or key, a value of the wrong type or an invalid value is an error (ConfigError), never ignored. Paths are
relative to the project root and use `/`; `docs`-relative ones are named as such below.

  [project]    name (default: the root folder's name), docs (the design-docs folder; default "design", so that a
               project's docs/ stays free for its documentation), readme (the file in docs with the layer headings,
               subsystem tables and diagram), stale_days
  [layout]     design_file, implementation_file, history_dir (files under it are registered but not counted),
               top_level_ignore (file names directly in docs that are not read as items; the readme and the Markdown
               overview are always ignored too, and changes.md and goals.md, the generated indexes, are in the default list),
               unlisted_dirs (folders under docs, such as "tools", whose design.md need not
               be in a README table), diagram_aliases (entries like "KS=KE": a subsystem that may also use the diagram
               box KE for the layer-direction check; none by default)
  [approval]   bypass_env (the environment variable that, set to 1 by the person who commits, turns the approval-guard
               findings into notices; default DQ_DESIGN_ALLOW_APPROVED_EDIT)
  [manual]     folder (the manual pages, relative to the project root), covers_keyword (a page starts with
               <!-- covers: ID, ID -->), stub_marker (a page that carries it is a stub), ignore_files (page names that are
               not pages). The whole group of checks is switched by [checks] manual.
  [ids]        prefix (a regex without groups for the subsystem prefix) and project_prefix (a change or goal is numbered
               for the whole project: P-C12 is change 12; the project prefix is capitals that the subsystem prefix regex
               does not match). The letters of the kinds (D, Q, R, I, C, G) are fixed (LETTERS), TC-D81. Also enabled (true, the
               default; false switches `next-id` and every text about it off), remote (the git remote the reservations are
               pushed to, default origin) and namespace (the part of the reservation ref refs/<namespace>/<id> between
               refs/ and the id, default dq-design/ids; valid as for [claims], and neither the [claims] namespace nor
               inside it; TC-D112)
  [changes]    folder (the change files, relative to the docs folder; one file per change)
  [goals]      folder (the goal files, relative to the docs folder; one file per goal, MI-D22)

The status words of each kind are fixed too (STATUS_DEFAULTS). The id letters, the status words and the goal word stopped
being settings (TC-D81), so a file that sets one is an unknown key.
  [source]     roots (the folders, relative to the project root, scanned for code and tests), skip_dirs (folder names not
               entered), languages (the adapters in the languages package: rust, python, wit, java), test_name (a regex,
               matched at the start of a function name, with the named groups `prefix` and `number`, that says which
               decision a test is named after; default `^(?:test_)?(?P<prefix>[a-z]{2,3})_d(?P<number>[0-9]+)_`, built
               from [ids], under which a Coverage cell's `pc_d5_*` also finds `test_pc_d5_...`; the prefix is compared
               upper-cased, e.g. `^(?P<prefix>[a-z]{2,3})D(?P<number>[0-9]+)` for `pcD5Starts`), python_tests (glob
               patterns; a Python `def` is a test when its name matches one; default `["test_*"]`)
  [evidence]   extensions (a backticked token with one of these extensions counts as a file path in an implementation item's Evidence and
               Deliverables, and `name.ext:12` positions are stripped from messages), ignore_dirs (folder names whose
               paths are not checked, e.g. build output that git ignores)
  [output]     html, markdown, json, baseline, icon (markdown, baseline and icon default to STATUS.md,
               design-baseline.txt and favicon.svg in the docs folder, wherever [project] docs puts it; icon is a .svg,
               .png or .ico file of at most 16 KB embedded in the HTML pages, empty for none, OV-D58)
  [worktree]   copy (the git-ignored files that `worktree-setup` copies from the main checkout into a new worktree:
               paths or glob patterns relative to the project root, with / as the separator; empty by default, MC-D9)
  [notify]     urls (the Apprise URLs that notifications go to, each as <scheme>://..., MC-D10; they hold tokens, so
               they belong in dq-design.local.toml: --show-config masks them, and one in dq-design.toml is a finding),
               glyph (the emoji that marks the project in a notification: at most eight characters, no whitespace, empty
               for none; default one of nine squares picked by the SHA-256 of the project name, MC-D13)
  [claims]     enabled (true, the default; false switches the whole claim feature and every text about it off), remote
               (the git remote the claims are pushed to, default origin), namespace (the part of the claim ref
               refs/<namespace>/<id> between refs/ and the id, default dq-design/claims; it must make a valid ref name and
               may not start with heads/ or tags/), stale_days (the age at which a claim is stale, default 2; TC-D84)
  [perf]       timings (true prints a timing report of build, check and ready on stderr; default false), json (a path,
               relative to the project root, that also receives the report as JSON; default empty). The environment
               variable DQ_DESIGN_TIMINGS wins: 1 prints the report, any other non-empty value is a file path that
               also receives it as JSON (TC-D85)
  [work]       commit_per_implementation_item (false, the default; true makes an implement run commit a clean starting point
               before each implementation item and commit after each one, without asking: `start-work` starts with the
               answer yes, and `--commit no` still wins for a run; it allows no other commit, TC-D106)
  [consolidate] ignore (glob patterns, relative to the project root with / as the separator, of the files that
               `consolidate` does not search for the old ids; empty by default, TC-D132), history_files (glob patterns
               of the same kind, of the files that `consolidate` neither edits nor lists because they record what was
               true when written; the root CHANGELOG.md by default, a list a project sets replaces it, TC-D135) and
               batch (the number of outstanding items one run shows, 5 by default; `--limit N` and `--all` win, TC-D133)
  [status]     git_age (true, the default, shows the "Last change" and "Oldest waiting" columns of the overview; false
               leaves them out and makes none of the git log and blame calls that fill them; the review flag of `ready`
               is not switched by it, MC-D11)
  [live]       enabled (true, the default; false makes the commands write no live-status.js) and stale_minutes (the age at
               which the overview page greys a live entry, default 60; TC-D127). The file sits beside [output] html in the
               main worktree; no setting for the place
  [projects.N] other projects whose ids this one may cite as N-<id> (MC-D7): N is a lower-case name; path (the folder of a
               local checkout, relative to the project root or absolute) and url, both optional strings
  [checks]     approval_guard, manual, source, known_gaps, layout, changes, goals, research, readme, projects, rationale, titles (each a group of finding kinds, on
               by default; `titles` is `title-missing` and `title-too-long`, CX-D52), decision_max_chars (a decision longer than this many characters is `decision-too-long`; default 1400, CX-D49), no_code_reason (a 'none' row of the Coverage table must say "no code: <reason>"; off by
               default), modifications (a decision worded as replacing, extending or amending part of an approved one
               must say `modifies` for it; off by default), modification_chain_depth (an approved decision with at least
               this many `modified by` tags gets `notice[modification-chain-deep]`; default 2, 0 turns it off, CX-D38),
               disable_kinds (single finding kinds to turn off) and unknown_prefix_skip (folders whose files
               id-unknown-prefix does not read, CX-D21)

A second file, `dq-design.local.toml`, next to the first, holds the settings of one machine (MC-D8): it is merged over
the first before validation, table by table with the local value winning, and it is kept out of git.
"""
import hashlib
import json
import os
import re
import tomllib
import unicodedata

from . import languages, package_version

SCHEMA = 1
CONFIG_NAME = "dq-design.toml"
LOCAL_NAME = "dq-design.local.toml"  # MC-D8: the settings of one machine, ignored by git
KINDS = ("decision", "question", "research", "implementation")  # the kinds of a subsystem's ids
STATUS_KINDS = KINDS + ("change", "goal")  # every kind with a status table; changes and goals are numbered project-wide
# TC-D81: the letter of each kind of id, fixed. example-PC-D5 is decision 5 of subsystem PC; P-C12 is change 12.
LETTERS = {"decision": "D", "question": "Q", "research": "R", "implementation": "I", "change": "C", "goal": "G"}
GOAL_WORD = "goal"  # what output calls a goal (TC-D81)

# The status words of each kind and the role each plays (TC-D81: fixed, not settings). The checks compare the words.
STATUS_DEFAULTS = {
    # MI-D37: the words of the tag. The old spellings (`settled by`, `open`, `folded into`, ...) are not read (TC-D91 (3)).
    # MI-D35: `blocked` is a word of every kind but an implementation item and a goal; a change is `blocked; by` too (MI-D43).
    "decision": {"proposed": "proposed", "approved": "approved", "deferred": "deferred", "superseded": "superseded",
                 "replaced": "replaced", "blocked": "blocked"},  # MI-D64 (2): `replaced` is a fixed word of a decision only
    "question": {"todo": "todo", "deferred": "deferred", "done": "done", "superseded": "superseded",
                 "dropped": "dropped", "blocked": "blocked"},
    "research": {"todo": "todo", "deferred": "deferred", "done": "done", "blocked": "blocked"},
    "implementation": {"todo": "todo", "blocked": "blocked", "in progress": "active", "done": "done",
                       "dropped": "dropped", "superseded": "superseded"},  # MI-D68 (1)
    "change": {"open": "open", "accepted": "accepted", "deferred": "deferred", "done": "done", "rejected": "rejected",
               "superseded": "superseded", "blocked": "blocked"},
    "goal": {"planned": "planned", "active": "active", "done": "done", "dropped": "dropped"},
}
# MI-D37: the bare status words of the tag of a decision, a question and a research topic (the grammar of MI-D36), fixed
# like the others (TC-D81). `todo` and `done` belong to a question and to a research topic; what each requires follows the kind.
TAG_WORDS = {
    "decision": ("proposed", "approved", "superseded", "replaced", "deferred", "blocked"),
    "question": ("todo", "done", "dropped", "superseded", "deferred", "blocked"),
    "research": ("todo", "done", "deferred", "blocked"),
}
# MI-D38 (1): the clause a word requires of a kind, as (kind, word) -> clause name. A word not listed requires none.
TAG_REQUIRED_CLAUSE = {
    ("question", "done"): "by", ("research", "done"): "findings",
    ("decision", "superseded"): "by", ("question", "superseded"): "by", ("decision", "replaced"): "by",
    ("decision", "blocked"): "by", ("question", "blocked"): "by", ("research", "blocked"): "by",
}
# MI-D38 (1): the optional clause of a word (`proposed by` after `todo` on a question).
# MI-D56 (1): `deferred` takes the optional clause `until <ids>` on a decision, a question and a research topic.
TAG_OPTIONAL_CLAUSE = {("question", "todo"): "proposed by", ("decision", "deferred"): "until",
                       ("question", "deferred"): "until", ("research", "deferred"): "until"}
# MI-D38 (2): the clauses that describe the design record item, by the kinds that take them. `modified by` and `revised` follow `approved` only.
TAG_ITEM_CLAUSES = {
    "settles": ("decision",), "modifies": ("decision",), "modified by": ("decision",), "supersedes": ("decision",),
    "replaces": ("decision",),  # MI-D64 (1)
    "part of": ("decision",),  # MI-D67 (2): any status of a decision
    "revised": ("decision",), "see": ("decision", "question", "research"),
    "rationale": ("decision",),  # MI-D52 (2): the decision has a file `rationale/<id>.md`
}
TAG_BARE_CLAUSES = ("rationale",)  # clauses that take no detail (MI-D52 (2))
TAG_APPROVED_ONLY = ("modified by", "revised")
# The counter each role adds to (see FIELDS in build_overview.py).
COUNTERS = {
    "decision": {"proposed": "d_proposed", "approved": "d_approved", "deferred": "d_deferred",
                 "superseded": "d_superseded", "replaced": "d_superseded",  # MI-D64 (2): counted with the decisions that are not live
                 "blocked": "d_blocked"},
    "question": {"todo": "q_todo", "deferred": "q_deferred", "done": "q_done",
                 "superseded": "q_superseded", "dropped": "q_done", "blocked": "q_blocked"},  # MC-D12
    "research": {"todo": "r_todo", "deferred": "r_deferred", "done": "r_done", "blocked": "r_blocked"},
    "implementation": {"todo": "i_todo", "blocked": "i_blocked", "active": "i_active", "done": "i_done",
                       "dropped": "i_dropped", "superseded": "i_superseded"},  # CX-D65 (2): counted apart from dropped
    "change": {"open": "c_open", "accepted": "c_accepted", "deferred": "c_deferred", "done": "c_done",
               "rejected": "c_rejected", "superseded": "c_superseded", "blocked": "c_blocked"},  # OV-D55
    "goal": {"planned": "g_planned", "active": "g_active", "done": "g_done", "dropped": "g_dropped"},
}
CANON_WORD = {k: {role: word for word, role in table.items()} for k, table in STATUS_DEFAULTS.items()}

# The finding kinds that a switch in [checks] turns off. Every other kind is always on (disable_kinds can turn one off).
CHECK_GROUPS = {
    "approval_guard": ["approved-text-changed", "approved-removed", "approved-reopened", "approval-git-error"],
    "manual": ["manual-no-covers", "manual-covers-missing", "manual-covers-unknown", "manual-stub", "manual-early",
               "implementation-manual"],
    "source": ["source-unknown-ref", "source-superseded-ref", "test-not-a-test", "test-ignored", "coverage-tests"],
    "known_gaps": ["gap-untracked", "gap-target-unknown", "gap-target-finished", "gap-target-self"],
    "layout": ["changes-stale", "folder-unlisted", "id-gap", "line-endings", "prefix-layer", "status-stale"],
    "no_code_reason": ["coverage-none-reason"],
    "modifications": ["modification-untagged"],
    "changes": ["change-summary", "change-scope", "change-file-name", "change-created", "change-source",
                "change-unfinished", "change-nothing-spawned", "change-outcome",
                "change-malformed", "change-questions-missing", "change-question-untagged", "change-question-ref"],
    "research": ["research-file-missing", "research-file-name"],
    "goals": ["goal-summary", "goal-malformed", "goal-file-name", "goal-created", "goal-incomplete", "goal-cycle",
              "goal-excluded-needed", "goal-needs-deferred", "goal-needs-dead", "goal-done-unfinished", "goals-stale"],
    "projects": ["id-unknown-prefix", "project-id-unresolved"],
    "rationale": ["rationale-orphan", "rationale-missing"],  # CX-D48
    "titles": ["title-missing", "title-too-long"],  # CX-D52, CX-D53
    "readme": ["readme-no-layer", "readme-layer-heading", "readme-layer-duplicate", "readme-row-duplicate",
               "readme-row-malformed", "readme-row-before-layer", "readme-folder-missing"],
}
OTHER_KINDS = [
    "coverage-missing", "coverage-unknown", "coverage-unknown-implementation", "coverage-row", "coverage-mismatch",
    "coverage-repeated",  # CX-D41
    "covers-unknown", "covers-superseded", "done-covers-proposed",
    "covers-replaced",  # CX-D61 (3)
    "implementation-summary", "implementation-malformed", "implementation-evidence", "evidence-missing-path", "deliverable-missing-path", "implementation-deviations",
    "depends-unknown", "depends-unfinished", "depends-cycle", "blocked-by-finished", "blocked-by-unknown",
    "blocked-by-deferred", "blocked-by-cycle", "blocked-by-self",  # CX-D29
    "deferred-until-unknown", "deferred-until-self", "deferred-until-cycle",  # CX-D54
    "header-status",
    "dangling-ref", "cites-superseded", "cites-closed", "reading-list-unsupported", "depends-on-items-renamed",
    "modifies-mismatch", "builds-on-unknown", "builds-on-retired", "depends-wrong-kind",
    "supersedes-mismatch",  # CX-D38 (1)
    "replaces-mismatch",  # CX-D61 (1)
    "part-of-mismatch",  # MI-D67 (3), (7)
    "replaced-unapproved",  # CX-D64
    "item-superseded-by",  # CX-D65 (3)
    "settled-superseded", "settled-unapproved", "settled-wrong-kind", "settled-no-settler", "open-proposed-stale",
    "tag-malformed", "design-record-malformed",  # CX-D30
    "decision-unarchived", "archive-orphan",  # CX-D35, CX-D36
    "stub-without-entry",  # CX-D37
    "decision-too-long",  # CX-D49: held by the baseline; the limit is [checks] decision_max_chars
    "decision-multiple-lists",  # CX-D50
    "decision-point-unknown",  # CX-D58
    "claim-stale", "claim-finished",  # TC-D84 (6): reported only by `check --claims` and `build --claims`
    "id-unreserved",  # TC-D116: an id added on the branch that next-id did not reserve; `ids-unchecked` is its notice
    "done-open-question", "layer-direction", "local-config-tracked", "notify-url-committed", "project-id-misplaced",
]
ALL_KINDS = sorted(set(OTHER_KINDS).union(*CHECK_GROUPS.values()))
# The old finding kind names that TC-D137 renamed, read as the new kind in design-baseline.txt and in [checks]
# disable_kinds (TC-D138). The aliases stay until a later decision removes them. Findings are only ever reported under the
# new name. `depends-on-items-renamed` is not here: it keeps its name.
RENAMED_KINDS = {
    "item-malformed": "implementation-malformed",
    "item-summary": "implementation-summary",
    "item-deviations": "implementation-deviations",
    "item-evidence": "implementation-evidence",
    "item-manual": "implementation-manual",
    "coverage-unknown-item": "coverage-unknown-implementation",
    "item-line-malformed": "design-record-malformed",
}

# The [output] files that live in the docs folder: unless a project sets them, they follow [project] docs.
IN_DOCS = {"markdown": "STATUS.md", "baseline": "design-baseline.txt", "icon": "favicon.svg"}
# The generated change index, written next to the Markdown overview in the docs folder (OV-D24).
CHANGES_INDEX = "changes.md"
# The generated goals index beside it (OV-D39), written only in a project that has goal files.
GOALS_INDEX = "goals.md"

GLYPH_MAX = 8  # the longest [notify] glyph (MC-D13)
GLYPH_SQUARES = ("\U0001F7E5", "\U0001F7E7", "\U0001F7E8", "\U0001F7E9", "\U0001F7E6", "\U0001F7EA", "\U0001F7EB",
                 "⬛", "⬜")  # red, orange, yellow, green, blue, purple, brown, black, white (MC-D13 (2))
PROJECT_KEYS = ("path", "url")  # the keys of a [projects.<name>] table (MC-D7)
NOTIFY_URL = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://\S(?:.*\S)?")  # an entry of [notify] urls (MC-D10)

DEFAULTS = {
    "project": {"name": "", "docs": "design", "readme": "README.md", "stale_days": 14},
    "layout": {
        "design_file": "design.md",
        "implementation_file": "implementation.md",
        "history_dir": "history",
        "top_level_ignore": ["README.md", "IMPLEMENTATION.md", "MIGRATION.md", "STATUS.md", CHANGES_INDEX, GOALS_INDEX],
        "unlisted_dirs": [],
        "diagram_aliases": [],
    },
    "approval": {"bypass_env": "DQ_DESIGN_ALLOW_APPROVED_EDIT"},
    "manual": {"folder": "manual", "covers_keyword": "covers", "stub_marker": "<!-- stub -->",
               "ignore_files": ["README.md", "SUMMARY.md"]},
    # enabled, remote, namespace (TC-D112 (5)): the reservation of a new record's number through a git ref.
    "ids": {"prefix": "[A-Z]{2,3}", "project_prefix": "P", "enabled": True, "remote": "origin",
            "namespace": "dq-design/ids"},
    "changes": {"folder": "changes"},
    "goals": {"folder": "goals"},
    # The answers `init` was given, one key per question id, each a string (TC-D32 (3)); the keys are not fixed here,
    # because a later release adds a question without a change to this file.
    "init": {},
    # The git-ignored files that `worktree-setup` copies into a new worktree (MC-D9).
    "worktree": {"copy": []},
    # The Apprise URLs that notifications go to (MC-D10).
    # glyph (MC-D13): None is absent, so that the project picks a square by its name (Config.notify_glyph).
    "notify": {"urls": [], "glyph": None},
    # TC-D84 (4), (10): claiming an item through a git ref. `enabled` switches the whole feature; `remote` is the remote the
    # claims are pushed to; `namespace` is the part of the ref name between refs/ and the id; `stale_days` is the age at
    # which a claim is reported stale.
    "claims": {"enabled": True, "remote": "origin", "namespace": "dq-design/claims", "stale_days": 2},
    # The timing report of build, check and ready (TC-D85): off by default; DQ_DESIGN_TIMINGS wins over these.
    "perf": {"timings": False, "json": ""},
    # TC-D106: true makes an implement run commit before and after each implementation item, without the question.
    "work": {"commit_per_implementation_item": False},
    # TC-D132 (4): the paths that `consolidate` leaves out when it lists the other files that name an old id.
    # TC-D133 (4): `batch` is the number of outstanding items one run shows (`--limit` and `--all` win).
    # TC-D135: the files that `consolidate` neither edits nor lists (a record of what was true when it was written).
    "consolidate": {"ignore": [], "history_files": ["CHANGELOG.md"], "batch": 5},
    # MC-D11: false leaves the "Last change" and "Oldest waiting" columns out of the overview, and with them the git
    # log and blame calls that fill them.
    "status": {"git_age": True},
    # TC-D127 (6): the live file of OV-D63. `enabled` switches the writing; `stale_minutes` is the age at which the overview
    # page greys an entry. There is no setting for the place: it is beside [output] html in the main worktree.
    "live": {"enabled": True, "stale_minutes": 60},
    # Other projects whose ids may be cited as <name>-<id> (MC-D7): name -> {"path": ..., "url": ...}, both optional.
    "projects": {},
    "source": {"roots": ["core", "tools"], "skip_dirs": ["target", "node_modules", ".git"],
               "languages": ["rust", "python", "wit"], "test_name": "", "python_tests": ["test_*"]},
    "evidence": {"extensions": [".rs", ".py", ".wit", ".md", ".sh", ".ps1"], "ignore_dirs": ["target"]},
    "output": {
        "html": "target/design-overview.html",
        "markdown": "design/STATUS.md",
        "json": "target/design-overview.json",
        "baseline": "design/design-baseline.txt",
        "icon": "design/favicon.svg",  # OV-D58: empty turns the icon off; an absent default file means no icon
    },
    "checks": {"approval_guard": True, "manual": True, "source": True, "known_gaps": True, "layout": True,
               "changes": True, "goals": True, "research": True, "readme": True, "projects": True, "rationale": True, "titles": True, "decision_max_chars": 1400,  # CX-D48, CX-D49, CX-D53
               "no_code_reason": False, "modifications": False, "modification_chain_depth": 2,  # CX-D38 (2)
               "disable_kinds": [], "unknown_prefix_skip": []},
}


def alt(words):
    """A regex alternation of literal words, the longest first so that 'open proposed by' wins over 'open'."""
    return "|".join(re.escape(w) for w in sorted(set(words), key=lambda w: (-len(w), w)))


def lower_regex(rx):
    """A regex with its letters lower-cased and its escapes (\\d, \\w, ...) left alone: '[A-Z]{2,3}' -> '[a-z]{2,3}'.
    Test names carry the lower-cased prefix (pc_d5_...)."""
    return re.sub(r"\\.|[A-Z]", lambda m: m.group(0) if m.group(0).startswith("\\") else m.group(0).lower(), rx)


class ConfigError(Exception):
    """A config file that cannot be used; the message names the file and the key."""


class ConfigSyntaxError(ConfigError):
    """A config file that is not valid TOML (TC-D144 (4): `init` stops on it, where it reads the rest leniently)."""


def _check_type(where, value, default):
    if isinstance(default, bool):
        ok = isinstance(value, bool)
    elif isinstance(default, int):
        ok = isinstance(value, int) and not isinstance(value, bool)
    elif isinstance(default, list):
        ok = isinstance(value, list) and all(isinstance(v, str) for v in value)
    else:
        ok = isinstance(value, str)
    if not ok:
        want = {bool: "true or false", int: "an integer", list: "a list of strings", str: "a string"}[type(default)]
        raise ConfigError("%s must be %s" % (where, want))


def _check_glyph(where, value):
    """MC-D13 (1): a string of at most eight characters, none of them whitespace or a control character; empty is off."""
    if not isinstance(value, str):
        raise ConfigError("%s must be a string" % where)
    if len(value) > GLYPH_MAX:
        raise ConfigError("%s must be at most %d characters" % (where, GLYPH_MAX))
    if any(c.isspace() or unicodedata.category(c) == "Cc" for c in value):
        raise ConfigError("%s must have no whitespace and no control character" % where)


def _rel_path(where, value):
    if not value or value != value.strip():
        raise ConfigError("%s must be a non-empty path" % where)
    if os.path.isabs(value) or value.startswith("/") or re.match(r"^[A-Za-z]:", value):
        raise ConfigError("%s must be relative to the project root, not %r" % (where, value))
    if "\\" in value:
        raise ConfigError("%s must use / as the separator: %r" % (where, value))
    if ".." in value.split("/"):
        raise ConfigError("%s must stay inside the project root: %r" % (where, value))


def valid_ref_name(name):
    """True when `name` is a valid git ref name (the rules of `git check-ref-format`, without the one-level option)."""
    if not name or name.startswith("/") or name.endswith("/") or name.endswith(".") or name == "@":
        return False
    if ".." in name or "@{" in name or "//" in name or re.search(r"[\x00-\x20\x7f~^:?*\[\\]", name):
        return False
    return all(part and not part.startswith(".") and not part.endswith(".lock") for part in name.split("/"))


def _validate_ref_settings(table, values, what):
    """The `namespace` and `remote` keys of `[claims]` and `[ids]` are checked alike, even when the feature is off."""
    ns = values["namespace"]
    if not valid_ref_name("refs/%s/x" % ns) or ns != ns.strip():
        raise ConfigError("[%s] namespace must make a valid git ref name (refs/<namespace>/<id>), not %r" % (table, ns))
    if ns.split("/")[0] in ("heads", "tags"):
        raise ConfigError("[%s] namespace must not start with heads/ or tags/ (%s would become a branch or a tag), "
                          "not %r" % (table, what, ns))
    remote = values["remote"]
    if not remote or re.search(r"\s", remote) or remote.startswith("-"):
        raise ConfigError("[%s] remote must be the name of a git remote, not %r" % (table, remote))


def _validate_claims(claims):
    """TC-D84 (4): the `[claims]` keys are checked even when claims are switched off, so a typo shows."""
    _validate_ref_settings("claims", claims, "a claim")
    if claims["stale_days"] < 1:
        raise ConfigError("[claims] stale_days must be at least 1")


def _validate(data):
    """Raises ConfigError when the merged settings cannot be used."""
    p, lay, ids, out = data["project"], data["layout"], data["ids"], data["output"]
    _rel_path("[project] docs", p["docs"])
    _rel_path("[project] readme", p["readme"])
    if p["stale_days"] < 1:
        raise ConfigError("[project] stale_days must be at least 1")
    for key in ("design_file", "implementation_file", "history_dir"):
        if not lay[key] or "/" in lay[key] or "\\" in lay[key]:
            raise ConfigError("[layout] %s must be a plain name, not %r" % (key, lay[key]))
    if lay["design_file"] == lay["implementation_file"]:
        raise ConfigError("[layout] design_file and implementation_file must differ")
    for n in lay["top_level_ignore"]:
        _rel_path("[layout] top_level_ignore entry", n)
    for n in lay["unlisted_dirs"]:
        _rel_path("[layout] unlisted_dirs entry", n)
    for a in lay["diagram_aliases"]:
        if not re.fullmatch(r"\w+=\w+", a):
            raise ConfigError("[layout] diagram_aliases entries look like 'KS=KE', not %r" % a)
    if not re.fullmatch(r"[A-Za-z_]\w*", data["approval"]["bypass_env"]):
        raise ConfigError("[approval] bypass_env must be an environment variable name, not %r"
                          % data["approval"]["bypass_env"])
    man = data["manual"]
    _rel_path("[manual] folder", man["folder"])
    if not re.fullmatch(r"[A-Za-z][\w-]*", man["covers_keyword"]):
        raise ConfigError("[manual] covers_keyword must be a plain word, not %r" % man["covers_keyword"])
    if not man["stub_marker"].strip():
        raise ConfigError("[manual] stub_marker must not be empty")
    try:
        rx = re.compile(ids["prefix"])
    except re.error as e:
        raise ConfigError("[ids] prefix is not a valid regex: %s" % e)
    if rx.groups:
        raise ConfigError("[ids] prefix must not contain capturing groups (use (?:...))")
    if rx.match(""):
        raise ConfigError("[ids] prefix must not match the empty string")
    if not re.fullmatch(r"[A-Z]+", ids["project_prefix"]):
        raise ConfigError("[ids] project_prefix must be capital letters, not %r" % ids["project_prefix"])
    if rx.fullmatch(ids["project_prefix"]):
        raise ConfigError("[ids] project_prefix %r could be a subsystem prefix (it matches [ids] prefix)"
                          % ids["project_prefix"])
    _rel_path("[changes] folder", data["changes"]["folder"])
    _rel_path("[goals] folder", data["goals"]["folder"])
    if data["goals"]["folder"] == data["changes"]["folder"]:
        raise ConfigError("[goals] folder and [changes] folder must differ")
    for key, value in out.items():
        if key == "icon" and not value:  # OV-D58: empty turns the icon off
            continue
        _rel_path("[output] %s" % key, value)
    if out["icon"] and not re.search(r"\.(svg|png|ico)$", out["icon"], re.I):
        raise ConfigError("[output] icon %s must be a .svg, .png or .ico file" % out["icon"])
    src = data["source"]
    for r in src["roots"]:
        _rel_path("[source] roots entry", r)
    for d in src["skip_dirs"]:
        if not d or "/" in d or "\\" in d:
            raise ConfigError("[source] skip_dirs entries must be plain folder names, not %r" % d)
    for lang in src["languages"]:
        if lang not in languages.ADAPTERS:
            raise ConfigError("[source] languages names %r; the adapters are %s" % (lang, ", ".join(languages.ADAPTERS)))
    if src["test_name"]:
        try:
            rx = re.compile(src["test_name"])
        except re.error as e:
            raise ConfigError("[source] test_name is not a valid regex: %s" % e)
        if not {"prefix", "number"} <= set(rx.groupindex):
            raise ConfigError("[source] test_name needs the named groups (?P<prefix>...) and (?P<number>...)")
    if not src["python_tests"] or not all(src["python_tests"]):
        raise ConfigError("[source] python_tests needs at least one glob pattern, none of them empty")
    ev = data["evidence"]
    for e in ev["extensions"]:
        if not re.fullmatch(r"\.\w+", e):
            raise ConfigError("[evidence] extensions entries look like '.rs', not %r" % e)
    for d in ev["ignore_dirs"]:
        if not d or "/" in d or "\\" in d:
            raise ConfigError("[evidence] ignore_dirs entries must be plain folder names, not %r" % d)
    try:
        languages.by_extension(src["languages"])
    except ValueError as e:
        raise ConfigError("[source] languages: %s" % e)
    own = data["project"]["name"].lower()
    if own in data["projects"]:
        raise ConfigError("[projects.%s] is this project itself; list only other projects" % own)
    for e in data["worktree"]["copy"]:
        _rel_path("[worktree] copy entry", e)
    for e in data["consolidate"]["ignore"]:
        _rel_path("[consolidate] ignore entry", e)
    for e in data["consolidate"]["history_files"]:
        _rel_path("[consolidate] history_files entry", e)
    if data["consolidate"]["batch"] < 1:  # TC-D133 (4)
        raise ConfigError("[consolidate] batch must be at least 1")
    if data["perf"]["json"]:
        _rel_path("[perf] json", data["perf"]["json"])
    _validate_claims(data["claims"])
    if data["live"]["stale_minutes"] < 1:  # TC-D127 (6)
        raise ConfigError("[live] stale_minutes must be at least 1")
    _validate_ref_settings("ids", ids, "a reservation")  # TC-D112 (5): also when switched off
    cns, ins = data["claims"]["namespace"], ids["namespace"]
    if ins == cns or ins.startswith(cns + "/"):
        raise ConfigError("[ids] namespace %r must differ from the [claims] namespace %r and not lie inside it" % (ins, cns))
    for d in data["checks"]["unknown_prefix_skip"]:
        _rel_path("[checks] unknown_prefix_skip entry", d)
    if data["checks"]["modification_chain_depth"] < 0:
        raise ConfigError("[checks] modification_chain_depth must be 0 (off) or more")
    limit = data["checks"]["decision_max_chars"]
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ConfigError("[checks] decision_max_chars must be a whole number of at least 1, not %r" % (limit,))
    kinds = []
    for k in data["checks"]["disable_kinds"]:
        k = RENAMED_KINDS.get(k, k)  # TC-D138 (2): an old name is read as the new kind
        if k not in kinds:
            kinds.append(k)
    data["checks"]["disable_kinds"] = kinds
    for k in kinds:
        if k not in ALL_KINDS:
            raise ConfigError("[checks] disable_kinds names %r, which is not a finding kind" % k)


def _merge(user, where):
    """The defaults overridden by the user's tables; an unknown table or key is an error."""
    data = {t: (dict(v) if t != "projects" else {k: dict(w) for k, w in v.items()}) for t, v in DEFAULTS.items()}
    data["projects"] = {}
    for key in ("top_level_ignore", "unlisted_dirs", "diagram_aliases"):
        data["layout"][key] = list(DEFAULTS["layout"][key])
    data["manual"]["ignore_files"] = list(DEFAULTS["manual"]["ignore_files"])
    data["checks"]["disable_kinds"] = []
    data["checks"]["unknown_prefix_skip"] = []
    data["worktree"]["copy"] = []
    data["consolidate"]["ignore"] = []
    data["consolidate"]["history_files"] = list(DEFAULTS["consolidate"]["history_files"])
    data["notify"]["urls"] = []
    for key in ("roots", "skip_dirs", "languages", "python_tests"):
        data["source"][key] = list(DEFAULTS["source"][key])
    for key in ("extensions", "ignore_dirs"):
        data["evidence"][key] = list(DEFAULTS["evidence"][key])
    for table, body in user.items():
        if table == "schema":
            continue
        if table not in DEFAULTS:
            raise ConfigError("%s: unknown table [%s]" % (where, table))
        if not isinstance(body, dict):
            raise ConfigError("%s: [%s] must be a table" % (where, table))
        if table == "projects":  # MC-D7: any lower-case name, each with the optional keys path and url
            for name, entry in body.items():
                if not re.fullmatch(r"[a-z][a-z0-9]*", name):
                    raise ConfigError("%s: [projects.%s] the name must be lower-case letters and digits, starting with a "
                                      "letter" % (where, name))
                if not isinstance(entry, dict):
                    raise ConfigError("%s: [projects.%s] must be a table" % (where, name))
                for key, value in entry.items():
                    if key not in PROJECT_KEYS:
                        raise ConfigError("%s: unknown key %s in [projects.%s]" % (where, key, name))
                    if not isinstance(value, str) or not value.strip() or value != value.strip():
                        raise ConfigError("%s: [projects.%s] %s must be a non-empty string" % (where, name, key))
                data["projects"][name] = dict(entry)
            continue
        if table == "init":  # TC-D32 (3): any question id, each answer a string
            for key, value in body.items():
                if not re.fullmatch(r"[a-z][a-z0-9-]*", key) or not isinstance(value, str):
                    raise ConfigError("%s: [init] %s must be an answer written as a string, under a question id"
                                      % (where, key))
                data["init"][key] = value
            continue
        for key, value in body.items():
            if key not in DEFAULTS[table]:
                raise ConfigError("%s: unknown key %s in [%s]" % (where, key, table))
            if (table, key) == ("notify", "glyph"):  # MC-D13
                _check_glyph("%s: [notify] glyph" % where, value)
            else:
                _check_type("%s: [%s] %s" % (where, table, key), value, DEFAULTS[table][key])
            data[table][key] = list(value) if isinstance(value, list) else value
    # MC-D10. Checked here rather than in _validate so that the message names the file that holds the URL; it must not
    # repeat the value, which holds a token.
    for i, url in enumerate(data["notify"]["urls"], 1):
        if not NOTIFY_URL.fullmatch(url):
            raise ConfigError("%s: [notify] urls entry %d must be a URL of the form <scheme>://..." % (where, i))
    for key, name in IN_DOCS.items():
        if key not in user.get("output", {}):
            data["output"][key] = data["project"]["docs"].rstrip("/") + "/" + name
    return data


class Config:
    """The validated settings. `data` is the merged nested dict (what --show-config prints)."""

    def __init__(self, data, local_file=None, local_keys=(), shared_file=None, shared_notify_urls=0, icon_given=False):
        self.data = data
        self.icon_given = icon_given  # OV-D58: [output] icon was set, so a missing file is an error, not "no icon"
        self.shared_file = shared_file  # the dq-design.toml that was read from disk, None for text without a file
        self.shared_notify_urls = shared_notify_urls  # how many [notify] urls that file holds (MC-D10)
        self.local_file = local_file  # MC-D8: where dq-design.local.toml is (or would be), None for text without a file
        self.local_keys = frozenset(local_keys)  # the paths of the values that it set, as tuples of keys

    def project_checkout(self, name, root):
        """The absolute folder of the local checkout of a listed project, or None when it has no path (MC-D7)."""
        path = self.data["projects"].get(name, {}).get("path")
        return os.path.normpath(os.path.join(root, path)) if path else None

    # [project]
    name = property(lambda self: self.data["project"]["name"])
    docs = property(lambda self: self.data["project"]["docs"])
    readme = property(lambda self: self.data["project"]["readme"])
    stale_days = property(lambda self: self.data["project"]["stale_days"])
    # [layout]
    design_file = property(lambda self: self.data["layout"]["design_file"])
    implementation_file = property(lambda self: self.data["layout"]["implementation_file"])
    history_dir = property(lambda self: self.data["layout"]["history_dir"])
    top_level_ignore = property(lambda self: list(self.data["layout"]["top_level_ignore"]))
    unlisted_dirs = property(lambda self: list(self.data["layout"]["unlisted_dirs"]))
    diagram_aliases = property(lambda self: dict(a.split("=") for a in self.data["layout"]["diagram_aliases"]))
    # [approval], [manual]
    bypass_env = property(lambda self: self.data["approval"]["bypass_env"])
    manual_folder = property(lambda self: self.data["manual"]["folder"])
    covers_keyword = property(lambda self: self.data["manual"]["covers_keyword"])
    stub_marker = property(lambda self: self.data["manual"]["stub_marker"])
    manual_ignore_files = property(lambda self: list(self.data["manual"]["ignore_files"]))
    # [ids]
    prefix = property(lambda self: self.data["ids"]["prefix"])
    project_prefix = property(lambda self: self.data["ids"]["project_prefix"])
    ids_enabled = property(lambda self: self.data["ids"]["enabled"])
    ids_remote = property(lambda self: self.data["ids"]["remote"])
    ids_namespace = property(lambda self: self.data["ids"]["namespace"])
    # [changes]
    changes_folder = property(lambda self: self.data["changes"]["folder"])
    # [goals]
    goals_folder = property(lambda self: self.data["goals"]["folder"])
    goal_word = property(lambda self: GOAL_WORD)
    # [projects]
    projects = property(lambda self: {n: dict(e) for n, e in self.data["projects"].items()})
    # [worktree]
    worktree_copy = property(lambda self: list(self.data["worktree"]["copy"]))
    # [notify]
    notify_urls = property(lambda self: list(self.data["notify"]["urls"]))
    glyph_given = property(lambda self: self.data["notify"]["glyph"] is not None)

    def notify_glyph(self, root=None):
        """The glyph that marks the project in a notification (MC-D13): the set value (empty is off), else one of nine
        squares picked by the SHA-256 of the project name, or of the name of the root folder."""
        given = self.data["notify"]["glyph"]
        if given is not None:
            return given
        name = self.name or (os.path.basename(os.path.abspath(root)) if root else "")
        digest = hashlib.sha256(name.encode("utf-8")).digest()
        return GLYPH_SQUARES[int.from_bytes(digest, "big") % len(GLYPH_SQUARES)]
    # [claims]
    claims_enabled = property(lambda self: self.data["claims"]["enabled"])
    claims_remote = property(lambda self: self.data["claims"]["remote"])
    claims_namespace = property(lambda self: self.data["claims"]["namespace"])
    claims_stale_days = property(lambda self: self.data["claims"]["stale_days"])
    # [work]
    work_commit_per_item = property(lambda self: self.data["work"]["commit_per_implementation_item"])
    # [consolidate]
    consolidate_ignore = property(lambda self: list(self.data["consolidate"]["ignore"]))
    consolidate_history_files = property(lambda self: list(self.data["consolidate"]["history_files"]))
    consolidate_batch = property(lambda self: self.data["consolidate"]["batch"])
    # [perf]
    perf_timings = property(lambda self: self.data["perf"]["timings"])
    perf_json = property(lambda self: self.data["perf"]["json"])
    # [status]
    decision_max_chars = property(lambda self: self.data["checks"]["decision_max_chars"])  # CX-D49
    status_git_age = property(lambda self: self.data["status"]["git_age"])
    live_enabled = property(lambda self: self.data["live"]["enabled"])
    live_stale_minutes = property(lambda self: self.data["live"]["stale_minutes"])
    # [init]
    init_answers = property(lambda self: dict(self.data["init"]))
    # [source]
    source_roots = property(lambda self: list(self.data["source"]["roots"]))
    skip_dirs = property(lambda self: list(self.data["source"]["skip_dirs"]))
    languages = property(lambda self: list(self.data["source"]["languages"]))
    test_name = property(lambda self: self.data["source"]["test_name"])
    python_tests = property(lambda self: list(self.data["source"]["python_tests"]))
    # [evidence]
    evidence_ext = property(lambda self: list(self.data["evidence"]["extensions"]))
    evidence_ignore_dirs = property(lambda self: list(self.data["evidence"]["ignore_dirs"]))
    # [output]
    html = property(lambda self: self.data["output"]["html"])
    markdown = property(lambda self: self.data["output"]["markdown"])
    json = property(lambda self: self.data["output"]["json"])
    baseline = property(lambda self: self.data["output"]["baseline"])
    icon = property(lambda self: self.data["output"]["icon"])

    def letter(self, kind):
        """The letter of a kind of id: letter("decision") is "D" (TC-D81)."""
        return LETTERS[kind]

    def status_words(self, kind):
        """The status words of a kind, in the order of the table."""
        return list(STATUS_DEFAULTS[kind])

    def disabled_kinds(self):
        """Every finding kind that is switched off, by its group or by disable_kinds."""
        off = set(self.data["checks"]["disable_kinds"])
        for group, kinds in CHECK_GROUPS.items():
            if not self.data["checks"][group]:
                off.update(kinds)
        return off

    def enabled(self, group):
        return self.data["checks"][group]


def default_config():
    return Config(_merge({}, "defaults"))


def _parse(text, where):
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        raise ConfigSyntaxError("%s: %s" % (where, e))


def _deep_merge(base, local):
    """`base` with `local` laid over it: tables key by key, any other value (a scalar or a list) replaced whole (MC-D8)."""
    out = dict(base)
    for key, value in local.items():
        out[key] = _deep_merge(out[key], value) if isinstance(value, dict) and isinstance(out.get(key), dict) else value
    return out


def _leaf_paths(table, prefix=()):
    """The paths, as tuples of keys, of every value in a nested dict that is not itself a table."""
    for key, value in table.items():
        if isinstance(value, dict):
            yield from _leaf_paths(value, prefix + (key,))
        else:
            yield prefix + (key,)


def _error(user, where):
    """The message of the first problem of the settings `user` once merged over the defaults, or None."""
    try:
        _validate(_merge(user, where))
    except ConfigError as e:
        return str(e)
    return None


def load_text(text, where, local_text=None, local_where=None, local_file=None):
    """Parse and validate a dq-design.toml from text (CX-D12), with the text of a dq-design.local.toml laid over it
    (MC-D8). A problem in the local file is reported under its own name."""
    user = _parse(text, where)
    if user.get("schema") != SCHEMA or isinstance(user.get("schema"), bool):
        raise ConfigError("%s: it must start with schema = %d" % (where, SCHEMA))
    # MC-D10: counted before the local file is laid over, because a list there replaces the whole list
    notify = user.get("notify")
    urls = notify.get("urls") if isinstance(notify, dict) else None
    shared_notify_urls = len(urls) if isinstance(urls, list) else 0
    local_keys = ()
    shared = user
    if local_text is not None:
        local = _parse(local_text, local_where)
        if "schema" in local and (local["schema"] != SCHEMA or isinstance(local["schema"], bool)):
            raise ConfigError("%s: schema must be %d, as in %s" % (local_where, SCHEMA, where))
        _merge(local, local_where)  # the same rules as the shared file, with the message naming the local one
        local_keys = set(_leaf_paths({k: v for k, v in local.items() if k != "schema"}))
        user = _deep_merge(user, local)
    data = _merge(user, where)
    try:
        _validate(data)
    except ConfigError as e:
        # MC-D8: the local file is named unless the shared file has the same problem without it
        blame = local_where if local_text is not None and _error(shared, where) != str(e) else where
        raise ConfigError("%s: %s" % (blame, e))
    return Config(data, local_file, local_keys, where if local_file else None, shared_notify_urls,
                  "icon" in user.get("output", {}))


def _read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8")
    except UnicodeDecodeError as e:
        raise ConfigError("%s: %s" % (path, e))


def load(root, path=None):
    """The config of the project at `root`: dq-design.toml there, or the file `path`; the defaults without a file.
    A dq-design.local.toml next to that file is laid over it (MC-D8)."""
    where = path or os.path.join(root, CONFIG_NAME)
    local_where = os.path.join(os.path.dirname(os.path.abspath(where)), LOCAL_NAME)
    if not os.path.exists(where):
        if path:
            raise ConfigError("%s does not exist" % path)
        return default_config()
    local_text = _read(local_where) if os.path.isfile(local_where) else None
    return load_text(_read(where), where, local_text, local_where, local_where)


def _usable(table, key, value, where):
    """None when the setting `[table] key = value` alone is accepted, else the reason it is not (TC-D144 (4))."""
    user = {table: {key: value}}
    if table not in ("projects", "init") and key not in DEFAULTS[table]:
        return "unknown key %s in [%s]" % (key, table)
    try:
        _validate(_merge(user, where))
    except ConfigError as e:
        text = str(e)
        return text[len(where) + 2:] if text.startswith(where + ": ") else text
    return None


def _sanitize(user, where, problems):
    """`user` without the tables and keys that are unknown or invalid, each one named in `problems` (TC-D144 (4))."""
    out = {}
    for table, body in user.items():
        if table == "schema":
            if body != SCHEMA or isinstance(body, bool):
                problems.append("%s: schema must be %d" % (where, SCHEMA))
            out[table] = SCHEMA
            continue
        if table not in DEFAULTS:
            problems.append("%s: unknown table [%s]" % (where, table))
            continue
        if not isinstance(body, dict):
            problems.append("%s: [%s] must be a table" % (where, table))
            continue
        kept = {}
        for key, value in body.items():
            reason = _usable(table, key, value, where)
            if reason:
                problems.append("%s: [%s] %s: %s" % (where, table, key, reason))
            else:
                kept[key] = value
        out[table] = kept
    return out


def load_lenient(root, path=None):
    """(config, problems) of the project at `root`, for `init` (TC-D144 (4)): an unknown table or key, or a value that is
    invalid, takes its default and is named in `problems`. A TOML syntax error is still a ConfigError, and so is a
    combination of valid settings that cannot be used together."""
    where = path or os.path.join(root, CONFIG_NAME)
    local_where = os.path.join(os.path.dirname(os.path.abspath(where)), LOCAL_NAME)
    if not os.path.exists(where):
        if path:
            raise ConfigError("%s does not exist" % path)
        return default_config(), []
    problems = []
    user = _sanitize(_parse(_read(where), where), where, problems)
    local_text = _read(local_where) if os.path.isfile(local_where) else None
    local_keys = ()
    if local_text is not None:
        local = _sanitize(_parse(local_text, local_where), local_where, problems)
        local_keys = set(_leaf_paths({k: v for k, v in local.items() if k != "schema"}))
        user = _deep_merge(user, local)
    notify = user.get("notify")
    urls = notify.get("urls") if isinstance(notify, dict) else None
    data = _merge(user, where)
    try:
        _validate(data)
    except ConfigError as e:
        raise ConfigError("%s: %s" % (where, e))
    return Config(data, local_where, local_keys, where, len(urls) if isinstance(urls, list) else 0,
                  "icon" in user.get("output", {})), problems


def _key(k):
    return k if re.fullmatch(r"[A-Za-z0-9_-]+", k) else json.dumps(k)


def _value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "[" + ", ".join(json.dumps(x) for x in v) + "]"
    return json.dumps(v, ensure_ascii=False) if isinstance(v, str) else str(v)  # an emoji is not a \u surrogate pair


def with_init_answers(text, answers):
    """`text` of a dq-design.toml with its [init] table holding `answers` (TC-D32 (3)).

    The table is replaced where it is, or added at the end; every other line is left as it is, and the line endings of
    the file are kept. Running it again with the same answers returns the same text."""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines()
    block = ["[init]"] + ["%s = %s" % (_key(k), json.dumps(v)) for k, v in answers.items()]
    start = next((i for i, line in enumerate(lines) if re.fullmatch(r"\s*\[init\]\s*(#.*)?", line)), None)
    if start is None:
        while lines and not lines[-1].strip():
            lines.pop()
        new = lines + ([""] if lines else []) + block
    else:
        end = start + 1
        while end < len(lines) and not lines[end].lstrip().startswith("["):
            end += 1
        new = lines[:start] + block + ([""] if end < len(lines) else []) + lines[end:]
    return nl.join(new) + nl


def mask_url(url):
    """A [notify] URL as it may be shown: the scheme only, since the rest holds a token (MC-D10)."""
    return "%s://****" % url.partition("://")[0]


def dump(cfg, root=None):
    """The settings as the text of a dq-design.toml (what --show-config prints)."""
    out = ["# dq-design %s" % package_version(), "schema = %d" % SCHEMA]  # TC-D9
    for table, body in cfg.data.items():
        if table in ("init", "projects") and not body:  # no empty table for a project that has none
            continue

        def line(path, k, v):  # MC-D8 (6): a value that came from the local file says so
            if path == ("notify", "urls"):  # MC-D10: the URLs hold tokens
                v = [mask_url(url) for url in v]
            mark = "  # from %s" % LOCAL_NAME if path in cfg.local_keys else ""
            if path == ("notify", "glyph"):  # MC-D13 (3): the value in use, and whether it is set or the default
                v = cfg.notify_glyph(root)
                mark = mark or ("  # set" if cfg.glyph_given else "  # default, picked by the SHA-256 of the project name")
            return "%s = %s%s" % (_key(k), _value(v), mark)

        if table == "projects":
            for sub, words in body.items():
                out += ["", "[%s.%s]" % (table, _key(sub))] + [line((table, sub, w), w, r) for w, r in words.items()]
        else:
            out += ["", "[%s]" % table] + [line((table, k), k, v) for k, v in body.items()]
    return "\n".join(out) + "\n"
