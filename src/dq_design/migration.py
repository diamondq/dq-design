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
"""Migration Steps and the migrating run of `init` (TC-D144, TC-D145, P-C143).

A Migration Step is one unit of work that a release asks of a project: an id, the release that introduced it,
instructions for the AI, an optional check and an optional automatic fix. The check returns what is wrong (a list of
lines, empty when clean), is idempotent and reads the files as they are. `steps()` is the registry, in the order the
steps run; a later implementation item adds its steps to `STEPS`."""

import os
import re
import tomllib
from dataclasses import dataclass
from typing import Callable, Optional

from . import project_state


@dataclass(frozen=True)
class Step:
    """One Migration Step (TC-D145 (1)). `release` None means every release (a built-in step, TC-D145 (3))."""

    id: str
    release: Optional[str]
    instructions: str
    check: Optional[Callable] = None  # (Context) -> list of lines, empty when clean
    fix: Optional[Callable] = None  # (Context) -> None


@dataclass
class Context:
    """What a check or a fix may read: the project root, its settings (read leniently), the problems found in them and
    the state file as it was read."""

    root: str
    cfg: object
    problems: list
    state: project_state.ProjectState
    state_error: Optional[str] = None


def _state_file_check(ctx):
    """The state file of an unversioned project is missing, or cannot be read (TC-D145 (3)). It reads the disk, not
    `ctx.state`, so the check is right after the fix."""
    try:
        current = project_state.read(ctx.root)
    except project_state.StateError as e:
        return ["%s cannot be used: %s" % (project_state.FILE_NAME, e)]
    if not current.present:
        return ["%s is missing (the project is unversioned)" % project_state.FILE_NAME]
    return []


def _state_file_fix(ctx):
    """Create the file at the oldest release in use, so that the steps after it run (TC-D141, TC-D144 (2))."""
    project_state.write(ctx.root, project_state.ProjectState(version=project_state.UNVERSIONED, present=True))


def _stub_lines(ctx):
    from . import skill
    lines = []
    for rel_path, found in skill.find_stale_stubs(ctx.root):
        lines.append("%s is %s (running dq-design is %s)"
                     % (rel_path, "missing its version marker" if found is None else "at version %s" % found,
                        skill.package_version()))
    return lines


def _stub_fix(ctx):
    """Rewrite each installed stub that is stale, and leave a current one alone (TC-D13, TC-D145 (3))."""
    from . import skill
    for rel_path, _ in skill.find_stale_stubs(ctx.root):
        skill.install_stub(os.path.join(ctx.root, *rel_path.split("/")), force=True, root=ctx.root)


# TC-D145 (1), TC-D146: each Migration Step below names the release in which the change it migrates arrived (the
# CHANGELOG entry), so a project at an older version runs it and one at or past that release does not.

# TC-D146 (2), TC-D81: the settings removed from `dq-design.toml`, each with the value the tool used to default to. A
# value equal to it is removed automatically; any other value is the project's own and is left for the AI.
_OLD_LETTERS = {"decision": "D", "question": "Q", "research": "R", "implementation": "I", "change": "C", "goal": "G"}
_OLD_GOAL_WORD = "goal"
_OLD_STATUS = {
    "decision": {"proposed": "proposed", "approved": "approved", "deferred": "deferred", "superseded by": "superseded"},
    "question": {"open": "open", "open proposed by": "open-proposed", "deferred": "deferred", "settled by": "settled",
                 "folded into": "folded", "dropped": "dropped"},
    "research": {"todo": "todo", "deferred": "deferred", "done": "done"},
    "implementation": {"todo": "todo", "blocked": "blocked", "in progress": "active", "done": "done",
                       "dropped": "dropped"},
    "change": {"open": "open", "accepted": "accepted", "deferred": "deferred", "done": "done", "rejected": "rejected",
               "folded into": "folded"},
    "goal": {"planned": "planned", "active": "active", "done": "done", "dropped": "dropped"},
}
_HEADER_RE = re.compile(r"^\s*\[\s*([^\[\]]+?)\s*\]\s*(#.*)?$")
_KEY_RE = re.compile(r"^\s*([A-Za-z0-9_-]+|\"[^\"]*\")\s*=")


def _config_path(ctx):
    from . import config
    return os.path.join(ctx.root, config.CONFIG_NAME)


def _removed_settings(ctx):
    """The removed settings that `dq-design.toml` sets, read as it is: [(where, is_default, shown value)]."""
    try:
        with open(_config_path(ctx), "rb") as fh:
            data = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError):
        return []  # a missing or unreadable file is not this step's business; the run reports it
    found = []
    ids = data.get("ids")
    if isinstance(ids, dict):
        for kind, letter in _OLD_LETTERS.items():
            if kind in ids:
                found.append(("[ids] %s" % kind, ids[kind] == letter, repr(ids[kind])))
    goals = data.get("goals")
    if isinstance(goals, dict) and "word" in goals:
        found.append(("[goals] word", goals["word"] == _OLD_GOAL_WORD, repr(goals["word"])))
    status = data.get("status")
    if isinstance(status, dict):
        for kind, table in status.items():
            if isinstance(table, dict) or kind in _OLD_STATUS:
                found.append(("[status.%s]" % kind, kind in _OLD_STATUS and table == _OLD_STATUS[kind],
                              "%d word(s)" % len(table) if isinstance(table, dict) else repr(table)))
    return found


def _removed_settings_check(ctx):
    lines = []
    for where, default, shown in _removed_settings(ctx):
        if default:
            lines.append("%s = %s is a removed setting and equals the old default; remove it" % (where, shown))
        else:
            lines.append("%s = %s is a removed setting with the project's own value; move the project to the fixed "
                         "letters, status words and goal word (TC-D81), then delete the setting" % (where, shown))
    return lines


def _removed_settings_fix(ctx):
    """Remove, line by line, the removed settings whose value is the default, and leave the rest (TC-D146 (2)). The
    result must still be valid TOML, or the file is not touched."""
    path = _config_path(ctx)
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    gone = {where for where, default, _ in _removed_settings(ctx) if default}
    out, table, skipping = [], "", False
    for line in text.splitlines(keepends=True):
        header = _HEADER_RE.match(line)
        if header:
            table = re.sub(r"\s*\.\s*", ".", header.group(1))
            skipping = "[%s]" % table in gone
            if skipping:
                continue
        elif skipping:
            continue
        else:
            key = _KEY_RE.match(line)
            if key and "[%s] %s" % (table, key.group(1).strip('"')) in gone:
                continue
        out.append(line)
    new = "".join(out)
    try:
        tomllib.loads(new)
    except tomllib.TOMLDecodeError:
        return
    if new != text:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new)


def _agent_hooks_check(ctx):
    from . import agent_hooks
    return agent_hooks.stale(ctx.root)


def _agent_hooks_fix(ctx):
    """Rewrite the launcher copies and add the missing events, with the writer of `init --agent-hooks` (TC-D146 (3))."""
    from . import agent_hooks
    agent_hooks.refresh(ctx.root)


def _ci_workflow_check(ctx):
    from . import ci_workflow
    return ci_workflow.stale(ctx.root)


def _ci_workflow_fix(ctx):
    """Regenerate the workflow with the writer of `init --ci github --force` (TC-D146 (4))."""
    from . import ci_workflow
    ci_workflow.refresh(ctx.root)


def _baselined_ids(ctx):
    """The ids that design-baseline.txt holds as a `decision-unarchived` finding (TC-D146 (5))."""
    path = os.path.join(ctx.root, *ctx.cfg.baseline.split("/"))
    try:
        with open(path, encoding="utf-8") as fh:
            lines = [l for l in fh if l.startswith("decision-unarchived ")]
    except OSError:
        return set()
    return {m for l in lines for m in re.findall(r"[A-Z][A-Za-z]*-D\d+", l)}


def _unarchived(ctx):
    """[(id, file, line, baselined, word)] of the superseded and replaced decisions whose text is still in a design.md."""
    from . import archive_move
    from .grammar import Grammar
    grammar = Grammar(ctx.cfg, ctx.root)
    baselined = _baselined_ids(ctx)
    found = []
    for path in archive_move.design_files(grammar):
        try:
            for ident, line, word in archive_move.unarchived_words(path, grammar):
                found.append((ident, grammar.rel(path), line, ident in baselined, word))
        except (archive_move.ArchiveError, OSError, UnicodeDecodeError):
            continue  # a file that cannot be read safely is reported by `check` and by `archive`
    return found


def _archive_superseded_check(ctx):
    lines = []
    for ident, rel, line, baselined, word in _unarchived(ctx):
        where = "%s (%s:%d) is %s and its text is still in design.md" % (ident, rel, line, word)
        if baselined:
            lines.append("%s, and the project baselined that finding: ask the user whether to archive it now (then run "
                         "`dq-design archive`, and `dq-design baseline update` to drop the entry); do not decide it"
                         % where)
        else:
            lines.append(where)
    return lines


def _archive_superseded_fix(ctx):
    """Run `dq-design archive` on the decisions the project did not baseline (TC-D146 (5)); a baselined one stays."""
    from . import archive_move
    from .grammar import Grammar
    grammar = Grammar(ctx.cfg, ctx.root)
    skip = {ident for ident, _, _, baselined, _w in _unarchived(ctx) if baselined}
    for path in archive_move.design_files(grammar):
        archive_move.archive_file(path, grammar, skip)


def _baseline_path(ctx):
    return os.path.join(ctx.root, *ctx.cfg.baseline.split("/"))


def _old_kinds_in_config(ctx):
    """The old finding kind names that `[checks] disable_kinds` of dq-design.toml holds, read as written."""
    try:
        with open(_config_path(ctx), "rb") as fh:
            data = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError):
        return []
    checks = data.get("checks")
    kinds = checks.get("disable_kinds") if isinstance(checks, dict) else None
    if not isinstance(kinds, list):
        return []
    from .config import RENAMED_KINDS
    return [k for k in kinds if isinstance(k, str) and k in RENAMED_KINDS]


def _old_kinds_in_baseline(ctx):
    """[(line number, old kind)] of the baseline lines that name an old finding kind."""
    from .config import RENAMED_KINDS
    try:
        with open(_baseline_path(ctx), encoding="utf-8", newline="") as fh:
            lines = fh.read().split("\n")
    except (OSError, UnicodeDecodeError):
        return []
    return [(n, l.partition(" ")[0]) for n, l in enumerate(lines, 1)
            if not l.startswith("#") and l.partition(" ")[0] in RENAMED_KINDS]


def _renamed_kinds_check(ctx):
    from .config import CONFIG_NAME, RENAMED_KINDS
    lines = ["%s [checks] disable_kinds names %s, which is now %s" % (CONFIG_NAME, k, RENAMED_KINDS[k])
             for k in _old_kinds_in_config(ctx)]
    rel = ctx.cfg.baseline
    lines += ["%s:%d names the old finding kind %s, which is now %s" % (rel, n, k, RENAMED_KINDS[k])
              for n, k in _old_kinds_in_baseline(ctx)]
    return lines


def _rename_in_config(text):
    """`text` with each old kind name inside the `disable_kinds` value of `[checks]` replaced by the new one."""
    from .config import RENAMED_KINDS
    out, table, inside, depth = [], "", False, 0
    for line in text.splitlines(keepends=True):
        if not inside:
            header = _HEADER_RE.match(line)
            if header:
                table = re.sub(r"\s*\.\s*", ".", header.group(1))
            else:
                key = _KEY_RE.match(line)
                if table == "checks" and key and key.group(1).strip('"') == "disable_kinds":
                    inside, depth = True, 0
        if inside:
            line = re.sub(r"([\"'])([A-Za-z0-9_-]+)\1",
                          lambda m: m.group(1) + RENAMED_KINDS.get(m.group(2), m.group(2)) + m.group(1), line)
            depth += line.count("[") - line.count("]")
            if depth <= 0:
                inside = False
        out.append(line)
    return "".join(out)


def _renamed_kinds_fix(ctx):
    """Write the new names into dq-design.toml and the baseline (TC-D146 (6), TC-D138); the result of the toml must
    still be valid TOML, or the file is not touched."""
    if _old_kinds_in_config(ctx):
        path = _config_path(ctx)
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new = _rename_in_config(text)
        try:
            tomllib.loads(new)
        except tomllib.TOMLDecodeError:
            new = text
        if new != text:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(new)
    if _old_kinds_in_baseline(ctx):
        from .checks.baseline import renamed_line
        path = _baseline_path(ctx)
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        new = "\n".join(l if l.startswith("#") else renamed_line(l) for l in text.split("\n"))
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new)


def _tag_plan(ctx):
    from . import migrate_tags
    from .grammar import Grammar
    return migrate_tags.plan(Grammar(ctx.cfg, ctx.root))


def _tag_spellings_check(ctx):
    """The files that hold an old spelling (the rewrite of TC-D89 (2) would change them), then every line the grammar
    rejects that the rewrite cannot fix, with file, line and reason (TC-D89 (3), TC-D147 (2))."""
    result = _tag_plan(ctx)
    lines = []
    for rel in sorted(result.files):
        _, old, new = result.files[rel]
        changed = sum(1 for a, b in zip(old.splitlines(), new.splitlines()) if a != b)
        lines.append("%s holds %d line(s) with an old spelling of a tag, a change, a goal or an implementation item"
                     % (rel, changed))
    for rel, line, ident, reason in result.left:
        lines.append("%s:%d: %s: cannot be rewritten, fix it by hand: %s" % (rel, line, ident or "-", reason))
    return lines


def _tag_spellings_fix(ctx):
    """Write the rewrite of the old tag spellings (TC-D147 (1)): refuse to write over uncommitted changes to the files it would
    touch, so that the diff of the migration commit is the migration (TC-D89 (1)). The lines it cannot rewrite stay for
    the check to list."""
    from . import migrate_tags
    from .grammar import Grammar
    grammar = Grammar(ctx.cfg, ctx.root)
    result = migrate_tags.plan(grammar)
    if not result.files:
        return
    dirty = migrate_tags.uncommitted(grammar, sorted(result.files))
    if dirty is None:
        raise RuntimeError("cannot read the git status, so it cannot tell whether the files the rewrite would touch have "
                           "uncommitted changes")
    if dirty:
        raise RuntimeError("refusing to rewrite: uncommitted changes to files the rewrite would touch (%s); commit or "
                           "stash them first, so that the diff of the migration commit is the migration (TC-D89 (1))"
                           % ", ".join(dirty))
    migrate_tags.write_plan(result)


# The registry. The two built-in steps of every release come first (TC-D145 (3)); a step of a release is added after.
STEPS = [
    Step("state-file", None, "create " + project_state.FILE_NAME + " at the project root", _state_file_check,
         _state_file_fix),
    Step("skill-stubs", None, "refresh the installed skill stubs with `dq-design skill install-stub --force`",
         _stub_lines, _stub_fix),
    Step("tag-spellings", "0.3.17",
         "rewrite the old spellings of the tags of decisions, questions and research topics, of changes, goals and "
         "implementation items to the tag grammar; the lines listed with a file, a line and a reason are left for a "
         "person: fix each by hand, then run `dq-design init` again",
         _tag_spellings_check, _tag_spellings_fix),
    Step("removed-settings", "0.3.10",
         "remove the `[ids]` letters, the `[status.<kind>]` tables and `[goals] word` from dq-design.toml (TC-D81); "
         "a value that is not the old default is the project's own: rewrite the docs to the fixed vocabulary first",
         _removed_settings_check, _removed_settings_fix),
    Step("agent-hooks", "0.3.11",
         "rewrite the agent hook files and the launcher from this release with `dq-design init --agent-hooks`",
         _agent_hooks_check, _agent_hooks_fix),
    Step("ci-workflow", None,
         "regenerate the design-site workflow pinned to an older release with `dq-design init --ci github --force` "
         "(add `--public` when it deploys to GitHub Pages)",
         _ci_workflow_check, _ci_workflow_fix),
    Step("archive-superseded", "0.3.12",
         "move the text of each superseded or replaced decision into archive.md with `dq-design archive`; when the project "
         "baselined the finding `decision-unarchived`, put the question to the user (the step leaves that decision)",
         _archive_superseded_check, _archive_superseded_fix),
    Step("renamed-finding-kinds", "0.3.18",
         "write the new finding kind names in place of the old ones in `[checks] disable_kinds` of dq-design.toml and "
         "in the baseline file (TC-D138)",
         _renamed_kinds_check, _renamed_kinds_fix),
]


def steps():
    """The registry, in the order the steps run (TC-D145)."""
    return list(STEPS)


def find(step_id):
    return next((s for s in steps() if s.id == step_id), None)


def applies(step, version, running):
    """True when `step` is asked of a project at `version` that migrates to `running` (TC-D144 (2)): a step of every
    release, or one introduced after `version` and not after `running`."""
    if step.release is None:
        return True
    key = project_state.release_key(step.release)
    return project_state.release_key(version) < key <= project_state.release_key(running)


def check_lines(step, ctx):
    return list(step.check(ctx)) if step.check else []


def migrate(ctx, running, done_request=(), say=print):
    """The migrating run of `init` (TC-D144 (2), (3)). Returns the exit code: 0 with every step clean, 1 otherwise.

    The steps after `version` that are not done run in order: an automatic fix is followed by its check, a manual step
    is printed for the AI. Progress is written to the state file after each step, so an interrupted run keeps `target`
    and `done`; with every step clean it writes `version` at `running` and removes `target` and `done`."""
    if ctx.state_error or not project_state.is_release(ctx.state.version):
        if not ctx.state_error:
            ctx.state_error = "the version %r is not a dotted release" % ctx.state.version
        version = project_state.UNVERSIONED
    else:
        version = ctx.state.version
    if project_state.release_key(version) > project_state.release_key(running):
        say("error: this project needs dq-design %s or later (this is %s); install that release or a newer one"
            % (version, running))
        return 1
    done = list(ctx.state.done) if ctx.state.target == running and not ctx.state_error else []
    for step_id in done_request:  # TC-D144 (3)
        step = find(step_id)
        if step is None:
            say("error: --done %s: there is no Migration Step with that id (%s)"
                % (step_id, ", ".join(s.id for s in steps())))
            return 1
        if step.check is not None:
            say("error: --done %s: that Migration Step has a check; fix what the check finds, --done is for a step "
                "without one" % step_id)
            return 1
        if step_id not in done:
            done.append(step_id)

    def save():
        project_state.write(ctx.root, project_state.ProjectState(version=version, target=running, done=list(done),
                                                                 present=True))

    for problem in ctx.problems:
        say("note: %s; the default is used" % problem)
    say("dq-design init: migrating the project from %s to %s" % (version, running))
    unresolved = []
    started = False
    for step in steps():
        if not applies(step, version, running) or (step.check is None and step.id in done):
            continue
        found = check_lines(step, ctx)
        if step.check is not None and not found:
            continue  # TC-D145 (2): clean, so not pending
        if not started:
            save()  # record the target before the work begins, so an interrupted run keeps it
        started = True
        say("Migration Step %s (release %s): pending" % (step.id, step.release or "every"))
        for line in found:
            say("  found: %s" % line)
        if step.fix is None:
            say("  manual: %s" % step.instructions)  # TC-D144 (2): instructions for the AI
            if step.check is None:
                say("  then run: dq-design init --done %s" % step.id)
            unresolved.append(step.id)
            continue
        try:
            step.fix(ctx)
        except Exception as e:  # noqa: BLE001 - a failing fix is reported and leaves the step pending
            say("  fix failed: %s" % e)
            unresolved.append(step.id)
            continue
        after = check_lines(step, ctx)  # TC-D145 (2): an automatic fix is followed by its check, which must be clean
        if after:
            for line in after:
                say("  still found after the fix: %s" % line)
            say("  manual: %s" % step.instructions)  # what is left is for the AI or a person
            unresolved.append(step.id)
            continue
        say("  fixed")
        if step.id not in done:
            done.append(step.id)
        save()
    if unresolved:
        save()
        say("dq-design init: %d Migration Step(s) are not done (%s); do them and run `dq-design init` again"
            % (len(unresolved), ", ".join(unresolved)))
        return 1
    project_state.write(ctx.root, project_state.ProjectState(version=running, present=True))
    say("dq-design init: every Migration Step is done; %s is at %s" % (project_state.FILE_NAME, running))
    return 0
