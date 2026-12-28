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
"""Reserve the next number of a series through a git ref, so that two worktrees or machines never number two records alike
(TC-D112, P-C119).

A series is an id prefix with its kind letter (`TC-D`, `TC-I`, `P-C`). The candidate is one more than the highest number
of the series defined in the checked-out design tree (the archive files included) and above the reservations read from
the remote (one `ls-remote`) or, with no remote, from the local refs. The reservation is the ref `refs/<namespace>/<id>`
on a commit made as a claim is made (`claims.py`), pushed without force; a refusal means the number is taken, so the next
one is tried, up to `RETRIES` more times. No command deletes a reservation.
"""
import os
import re
import uuid

from . import claims, git

RETRIES = 20  # TC-D112 (3): tries after the first
SERIES = re.compile(r"([A-Za-z][A-Za-z0-9]*)-([A-Z])")
HEADER = "dq-design id"


class IdError(claims.ClaimError):
    """A `next-id` that cannot go on; the message is printed after `error:` and the exit code is `code` (1 or 2)."""


def check_series(model, cfg, series):
    """Raises IdError (exit 2) unless `series` is a subsystem prefix with the letter of a decision, a question, a research
    topic or an implementation item, or the project prefix with the letter of a change or a goal (TC-D112 (1))."""
    m = SERIES.fullmatch(series or "")
    if not m:
        raise IdError("%r is not a series: give an id prefix and a kind letter, such as TC-D, TC-I, P-C or P-G" % series, 2)
    prefix, letter = m.groups()
    subsystems = {s["prefix"] for layer in model["layers"] for s in layer["subsystems"]}
    own = [cfg.letter(k) for k in ("decision", "question", "research", "implementation")]
    project = [cfg.letter(k) for k in ("change", "goal")]
    if prefix == cfg.project_prefix:
        if letter not in project:
            raise IdError("%s is not a series: the project prefix %s numbers changes (%s) and goals (%s)"
                          % (series, prefix, project[0], project[1]), 2)
    elif prefix in subsystems:
        if letter not in own:
            raise IdError("%s is not a series: a subsystem numbers decisions, questions, research topics and "
                          "implementation items (%s)" % (series, ", ".join(own)), 2)
    else:
        raise IdError("%s is not a series: %s is neither the project prefix nor the prefix of a subsystem" % (series, prefix), 2)


def tree_ids(model):
    """Every id the design tree defines: the ids of the design files, the implementation files, the change and goal files
    and the archive entries (TC-D112 (2))."""
    found = set(model["defined"]) | set(model["seen"]) | set(model.get("archive", {}))
    return found


def tree_highest(model, series):
    """The highest number of `series` among the ids the design tree defines (0 when there is none) (TC-D112 (2))."""
    pattern = re.compile(re.escape(series) + r"(\d+)")
    found = tree_ids(model)
    numbers = [int(m.group(1)) for m in (pattern.fullmatch(i) for i in found) if m]
    return max(numbers, default=0)


def _remote(cfg, root):
    """The remote to reserve on, or None for a reservation kept as a local ref (the repository has no remote at all)."""
    names = git.remote_names(root)
    if not names:
        return None
    if cfg.ids_remote not in names:
        raise IdError("[ids] remote names %r, but the remotes of this repository are %s" % (cfg.ids_remote, ", ".join(names)), 2)
    return cfg.ids_remote


def reserved_highest(root, cfg, remote, series):
    """The highest number of `series` that is reserved (0 when none). Raises IdError (exit 1) when the remote cannot be read."""
    prefix = "refs/%s/" % cfg.ids_namespace
    if remote is None:
        refs = git.local_refs(root, prefix)
    else:
        refs, err = git.ls_remote(root, remote, prefix + series + "*", git.CLAIM_READ_TIMEOUT)
        if err:
            raise IdError("cannot read the reservations from %s: %s" % (remote, err))
    pattern = re.compile(re.escape(prefix + series) + r"(\d+)")
    numbers = [int(m.group(1)) for m in (pattern.fullmatch(r) for r in refs) if m]
    return max(numbers, default=0)


def _message(ident, name, worktree):
    return "%s %s\n\nholder: %s\nworktree: %s\nnonce: %s\n" % (HEADER, ident, name, worktree, uuid.uuid4().hex)


def _reserve(root, cfg, remote, holder, series, floor):
    """Reserve the first free number of `series` from `floor` up and return it as an id (TC-D112 (3)). Raises IdError."""
    name, worktree = holder
    number = floor
    for _ in range(RETRIES + 1):
        ident = "%s%d" % (series, number)
        ref = "refs/%s/%s" % (cfg.ids_namespace, ident)
        sha, err = git.make_claim_commit(root, name, _message(ident, name, worktree))
        if sha is None:
            raise IdError("cannot make the reservation commit: %s" % err)
        err = git.push_ref(root, remote, sha, ref) if remote else git.update_local_ref(root, ref, sha, "")
        if err is None:
            return ident
        # Refused: the number is taken. The read is the remote's answer too, so an unreachable remote stops here.
        number = max(number, reserved_highest(root, cfg, remote, series)) + 1
    raise IdError("cannot reserve a number of %s: %d tries were refused" % (series, RETRIES + 1))


def next_id(root, cfg, model, series):
    """Reserve the next number of `series` and return the id (TC-D112). Raises IdError: exit 2 for a bad series or
    remote setting, exit 1 when the remote cannot be read or pushed to or the reservation was refused too often."""
    return next_ids(root, cfg, model, [(series, 1)])[0]


MAX_RESERVED = 100  # TC-D126 (2): numbers in one call


def parse_specs(args):
    """The list of (series, count) of the arguments `SERIES` or `SERIES:COUNT` (TC-D126 (1)). Raises IdError (exit 2) for a
    bad count, a series given twice, or more than `MAX_RESERVED` numbers in all."""
    specs, seen = [], set()
    for arg in args:
        series, sep, text = arg.partition(":")
        count = 1
        if sep:
            if not re.fullmatch(r"[0-9]+", text) or int(text) < 1:
                raise IdError("%r has a bad count: give a whole number of at least 1 after the colon" % arg, 2)
            count = int(text)
        if series in seen:
            raise IdError("the series %s is given twice: give it once, with its count" % series, 2)
        seen.add(series)
        specs.append((series, count))
    total = sum(c for _, c in specs)
    if total > MAX_RESERVED:
        raise IdError("%d numbers asked for: a call reserves at most %d" % (total, MAX_RESERVED), 2)
    return specs


def next_ids(root, cfg, model, specs):
    """Reserve `count` numbers of each `(series, count)` and return the ids, in the order given and increasing within a
    series (TC-D126). The tree was built once by the caller and the reservations of each series are read once. Raises
    IdError: exit 2 before anything is reserved for a bad series or setting; exit 1 as `next_id` does, with the ids
    already reserved in the attribute `reserved`."""
    for series, _ in specs:
        check_series(model, cfg, series)
    remote = _remote(cfg, root)
    holder = claims.holder(root)
    out = []
    try:
        for series, count in specs:
            floor = max(tree_highest(model, series), reserved_highest(root, cfg, remote, series)) + 1
            for _ in range(count):
                ident = _reserve(root, cfg, remote, holder, series, floor)
                out.append(ident)
                floor = int(ident[len(series):]) + 1
    except IdError as e:
        e.reserved = out
        raise
    return out


def _line_of(grammar, rel, ident):
    """The 1-based line of the definition of `ident` in the file `rel` (1 for a change or goal file, or when not found)."""
    try:
        with open(os.path.join(grammar.repo, rel), encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                if line.startswith("- **%s**" % ident) or line.startswith("### %s " % ident):
                    return n
    except OSError:
        pass
    return 1


def _all_reserved(root, cfg, remote):
    """(the set of reserved ids, error): every reservation of the namespace, read with one `ls-remote` or, with no remote,
    from the local refs (TC-D116 (3))."""
    prefix = "refs/%s/" % cfg.ids_namespace
    if remote is None:
        refs = git.local_refs(root, prefix)
    else:
        refs, err = git.ls_remote(root, remote, prefix + "*", git.CLAIM_READ_TIMEOUT)
        if err:
            return set(), "cannot read the reservations from %s: %s" % (remote, err)
    return {r[len(prefix):] for r in refs if r.startswith(prefix)}, None


def unreserved(root, cfg, model, grammar):
    """(findings, notices) of TC-D116: `id-unreserved` for each id that the tree defines, the merge base with the default
    branch does not, and no reservation covers; the notice `ids-unchecked` when the reservations or the base cannot be
    read. Nothing at all when `[ids]` is switched off or the branch added no id."""
    if not cfg.ids_enabled:
        return [], []

    def unchecked(reason):
        return [], [("ids-unchecked", "the ids added on this branch were not checked against the reservations of next-id "
                                      "(%s)" % reason)]
    try:
        remote = _remote(cfg, root)
    except IdError as e:
        return unchecked(str(e))
    ref = git.default_branch_ref(root, remote)
    if ref is None:
        return unchecked("no default branch found: looked for the HEAD, main and master of the remote, then main and master")
    base, err = git.merge_base(root, ref)
    if base is None:
        return unchecked("no merge base with %s: %s" % (ref, err))
    then, err = git.ids_defined_at(root, base)
    if err:
        return unchecked("cannot read the design files at %s: %s" % (ref, err))
    added = sorted(i for i in tree_ids(model) - then if git.ID_DEFINITION.fullmatch(i))
    if not added:
        return [], []
    reserved, err = _all_reserved(root, cfg, remote)
    if err:
        return unchecked(err)
    out = []
    for ident in added:
        if ident in reserved:
            continue
        rel = model["defined"].get(ident) or model["seen"].get(ident) or "?"
        out.append(("id-unreserved", "%s (%s:%d) was added on this branch but next-id did not reserve it: number it again "
                    "with the renumbering step of the implement-worktrees guide, taking the new number from `dq-design "
                    "next-id %s`" % (ident, rel, _line_of(grammar, rel, ident), re.sub(r"\d+$", "", ident))))
    return out, []
