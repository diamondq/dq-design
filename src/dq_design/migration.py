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


# The registry. The two built-in steps of every release come first (TC-D145 (3)); a step of a release is added after.
STEPS = [
    Step("state-file", None, "create " + project_state.FILE_NAME + " at the project root", _state_file_check,
         _state_file_fix),
    Step("skill-stubs", None, "refresh the installed skill stubs with `dq-design skill install-stub --force`",
         _stub_lines, _stub_fix),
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
