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
"""The live file `live-status.js` that the commands which record work keep up to date (TC-D127, OV-D63, P-C130).

The file is `window.DQ_LIVE = {"format": 1, "updated": ..., "entries": {...}};`, an entry per item id with `state`
(`reserved`, `started`, `done`, `ended`, `aborted`), `holder`, `worktree`, `branch`, `target`, `since` and `updated`. It
sits beside `[output] html` in the main worktree (the first of `git worktree list`), found from any worktree, so that the
overview page of the main worktree shows what runs in the others.

One writer at a time: `live-status.lock` is taken with `O_EXCL` and retried for a few seconds, and broken when it is about
10 seconds old (a crashed writer). The writer reads the file (an unreadable one is empty), applies its change, prunes and
writes the file whole with the retry of OV-D57 (`atomic.write_text`). A failed write prints one note and never changes the
exit status of the command (`record` does not raise).
"""
import contextlib
import datetime
import io
import json
import os
import sys
import time

from . import atomic, claims, git, worktree

FILE = "live-status.js"
LOCK = "live-status.lock"
PREFIX = "window.DQ_LIVE = "
FORMAT = 1
LOCK_WAIT = 5.0  # seconds a writer waits for the lock (TC-D127 (3): "a few seconds")
LOCK_STALE = 10.0  # seconds after which a lock is broken (TC-D127 (3): "about 10 seconds")
LOCK_PAUSE = 0.05
STATES = ("reserved", "started", "done", "ended", "aborted")
FINISHED = ("done", "ended", "aborted")  # an entry in one of these states is no longer running
_noted = False  # a failed write has been reported in this process


class LiveError(Exception):
    """The live file cannot be updated; the message is printed after `note:`."""


def main_root(root):
    """The project root in the main worktree (the first of `git worktree list`), or `root` when git cannot say
    (TC-D127 (2))."""
    try:
        return worktree.main_checkout(root)
    except worktree.SetupError:
        return os.path.abspath(root)


def live_path(root, cfg):
    """The path of the live file: beside `[output] html` in the main worktree (TC-D127 (2))."""
    html = os.path.join(main_root(root), *cfg.html.split("/"))
    return os.path.join(os.path.dirname(html), FILE)


def now_text(now=None):
    return datetime.datetime.fromtimestamp(time.time() if now is None else now, datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def read_entries(path):
    """The entries of the live file; a file that is missing or cannot be read as a format-1 file is empty (TC-D127 (3))."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read().strip()
        if not text.startswith(PREFIX):
            return {}
        data = json.loads(text[len(PREFIX):].rstrip(";").strip())
    except (OSError, ValueError):
        return {}
    entries = data.get("entries") if isinstance(data, dict) and data.get("format") == FORMAT else None
    if not isinstance(entries, dict):
        return {}
    return {k: v for k, v in entries.items() if isinstance(v, dict)}


def render(entries, now=None):
    return PREFIX + json.dumps({"format": FORMAT, "updated": now_text(now), "entries": entries}, indent=1, sort_keys=True,
                               ensure_ascii=False) + ";\n"


@contextlib.contextmanager
def locked(folder):
    """Holds `live-status.lock` in `folder` (TC-D127 (3)); raises LiveError when it cannot be taken in `LOCK_WAIT`."""
    lock = os.path.join(folder, LOCK)
    deadline = time.time() + LOCK_WAIT
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            pass
        except PermissionError:  # Windows: the lock is just being removed
            pass
        try:
            if time.time() - os.path.getmtime(lock) > LOCK_STALE:
                os.remove(lock)  # a crashed writer
                continue
        except OSError:
            continue  # gone meanwhile: try to take it
        if time.time() > deadline:
            raise LiveError("%s is held by another writer" % LOCK)
        time.sleep(LOCK_PAUSE)
    try:
        yield
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def _age_minutes(entry, now):
    """Minutes since the entry's `updated`, or None when it has none that can be read."""
    try:
        when = datetime.datetime.strptime(entry.get("updated"), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return None
    return (now - when.timestamp()) / 60.0


def _defined_ids(cfg, folder):
    """The ids defined in the design tree at `folder`, read from disk (an uncommitted file counts) with the parse that
    `show` and the checks use (TC-D128 (1)); None when it cannot be parsed (TC-D128 (4))."""
    from .grammar import Grammar
    from .model.build import build
    try:
        with contextlib.redirect_stderr(io.StringIO()):  # the parse warns on stderr about what it finds
            return set(build(Grammar(cfg, folder), git_age=False)["defined"])
    except Exception:  # any failure to read the design: nothing is dropped for rule 1
        return None


def prune(entries, main, cfg=None, now=None):
    """Drops, in place, the entries whose worktree is gone, and the finished ones (`done`, `ended`, `aborted`) whose branch
    is merged into main, by `git merge-base --is-ancestor` against the main worktree's `HEAD` (TC-D127 (4)). A running
    entry is never dropped for a merge: a branch that has just been made is an ancestor of main too. Returns the ids
    dropped. When git cannot list the worktrees nothing is dropped.

    With `cfg` it applies TC-D128 as well: a `reserved` entry is dropped when its id is defined in the design of its
    worktree or of the main worktree (one parse of each, only when a reserved entry is left) or when it is older than
    `[live] stale_minutes`; then every entry of a holder and branch with no `started` entry whose newest entry is older
    than that goes. A `started` entry is never dropped by those."""
    trees = git.worktree_list(main)
    if not trees:
        return []
    names = {os.path.basename(os.path.normpath(t["path"])) for t in trees}
    main_head, main_branch = trees[0]["head"], trees[0]["branch"]
    dropped = []
    for ident, e in list(entries.items()):
        branch = e.get("branch")
        gone = e.get("worktree") not in names
        merged = (not gone and e.get("state") in FINISHED and main_head and isinstance(branch, str)
                  and branch not in ("", "HEAD", main_branch)
                  and git.run_git(main, "merge-base", "--is-ancestor", "refs/heads/" + branch, main_head) is not None)
        if gone or merged:
            del entries[ident]
            dropped.append(ident)
    if cfg is not None:
        dropped += _prune_idle(entries, main, cfg, trees, time.time() if now is None else now)
    return dropped


def _prune_idle(entries, main, cfg, trees, now):
    """The rules of TC-D128 on what `prune` has left."""
    limit = cfg.live_stale_minutes
    dropped = []
    reserved = {i: e for i, e in entries.items() if e.get("state") == "reserved"}
    for ident, e in list(reserved.items()):  # (2) old
        age = _age_minutes(e, now)
        if age is not None and age > limit:
            del entries[ident], reserved[ident]
            dropped.append(ident)
    if reserved:  # (1) defined: one parse of the main design and of each worktree design that has a reserved entry
        rel = os.path.relpath(main, trees[0]["path"])
        folders = {os.path.basename(os.path.normpath(t["path"])): os.path.normpath(os.path.join(t["path"], rel))
                   for t in trees}
        folders[os.path.basename(os.path.normpath(trees[0]["path"]))] = os.path.normpath(main)
        wanted = {os.path.normpath(main)} | {folders[e.get("worktree")] for e in reserved.values() if e.get("worktree") in folders}
        parsed = {f: _defined_ids(cfg, f) for f in sorted(wanted)}
        if all(v is not None for v in parsed.values()):
            for ident, e in list(reserved.items()):
                if ident in parsed[os.path.normpath(main)] or ident in parsed.get(folders.get(e.get("worktree")), ()):
                    del entries[ident]
                    dropped.append(ident)
    groups = {}  # (3) idle: a holder and branch with no started entry and nothing newer than the limit
    for ident, e in entries.items():
        groups.setdefault((e.get("holder"), e.get("branch")), []).append(ident)
    for ids in groups.values():
        if any(entries[i].get("state") == "started" for i in ids):
            continue
        ages = [_age_minutes(entries[i], now) for i in ids]
        if all(a is not None and a > limit for a in ages):
            for i in ids:
                del entries[i]
                dropped.append(i)
    return dropped


def _write(root, cfg, change):
    """Takes the lock, reads the file, calls `change(entries)`, prunes and writes the file whole. Returns the ids pruned."""
    path = live_path(root, cfg)
    folder = os.path.dirname(path)
    try:
        os.makedirs(folder, exist_ok=True)
        with locked(folder):
            entries = read_entries(path)
            change(entries)
            dropped = prune(entries, main_root(root), cfg)
            atomic.write_text(path, render(entries))
    except OSError as e:
        raise LiveError("%s: %s" % (path, e))
    return dropped


def record(root, cfg, updates, target="", keep_done=False, now=None):
    """Writes `updates`, a list of (item id, state), into the live file for the calling worktree (TC-D127 (1)).

    With `keep_done` an entry that is `done` stays so (the end of a run). Does nothing with `[live] enabled` false. A
    failure prints one note on stderr and returns False; nothing is raised, so the exit status of the command is never
    changed. Returns True when the file was written."""
    if not cfg.live_enabled or not updates:
        return False
    try:
        name, tree = claims.holder(root)
        branch = git.current_branch(root) or ""
        stamp = now_text(now)

        def apply(entries):
            for ident, state in updates:
                old = entries.get(ident) or {}
                if keep_done and old.get("state") == "done":
                    continue
                if state not in STATES:
                    raise LiveError("%r is not a state" % state)
                mine = (old.get("holder"), old.get("worktree")) == (name, tree)
                running = old.get("state") in ("reserved", "started")
                entries[ident] = {
                    "state": state, "holder": name, "worktree": tree, "branch": branch,
                    "target": target or (old.get("target") if mine else "") or "",
                    "since": old.get("since") if mine and running and old.get("since") else stamp,
                    "updated": stamp}

        _write(root, cfg, apply)
        return True
    except (LiveError, OSError, ValueError) as e:
        global _noted
        if not _noted:  # one note for a command, however many writes it makes
            _noted = True
            print("note: %s not updated: %s" % (FILE, e), file=sys.stderr)
        return False


def end_entries(root, cfg, ids, state):
    """The end of a run: every id of `ids` that is not `done` becomes `state` (`ended` or `aborted`, TC-D127 (1))."""
    return record(root, cfg, [(i, state) for i in ids], keep_done=True)


def release_entry(root, cfg, ident):
    """`release` by hand: an entry that exists becomes `ended`; nothing is written for an id with no entry."""
    try:
        if ident not in read_entries(live_path(root, cfg)):
            return False
    except OSError:
        return False
    return record(root, cfg, [(ident, "ended")], keep_done=True)


def refresh(root, cfg):
    """`live refresh` (TC-D127 (4)): the prune alone. Returns the ids dropped; raises LiveError when the file cannot be
    written. A missing file is not created."""
    path = live_path(root, cfg)
    if not os.path.isfile(path):
        return []
    return _write(root, cfg, lambda entries: None)
