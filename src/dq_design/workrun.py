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
"""The implement run of `start-work` (TC-D97): the state it keeps, the start for each kind of target, the continuation
with its move-on checks, the progress count and the status lines.

The run is recorded in the calling session's state (`state.py`) under these keys, every value on one line:

- `work-target`: the id the run was started with; `work-kind`: `goal`, `change`, `implementation` or `research` (a run recorded by an earlier release holds `item`).
- `work-commit`: the answer about committing, `ask` (not asked yet), `yes` or `no`.
- `work-head` and `work-status`: the git `HEAD` and the `git status` (a JSON list of lines) at the start.
- `work-change`: the change being implemented (for a goal, the one that started last); `work-item`: the implementation item or research
  topic handed off and not yet checked.
- `work-claimed`: a JSON list of the ids this run claimed and has not released.
- `work-live`: a JSON list of the ids the run wrote into the live file (TC-D127), which `end-work` ends.
- `implementing-goal`, `implementing-change` and `implementing`: what the guides record for the session to show.

`end-work` (TC-I89) releases what `work-claimed` lists and deletes these keys. A refused step raises `WorkError`; the command prints it after `error:` and
exits with its code (1 for a stop of the run, 2 for a wrong command line or settings).
"""
import collections
import json
import os
import re

from . import agents as agents_mod
from .checks.source import path_tokens
from .model.impl import parse_impl
from . import claims as claims_mod
from . import git
from . import live as live_mod
from . import state as state_mod
from .model import goals as goals_model
from .model import ready as ready_model
from .model import show as show_model
from .model.docs import blockers as blocker_ids

TARGET, KIND, COMMIT, HEAD, STATUS = "work-target", "work-kind", "work-commit", "work-head", "work-status"
CHANGE, ITEM, CLAIMED = "work-change", "work-item", "work-claimed"
LIVE = "work-live"  # TC-D127: a JSON list of the ids the run wrote into the live file, so that `end-work` ends them
RUN_KEYS = (TARGET, KIND, COMMIT, HEAD, STATUS, CHANGE, ITEM, CLAIMED, LIVE)
GUIDE_KEYS = ("implementing-goal", "implementing-change", "implementing")
COMMIT_ANSWERS = ("yes", "no")
HAND_OFF_KINDS = ("implementation", "research")  # what is handed to a subagent; a change never is (TC-D95 (3))
WAITING_WORDS = {"approve": "approved", "answer": "answered", "review": "reviewed"}


class WorkError(Exception):
    """A step that cannot go on; the message is printed after `error:` and the exit code is `code`."""

    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


class Run:
    """What the commands need: the project, the session's state layers, and the two things cli.py provides (`load_model`
    builds the model again, `check_build` runs `build --strict` and returns (exit code, output))."""

    def __init__(self, root, cfg, grammar, layers, load_model, check_build):
        self.root, self.cfg, self.grammar, self.layers = root, cfg, grammar, layers
        self.load_model, self.check_build = load_model, check_build

    def get(self, key):
        return state_mod.get(self.layers, key)

    def put(self, key, value):
        state_mod.set_value(self.layers, key, value)

    def drop(self, key):
        state_mod.delete(self.layers, key)

    def claimed(self):
        text = self.get(CLAIMED)
        try:
            found = json.loads(text) if text else []
        except ValueError:
            found = []
        return found if isinstance(found, list) else []

    def live_ids(self):
        text = self.get(LIVE)
        try:
            found = json.loads(text) if text else []
        except ValueError:
            found = []
        return found if isinstance(found, list) else []

    def live_started(self, ident):
        """TC-D127 (1): the run took `ident` (the target, a change it works on or an implementation item handed off): its live entry is
        `started`. A failed write prints a note and changes nothing else."""
        held = self.live_ids()
        if ident not in held:
            self.put(LIVE, json.dumps(held + [ident]))
        live_mod.record(self.root, self.cfg, [(ident, "started")], target=self.get(TARGET) or ident)

    def live_done(self, ident):
        """TC-D127 (1): the implementation item that returned is checked `done`."""
        live_mod.record(self.root, self.cfg, [(ident, "done")], target=self.get(TARGET) or "")

    def live_end(self, state):
        """TC-D127 (1): the ids the run wrote that are not `done` become `ended` (or `aborted`)."""
        ids = self.live_ids()
        if ids:
            live_mod.end_entries(self.root, self.cfg, ids, state)

    def clear(self, live_state="aborted"):
        """Release what the run still holds, end its live entries (`ended` or `aborted`) and delete every key of it, and of
        the guides."""
        self.live_end(live_state)
        for ident in self.claimed():
            try:
                self.release(ident, record=False)
            except WorkError:
                pass
        for key in RUN_KEYS + GUIDE_KEYS:
            if self.get(key) is not None:
                self.drop(key)

    def claim(self, ident):
        if not self.cfg.claims_enabled:
            self.live_started(ident)  # TC-D127 (6): the overlay does not depend on [claims] enabled
            return
        try:
            claims_mod.claim(self.root, self.cfg, ident)
        except claims_mod.ClaimError as e:
            raise WorkError(str(e), e.code)
        held = self.claimed()
        if ident not in held:
            self.put(CLAIMED, json.dumps(held + [ident]))
        self.live_started(ident)  # TC-D127 (1): after the claim is taken

    def release(self, ident, record=True):
        if not self.cfg.claims_enabled or ident not in self.claimed():
            return
        try:
            claims_mod.release(self.root, self.cfg, ident)
        except claims_mod.ClaimError as e:
            raise WorkError(str(e), e.code)
        if record:
            self.put(CLAIMED, json.dumps([i for i in self.claimed() if i != ident]))


def status_snapshot(root):
    """The lines of `git status --porcelain`, each file named, sorted."""
    out = git.run_git(root, "status", "--porcelain", "--untracked-files=all")
    return sorted(line.rstrip() for line in (out or "").splitlines() if line.strip())


def beyond_start(run):
    """The `git status` lines now that were not there at the start of the run."""
    try:
        before = set(json.loads(run.get(STATUS) or "[]"))
    except ValueError:
        before = set()
    return [line for line in status_snapshot(run.root) if line not in before]


def per_item(run):
    """True when the run commits before and after each implementation item (TC-D106): the setting is on and the run's
    answer about committing is still `yes` (an explicit `--commit no` turns the pattern off for that run)."""
    return run.cfg.work_commit_per_item and run.get(COMMIT) == "yes"


PARENT_NOTE = "Note for the parent: "


def per_item_note(run):
    """The line of the hand-off output that tells the parent the pattern of TC-D106 is on (`report_block` moves it out of
    the part that is for the subagent)."""
    return (PARENT_NOTE + "`[work] commit_per_implementation_item` is on: when the subagent returns, check the implementation item and "
            "commit it with a message you write without asking, then run `dq-design start-work`. Before the next implementation item "
            "`start-work` checks `git status`: you commit what is clearly related to the run and ask the user about any "
            "other dirty file.")


def _porcelain_path(line):
    """The path a `git status --porcelain` line names (the new name of a rename), with git's quotes taken off."""
    path = line[3:]
    if " -> " in path:
        path = path.split(" -> ", 1)[1]
    return path.strip().strip('"').replace("\\", "/")


def _named_paths(run, model, st, ident):
    """The file paths that `Deliverables` and `Evidence` name (TC-D106 (3)), for the implementation item about to be handed off, the
    target and what the target needs: the implementation items of a change stand for it, as a change names no files of its own."""
    ids = {ident, run.get(TARGET), run.get(CHANGE)} | set(remaining(run, st))
    for cid in [i for i in ids if i in st["changes"]]:
        ids.update(st["changes"][cid]["spawned"])
    paths = set()
    cache = {}
    for item in sorted(i for i in ids if i in model["defined"] and i in st["items"]):
        rel = model["defined"][item]
        if rel not in cache:
            cache[rel] = parse_impl(os.path.join(run.grammar.repo, *rel.split("/")), run.grammar)["items"]
        for it in cache[rel]:
            if it["id"] == item:
                for field in ("deliverables", "evidence"):
                    paths.update(path_tokens(it["fields"].get(field, ""), run.grammar))
    return paths


def _related(path, docs, named):
    """True when `path` is under the design folder or is one of the named paths (a bare or partial name matches the tail
    of the path, a folder name the files under it)."""
    if path == docs or path.startswith(docs + "/"):
        return True
    for tok in named:
        tok = tok.rstrip("/")
        if tok and (path == tok or path.endswith("/" + tok) or path.startswith(tok + "/") or ("/" + tok + "/") in path):
            return True
    return False


def _clean_start(run, model, st, ident):
    """The clean start of TC-D106 (3), before the implementation item `ident` is handed off: `git status` is looked at. Returns "" when
    the tree is clean, the next action for the parent when only related files are dirty (it commits them), and raises
    `WorkError` when a file that is not clearly related to the run is dirty (the parent asks the user)."""
    dirty = [_porcelain_path(line) for line in status_snapshot(run.root)]
    if not dirty:
        return ""
    docs = run.cfg.docs.strip("/")
    named = _named_paths(run, model, st, ident)
    related = [p for p in dirty if _related(p, docs, named)]
    other = [p for p in dirty if p not in related]
    if other:
        raise WorkError("`[work] commit_per_implementation_item` is on, but these changed files are not clearly related to "
                        "the run (not under %s/ and not named in the Deliverables or Evidence of the target or its "
                        "implementation items):\n  %s\nAsk the user what to do with them (commit, stash or leave them), then run "
                        "`dq-design start-work`" % (docs, "\n  ".join(other[:10])), 1)
    return ("Next action: commit these changed files now with a message you write without asking (they are related to the "
            "run), before %s starts, then run `dq-design start-work`:\n  %s" % (ident, "\n  ".join(related[:10])))


def summary_of(st, ident, fallback=""):
    """The `Desc:` text of the `Summary:` line of a goal, change or implementation item, and its title when it has none (TC-D95 (4))."""
    for table in ("goals", "changes", "items"):
        rec = st[table].get(ident)
        if rec is not None:
            return (rec.get("desc") or rec.get("title") or fallback).strip()
    return fallback


def progress(st, change_id):
    """`<change id> stands at <n> of <m> implementation items done. ` with `m` the implementation items the change spawned and `n` those
    that are `done`, or nothing when it spawned none (TC-D97 (4)). Counted per change, also inside a goal."""
    spawned = st["changes"][change_id]["spawned"] if change_id in st["changes"] else []
    items = [i for i in spawned if i in st["items"]]
    if not items:
        return ""
    done = sum(1 for i in items if st["items"][i]["status"] == "done")
    return "%s stands at %d of %d implementation items done. " % (change_id, done, len(items))


def change_of(st, ident):
    """The change that spawned `ident`: the first unfinished one, else the first one, or None."""
    found = [cid for cid, c in st["changes"].items() if ident in c["spawned"]]
    open_ones = [cid for cid in found if st["changes"][cid]["status"] not in ready_model.CHANGE_FINISHED]
    return (open_ones or found or [None])[0]


def hand_off_line(run, st, ident, fallback=""):
    """`[<progress>]Handing off <id> to a subagent: <summary>`, TC-D97 (4). The worktrees guide has no such line: its child
    runs its own `start-work` (TC-D125)."""
    if run.get(KIND) == "change":
        cid = run.get(TARGET)
    else:
        cid = run.get(CHANGE) if run.get(KIND) == "goal" else None
        if cid is None or ident not in st["changes"].get(cid, {}).get("spawned", ()):
            cid = change_of(st, ident)
    return "%sHanding off %s to a subagent: %s" % (progress(st, cid) if cid else "", ident, summary_of(st, ident, fallback))


def is_status_line(line):
    """True for a status line of TC-D95 (4): `Implementing ...` or the hand-off line (with its progress prefix)."""
    return line.startswith("Implementing ") or line.startswith("Handing off ") or " Handing off " in line


HAND_OFF = re.compile(r"(?:(?P<change>\S+ stands at \d+ of \d+ implementation items done\.) )?(?P<hand>Handing off \S+ to an? \w+:) ?"
                      r"(?P<summary>.*)", re.DOTALL)
REPORT_INSTRUCTION = ("Report the block below to the user exactly as it is, as the text of your next message and before "
                      "any tool call: the user does not see tool output.")
FOR_SUBAGENT = "The rest of this output is for the subagent. Do not repeat it to the user."


def report_block(lines):
    """`lines` for printing (TC-D100): the leading `Implementing` lines as they are, then, when a hand-off line follows,
    the instruction to report, the fenced `text` block of the change line, the hand-off line and the summary (every
    backtick removed from the summary), and a line saying that the rest is for the subagent. The user sees the agent's
    reply and not the tool output, so the agent has to say the block itself. Output with no status line is unchanged."""
    count = 0
    while count < len(lines) and is_status_line(lines[count]):
        count += 1
    found = HAND_OFF.fullmatch(lines[count - 1]) if count else None
    if found is None:
        return lines
    block = [found.group("change"), found.group("hand"), found.group("summary").replace("`", "")]
    notes = 0  # TC-D106: a note for the parent comes right after the hand-off line and is not for the subagent
    while count + notes < len(lines) and lines[count + notes].startswith(PARENT_NOTE):
        notes += 1
    return (lines[:count - 1] + [REPORT_INSTRUCTION, "```text"] + [b for b in block if b is not None] +
            ["```"] + lines[count:count + notes] + [FOR_SUBAGENT] + lines[count + notes:])


def scope_name(ident):
    """The `--scope` name of the subagent that gets `ident`: the id in lower case, so it differs for each subagent."""
    return ident.lower()


def task_lines(run, st, ident):
    """The subagent's task, built by the tool (TC-D97 (3)): printed after the hand-off line. It is "What to tell the
    subagent" of `implement.md`, with the claim conditional (claims on or off) and the state conditional (the `--scope`
    sentence, for the agents that get it). A child in a worktree runs its own `start-work` and gets this same task for
    each of its subagents (TC-D125)."""
    target = run.get(TARGET)
    claims = run.cfg.claims_enabled
    agent = agents_mod.calling_agent()
    scope = scope_name(ident)
    noun = "implementation item" if ident in st["items"] else "research topic"
    out = ["Task for the subagent (give it this text; it starts without this conversation):",
           "You are implementing %s %s, for the target %s." % (noun, ident, target),
           "- Only the parent runs `dq-design start-work` and `dq-design end-work`. You must not run either.",
           "- Read `dq-design skill` first and nothing else from the guide (never `dq-design skill --implement`, "
           "which is for the parent alone), then implement the %s with its code, tests, docs and status updates." % noun]
    out.append("- Run the project's full test suite once, at the end of your work, and `dq-design build --strict` "
               "before returning. Run the suite in the foreground with a long timeout and write its output to a "
               "file; start no background command and no monitor. If a run cannot finish in the longest foreground "
               "time, start it in the background, wait for it and make sure none of it still runs before you return.")
    if claims:
        out.append("- Claim and release nothing: the parent claimed %s before handing it over." % ident)
    out.append("- Never commit or stage anything.")
    out += [t.replace("{noun}", noun) for t in (
            "- A gap is something the approved decisions do not settle that changes behaviour, an interface or a file "
            "format (choices inside the code are your own; when in doubt it is a gap; a decision the {noun} covers that "
            "you cannot meet is a gap too). For a gap, record one of a `*(proposed)*` decision (when you can say what "
            "the answer should be) or an open question (when you cannot) in `design.md`, put its id in the {noun}'s "
            "`Blocked By`, mark the {noun} `blocked`, stop, and return the pending ids.",
            "- Anything needed for the {noun} to do what its `Covers:` decisions say, including tests for its edge cases, "
            "is part of the {noun}: do it. Anything else you notice that is outside the {noun} and needs a decision or "
            "work of its own is an observation: record no change for it, do not fix it, carry on with the {noun} and "
            "return it with a one-line reason it is not part of the {noun} (what was seen, where, and during which "
            "{noun}).")]
    if agent in ("claude", "opencode"):
        out.append("- Add `--scope %s` to every `dq-design state` and `dq-design ready` call%s. Its sets then stay in "
                   "its own layer and its gets still see the parent's." % (
                       scope, ", and add `--parent-session <the parent's OPENCODE_SESSION_ID>`" if agent == "opencode"
                       else ""))
        out.append("- Set no `implementing` key yourself: the parent set it before handing you the %s." % noun)
    out.append("- Return what you did, the test result (the command you ran and the outcome), any pending ids, and any "
               "observations, each with a one-line reason it is not part of the %s." % noun)
    return out


def start(run, ident, commit=None, restart=False):
    """`start-work <id>`: record the run, start the target and say what comes next. Returns the lines to print."""
    if commit is not None and commit not in COMMIT_ANSWERS:
        raise WorkError("--commit takes yes or no", 2)
    if state_mod.in_subagent(run.layers):
        raise WorkError("start-work is run by the parent only, not by a subagent", 2)
    recorded = run.get(TARGET)
    if recorded and not restart:
        raise WorkError("a run for %s is already recorded in this session; `dq-design start-work` continues it, and "
                        "`dq-design start-work %s --restart` or `dq-design end-work --abort` clears it" % (recorded, ident), 1)
    model = run.load_model()
    try:
        claims_mod.check_id(model, run.grammar, ident)
    except claims_mod.ClaimError as e:
        raise WorkError(str(e), e.code)
    rec = show_model.locate(ident, model, run.grammar)
    kind = {"goal": "goal", "change": "change", "implementation": "implementation", "item": "implementation", "research item": "research"}[rec["kind"]]
    if recorded:
        run.clear("aborted")  # TC-D127 (1): the run that is given up ends its live entries as aborted
    try:
        run.claim(ident)
        run.put(TARGET, ident)
        run.put(KIND, kind)
        # TC-D106 (2): with the setting on the run starts with `yes` and never asks; an explicit `--commit no` wins.
        run.put(COMMIT, commit or ("yes" if run.cfg.work_commit_per_item else "ask"))
        run.put(HEAD, (git.run_git(run.root, "rev-parse", "HEAD") or "none").strip())
        run.put(STATUS, json.dumps(status_snapshot(run.root)))
        st = ready_model.run_analysis(model, run.grammar)
        lines = []
        if kind == "goal":
            run.put("implementing-goal", ident)
            lines.append("Implementing goal %s: %s" % (ident, summary_of(st, ident)))
        elif kind == "change":
            lines += _focus(run, st, ident)
    except WorkError:
        run.clear("aborted")
        raise
    return lines + advance(run, model, st)


def resume(run, commit=None):
    """`start-work` with no id: check the implementation item that returned, release it and go on. Returns the lines to print."""
    if run.get(TARGET) is None:
        raise WorkError("no run is recorded in this session; start one with `dq-design start-work <id>`", 2)
    if commit is not None:
        if commit not in COMMIT_ANSWERS:
            raise WorkError("--commit takes yes or no", 2)
        run.put(COMMIT, commit)
    item = run.get(ITEM)
    if item:
        _check_returned(run, item)
        run.live_done(item)  # TC-D127 (1): each implementation item finished, where it is checked `done`
        run.release(item)
        run.drop(ITEM)
        run.drop("implementing")
    model = run.load_model()
    st = ready_model.run_analysis(model, run.grammar)
    return advance(run, model, st)


def _check_returned(run, item):
    """The move-on checks of TC-D97 (2): the implementation item is `done`, `build --strict` passes and, when the user chose to commit,
    nothing beyond the starting `git status` is uncommitted. The first that fails stops the run."""
    model = run.load_model()
    rec = show_model.locate(item, model, run.grammar)
    word = ((rec or {}).get("status") or "").split(";")[0].strip() or "unknown"
    if word != "done":
        why = " (blocked by %s)" % ", ".join(rec["blocked_by"]) if rec and rec["blocked_by"] else ""
        raise WorkError("%s is %s%s, not done, so the run stops here: a gap or an observation the subagent returned goes "
                        "to the user first, then run `dq-design start-work` again" % (item, word, why), 1)
    code, text = run.check_build()
    if code != 0:
        raise WorkError("`build --strict` fails after %s, so the run stops here; fix it, then run `dq-design start-work` "
                        "again:\n%s" % (item, text.strip()), 1)
    if run.get(COMMIT) == "yes":
        extra = beyond_start(run)
        if extra:
            raise WorkError("%s is done, but the answer was to commit and these changes are not committed:\n  %s\nCommit "
                            "them, then run `dq-design start-work` again" % (item, "\n  ".join(extra[:10])), 1)


def _focus(run, st, change_id):
    """Start working on a change of the run: claim it, record it and print its line. Returns the lines."""
    previous = run.get(CHANGE)
    if previous == change_id:
        return []
    if previous:
        run.release(previous)
    if change_id != run.get(TARGET):  # the target was claimed when the run started
        run.claim(change_id)
    run.put(CHANGE, change_id)
    run.put("implementing-change", change_id)
    return ["Implementing %s: %s" % (change_id, summary_of(st, change_id))]


def remaining(run, st):
    """The unfinished implementation items and research topics of the run's target (TC-D97 (5)): the target itself for an
    implementation item or a research topic, the implementation items a change spawned,
    the implementation items among what a goal needs (through its changes)."""
    target, kind = run.get(TARGET), run.get(KIND)
    if kind == "change":
        ids = st["changes"].get(target, {}).get("spawned", [])
    elif kind == "goal":
        ids = list(goals_model.membership(target, st["links"])[0]) if target in st["goals"] else []
        for cid in [i for i in ids if i in st["changes"]]:
            ids += [i for i in st["changes"][cid]["spawned"] if i not in ids]
    else:
        ids = [target]
    left = []
    for ident in ids:
        if ident in st["items"]:
            unfinished = st["items"][ident]["status"] not in ready_model.ITEM_FINISHED
        elif ident == target and kind == "research":
            unfinished = not ready_model.is_member_finished(ident, st, run.grammar)
        else:
            unfinished = False
        if unfinished and ident not in left:
            left.append(ident)
    return left


def _commits_since(run):
    head = run.get(HEAD)
    span = ["%s..HEAD" % head] if head and head != "none" else ["HEAD"]
    out = git.run_git(run.root, "log", "--format=%h %s", *span)
    return [line.strip() for line in (out or "").splitlines() if line.strip()]


def _changes_recorded(run, st):
    """The ids of the change files that are new since the starting `HEAD` (committed, staged or not yet added), each with
    its summary."""
    folder = "%s/%s" % (run.cfg.docs.strip("/"), run.cfg.changes_folder.strip("/"))
    head = run.get(HEAD)
    names = []
    if head and head != "none":
        names += (git.run_git(run.root, "diff", "--name-only", "--diff-filter=A", head, "--", folder) or "").splitlines()
    names += (git.run_git(run.root, "ls-files", "--others", "--exclude-standard", "--", folder) or "").splitlines()
    found = []
    for name in names:
        m = re.match(r"([A-Za-z]+-C\d+)", name.replace("\\", "/").rsplit("/", 1)[-1])
        if m and m.group(1) not in found:
            found.append(m.group(1))
    return ["%s: %s" % (i, summary_of(st, i)) if summary_of(st, i) else i for i in sorted(found, key=_number)]


def _number(ident):
    return int(re.search(r"(\d+)$", ident).group(1))


Finish = collections.namedtuple("Finish", "word target kind comment text")  # the parts of the finish notification (TC-D103)


def end(run, abort=False):
    """`end-work [--abort]`: refuse while items remain (not with `--abort`), then list the commits and the changes of the
    run, release the claims still held and delete the keys. Returns (lines to print, the `Finish` of the notification:
    `Finished` or `Aborted`, the target, the kind of event, the comment and the target's own text, TC-D103)."""
    if state_mod.in_subagent(run.layers):
        raise WorkError("end-work is run by the parent only, not by a subagent", 2)
    target = run.get(TARGET)
    if target is None:
        raise WorkError("no run is recorded in this session; there is nothing to end", 2)
    model = run.load_model()
    st = ready_model.run_analysis(model, run.grammar)
    if not abort:
        left = remaining(run, st)
        if left:
            raise WorkError("%s still has %d implementation item(s) to do (%s); finish them with `dq-design start-work`, or give the "
                            "run up with `dq-design end-work --abort`" % (target, len(left), ", ".join(left)), 1)
    commits, changes = _commits_since(run), _changes_recorded(run, st)
    waiting = [] if abort else waiting_on(model, run.grammar, target)  # TC-D123 (3)
    held = run.claimed()
    pattern = per_item(run)
    run.clear("aborted" if abort else "ended")  # TC-D127 (1): the entries not `done` end with the run
    word = "Aborted" if abort else "Finished"
    lines = ["%s the run for %s." % (word, target)]
    if pattern:  # TC-D106 (6)
        lines.append("`[work] commit_per_implementation_item` was on: each implementation item was committed before it "
                     "started and after it finished, with messages you wrote.")
    if held:
        lines.append("Released: %s." % ", ".join(held))
    lines.append("Commits since the start (%d):" % len(commits) if commits else "No commits since the start.")
    lines += ["  " + c for c in commits]
    lines.append("Changes recorded during the run (%d):" % len(changes) if changes else "No changes recorded during the run.")
    lines += ["  " + c for c in changes]
    if waiting:  # TC-D123 (3), (4): tell only; the agent edits the records, so the edit is in the same diff
        lines.append("Still blocked by %s (%d):" % (target, len(waiting)))
        lines += ["  " + i for i in waiting]
        lines.append("Unblock each: remove %s from its blockers; when none is left, an implementation item becomes `todo`, a decision "
                     "`proposed`, a question or research topic `todo` and a change `open`." % target)
    comment = "%d commit(s), %d change(s) recorded" % (len(commits), len(changes))
    return lines, Finish(word, target, "aborted" if abort else "finished", comment, summary_of(st, target))


def waiting_on(model, grammar, ident):
    """TC-D123 (2), (3): the ids of the records that wait on `ident`, found the way `blocked-by-finished` finds them: an
    implementation item with a `Blocked By` entry, a decision, question or research topic tagged `blocked; by`, a change `blocked; by`.
    Sorted by id; only the records that still say `blocked` count."""
    found = set()
    for layer in model["layers"]:
        for s in layer["subsystems"]:
            if not s["impl"]:
                continue
            for it in parse_impl(os.path.join(grammar.repo, s["impl"]), grammar)["items"]:
                if it["status"] == "blocked" and ident in it["blocked_by"]:
                    found.add(it["id"])
    for tid, t in model["tags"].items():
        if t["word"] == "blocked" and ident in t["blocked_by"]:
            found.add(tid)
    for c in model.get("changes", []):
        if c["id"] and c["status"] == "blocked" and ident in blocker_ids(grammar, c["detail"]):
            found.add(c["id"])
    found.discard(ident)
    return sorted(found, key=lambda i: (i.split("-")[0], re.sub(r"\d+$", "", i), _number(i)))


def _unblock_text(model, grammar, ident):
    """The words that name the records waiting on `ident` and say to unblock them (TC-D123 (2)); empty when none waits."""
    waiting = waiting_on(model, grammar, ident)
    if not waiting:
        return ""
    return ", then unblock %s, which wait%s on %s" % (", ".join(waiting), "s" if len(waiting) == 1 else "", ident)


def _row(run, model):
    """The one row `ready --next --target` gives for the run, or None when nothing is left."""
    view = claims_mod.read_view(run.root, run.cfg, model, run.grammar) if run.cfg.claims_enabled else None
    result = ready_model.query(model, run.grammar, mode="next", target=run.get(TARGET), claims=view, git_age=False,
                               stale_days=run.cfg.stale_days)
    return result["items"][0] if result["items"] else None


def advance(run, model, st):
    """Find what comes next and return its lines: a status line and one next action (TC-D97 (1)): what waits on the user,
    the question about committing, or the hand-off of the next item."""
    target, kind = run.get(TARGET), run.get(KIND)
    row = _row(run, model)
    if row is None:
        return ["Next action: nothing is left of %s; run `dq-design end-work`%s." % (
            target, _unblock_text(model, run.grammar, target))]
    stage, ident = row["stage"], row["id"]
    lines = []
    if stage == "waiting":
        return lines + [_waiting_action(run, st, row, model)]
    if kind == "goal" and (row["kind"] == "change" or ident in st["items"]):
        cid = ident if row["kind"] == "change" else change_of(st, ident)
        if cid:
            lines += _focus(run, st, cid)
    if stage == "blocked":
        blockers = ", ".join(b["id"] for b in row["blockers"]) or "something unfinished"
        raise WorkError("nothing can start: %s is blocked by %s; settle that with the user, then run `dq-design "
                        "start-work`" % (ident, blockers), 1)
    if row["kind"] == "change":
        return lines + ["Next action: accept %s, settle its questions and decisions with the user, and record its "
                        "implementation items (\"Taking on a change\" in decisions.md), then run `dq-design start-work`."
                        % ident]
    if stage == "ready to refine":
        return lines + ["Next action: refine %s before it is handed off (%s), then run `dq-design start-work`."
                        % (ident, "; ".join(row.get("refine_reasons") or ["it is not ready to start"]))]
    if row["kind"] not in HAND_OFF_KINDS:
        return lines + ["Next action: %s waits on you (%s); settle it, then run `dq-design start-work`."
                        % (ident, row.get("reason") or stage)]
    answer = run.get(COMMIT) or "ask"
    if answer == "ask":
        return lines + ["Next action: ask the user once whether to commit after each implementation item; say that the answer covers "
                        "the whole run and the commit messages, which you write without asking again. Then run "
                        "`dq-design start-work --commit yes` or `dq-design start-work --commit no`."]
    if answer == "yes" and run.cfg.work_commit_per_item:
        action = _clean_start(run, model, st, ident)
        if action:
            return lines + [action]
    elif answer == "yes":
        extra = beyond_start(run)
        if extra:
            return lines + ["Next action: commit the settled design now, before the first implementation item (changed since the start "
                            "of the run:\n  %s\n), then run `dq-design start-work`." % "\n  ".join(extra[:10])]
    run.claim(ident)
    run.put(ITEM, ident)
    run.put("implementing", ident)
    lines.append(hand_off_line(run, st, ident, row.get("title", "")))
    if per_item(run):
        lines.append(per_item_note(run))
    return lines + task_lines(run, st, ident)


def _waiting_action(run, st, row, model):
    ident, action = row["id"], row.get("action")
    unblock = _unblock_text(model, run.grammar, ident)
    title = row.get("title") or ident
    if action in WAITING_WORDS:
        return "Next action: %s (%s) waits on the user to be %s; put it to the user, then run `dq-design start-work`." % (
            ident, title, WAITING_WORDS[action])
    if row["kind"] == "goal":
        return ("Next action: nothing is left of goal %s; only the user marks a goal done, so ask, then run `dq-design "
                "end-work`." % ident)
    after = "dq-design start-work" if run.get(KIND) == "goal" else "dq-design end-work"
    # TC-D123 (2): the records that wait on the change are named in the same prompt, so they are unblocked in its diff.
    return ("Next action: every implementation item of %s is done; write its `Outcome:`, mark it done%s, run `dq-design build --strict`, "
            "commit or stage it as the user chose, then run `%s`." % (ident, unblock, after))
