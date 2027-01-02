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
"""Ready-work query engine over the parsed design model (MI-D17, MI-D18, CX-D11)."""
import os
import re
import tempfile
import time
from collections import OrderedDict, deque

from .. import git, timing
from ..grammar import Grammar
from ..item_grammar import covers_none
from .build import build, percent
from .docs import FINISHED, blockers as blocker_ids
from .goals import GOAL_FINISHED, Links, membership
from .impl import parse_impl

ALIASES = {"item": "implementation"}  # TC-D136 (1): the old value of `--kind`, still accepted

ITEM_FINISHED = {"done", "dropped", "superseded"}  # CX-D65 (1)
CHANGE_FINISHED = {"done", "rejected", "superseded"}
QUESTION_FINISHED = {"done", "superseded", "dropped"}  # MI-D37 (5)
DECISION_FINISHED = {"approved", "superseded", "replaced"}  # MI-D64 (2)
RESEARCH_FINISHED = {"done"}


class QueryError(Exception):
    """Raised when a query argument (such as --target or --since) cannot be resolved."""


def _tag_kind(ident, grammar):
    if grammar.md in ident:
        return "decision"
    if grammar.mq in ident:
        return "question"
    if ("-" + grammar.kr) in ident:
        return "research"
    return "design"


def _is_tag_finished(ident, word, grammar):
    kind = _tag_kind(ident, grammar)
    if kind == "decision":
        return word in DECISION_FINISHED
    if kind == "question":
        return word in QUESTION_FINISHED
    if kind == "research":
        return word in RESEARCH_FINISHED
    return word in FINISHED


def _is_id_finished(ident, items, tags, changes, grammar):
    if ident in items:
        return items[ident]["status"] in ITEM_FINISHED
    if ident in tags:
        return _is_tag_finished(ident, tags[ident]["word"], grammar)
    if ident in changes:
        return changes[ident]["status"] in CHANGE_FINISHED
    return False


def _is_deferred(ident, tags, changes):
    """True when `ident` is a decision, question, research topic or change that is `deferred` now (MI-D57)."""
    if ident in tags:
        return tags[ident]["word"] == "deferred"
    return ident in changes and changes[ident]["status"] == "deferred"


def counted_spawned(spawned, tags, changes):
    """The ids of a change's `Spawned:` that its progress, `--target` lists and close test count (MI-D57 (1)): a record
    the user deferred is left out, and it counts again as soon as it is no longer `deferred` (MI-D57 (5))."""
    return [r for r in spawned if not _is_deferred(r, tags, changes)]


def split_spawned(spawned, model, grammar):
    """(not-pending count, pending ids) of a change's spawned ids, in their order (OV-D48). An id is not-pending exactly
    when `_is_id_finished` is true for it; an id that does not resolve is pending, so a typo stays visible."""
    items = {ident: {"status": st} for ident, st in model["impl_status"].items()}
    changes = {c["id"]: c for c in model["changes"]}
    # OV-D68 (3): a deferred spawned id is neither done nor pending, so it is left out of the cell and of the count
    live = [r for r in spawned if not _is_deferred(r, model["tags"], changes)]
    pending = [r for r in live if not _is_id_finished(r, items, model["tags"], changes, grammar)]
    return len(live) - len(pending), pending


def spawned_cell(spawned, model, grammar, fmt=str):
    """The Spawned cell of the open and accepted changes (OV-D48, OV-D62): `<n> done`, then the pending ids, each
    through `fmt`. Nothing done gives the plain list, nothing pending the count alone, nothing spawned nothing."""
    done, pending = split_spawned(spawned, model, grammar)
    return ", ".join((["%d done" % done] if done else []) + [fmt(r) for r in pending])


def is_member_finished(ident, state, grammar):
    """True when one member of a goal is finished (MI-D25); `state` holds implementation items, tags, changes and goals by id."""
    if ident in state["goals"]:
        return state["goals"][ident]["status"] in GOAL_FINISHED
    return _is_id_finished(ident, state["items"], state["tags"], state["changes"], grammar)


def _progress(members, state, grammar):
    """(done, total) of a goal's members (MI-D25)."""
    return sum(1 for r in members if is_member_finished(r, state, grammar)), len(members)


def _goal_summary(gid, state, grammar):
    """One goal as the views show it (OV-D39): progress, the next item to start, and the open questions and proposed
    decisions among what it needs. `nothing_left` marks a planned or active goal that only waits to be marked done."""
    g = state["goals"][gid]
    members = membership(gid, state["links"])[0]
    done, total = _progress(members, state, grammar)
    tags = state["tags"]
    holding = sorted(
        r for r in members
        if r in tags and tags[r]["word"] in ("todo", "proposed")
        and (grammar.mq in r or tags[r]["word"] == "proposed" and grammar.md in r)
    )
    return OrderedDict([
        ("id", gid),
        ("title", g["title"] or g["desc"]),
        ("status", g["status"]),
        ("description", g["desc"]),
        ("file", g["file"]),
        ("created", g["created"]),
        ("needs", list(g["needs"])),
        ("excludes", list(g["excludes"])),
        ("done", done),
        ("total", total),
        ("next_ready", next(
            (r["id"] for r in state["ready"] if r["id"] in members and r["stage"] == "ready to start"), None)),
        ("holding", holding),
        ("nothing_left", g["status"] in ("planned", "active") and total > 0 and done == total),
    ])


def goal_summaries(model, grammar):
    """Every goal of the model with what it needs worked out, in file order (OV-D39). Nothing is taken from git."""
    if not model.get("goals"):
        return []
    state = _analyze(model, grammar, include_git_age=False)
    # OV-D67 (3): the changes among what each goal needs, for the implementation items the live overlay counts
    model["goal_changes"] = {gid: [m for m in membership(gid, state["links"])[0] if m in state["changes"]]
                             for gid in state["goals"]}
    return [_goal_summary(gid, state, grammar) for gid in state["goals"]]


def live_items(model):
    """The implementation items the live overlay counts, per change and goal that has any (OV-D67): `{id: {"ids": [...], "done": [...]}}`
    with the non-dropped implementation items a change spawned (a goal: those of all its changes) and the ones that are
    `done` now. An id that is not an implementation item, and a dropped one, is left out."""
    status = model["impl_status"]
    # OV-D68 (4): M and N leave a deferred id out too (a deferred record is no implementation item, so it has no status)
    spawned = {c["id"]: [i for i in c["spawned"] if status.get(i) not in (None, "dropped", "superseded", "deferred")]
               for c in model.get("changes", []) if c["id"]}
    groups = dict(spawned)
    for gid, cids in (model.get("goal_changes") or {}).items():
        ids = []
        for cid in cids:
            ids += [i for i in spawned.get(cid, []) if i not in ids]
        groups[gid] = ids
    out = OrderedDict()
    for ident, ids in groups.items():
        ids = list(OrderedDict.fromkeys(ids))
        if ids:
            out[ident] = {"ids": ids, "done": [i for i in ids if status[i] == "done"]}
    return out


def run_analysis(model, grammar):
    """The analysis `start-work` reads (TC-D97): the implementation items, changes, goals, tags and goal links by id, with nothing taken
    from git."""
    return _analyze(model, grammar, include_git_age=False)


def _resolve_blocker(ref, items, tags, changes, subs, grammar):
    """Resolve one Blocked By entry to its kind, live state, and whether it is finished (MI-D17)."""
    if ref in items:
        it = items[ref]
        st = it["status"] or "unknown"
        fin = st in ITEM_FINISHED
        return {
            "id": ref,
            "kind": "implementation",
            "state": st,
            "finished": fin,
            "stale": fin,
            "where": "%s:%d" % (it["file"], it["line"]),
        }
    if ref in tags:
        t = tags[ref]
        kind = _tag_kind(ref, grammar)
        fin = _is_tag_finished(ref, t["word"], grammar)
        return {
            "id": ref,
            "kind": kind,
            "state": t["word"],
            "finished": fin,
            "stale": fin,
            "where": t["where"],
        }
    if ref in changes:
        c = changes[ref]
        st = c["status"] or "unknown"
        fin = st in CHANGE_FINISHED
        return {
            "id": ref,
            "kind": "change",
            "state": st,
            "finished": fin,
            "stale": fin,
            "where": "%s:%d" % (c["file"], c["line"]),
        }
    if ref in subs:
        # Bare subsystem prefix is fail-closed until an implementation item of that subsystem exists (MI-D17).
        s = subs[ref]
        return {
            "id": ref,
            "kind": "subsystem",
            "state": "bare subsystem",
            "finished": False,
            "stale": False,
            "where": s.get("design") or s.get("folder"),
        }
    # Unknown id is fail-closed (MI-D17).
    return {
        "id": ref,
        "kind": "unknown",
        "state": "unknown",
        "finished": False,
        "stale": False,
        "where": None,
    }


def _revisit_record(ident, kind, layer, subsystem, title, where, until, items, tags, changes, subs, grammar):
    """A deferred record that can be revisited (MI-D56 (4)): the records it named, each with its live state."""
    named = [_resolve_blocker(r, items, tags, changes, subs, grammar) for r in until]
    return {
        "id": ident,
        "kind": kind,
        "layer": layer,
        "subsystem": subsystem,
        "status": "deferred",
        "stage": "revisit",
        "title": title,
        "reason": "until %s" % ", ".join("%s (%s)" % (n["id"], n["state"]) for n in named),
        "until": [{"id": n["id"], "kind": n["kind"], "state": n["state"]} for n in named],
        "blockers": [],
        "stale_blockers": [],
        "wave": None,
        "score": 0,
        "score_parts": {"transitive_unblocks": 0, "chain_length": 0},
        "unblocks": [],
        "where": where,
    }


def _blocked_record(ident, kind, layer, subsystem, title, where, file, line, resolved, active):
    """A decision, question, research topic or change tagged `blocked` (MI-D35), as a record of the blocked work."""
    return {
        "id": ident,
        "kind": kind,
        "layer": layer,
        "subsystem": subsystem,
        "status": "blocked",
        "stage": "blocked",
        "ready": False,
        "title": title,
        "desc": title,
        "blockers": active,
        "stale_blockers": [r for r in resolved if r["finished"]],
        "all_blockers": resolved,
        "refine_reasons": [],
        "depends": [],
        "covers": [],
        "covers_raw": None,
        "where": where,
        "file": file,
        "line": line,
    }


def _refine_reasons(it, tags):
    """Design preconditions for ready-to-start vs ready-to-refine (MI-D17, CX-D11)."""
    reasons = []
    covers_raw = it.get("covers_raw")
    if covers_raw is None or not covers_raw.strip():
        reasons.append("no Covers: line")
    else:
        if not covers_none(covers_raw):  # MI-D47: `none (<reason>)` is a deliberate empty list
            if not it["covers"]:
                reasons.append("no Covers: line")
            else:
                for d in it["covers"]:
                    t = tags.get(d)
                    if t and t["word"] == "proposed":
                        reasons.append("covers proposed decision %s" % d)
    return reasons


def _scan_sibling_worktrees(grammar):
    """Return {item_id: [{worktree, branch}]} for implementation items `in progress` in sibling local worktrees (MI-D18)."""
    here = os.path.abspath(grammar.repo)
    found = {}
    for wt in git.worktree_list(grammar.repo):
        if wt.get("bare"):
            continue
        wt_path = os.path.abspath(wt["path"])
        if os.path.normcase(wt_path) == os.path.normcase(here):
            continue
        if not os.path.isdir(wt_path):
            continue
        wt_grammar = Grammar(grammar.cfg, wt_path)
        readme = os.path.join(wt_grammar.docs, grammar.cfg.readme)
        if not os.path.isfile(readme):
            continue
        from .docs import parse_readme
        for layer in parse_readme(wt_grammar):
            for s in layer["subsystems"]:
                impl_path = os.path.join(wt_path, s["folder"], grammar.cfg.implementation_file)
                if not os.path.isfile(impl_path):
                    continue
                for it in parse_impl(impl_path, wt_grammar)["items"]:
                    if it["status"] == "in progress":
                        found.setdefault(it["id"], []).append({
                            "worktree": wt_path,
                            "branch": wt.get("branch") or "HEAD",
                        })
    return found


def _analyze(model, grammar, stale_days=14, now=None, include_git_age=True):
    """Compute full readiness, waves, scores, blocked items and waiting queue from a parsed model (MI-D17, MI-D18)."""
    if now is None:
        now = time.time()
    layers = model["layers"]
    tags = model["tags"]
    subs = OrderedDict()
    sub_layer = {}
    for layer in layers:
        for s in layer["subsystems"]:
            subs[s["prefix"]] = s
            sub_layer[s["prefix"]] = layer["letter"]

    changes = OrderedDict()
    for c in model.get("changes", []):
        if c["id"] and c["id"] not in changes:
            changes[c["id"]] = c

    items = OrderedDict()
    for prefix, s in subs.items():
        if not s["impl"]:
            continue
        parsed = parse_impl(os.path.join(grammar.repo, s["impl"]), grammar)
        for it in parsed["items"]:
            it["file"] = s["impl"]
            it["subsystem"] = prefix
            it["layer"] = sub_layer[prefix]
            items[it["id"]] = it

    goals = OrderedDict((g["id"], g) for g in model.get("goals", []) if g["status"])
    links = Links(items, tags, changes, goals, grammar)

    # Unfinished work records: unfinished implementation items + todo research topics (MI-D17).
    work = OrderedDict()
    for ident, it in items.items():
        if it["status"] in ITEM_FINISHED:
            continue
        if not it["status"]:
            continue  # MI-D45: an unreadable Summary line leaves the implementation item in no list (`check` reports implementation-malformed)
        resolved = [_resolve_blocker(b, items, tags, changes, subs, grammar) for b in it["blocked_by"]]
        active_blockers = [b for b in resolved if not b["finished"]]
        stale_blockers = [b for b in resolved if b["finished"]]
        status = it["status"]
        if status in ("todo", "in progress") and not active_blockers:
            is_ready = True
            if status == "in progress":
                stage = "in progress"
                refine = []
            else:
                refine = _refine_reasons(it, tags)
                stage = "ready to refine" if refine else "ready to start"
        else:
            is_ready = False
            stage = "blocked"
            refine = []
        work[ident] = {
            "id": ident,
            "kind": "implementation",
            "layer": it["layer"],
            "subsystem": it["subsystem"],
            "status": status,
            "stage": stage,
            "ready": is_ready,
            "title": it.get("title") or it.get("desc") or ident,
            "desc": it.get("desc", ""),
            "blockers": active_blockers,
            "stale_blockers": stale_blockers,
            "all_blockers": resolved,
            "refine_reasons": refine,
            "depends": list(it["depends"]),
            "covers": list(it["covers"]),
            "covers_raw": it.get("covers_raw"),
            "where": "%s:%d" % (it["file"], it["line"]),
            "file": it["file"],
            "line": it["line"],
            "summary_line": it.get("summary_line", it["line"]),
        }

    # MI-D35: a decision, a question, a research topic or a change tagged `blocked` waits on its blockers, of any kind.
    # With a blocker still open it is blocked work; with every blocker finished the tag is stale (CX-D29) and the item
    # is what it was before: waiting for approval or an answer, ready research, or an open change.
    again = {"d_blocked": "d_proposed", "q_blocked": "q_todo", "r_blocked": "r_todo"}
    revived = {}  # subsystem prefix -> entries of `waiting`, as classify_items makes them
    scope_of = {}
    still_blocked = set()  # blocked changes with a blocker that is not finished
    for layer in layers:
        for s in layer["subsystems"]:
            for b in s.get("blocked_tags", []):
                resolved = [_resolve_blocker(r, items, tags, changes, subs, grammar) for r in b["blockers"]]
                active = [r for r in resolved if not r["finished"]]
                if not active:
                    revived.setdefault(s["prefix"], []).append(dict(b, field=again[b["field"]]))
                    continue
                work[b["ident"]] = _blocked_record(
                    b["ident"], _tag_kind(b["ident"], grammar), layer["letter"], s["prefix"], b["text"],
                    "%s:%d" % (b["path"], b["line"]), b["path"], b["line"], resolved, active)
    layer_letters = {l["letter"] for l in layers}
    for cid, c in changes.items():
        scope = c["scope"]
        c_layer = scope if scope in layer_letters else sub_layer.get(scope)
        c_sub = scope if scope in subs else None
        scope_of[cid] = (c_layer, c_sub)
        if c["status"] != "blocked":
            continue
        resolved = [_resolve_blocker(r, items, tags, changes, subs, grammar) for r in blocker_ids(grammar, c["detail"])]
        active = [r for r in resolved if not r["finished"]]
        if active:
            still_blocked.add(cid)
            work[cid] = _blocked_record(cid, "change", c_layer, c_sub, c["title"] or c["desc"],
                                        "%s:%d" % (c["file"], c["line"]), c["file"], c["line"], resolved, active)
            work[cid]["scope"] = scope

    # Include `todo` research topics in ready work (MI-D17).
    for layer in layers:
        for s in layer["subsystems"]:
            for w in s.get("waiting", []) + revived.get(s["prefix"], []):
                if w["field"] != "r_todo":
                    continue
                ident = w["ident"]
                work[ident] = {
                    "id": ident,
                    "kind": "research",
                    "layer": layer["letter"],
                    "subsystem": s["prefix"],
                    "status": "todo",
                    "stage": "ready to start",
                    "ready": True,
                    "title": w["text"],
                    "desc": w["text"],
                    "blockers": [],
                    "stale_blockers": [],
                    "all_blockers": [],
                    "refine_reasons": [],
                    "depends": [],
                    "covers": [],
                    "covers_raw": None,
                    "where": "%s:%d" % (w["path"], w["line"]),
                    "file": w["path"],
                    "line": w["line"],
                }

    # Dependency waves from `Implementation Item Dependencies` (MI-D18).
    wave_cache = {}
    visiting_wave = set()

    def compute_wave(uid):
        if uid in wave_cache:
            return wave_cache[uid]
        if uid in visiting_wave:
            return None  # cycle guard
        visiting_wave.add(uid)
        rec = work[uid]
        # Any non-work active blocker (question, decision, unknown, bare subsystem, change) prevents a wave number.
        if any(b["id"] not in work for b in rec["blockers"]):
            visiting_wave.discard(uid)
            wave_cache[uid] = None
            return None
        preds = [d for d in rec["depends"] if d in work and d != uid]
        for b in rec["blockers"]:
            if b["id"] in work and b["id"] != uid and b["id"] not in preds:
                preds.append(b["id"])
        if not preds:
            w_val = 0 if rec["ready"] else None
        else:
            pred_waves = [compute_wave(p) for p in preds]
            w_val = None if any(pw is None for pw in pred_waves) else 1 + max(pred_waves)
        visiting_wave.discard(uid)
        wave_cache[uid] = w_val
        return w_val

    for uid in work:
        work[uid]["wave"] = compute_wave(uid)

    # Reverse graph for transitive unblocks and longest blocking chain (MI-D18, OV-D13).
    rev = {uid: set() for uid in work}
    for vid, rec in work.items():
        for d in rec["depends"]:
            if d in work and d != vid:
                rev[d].add(vid)
        for b in rec["blockers"]:
            if b["id"] in work and b["id"] != vid:
                rev[b["id"]].add(vid)

    chain_cache = {}

    def longest_chain(uid, path_seen):
        if uid in chain_cache and not (path_seen & rev[uid]):
            return chain_cache[uid]
        best = 0
        for nxt in sorted(rev[uid]):
            if nxt in path_seen:
                continue
            cand = 1 + longest_chain(nxt, path_seen | {nxt})
            if cand > best:
                best = cand
        if len(path_seen) == 1:
            chain_cache[uid] = best
        return best

    # The active goals that need each piece of work (MI-D24).
    for rec in work.values():
        rec["goals"] = []
    for gid, g in goals.items():
        if g["status"] != "active":
            continue
        for member in membership(gid, links)[0]:
            if member in work:
                work[member]["goals"].append(gid)

    for uid, rec in work.items():
        # Transitive unblocks via BFS.
        seen_u = set()
        q = deque(sorted(rev[uid]))
        while q:
            nxt = q.popleft()
            if nxt in seen_u or nxt == uid:
                continue
            seen_u.add(nxt)
            for nn in sorted(rev[nxt]):
                if nn not in seen_u:
                    q.append(nn)
        trans = sorted(seen_u)
        chain = longest_chain(uid, {uid})
        rec["direct_unblocks"] = sorted(rev[uid])
        rec["unblocks"] = trans
        rec["score_parts"] = {"transitive_unblocks": len(trans), "chain_length": chain}
        rec["score"] = len(trans) + chain
        if rec["ready"]:
            parts = []
            if rec["wave"] is not None:
                parts.append("wave %d" % rec["wave"])
            if rec["goals"]:
                parts.append("for %s" % " ".join(rec["goals"]))
            parts.append("unblocks %d" % len(trans))
            if rec["refine_reasons"]:
                parts.append("; ".join(rec["refine_reasons"]))
            if rec["stale_blockers"]:
                parts.append("stale: %s" % ", ".join(b["id"] for b in rec["stale_blockers"]))
            rec["reason"] = ", ".join(parts)
        else:
            if rec["blockers"]:
                rec["reason"] = "blocked by: " + ", ".join(
                    "%s [%s: %s]" % (b["id"], b["kind"], b["state"]) for b in rec["blockers"]
                )
            elif rec["stale_blockers"]:
                rec["reason"] = "status blocked with finished blockers: " + ", ".join(
                    b["id"] for b in rec["stale_blockers"]
                )
            else:
                rec["reason"] = "status blocked with no blockers listed"

    # Waiting-on-a-person queue (MI-D18).
    waiting = []
    revisit = []  # MI-D56 (4): deferred records whose `until` records have all left `deferred`
    for layer in layers:
        for s in layer["subsystems"]:
            for w in s.get("waiting", []) + revived.get(s["prefix"], []):
                if w["field"] == "d_proposed":
                    waiting.append({
                        "id": w["ident"],
                        "kind": "decision",
                        "layer": layer["letter"],
                        "subsystem": s["prefix"],
                        "status": "proposed",
                        "stage": "waiting",
                        "action": "approve",
                        "title": w["text"],
                        "reason": "proposed decision",
                        "blockers": [],
                        "stale_blockers": [],
                        "wave": None,
                        "score": 0,
                        "score_parts": {"transitive_unblocks": 0, "chain_length": 0},
                        "unblocks": [],
                        "where": "%s:%d" % (w["path"], w["line"]),
                    })
                elif w["field"] == "q_todo":
                    t = tags.get(w["ident"], {})
                    st = t.get("word", "todo")
                    proposed_by = t.get("proposed_by", [])
                    reason = "todo question" if not proposed_by else "todo question proposed by %s" % ", ".join(proposed_by)
                    waiting.append({
                        "id": w["ident"],
                        "kind": "question",
                        "layer": layer["letter"],
                        "subsystem": s["prefix"],
                        "status": st,
                        "stage": "waiting",
                        "action": "answer",
                        "title": w["text"],
                        "reason": reason,
                        "blockers": [],
                        "stale_blockers": [],
                        "wave": None,
                        "score": 0,
                        "score_parts": {"transitive_unblocks": 0, "chain_length": 0},
                        "unblocks": [],
                        "where": "%s:%d" % (w["path"], w["line"]),
                    })
            for d in s.get("deferred", []):
                if d.get("revisitable"):  # MI-D56 (4): listed under `revisit`, in no other list
                    kind = {"d_deferred": "decision", "q_deferred": "question", "r_deferred": "research"}.get(
                        d["field"], "design")
                    revisit.append(_revisit_record(d["ident"], kind, layer["letter"], s["prefix"], d["text"],
                                                   "%s:%d" % (d["path"], d["line"]), d["until"],
                                                   items, tags, changes, subs, grammar))

    # `in progress` implementation items covering a proposed decision or unchanged in git for N days (MI-D18). Only the line of the
    # Summary of each implementation item is blamed, one call per file, side by side (TC-D87 (1), (3)).
    blame_at = {}
    if include_git_age and stale_days is not None and stale_days >= 0:
        wanted = {}
        for rec in work.values():
            if rec["kind"] == "implementation" and rec["status"] == "in progress":
                wanted.setdefault(rec["file"], set()).add(rec["summary_line"])
        paths = sorted(wanted)
        got = git.parallel([(git.blame_lines, (grammar.repo, p, wanted[p])) for p in paths])
        blame_at = dict(zip(paths, got))
    for ident, rec in work.items():
        if rec["kind"] != "implementation" or rec["status"] != "in progress":
            continue
        review_reasons = []
        proposed = [d for d in rec["covers"] if d in tags and tags[d]["word"] == "proposed"]
        if proposed:
            review_reasons.append("covers proposed decision %s" % ", ".join(proposed))
        if include_git_age and stale_days is not None and stale_days >= 0:
            times = blame_at[rec["file"]]
            # The age of the Summary line, where the status is written (TC-D88).
            ts = times.get(rec["summary_line"])
            if ts is not None:
                age_days = int((now - ts) // 86400)
                if age_days >= stale_days:
                    review_reasons.append("unchanged in git for %d days" % age_days)
        if review_reasons:
            waiting.append({
                "id": ident,
                "kind": "implementation",
                "layer": rec["layer"],
                "subsystem": rec["subsystem"],
                "status": "in progress",
                "stage": "waiting",
                "action": "review",
                "title": rec["title"],
                "reason": "; ".join(review_reasons),
                "blockers": rec["blockers"],
                "stale_blockers": rec["stale_blockers"],
                "wave": rec["wave"],
                "score": rec["score"],
                "score_parts": rec["score_parts"],
                "unblocks": rec["unblocks"],
                "where": rec["where"],
            })

    # Deferred changes whose target finished, accepted changes ready to close, and open changes (MI-D18, OV-D30).
    open_changes = []
    for cid, c in changes.items():
        scope = c["scope"]
        c_layer, c_sub = scope_of[cid]
        # A change blocked by finished work is open again, and its stale tag is reported (MI-D35 (3)).
        if c["status"] == "open" or (c["status"] == "blocked" and cid not in still_blocked):
            open_changes.append({
                "id": cid,
                "kind": "change",
                "layer": c_layer,
                "subsystem": c_sub,
                "scope": scope,
                "status": "open",
                "stage": "open",
                "title": c["title"] or c["desc"],
                "reason": "scope: %s" % scope,
                "blockers": [],
                "stale_blockers": [],
                "wave": None,
                "score": 0,
                "score_parts": {"transitive_unblocks": 0, "chain_length": 0},
                "unblocks": [],
                "where": "%s:%d" % (c["file"], c["line"]),
            })
        elif c["status"] == "deferred":
            if c.get("revisitable"):  # MI-D56 (4)
                rec = _revisit_record(cid, "change", c_layer, c_sub, c["title"] or c["desc"],
                                      "%s:%d" % (c["file"], c["line"]), c["until"], items, tags, changes, subs, grammar)
                rec["scope"] = c["scope"]
                revisit.append(rec)
        elif c["status"] == "accepted" and c["spawned"]:
            counted = counted_spawned(c["spawned"], tags, changes)  # MI-D57 (1): a deferred record is not counted
            all_fin = all(_is_id_finished(r, items, tags, changes, grammar) for r in counted)
            has_outcome = bool(re.sub(r"[\s`.*_]", "", c["outcome"]))
            if all_fin and not has_outcome:
                waiting.append({
                    "id": cid,
                    "kind": "change",
                    "layer": c_layer,
                    "subsystem": c_sub,
                    "status": "accepted",
                    "stage": "waiting",
                    "action": "close",
                    "title": c["title"] or c["desc"],
                    "reason": "all %d spawned items finished; needs Outcome" % len(counted),
                    "blockers": [],
                    "stale_blockers": [],
                    "wave": None,
                    "score": 0,
                    "score_parts": {"transitive_unblocks": 0, "chain_length": 0},
                    "unblocks": [],
                    "where": "%s:%d" % (c["file"], c["line"]),
                })

    # A goal with nothing left waits on a person, who alone marks it done (OV-D39, MI-D22).
    goal_state = {"items": items, "tags": tags, "changes": changes, "goals": goals}
    for gid, g in goals.items():
        if g["status"] not in ("planned", "active"):
            continue
        done, total = _progress(membership(gid, links)[0], goal_state, grammar)
        if total and done == total:
            waiting.append({
                "id": gid,
                "kind": "goal",
                "layer": None,
                "subsystem": None,
                "status": g["status"],
                "stage": "waiting",
                "action": "close",
                "title": g["title"] or g["desc"],
                "reason": "nothing left of %d; check 'Done when:' and mark it done" % total,
                "blockers": [],
                "stale_blockers": [],
                "wave": None,
                "score": 0,
                "score_parts": {"transitive_unblocks": 0, "chain_length": 0},
                "unblocks": [],
                "where": "%s:%d" % (g["file"], g["line"]),
            })

    # Attach unblock counts to waiting items that are directly named in Blocked By.
    blocked_by_ref = {}
    for vid, rec in work.items():
        for b in rec["blockers"]:
            blocked_by_ref.setdefault(b["id"], []).append(vid)
    for w in waiting:
        if not w["unblocks"] and w["id"] in blocked_by_ref:
            ub = sorted(blocked_by_ref[w["id"]])
            w["unblocks"] = ub
            w["score_parts"] = {"transitive_unblocks": len(ub), "chain_length": 1 if ub else 0}
            w["score"] = len(ub) + (1 if ub else 0)

    def sort_key(r):
        w_ord = r["wave"] if r["wave"] is not None else 999999
        # MI-D24: within a wave, work needed by more active goals first, work none needs last.
        return (w_ord, -len(r["goals"]), -r["score"], -r["score_parts"]["transitive_unblocks"],
                -r["score_parts"]["chain_length"], r["id"])

    ready_list = sorted([r for r in work.values() if r["ready"]], key=sort_key)
    blocked_list = sorted([r for r in work.values() if not r["ready"]], key=sort_key)
    action_order = {"approve": 0, "answer": 1, "review": 2, "close": 3}
    waiting.sort(key=lambda r: (action_order.get(r["action"], 9), -r["score"], r["id"]))

    return {
        "subs": subs,
        "items": items,
        "changes": changes,
        "goals": goals,
        "links": links,
        "tags": tags,
        "work": work,
        "ready": ready_list,
        "blocked": blocked_list,
        "waiting": waiting,
        "revisit": sorted(revisit, key=lambda r: r["id"]),
        "open_changes": open_changes,
    }


def _collect_upstream(seed_ids, items):
    """Collect seed_ids plus all transitive upstream Implementation Item Dependencies and Blocked By ids."""
    scope = set()
    q = deque(seed_ids)
    while q:
        cur = q.popleft()
        if cur in scope:
            continue
        scope.add(cur)
        it = items.get(cur)
        if it:
            for dep in it["depends"]:
                if dep not in scope:
                    q.append(dep)
            for blk in it["blocked_by"]:
                if blk not in scope:
                    q.append(blk)
    return scope


def _resolve_target(target_id, state, grammar):
    """Compute target scope id set and target metadata (including change Spawned: progress) (MI-D18)."""
    items, tags, changes = state["items"], state["tags"], state["changes"]
    if target_id in state["goals"]:
        summary = _goal_summary(target_id, state, grammar)
        scope = set(membership(target_id, state["links"])[0]) | {target_id}
        info = {"id": target_id, "kind": "goal", "word": grammar.cfg.goal_word}
        info.update((k, summary[k]) for k in ("title", "status", "done", "total", "next_ready", "holding",
                                               "nothing_left"))
        return scope, info
    if target_id in changes:
        c = changes[target_id]
        spawned = counted_spawned(c["spawned"], tags, changes)  # MI-D57: a deferred record is named nowhere
        scope = _collect_upstream(spawned, items) | {target_id}
        total = len(spawned)
        done = sum(1 for r in spawned if _is_id_finished(r, items, tags, changes, grammar))
        next_ready = next(
            (r["id"] for r in state["ready"] if r["id"] in scope and r["stage"] == "ready to start"),
            None,
        )
        return scope, {
            "id": target_id,
            "kind": "change",
            "title": c["title"] or c["desc"],
            "status": c["status"],
            "done": done,
            "total": total,
            "next_ready": next_ready,
        }
    if target_id in items:
        it = items[target_id]
        scope = _collect_upstream([target_id], items)
        return scope, {
            "id": target_id,
            "kind": "implementation",
            "title": it.get("title") or it.get("desc") or target_id,
            "status": it["status"],
        }
    if target_id in tags:
        kind = _tag_kind(target_id, grammar)
        seeds = [target_id]
        if kind == "decision":
            seeds.extend(iid for iid, it in items.items() if target_id in it["covers"])
        else:
            seeds.extend(iid for iid, it in items.items() if target_id in it["blocked_by"])
        scope = _collect_upstream(seeds, items)
        return scope, {
            "id": target_id,
            "kind": kind,
            "title": target_id,
            "status": tags[target_id]["word"],
        }
    raise QueryError("unknown --target id: %s" % target_id)


def _compute_since(grammar, current_state, since_spec, stale_days):
    """Compare current readiness/status against the design tree at a git ref or date (MI-D18)."""
    commit = git.resolve_since(grammar.repo, since_spec)
    if not commit:
        raise QueryError("cannot resolve --since %r to a git commit" % since_spec)
    with tempfile.TemporaryDirectory(prefix="dq-since-") as tmp:
        extracted = git.extract_tree(grammar.repo, commit, [grammar.cfg.docs], tmp)
        old_readme = os.path.join(tmp, *grammar.cfg.docs.split("/"), grammar.cfg.readme)
        if extracted and os.path.isfile(old_readme):
            old_grammar = Grammar(grammar.cfg, tmp)
            old_model = build(old_grammar)
            old_state = _analyze(old_model, old_grammar, stale_days=stale_days, include_git_age=False)
        else:
            old_state = {"items": {}, "work": {}, "ready": [], "blocked": [], "waiting": []}

    old_ready = {r["id"] for r in old_state["ready"]}
    cur_ready = {r["id"] for r in current_state["ready"]}
    old_blocked = {r["id"] for r in old_state["blocked"]}
    cur_blocked = {r["id"] for r in current_state["blocked"]}
    old_waiting = {r["id"] for r in old_state["waiting"]}
    cur_waiting = {r["id"] for r in current_state["waiting"]}

    old_finished = {iid for iid, it in old_state["items"].items() if it["status"] in ITEM_FINISHED}
    cur_finished = {iid for iid, it in current_state["items"].items() if it["status"] in ITEM_FINISHED}

    status_changed = []
    all_ids = sorted(set(old_state["items"]) | set(current_state["items"]))
    for iid in all_ids:
        o_st = old_state["items"][iid]["status"] if iid in old_state["items"] else None
        c_st = current_state["items"][iid]["status"] if iid in current_state["items"] else None
        if o_st != c_st:
            status_changed.append({"id": iid, "from": o_st, "to": c_st})

    return {
        "spec": since_spec,
        "commit": commit[:12],
        "newly_ready": sorted(cur_ready - old_ready),
        "newly_blocked": sorted(cur_blocked - old_blocked),
        "completed": sorted(cur_finished - old_finished),
        "status_changed": status_changed,
        "waiting_added": sorted(cur_waiting - old_waiting),
        "waiting_cleared": sorted(old_waiting - cur_waiting),
    }


def _matches_filters(rec, layer=None, subsystem=None, kind=None, status=None, scope_ids=None):
    if scope_ids is not None and rec["id"] not in scope_ids:
        return False
    if layer and (rec.get("layer") or "").upper() != layer.upper():
        return False
    if subsystem and (rec.get("subsystem") or "").upper() != subsystem.rstrip("-").upper():
        return False
    if kind and rec.get("kind") != ALIASES.get(kind.lower(), kind.lower()):
        return False
    if status:
        norm = status.lower().replace("-", " ")
        if rec.get("status") != norm and rec.get("stage") != norm:
            return False
    return True


def lowest_id(records):
    """The record with the lowest id by number (`P-C9` before `P-C10`)."""
    return min(records, key=lambda r: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", r["id"])])


def _next_item(waiting, ready, open_changes, blocked, has_target):
    """The one item `--next` returns (OV-D46 (3)): the first row with something in scope decides.

    The rows are waiting on a person (already ranked: approve, answer, review, close, then score), in progress,
    ready to start, ready to refine, open changes (an item only with a target: the lowest id), and blocked."""
    if waiting:
        return waiting[:1]
    for stage in ("in progress", "ready to start", "ready to refine"):
        rows = [r for r in ready if r["stage"] == stage]
        if rows:
            return rows[:1]
    if open_changes:
        return [lowest_id(open_changes)] if has_target else []
    return blocked[:1]


def _subsystem_counts(records):
    by_sub = OrderedDict()
    for r in records:
        key = r.get("subsystem") or r.get("layer") or "project"
        by_sub[key] = by_sub.get(key, 0) + 1
    return by_sub


def _subsystem_state(model, layer=None, subsystem=None):
    """OV-D37: the state of each subsystem that has work not yet done, from the counters of the STATUS.md rollups.

    Each row has the prefix, the percent of planned implementation items that are done (None without implementation items) and the number of
    open implementation items, open questions and proposed decisions. A subsystem with none of the three is left out."""
    rows = []
    for lay in model["layers"]:
        if layer and lay["letter"].upper() != layer.upper():
            continue
        for s in lay["subsystems"]:
            if subsystem and s["prefix"].upper() != subsystem.rstrip("-").upper():
                continue
            c = s["c"]
            open_items = sum(c[f] for f in ("i_active", "i_todo", "i_blocked"))
            if not (open_items or c["q_todo"] or c["d_proposed"]):
                continue
            pct = percent(c)
            rows.append(OrderedDict([
                ("subsystem", s["prefix"]),
                ("layer", lay["letter"]),
                ("percent_done", None if pct is None else round(pct)),
                ("open_items", open_items),
                ("open_questions", c["q_todo"]),
                ("proposed_decisions", c["d_proposed"]),
            ]))
    return rows


def _action_counts(records):
    """Waiting records counted by action, in the order of the waiting queue (OV-D31)."""
    by_action = OrderedDict()
    for a in ("approve", "answer", "review", "close"):
        n = sum(1 for r in records if r.get("action") == a)
        if n:
            by_action[a] = n
    return by_action


def query(
    model,
    grammar,
    *,
    mode="ready",
    layer=None,
    subsystem=None,
    kind=None,
    status=None,
    target=None,
    limit=None,
    worktrees=False,
    since=None,
    stale_days=14,
    now=None,
    git_age=True,
    claims=None,
    ai=False,
):
    """Run a read-only ready-work query over `model` (MI-D17, MI-D18).

    `ai` is true for `--ai`: with claims read, the result then also holds the `guidance` counts and lists without the items
    held by someone else, and names what was skipped (TC-D93).

    `mode` is one of: 'combined', 'ready', 'blocked', 'waiting', 'order', 'tracks', 'next'. With `git_age` false the
    review flag of an in-progress implementation item that is old in git is left out, and no `git blame` is asked for (TC-D87 (5)).
    `claims` is a `claims.View` (TC-D84 (5)), or None when the claims are not read: the result then has no claim key.
    """
    with timing.span("ready analysis"):
        state = _analyze(model, grammar, stale_days=stale_days, now=now, include_git_age=git_age)

    scope_ids, target_info = (None, None)
    if target:
        scope_ids, target_info = _resolve_target(target, state, grammar)

    # Sibling worktree `in progress` markers without merging state (MI-D18, MI-D1).
    wt_info = None
    sibling_active = {}
    if worktrees:
        sibling_active = _scan_sibling_worktrees(grammar)
        wt_info = git.worktree_list(grammar.repo)
        for rec in list(state["work"].values()) + state["waiting"]:
            if rec["id"] in sibling_active:
                rec["other_worktrees"] = sibling_active[rec["id"]]

    since_info = _compute_since(grammar, state, since, stale_days) if since else None

    f_kw = dict(layer=layer, subsystem=subsystem, kind=kind, status=status, scope_ids=scope_ids)
    f_ready = [r for r in state["ready"] if _matches_filters(r, **f_kw)]
    f_blocked = [r for r in state["blocked"] if _matches_filters(r, **f_kw)]
    f_waiting = [r for r in state["waiting"] if _matches_filters(r, **f_kw)]
    f_open_changes = [r for r in state["open_changes"] if _matches_filters(r, **f_kw)]
    f_revisit = [r for r in state["revisit"] if _matches_filters(r, **f_kw)]  # MI-D56 (4): shown in the combined view

    skipped = []
    if claims is not None and not claims.error:
        # TC-D84 (5): an item that is claimed shows who holds it, and `--next` skips one held by someone else.
        for rec in state["ready"] + state["blocked"] + state["waiting"] + state["open_changes"] + state["revisit"]:
            claim = claims.by_id.get(rec["id"])
            if claim is not None:
                rec["claim"] = claims.describe(claim)
        if mode == "next":
            def free(rs):
                skipped.extend(r["id"] for r in rs if claims.held_by_other(r["id"]))
                return [r for r in rs if not claims.held_by_other(r["id"])]
            f_ready, f_blocked, f_waiting, f_open_changes, f_revisit = (
                free(f_ready), free(f_blocked), free(f_waiting), free(f_open_changes), free(f_revisit))

    waves = None
    tracks = None
    sections = None
    if mode == "combined":
        # OV-D30: combined default view covering ready, blocked, waiting, and open changes.
        sections = OrderedDict([
            ("ready", f_ready),
            ("blocked", f_blocked),
            ("waiting", f_waiting),
            ("revisit", f_revisit),
            ("open_changes", f_open_changes),
        ])
        selected = f_ready + f_blocked + f_waiting + f_revisit + f_open_changes
    elif mode == "ready":
        selected = f_ready
    elif mode == "blocked":
        selected = f_blocked
    elif mode == "waiting":
        selected = f_waiting
    elif mode == "next":
        # OV-D46 (3): the one item of the first row with something in scope, the row the `AI Guidance:` line names.
        selected = _next_item(f_waiting, f_ready, f_open_changes, f_blocked, bool(target))
    elif mode == "order":
        # Dependency waves across all unfinished items that have a wave number (MI-D18).
        ordered = [r for r in (f_ready + f_blocked) if r["wave"] is not None]
        ordered.sort(key=lambda r: (r["wave"], -len(r["goals"]), -r["score"], r["id"]))
        selected = ordered
        waves = OrderedDict()
        for r in selected:
            waves.setdefault(r["wave"], []).append(r)
    elif mode == "tracks":
        selected = f_ready
        tracks = OrderedDict()
        for r in selected:
            sub_key = r.get("subsystem") or "project"
            tracks.setdefault(sub_key, []).append(r)
    else:
        raise QueryError("unknown query mode: %s" % mode)

    # OV-D32, OV-D34: full section sizes, recorded before any --limit slicing.
    section_totals = OrderedDict((k, len(rs)) for k, rs in sections.items()) if sections is not None else None

    if limit is not None:
        if limit < 0:
            raise QueryError("--limit must be non-negative")
        if sections is not None:
            sections = OrderedDict((k, rs[:limit]) for k, rs in sections.items())
            selected = [r for rs in sections.values() for r in rs]
        else:
            selected = selected[:limit]
        if waves is not None:
            waves = OrderedDict()
            for r in selected:
                waves.setdefault(r["wave"], []).append(r)
        if tracks is not None:
            tracks = OrderedDict()
            for r in selected:
                sub_key = r.get("subsystem") or "project"
                tracks.setdefault(sub_key, []).append(r)

    counts = {
        "total": len(selected),
        "by_subsystem": _subsystem_counts(selected),
        "ready": len(f_ready),
        "ready_to_start": sum(1 for r in f_ready if r["stage"] == "ready to start"),
        "ready_to_refine": sum(1 for r in f_ready if r["stage"] == "ready to refine"),
        "in_progress": sum(1 for r in f_ready if r["stage"] == "in progress"),
        "blocked": len(f_blocked),
        "waiting": len(f_waiting),
        "waiting_by_action": _action_counts(f_waiting),
        "open_changes": len(f_open_changes),
        "revisit": len(f_revisit),
    }

    result = {
        "mode": mode,
        "counts": counts,
        "checkout": {
            "worktree": os.path.abspath(grammar.repo),
            "branch": git.current_branch(grammar.repo),
        },
        "items": selected,
        "subs": {p: s["name"] for p, s in state["subs"].items()},
    }
    if sections is not None:
        result["sections"] = sections
        result["section_totals"] = section_totals
        result["limit"] = limit
        result["subsystem_state"] = _subsystem_state(model, layer, subsystem)
    if mode == "combined" and not target:
        goals = [_goal_summary(gid, state, grammar) for gid, g in state["goals"].items()
                 if g["status"] in ("active", "planned")]
        if goals:
            goals.sort(key=lambda g: g["status"] != "active")  # active ones first, else in file order
            result["goals"] = goals
            result["goal_word"] = grammar.cfg.goal_word
    if target_info is not None:
        result["target"] = target_info
    if waves is not None:
        result["waves"] = waves
    if tracks is not None:
        result["tracks"] = tracks
    if ai and mode != "next" and claims is not None and not claims.error:
        # TC-D93: the `AI Guidance` line never names an item held by someone else. The lists keep every item and its
        # `held by` mark; the guidance is built from these free lists and counts, and the note names what it skipped.
        lists = OrderedDict([("ready", f_ready), ("blocked", f_blocked), ("waiting", f_waiting),
                             ("revisit", f_revisit), ("open_changes", f_open_changes)])
        free_lists = OrderedDict(
            (k, [r for r in rs if not claims.held_by_other(r["id"])]) for k, rs in lists.items())
        skipped = [r["id"] for rs in lists.values() for r in rs if claims.held_by_other(r["id"])]
        if skipped:
            free_ready = free_lists["ready"]
            guided = dict(
                counts,
                ready=len(free_ready),
                ready_to_start=sum(1 for r in free_ready if r["stage"] == "ready to start"),
                ready_to_refine=sum(1 for r in free_ready if r["stage"] == "ready to refine"),
                in_progress=sum(1 for r in free_ready if r["stage"] == "in progress"),
                blocked=len(free_lists["blocked"]),
                waiting=len(free_lists["waiting"]),
                waiting_by_action=_action_counts(free_lists["waiting"]),
                open_changes=len(free_lists["open_changes"]),
                revisit=len(free_lists["revisit"]),
            )
            result["guidance"] = {
                "counts": guided,
                "sections": free_lists,
                "items": [r for r in selected if not claims.held_by_other(r["id"])],
            }
    if claims is not None and claims.summary(skipped):
        result["claims"] = claims.summary(skipped)
    if wt_info is not None:
        result["worktrees"] = wt_info
    if since_info is not None:
        result["since"] = since_info
    return result
