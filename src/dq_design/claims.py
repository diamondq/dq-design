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
"""Claim an item through a git ref, so that two sessions do not take the same one (TC-D84).

A claim is the ref `refs/<namespace>/<id>`, pointing at a parentless commit on the empty tree whose message names the
holder: the git user name and the folder name of the worktree, never an email address. The first push wins; a push
without force of a second claim is refused by git. The same holder claiming again renews the claim with a push that
names the commit it saw. With no remote at all the claim is a local ref of the repository, which its worktrees share.
"""
import datetime
import getpass
import os
import re
import time

from . import git

ID = re.compile(r"[A-Za-z][A-Za-z0-9]*-[A-Za-z][0-9]+")  # an id that is safe as the last part of a ref name
KINDS = ("item", "change", "research item", "goal")  # TC-D84 (1): what may be claimed
FINISHED = {"item": ("done", "dropped"), "change": ("done", "rejected", "folded into"), "goal": ("done", "dropped")}
HEADER = "dq-design claim"


class ClaimError(Exception):
    """A claim command that cannot go on; the message is printed after `error:` and the exit code is `code`."""

    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


class Claim:
    """A claim as read from a ref: who holds it, since when (the epoch seconds of the claim commit) and the commit."""

    def __init__(self, ident, ref, sha, holder, worktree, when):
        self.id, self.ref, self.sha, self.holder, self.worktree, self.when = ident, ref, sha, holder, worktree, when

    @property
    def who(self):
        return "%s (%s)" % (self.holder, self.worktree)

    @property
    def date(self):
        return datetime.datetime.fromtimestamp(self.when).strftime("%Y-%m-%d") if self.when else "an unknown date"

    def age_days(self, now=None):
        return ((now or time.time()) - self.when) / 86400 if self.when else 0

    def same_holder(self, other):
        return (self.holder, self.worktree) == (other.holder, other.worktree)


def ref_name(cfg, ident):
    """`refs/<namespace>/<id>` (TC-D84 (1), (4))."""
    return "refs/%s/%s" % (cfg.claims_namespace, ident)


def holder(root):
    """(user name, worktree folder name) of the caller: the git user name and the folder of the worktree (TC-D84 (1))."""
    name = git.user_name(root) or _fallback_user()
    top = git.toplevel(root) or root
    return name, os.path.basename(os.path.normpath(top)) or "root"


def _fallback_user():
    try:
        return " ".join(getpass.getuser().split()) or "unknown"
    except (OSError, KeyError, ImportError):
        return "unknown"


def message(ident, name, worktree):
    return "%s %s\n\nholder: %s\nworktree: %s\n" % (HEADER, ident, name, worktree)


def parse_message(text):
    """(holder, worktree) from the message of a claim commit, or (None, None)."""
    found = {}
    for line in text.splitlines():
        key, sep, value = line.partition(": ")
        if sep and key in ("holder", "worktree"):
            found[key] = value.strip()
    return found.get("holder"), found.get("worktree")


def _remote_mode(cfg, root):
    """The remote to use, or None for a claim kept as a local ref (the repository has no remote at all, TC-D84 (4))."""
    names = git.remote_names(root)
    if not names:
        return None
    if cfg.claims_remote not in names:
        raise ClaimError("[claims] remote names %r, but the remotes of this repository are %s"
                         % (cfg.claims_remote, ", ".join(names)), 2)
    return cfg.claims_remote


def _read_claim(root, ident, ref, sha, remote):
    if not git.has_object(root, sha):
        if remote is None or git.fetch_commits(root, remote, [ref]):
            return Claim(ident, ref, sha, "an unknown holder", "unknown", None)
    commit = git.read_commit(root, sha)
    if commit is None:
        return Claim(ident, ref, sha, "an unknown holder", "unknown", None)
    who, worktree = parse_message(commit[0])
    return Claim(ident, ref, sha, who or "an unknown holder", worktree or "unknown", commit[1])


def read(root, cfg, ident, remote, timeout=git.CLAIM_READ_TIMEOUT):
    """The claim on `ident`, or None when it is not held. Raises ClaimError when the remote cannot be read."""
    ref = ref_name(cfg, ident)
    if remote is None:
        sha = git.local_refs(root, ref).get(ref)
    else:
        refs, err = git.ls_remote(root, remote, ref, timeout)
        if err:
            raise ClaimError("cannot read the claim on %s from %s: %s" % (ident, remote, err))
        sha = refs.get(ref)
    return _read_claim(root, ident, ref, sha, remote) if sha else None


def read_all(root, cfg, timeout=git.CLAIM_READ_TIMEOUT):
    """{id: Claim} of every claim, with one `ls-remote` (or the local refs), for `ready` and `check --claims`. Raises
    ClaimError when the remote cannot be read."""
    remote = _remote_mode(cfg, root)
    prefix = "refs/%s/" % cfg.claims_namespace
    if remote is None:
        refs = git.local_refs(root, prefix)
    else:
        refs, err = git.ls_remote(root, remote, prefix + "*", timeout)
        if err:
            raise ClaimError("cannot read the claims from %s: %s" % (remote, err))
        missing = [r for r, sha in refs.items() if not git.has_object(root, sha)]
        if missing:
            git.fetch_commits(root, remote, missing)
    out = {}
    for ref, sha in refs.items():
        ident = ref[len(prefix):]
        if ID.fullmatch(ident):
            out[ident] = _read_claim(root, ident, ref, sha, None)
    return out


def check_id(model, grammar, ident):
    """Raises ClaimError (exit 2) unless `ident` is a change, a research topic, an implementation item or a goal that is
    not finished (TC-D84 (1))."""
    from .model import show as show_model
    if not ID.fullmatch(ident):
        raise ClaimError("%r is not an id" % ident, 2)
    rec = show_model.locate(ident, model, grammar)
    if rec is None:
        raise ClaimError("%s is not defined in any file" % ident, 2)
    if rec["kind"] not in KINDS:
        raise ClaimError("%s is a %s; only an implementation item, a change, a research topic or a goal can be claimed"
                         % (ident, rec["kind"]), 2)
    status = rec["status"] or ""
    word = status.split(";")[0].strip()
    if rec["kind"] == "research item":
        finished = word == "done"
    else:
        finished = any(word == w or word.startswith(w + " ") for w in FINISHED[rec["kind"]])
    if finished:
        raise ClaimError("%s is finished (%s), so it is not claimed" % (ident, word), 2)


def claim(root, cfg, ident):
    """Take the claim on `ident` (TC-D84 (1), (2)). Returns the line to print; raises ClaimError (exit 1: held by someone
    else, or the remote did not answer)."""
    remote = _remote_mode(cfg, root)
    ref = ref_name(cfg, ident)
    name, worktree = holder(root)
    mine = Claim(ident, ref, None, name, worktree, None)
    sha, err = git.make_claim_commit(root, name, message(ident, name, worktree))
    if sha is None:
        raise ClaimError("cannot make the claim commit: %s" % err)
    seen = read(root, cfg, ident, remote)
    if seen is not None and not seen.same_holder(mine):
        raise _held(seen)
    if seen is None:
        # Not held: the push is made without force, so that when two claims arrive at once git accepts one only.
        err = git.push_ref(root, remote, sha, ref) if remote else git.update_local_ref(root, ref, sha, "")
        if err is None:
            return "claimed %s as %s" % (ident, mine.who)
    else:
        # The same holder: renew it with a push that names the commit it saw, so that a claim someone took in between
        # is never overwritten.
        err = (git.push_ref(root, remote, sha, ref, expect=seen.sha) if remote
               else git.update_local_ref(root, ref, sha, seen.sha))
        if err is None:
            return "renewed the claim on %s for %s" % (ident, mine.who)
    now = read(root, cfg, ident, remote)  # refused: who holds it now?
    if now is not None and not now.same_holder(mine):
        raise _held(now)
    raise ClaimError("cannot claim %s: %s" % (ident, err))


def _held(seen):
    return ClaimError("%s is held by %s since %s" % (seen.id, seen.who, seen.date))


def release(root, cfg, ident, force=False):
    """Give the claim on `ident` back (TC-D84 (3)). Returns the line to print; raises ClaimError (exit 1) for a claim of
    another holder without `force`."""
    remote = _remote_mode(cfg, root)
    ref = ref_name(cfg, ident)
    name, worktree = holder(root)
    seen = read(root, cfg, ident, remote)
    if seen is None:
        return "no claim on %s, so nothing to release" % ident
    if not force and not seen.same_holder(Claim(ident, ref, None, name, worktree, None)):
        raise ClaimError("%s is held by %s since %s; `release --force` gives it up anyway" % (ident, seen.who, seen.date))
    expect = None if force else seen.sha
    err = (git.delete_remote_ref(root, remote, ref, expect) if remote else git.delete_local_ref(root, ref, seen.sha))
    if err is not None:
        raise ClaimError("cannot release %s: %s" % (ident, err))
    return "released %s (was held by %s since %s)" % (ident, seen.who, seen.date)
