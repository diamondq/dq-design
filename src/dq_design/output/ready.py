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
"""Output renderers for the ready-work query (OV-D29, OV-D30, TC-D9)."""
import json
import re
from collections import OrderedDict

from .. import package_version
from ..model.ready import QueryError, lowest_id

QUERY_JSON_FORMAT = 1

VALID_FIELDS = (
    "id", "kind", "layer", "subsystem", "status", "stage", "action",
    "title", "reason", "wave", "score", "unblocks", "where",
)


# OV-D32: row budgets per section of the combined text view; Ready and Open changes get more rows than the
# sections that are summarized by counts.
SECTION_BUDGETS = {"ready": 10, "blocked": 3, "waiting": 3, "revisit": 3, "open_changes": 10}
# OV-D37: rows of the per-subsystem state in the combined text view.
SUBSYSTEM_BUDGET = 10
# OV-D39: rows of the goals in the combined text view, and ids named per goal as holding it up.
GOAL_BUDGET = 10
HOLDING_BUDGET = 5

# OV-D32: the command that lists the rest of a capped section.
SECTION_MORE_COMMAND = {
    "ready": "dq-design ready --ready",
    "blocked": "dq-design ready --blocked",
    "waiting": "dq-design ready --waiting",
    "revisit": "dq-design ready --all",
    "open_changes": "dq-design ready --all",
}


def _header_line(result, version):
    mode = result["mode"]
    counts = result["counts"]
    if mode == "combined":
        # OV-D30: versioned summary header across all four buckets.
        return "dq-design %s · ready: %d, blocked: %d, waiting: %d, open changes: %d" % (
            version,
            counts.get("ready", 0),
            counts.get("blocked", 0),
            counts.get("waiting", 0),
            counts.get("open_changes", 0),
        )
    n = counts["total"]
    by_sub = counts["by_subsystem"]
    if mode == "next":
        if n == 0:
            return "dq-design %s · next: none" % version
        return "dq-design %s · next: 1 — %s" % (version, ", ".join("%s %d" % kv for kv in by_sub.items()))
    label = mode
    if n == 0:
        return "dq-design %s · %s: 0" % (version, label)
    facets = ", ".join("%s %d" % kv for kv in by_sub.items())
    return "dq-design %s · %s: %d — %s" % (version, label, n, facets)


def _format_open_change(rec, ai=False):
    """One-line format for an open change in the combined view: id, scope, title (OV-D30).

    In the flat `--ai` list (OV-D44) there is no heading, so the tag names the bucket and the scope follows the title."""
    scope = rec.get("scope") or "project"
    held = _claim_text(rec)
    if ai:
        return "%s  [open change]  %s  (%s)" % (rec["id"], rec["title"], "%s; %s" % (scope, held) if held else scope)
    return "%s  [%s]  %s%s" % (rec["id"], scope, rec["title"], "  (%s)" % held if held else "")


_WAITING_ACTIONS = (
    ("approve", "approve proposed decisions"),
    ("answer", "answer todo questions"),
    ("review", "review in-progress implementation items"),
    ("close", "close finished changes"),
)


def _waiting_breakdown(counts):
    """Non-zero waiting counts by action, like `51 approve, 66 answer` (OV-D31)."""
    by_action = counts.get("waiting_by_action") or {}
    return ", ".join("%d %s" % (by_action[a], a) for a, _ in _WAITING_ACTIONS if by_action.get(a))


def _guided(result):
    """The result as the guidance reads it: without the items held by someone else (TC-D93), the lists and counts the
    query made for it. A result with no such items is returned as it is."""
    g = result.get("guidance")
    if not g:
        return result
    out = dict(result, counts=g["counts"], items=g["items"])
    if "sections" in result:
        out["sections"] = g["sections"]
    return out


def build_ai_guidance(result):
    """Build structured AI guidance/summary for `ready --ai` (OV-D30, OV-D31)."""
    result = _guided(result)
    counts = result["counts"]
    ready_n = counts.get("ready", 0)
    start_n = counts.get("ready_to_start", 0)
    refine_n = counts.get("ready_to_refine", 0)
    prog_n = counts.get("in_progress", 0)
    blocked_n = counts.get("blocked", 0)
    waiting_n = counts.get("waiting", 0)
    open_c_n = counts.get("open_changes", 0)

    ready_pool = result["sections"]["ready"] if "sections" in result else (
        result["items"] if result["mode"] in ("ready", "next", "tracks", "order") else []
    )
    top_start = next((r["id"] for r in ready_pool if r.get("stage") == "ready to start"), None)
    top_progress = next((r["id"] for r in ready_pool if r.get("stage") == "in progress"), None)

    # OV-D31: waiting counts by action, in the summary.
    breakdown = _waiting_breakdown(counts)
    wtxt = "%d waiting on a person" % waiting_n + (" (%s)" % breakdown if breakdown else "")

    next_steps = []
    if prog_n > 0 and start_n > 0:
        state = "work-available"
        summary = (
            "%d implementation item(s) are in progress and %d are ready to start "
            "(%d blocked, %s, %d open change(s))."
            % (prog_n, start_n, blocked_n, wtxt, open_c_n)
        )
        next_steps.append("Finish in-progress %s or start %s." % (
            top_progress or "work", top_start or "the highest-ranked ready-to-start implementation item"))
    elif start_n > 0:
        state = "ready-to-start"
        summary = (
            "%d implementation item(s) are ready to start "
            "(%d blocked, %s, %d open change(s))."
            % (start_n, blocked_n, wtxt, open_c_n)
        )
        if top_start:
            # OV-D31: the top item is named, so no `--next` follow-up is suggested.
            next_steps.append("Start %s (highest-ranked ready-to-start implementation item)." % top_start)
        else:
            next_steps.append("Start the highest-ranked ready-to-start implementation item (`dq-design ready --next`).")
    elif prog_n > 0:
        state = "in-progress"
        summary = (
            "%d implementation item(s) are in progress with none ready to start "
            "(%d blocked, %s, %d open change(s))."
            % (prog_n, blocked_n, wtxt, open_c_n)
        )
        next_steps.append("Continue or finish %s." % (top_progress or "the in-progress implementation item(s)"))
    elif refine_n > 0:
        state = "needs-refinement"
        summary = (
            "%d implementation item(s) are ready to refine and none are ready to start "
            "(%d blocked, %s, %d open change(s))."
            % (refine_n, blocked_n, wtxt, open_c_n)
        )
        next_steps.append("Refine ready-to-refine implementation items (add Covers: or get proposed decisions approved) before coding.")
    elif waiting_n > 0:
        state = "waiting-on-person"
        summary = (
            "No implementation items are ready (ready: 0); %s "
            "(%d blocked, %d open change(s))."
            % (wtxt, blocked_n, open_c_n)
        )
        by_action = counts.get("waiting_by_action") or {}
        phrases = [p for a, p in _WAITING_ACTIONS if by_action.get(a)]
        if any(r.get("kind") == "goal" for r in result.get("sections", {}).get("waiting", [])):
            phrases = ["close finished changes and goals" if p == "close finished changes" else p for p in phrases]
        next_steps.append("Ask the user to %s." % (
            ", ".join(phrases) if phrases
            else "approve proposed decisions, answer todo questions, or close finished changes"))
    elif open_c_n > 0:
        state = "open-changes"
        summary = (
            "The implementation queue is empty (ready: 0, blocked: %d, waiting: 0), "
            "with %d open change(s) available to triage."
            % (blocked_n, open_c_n)
        )
        next_steps.append("Present the open changes to the user and accept one to spawn decisions and implementation items.")
    elif blocked_n > 0:
        state = "blocked"
        summary = "No implementation items are ready or waiting on a person, but %d implementation item(s) remain blocked." % blocked_n
        next_steps.append("Inspect blocked implementation items with `dq-design ready --blocked --explain` to resolve their blockers.")
    else:
        state = "all-clear"
        summary = "All implementation items are finished, nothing is waiting on a person, and there are no open changes."
        next_steps.append("Ask the user what new change or feature to record next.")

    if waiting_n > 0 and state not in ("waiting-on-person",):
        next_steps.append("Surface the %d waiting item(s) to the user: %s." % (
            waiting_n, breakdown or "approvals, answers, or closures"))
    if open_c_n > 0 and ready_n == 0 and state not in ("open-changes",):
        next_steps.append("Review %d open change(s) with the user if they want to queue new work." % open_c_n)
    if state != "all-clear":
        next_steps.append(
            "Answer from this output; run `--explain`, `--blocked`, `--waiting` or `--target <id>` "
            "only if the user asks to drill into an item or bucket.")

    return OrderedDict([
        ("state", state),
        ("summary", summary),
        ("next_steps", next_steps),
    ])

def _all_records(result):
    """Every item record of a query result, whether it is sectioned or a flat list."""
    if "sections" in result:
        return [r for key in ("ready", "blocked", "waiting", "open_changes") for r in result["sections"].get(key) or []]
    return list(result.get("items") or [])


def _wants_subagent(result, context):
    """True when `Start <id>` should say `in a subagent` (OV-D45): the plain implement guide is in use, the caller is
    not a subagent, and at least one implementation item of the target being implemented remains (TC-D95 (2) amends OV-D45 (5))."""
    if not context or context.get("agent") not in ("claude", "opencode"):
        return False
    if not context.get("implement") or context.get("worktrees") or context.get("subagent"):
        return False
    target = result.get("target")
    if not target or target.get("id") not in (context.get("implementing") or ()):
        return False
    counts = result["counts"]
    return counts.get("ready", 0) + counts.get("blocked", 0) >= 1


def _next_instruction(result, context):
    """The `AI Guidance:` line of `ready --next --ai`: the line of the row of the one item returned (OV-D46 (2), (3))."""
    items = result["items"]
    if not items:
        if result["counts"].get("open_changes", 0) > 0:  # row 5 without a target: no single item
            return "Ask the user to accept an open change. Get the list via dq-design ready --ai --kind change"
        return None
    rec = items[0]
    stage = rec.get("stage")
    if stage == "waiting":
        return "Ask the user to %s %s" % (rec["action"], rec["id"])
    if stage == "in progress":
        return "Finish %s" % rec["id"]
    if stage == "ready to start":
        return "Start %s in a subagent" % rec["id"] if _wants_subagent(result, context) else "Start %s" % rec["id"]
    if stage == "ready to refine":
        return "Refine %s" % rec["id"]
    if stage == "open":
        return "Ask the user whether to accept %s" % rec["id"]
    return "Nothing is ready. Resolve the blocker of %s" % rec["id"]


def build_ai_instruction(result, context=None):
    """The one instruction of the `AI Guidance:` line in `ready --ai` text, naming at most one id (OV-D44).

    `context` is what the calling session's state says (OV-D45), or None."""
    result = _guided(result)
    if result["mode"] == "next":
        line = _next_instruction(result, context)
        if line:
            return line
    counts = result["counts"]
    records = _all_records(result)

    def first_id(stage):
        return next((r["id"] for r in records if r.get("stage") == stage), None)

    if counts.get("waiting", 0) > 0:
        by_action = counts.get("waiting_by_action") or {}
        phrases = [p for a, p in _WAITING_ACTIONS if by_action.get(a)]
        if any(r.get("kind") == "goal" for r in result.get("sections", {}).get("waiting", [])):
            phrases = ["close finished changes and goals" if p == "close finished changes" else p for p in phrases]
        return "Ask the user to %s" % (
            ", ".join(phrases) if phrases
            else "approve proposed decisions, answer todo questions, or close finished changes")
    ident = first_id("in progress")
    if counts.get("in_progress", 0) > 0 or ident:
        return "Finish %s" % ident if ident else "Finish the in-progress implementation item"
    ident = first_id("ready to start")
    if counts.get("ready_to_start", 0) > 0 or ident:
        if not ident:
            return "Start the highest-ranked ready-to-start implementation item"
        return "Start %s in a subagent" % ident if _wants_subagent(result, context) else "Start %s" % ident
    ident = first_id("ready to refine")
    if counts.get("ready_to_refine", 0) > 0 or ident:
        return "Refine %s" % ident if ident else "Refine the highest-ranked ready-to-refine implementation item"
    if counts.get("open_changes", 0) > 0:  # OV-D46 (1): after all implementation work, before blocked items
        changes = result.get("sections", {}).get("open_changes", [])
        if result.get("target") is not None and changes:
            return "Ask the user whether to accept %s" % lowest_id(changes)["id"]  # never accepted by the agent itself
        return "Ask the user to accept an open change"
    blockers = OrderedDict()
    for r in records:
        if r.get("stage") == "blocked":
            for b in r.get("blockers") or []:
                blockers[b["id"]] = blockers.get(b["id"], 0) + 1
    if counts.get("blocked", 0) > 0 or blockers:
        if blockers:
            return "Nothing is ready. Resolve the blocker of %s" % max(blockers, key=blockers.get)
        return "Nothing is ready. Resolve the blockers of the blocked implementation items"
    target = result.get("target")
    if target is None:
        return "Nothing is left. Ask the user what to do next"
    if target.get("nothing_left"):
        return "Check 'Done when:' and mark %s done" % target["id"]
    return "This target is done. Ask the user what to do next"


def _ai_lines(result, context=None):
    """The single `AI Guidance:` line of `ready --ai` text output (OV-D44)."""
    return ["AI Guidance: %s" % build_ai_instruction(result, context)]


_NEXT_PICK = ("ready to start", "in progress", "ready to refine")


def next_step(result, target=None):
    """The one thing to do next, from a combined query result, as {state, id, text} (TC-D22, TC-D23).

    The first state that applies wins: an implementation item to implement (the `--next` ranking, then one in progress or to refine),
    a person to act (decision, question, review, change to close), an item blocked outside the queue, nothing left.
    With a `target` the result is already limited to it, and the last state names it.
    """
    sections = result["sections"]
    ready, waiting = sections["ready"], sections["waiting"]
    for stage in _NEXT_PICK:
        rec = next((r for r in ready if r.get("stage") == stage), None)
        if rec is None:
            continue
        if stage == "ready to start":
            text = "implement %s (run ready --next for details)." % rec["id"]
        elif stage == "in progress":
            text = "finish %s, which is in progress (run ready --ready for details)." % rec["id"]
        else:
            text = "refine %s before coding (add Covers: or get its decisions approved)." % rec["id"]
        return _next("implement", rec["id"], text)
    if waiting:
        rec = waiting[0]
        ident, kind, action = rec["id"], rec.get("kind"), rec.get("action")
        if kind == "decision":
            text = "the user must settle decision %s before work can continue." % ident
        elif kind == "question":
            text = "the user must answer question %s." % ident
        elif kind == "change" and action == "close":
            text = "close change %s (everything it spawned is done)." % ident
        elif kind == "goal":
            text = "the user must check goal %s and mark it done (nothing it needs is left)." % ident
        elif kind == "implementation":
            text = "the user must review in-progress implementation item %s." % ident
        else:
            text = "the user must %s %s %s." % (action or "review", kind or "implementation item", ident)
        return _next("user", ident, text)
    blocked = sections["blocked"]
    if blocked:
        rec = blocked[0]
        by = ", ".join(str(b) for b in rec.get("blockers") or []) or "something outside the repository"
        return _next("blocked", rec["id"], "nothing is ready; %s is blocked by %s." % (rec["id"], by))
    if target:
        return _next("none", None, "nothing left to implement in %s." % target)
    changes = len(sections["open_changes"])
    text = "nothing left to implement."
    if changes:
        text = "nothing left to implement (%d open change(s) await triage by the user)." % changes
    return _next("none", None, text)


def _next(state, ident, text):
    return OrderedDict([("state", state), ("id", ident), ("text", "Next: " + text)])


_WAVE_REASON = re.compile(r"^wave \d+(?:, |$)")


def _claim_text(rec):
    """`held by <who> since <date>` for an item someone else holds, `claimed by you ...` for a stale claim of the caller's
    own, and "" for an unclaimed item or the caller's own fresh claim (TC-D84 (5))."""
    c = rec.get("claim")
    if not c or (c["mine"] and not c["stale"]):
        return ""
    who = "claimed by you" if c["mine"] else "held by %s (%s)" % (c["holder"], c["worktree"])
    return "%s since %s%s" % (who, c["since"], ", stale" if c["stale"] else "")


def claim_lines(result):
    """The notes after the items: the claims were not read, claims on finished items, and what `--next` skipped."""
    c = result.get("claims")
    if not c:
        return []
    if not c["checked"]:
        return ["note: claims were not checked (%s)" % c["reason"]]
    lines = ["note: %s is finished but still claimed by %s (%s) since %s; `dq-design release %s` gives it up"
             % (f["id"], f["holder"], f["worktree"], f["since"], f["id"]) for f in c.get("finished", [])]
    if c.get("skipped"):
        lines.append("note: skipped, held by someone else: %s" % ", ".join(c["skipped"]))
    return lines


def _format_one_line(rec, ai=False):
    """One item line; with `ai` (compact `--ai` text, OV-D44) the wave is left out and a waiting item says so."""
    badge = rec.get("action") if rec.get("stage") == "waiting" else (rec.get("stage") or rec.get("status") or "")
    if ai and rec.get("stage") == "waiting":
        badge = "waiting: %s" % badge
    reason = rec.get("reason") or ""
    if ai:
        reason = _WAVE_REASON.sub("", reason)
    extra = []
    if rec.get("other_worktrees"):
        branches = ", ".join(w["branch"] for w in rec["other_worktrees"])
        extra.append("in progress in worktree: %s" % branches)
    extra.append(_claim_text(rec))
    tail = "; ".join([p for p in [reason] + extra if p])
    if tail:
        return "%s  [%s]  %s  (%s)" % (rec["id"], badge, rec["title"], tail)
    return "%s  [%s]  %s" % (rec["id"], badge, rec["title"])


def _format_explain(rec):
    lines = [_format_one_line(rec)]
    lines.append("  where: %s" % (rec.get("where") or "unknown"))
    lines.append("  kind: %s  status: %s  stage: %s" % (rec["kind"], rec["status"], rec["stage"]))
    all_b = rec.get("all_blockers")
    if all_b is None:
        all_b = rec.get("blockers", [])
    if all_b:
        parts = []
        for b in all_b:
            tag = "%s (%s: %s%s)" % (b["id"], b["kind"], b["state"], ", stale" if b.get("stale") else "")
            parts.append(tag)
        lines.append("  blockers: " + ", ".join(parts))
    else:
        lines.append("  blockers: none")
    if rec["kind"] == "implementation":
        if rec.get("refine_reasons"):
            lines.append("  refinement: unmet (%s)" % "; ".join(rec["refine_reasons"]))
        else:
            covers = ", ".join(rec.get("covers") or []) or (rec.get("covers_raw") or "none")
            lines.append("  refinement: ok (Covers: %s)" % covers)
    sp = rec.get("score_parts") or {"transitive_unblocks": 0, "chain_length": 0}
    w_str = str(rec["wave"]) if rec.get("wave") is not None else "none"
    lines.append("  wave: %s  score: %d (transitive_unblocks=%d, chain_length=%d)" % (
        w_str, rec.get("score", 0), sp["transitive_unblocks"], sp["chain_length"],
    ))
    if rec.get("goals"):
        lines.append("  active goals: %s" % ", ".join(rec["goals"]))
    ub = rec.get("unblocks") or []
    lines.append("  unblocks: %s" % (", ".join(ub) if ub else "none"))
    if rec.get("other_worktrees"):
        wt_s = ", ".join("%s (%s)" % (w["branch"], w["worktree"]) for w in rec["other_worktrees"])
        lines.append("  other_worktrees: %s" % wt_s)
    if rec.get("claim"):
        c = rec["claim"]
        lines.append("  claim: %s (%s) since %s%s" % (c["holder"], c["worktree"], c["since"],
                                                    ", stale" if c["stale"] else ""))
    return "\n".join(lines)


def _preamble_lines(result, version, ai=False):
    lines = [_header_line(result, version)]
    if "worktrees" in result:
        ck = result["checkout"]
        lines.append("worktree: %s (branch %s)" % (ck["worktree"], ck["branch"] or "unknown"))
    if "target" in result:
        t = result["target"]
        if t["kind"] in ("change", "goal"):
            # OV-D44: the `--ai` instruction names the next item, so the target line does not.
            nxt = ", next: %s" % t["next_ready"] if t.get("next_ready") and not ai else ""
            what = "%s %s" % (t["word"], t["status"]) if t["kind"] == "goal" else t["status"]
            lines.append("target %s (%s): %d/%d done%s" % (t["id"], what, t["done"], t["total"], nxt))
            if t.get("holding"):
                lines.append("held up by: %s" % ", ".join(t["holding"]))
            if t.get("nothing_left"):
                lines.append("nothing left: check 'Done when:' and mark it done")
        else:
            lines.append("target %s (%s: %s)" % (t["id"], t["kind"], t["status"]))
    return lines


def _since_lines(since):
    lines = ["", "since %s (%s):" % (since["spec"], since["commit"])]
    lines.append("  newly ready: %s" % (", ".join(since["newly_ready"]) if since["newly_ready"] else "none"))
    lines.append("  newly blocked: %s" % (", ".join(since["newly_blocked"]) if since["newly_blocked"] else "none"))
    lines.append("  completed: %s" % (", ".join(since["completed"]) if since["completed"] else "none"))
    if since["status_changed"]:
        ch = ", ".join("%s (%s -> %s)" % (x["id"], x["from"] or "new", x["to"] or "removed")
                       for x in since["status_changed"])
        lines.append("  status changed: %s" % ch)
    if since["waiting_added"]:
        lines.append("  waiting added: %s" % ", ".join(since["waiting_added"]))
    if since["waiting_cleared"]:
        lines.append("  waiting cleared: %s" % ", ".join(since["waiting_cleared"]))
    return lines


def _serialize_item(rec):
    out = OrderedDict([
        ("id", rec["id"]),
        ("kind", rec["kind"]),
        ("layer", rec.get("layer")),
        ("subsystem", rec.get("subsystem")),
        ("status", rec["status"]),
        ("stage", rec["stage"]),
        ("title", rec["title"]),
        ("reason", rec.get("reason", "")),
        ("blockers", rec.get("blockers", [])),
        ("stale_blockers", rec.get("stale_blockers", [])),
        ("wave", rec.get("wave")),
        ("score", rec.get("score", 0)),
        ("score_parts", rec.get("score_parts", {"transitive_unblocks": 0, "chain_length": 0})),
        ("unblocks", rec.get("unblocks", [])),
        ("where", rec.get("where")),
    ])
    if rec.get("scope"):
        out["scope"] = rec["scope"]
    if rec.get("goals"):
        out["goals"] = rec["goals"]  # MI-D24: an added key, which keeps the format number
    if rec.get("action"):
        out["action"] = rec["action"]
    if rec.get("until"):
        out["until"] = rec["until"]  # MI-D56 (4): the named records with their live state, on a revisit record
    if rec.get("refine_reasons"):
        out["refine_reasons"] = rec["refine_reasons"]
    if rec.get("other_worktrees"):
        out["other_worktrees"] = rec["other_worktrees"]
    if rec.get("claim"):
        out["claim"] = rec["claim"]  # TC-D84 (5): an added key, present only when the item is claimed
    return out


def render_json(result, ai=False, version=None):
    """Render the dedicated versioned query JSON shape (OV-D29, OV-D30, TC-D9)."""
    version = version or package_version()
    payload = OrderedDict([
        ("format", QUERY_JSON_FORMAT),
        ("version", version),
        ("mode", result["mode"]),
        ("counts", result["counts"]),
        ("checkout", result["checkout"]),
        ("items", [_serialize_item(r) for r in result["items"]]),
    ])
    if "sections" in result:
        payload["sections"] = OrderedDict(
            (name, [_serialize_item(r) for r in rs]) for name, rs in result["sections"].items()
        )
        # OV-D34: total/shown/truncated per section, so a consumer can tell capped from full output.
        totals = result.get("section_totals") or {}
        payload["sections_meta"] = OrderedDict(
            (name, OrderedDict([
                ("total", totals.get(name, len(rs))),
                ("shown", len(rs)),
                ("truncated", len(rs) < totals.get(name, len(rs))),
            ])) for name, rs in result["sections"].items()
        )
    if "subsystem_state" in result:
        payload["subsystem_state"] = result["subsystem_state"]  # OV-D37: a new key, none removed or renamed
    if "goals" in result:
        payload["goals"] = result["goals"]  # OV-D39: a new key, none removed or renamed
    if ai:
        payload["ai"] = build_ai_guidance(result)
    if "target" in result:
        payload["target"] = result["target"]
    if "waves" in result:
        payload["waves"] = OrderedDict((str(w), [r["id"] for r in rs]) for w, rs in result["waves"].items())
    if "tracks" in result:
        payload["tracks"] = OrderedDict((sub, [r["id"] for r in rs]) for sub, rs in result["tracks"].items())
    if "worktrees" in result:
        payload["worktrees"] = result["worktrees"]
    if "since" in result:
        payload["since"] = result["since"]
    if "claims" in result:
        payload["claims"] = result["claims"]  # TC-D84 (5): present only when the claims are read
    return json.dumps(payload, indent=2) + "\n"


def render_ids(result):
    """Render one id per line (OV-D29)."""
    items = result["items"]
    return ("\n".join(r["id"] for r in items) + "\n") if items else ""


def render_field(result, field_name):
    """Render one field value per item (OV-D29)."""
    if field_name not in VALID_FIELDS:
        raise QueryError("unknown --field %r; valid fields: %s" % (field_name, ", ".join(VALID_FIELDS)))
    lines = []
    for r in result["items"]:
        val = r.get(field_name)
        if val is None:
            lines.append("")
        elif isinstance(val, list):
            lines.append(", ".join(str(x) for x in val))
        else:
            lines.append(str(val))
    return ("\n".join(lines) + "\n") if lines else ""


def _subsystem_state_lines(rows, budgeted):
    """OV-D37: one line per subsystem with work not yet done, after the sections, within the budget of OV-D32."""
    shown = rows[:SUBSYSTEM_BUDGET] if budgeted else rows
    head = "Subsystems (%d of %d):" % (len(shown), len(rows)) if len(shown) < len(rows) else "Subsystems (%d):" % len(rows)
    lines = ["", head]
    for r in shown:
        pct = "no implementation items" if r["percent_done"] is None else "%d%% done" % r["percent_done"]
        lines.append("  %s-  %s, %d open implementation items, %d todo questions, %d proposed decisions" % (
            r["subsystem"], pct, r["open_items"], r["open_questions"], r["proposed_decisions"]))
    if len(shown) < len(rows):
        lines.append("  ... %d more (dq-design ready --all)" % (len(rows) - len(shown)))
    return lines


def _goal_lines(result, budgeted):
    """OV-D39: one line per planned or active goal, within a budget like the other sections."""
    rows = result["goals"]
    shown = rows[:GOAL_BUDGET] if budgeted else rows
    name = result["goal_word"].capitalize() + "s"
    of = "%d of %d" % (len(shown), len(rows)) if len(shown) < len(rows) else str(len(rows))
    lines = ["", "%s (%s):" % (name, of)]
    for g in shown:
        parts = ["%d/%d done" % (g["done"], g["total"])]
        if g["next_ready"]:
            parts.append("next: %s" % g["next_ready"])
        if g["holding"]:
            held = g["holding"][:HOLDING_BUDGET] if budgeted else g["holding"]
            more = len(g["holding"]) - len(held)
            parts.append("held up by: %s%s" % (", ".join(held), " and %d more" % more if more else ""))
        if g["nothing_left"]:
            parts.append("nothing left, mark it done")
        lines.append("  %s  [%s]  %s  (%s)" % (g["id"], g["status"], g["title"], "; ".join(parts)))
    if len(shown) < len(rows):
        lines.append("  ... %d more (dq-design ready --all)" % (len(rows) - len(shown)))
    return lines


def render_text(result, explain=False, ai=False, version=None, all_items=False, ai_context=None):
    """Render human-readable text output: combined, one-line, --explain, --order, or --tracks (OV-D29, OV-D30)."""
    version = version or package_version()
    lines = _preamble_lines(result, version, ai=ai)
    if ai:
        lines.extend(_ai_lines(result, ai_context))
    # OV-D44: `--ai` text is a flat list with no headings or blank lines (`--explain` keeps its multi-line records).
    compact = ai and not explain
    mode = result["mode"]
    if mode == "combined" and "sections" in result:
        section_defs = (
            ("ready", "Ready"),
            ("blocked", "Blocked"),
            ("waiting", "Waiting on a person"),
            ("revisit", "Revisit (deferred, and what they waited for has moved on)"),
            ("open_changes", "Open changes"),
        )
        totals = result.get("section_totals") or {}
        # OV-D32, OV-D33: section budgets unless --all or an explicit --limit was given.
        budgeted = not all_items and result.get("limit") is None
        for key, heading in section_defs:
            items = result["sections"].get(key) or []
            total = totals.get(key, len(items))
            if not total:
                continue
            if budgeted:
                items = items[:SECTION_BUDGETS[key]]
            indent = "- " if compact else "  "
            if not compact:
                lines.append("")
                if len(items) < total:
                    note = ""
                    if key == "waiting" and _waiting_breakdown(result["counts"]):
                        note = ": " + _waiting_breakdown(result["counts"])
                    lines.append("%s (%d of %d%s):" % (heading, len(items), total, note))
                else:
                    lines.append("%s (%d):" % (heading, len(items)))
            for r in items:
                if key == "open_changes" and not explain:
                    lines.append(indent + _format_open_change(r, ai=compact))
                else:
                    lines.append(indent + (
                        _format_explain(r).replace("\n", "\n  ") if explain else _format_one_line(r, ai=compact)))
            if len(items) < total:
                lines.append("%s... %d more (%s)" % (indent, total - len(items), SECTION_MORE_COMMAND[key]))
    elif mode == "order" and "waves" in result:
        for w, items in result["waves"].items():
            label = "Wave %d (ready):" % w if w == 0 else "Wave %d:" % w
            lines.append("")
            lines.append(label)
            for r in items:
                lines.append("  " + (_format_explain(r).replace("\n", "\n  ") if explain else _format_one_line(r)))
    elif mode == "tracks" and "tracks" in result:
        subs = result.get("subs", {})
        for sub, items in result["tracks"].items():
            name = subs.get(sub)
            heading = "%s (%s): %d" % (sub, name, len(items)) if name else "%s: %d" % (sub, len(items))
            lines.append("")
            lines.append(heading)
            for r in items:
                lines.append("  " + (_format_explain(r).replace("\n", "\n  ") if explain else _format_one_line(r)))
    else:
        for r in result["items"]:
            if compact and r.get("stage") == "open":  # `--next --target <change>` (OV-D46 (3))
                lines.append("- " + _format_open_change(r, ai=True))
                continue
            lines.append("- " + _format_one_line(r, ai=True) if compact
                         else (_format_explain(r) if explain else _format_one_line(r)))
        if ai and mode == "next" and result["items"]:  # TC-D77 (5): how to read the item
            lines.append("read it with: dq-design show %s" % result["items"][0]["id"])
    if mode == "combined" and result.get("goals"):
        goal_lines = _goal_lines(result, budgeted=not all_items and result.get("limit") is None)
        lines.extend(goal_lines[1:] if compact else goal_lines)
    # OV-D44: `--ai` text leaves out the per-subsystem state (`ready --json` and the plain text keep it).
    if mode == "combined" and result.get("subsystem_state") and not ai:
        lines.extend(_subsystem_state_lines(result["subsystem_state"], budgeted=not all_items and result.get("limit") is None))
    if "since" in result:
        lines.extend(_since_lines(result["since"]))
    lines.extend(claim_lines(result))
    return "\n".join(lines) + "\n"
