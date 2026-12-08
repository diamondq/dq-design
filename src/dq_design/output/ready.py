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
"""Output renderers for the ready-work query (OV-D29, TC-D9)."""
import json
from collections import OrderedDict

from .. import package_version
from ..model.ready import QueryError

QUERY_JSON_FORMAT = 1

VALID_FIELDS = (
    "id", "kind", "layer", "subsystem", "status", "stage", "action",
    "title", "reason", "wave", "score", "unblocks", "where",
)


def _header_line(result, version):
    mode = result["mode"]
    counts = result["counts"]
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


def _format_one_line(rec):
    badge = rec.get("action") if rec.get("stage") == "waiting" else (rec.get("stage") or rec.get("status") or "")
    reason = rec.get("reason") or ""
    extra = []
    if rec.get("other_worktrees"):
        branches = ", ".join(w["branch"] for w in rec["other_worktrees"])
        extra.append("in progress in worktree: %s" % branches)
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
    if rec["kind"] == "item":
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
    ub = rec.get("unblocks") or []
    lines.append("  unblocks: %s" % (", ".join(ub) if ub else "none"))
    if rec.get("other_worktrees"):
        wt_s = ", ".join("%s (%s)" % (w["branch"], w["worktree"]) for w in rec["other_worktrees"])
        lines.append("  other_worktrees: %s" % wt_s)
    return "\n".join(lines)


def _preamble_lines(result, version):
    lines = [_header_line(result, version)]
    if "worktrees" in result:
        ck = result["checkout"]
        lines.append("worktree: %s (branch %s)" % (ck["worktree"], ck["branch"] or "unknown"))
    if "target" in result:
        t = result["target"]
        if t["kind"] == "change":
            nxt = ", next: %s" % t["next_ready"] if t.get("next_ready") else ""
            lines.append("target %s (%s): %d/%d done%s" % (t["id"], t["status"], t["done"], t["total"], nxt))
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
    if rec.get("action"):
        out["action"] = rec["action"]
    if rec.get("refine_reasons"):
        out["refine_reasons"] = rec["refine_reasons"]
    if rec.get("other_worktrees"):
        out["other_worktrees"] = rec["other_worktrees"]
    return out


def render_json(result, version=None):
    """Render the dedicated versioned query JSON shape (OV-D29, TC-D9)."""
    version = version or package_version()
    payload = OrderedDict([
        ("format", QUERY_JSON_FORMAT),
        ("version", version),
        ("mode", result["mode"]),
        ("counts", result["counts"]),
        ("checkout", result["checkout"]),
        ("items", [_serialize_item(r) for r in result["items"]]),
    ])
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


def render_text(result, explain=False, version=None):
    """Render human-readable text output: default one-line, --explain, --order, or --tracks (OV-D29)."""
    version = version or package_version()
    lines = _preamble_lines(result, version)
    mode = result["mode"]
    if mode == "order" and "waves" in result:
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
            lines.append(_format_explain(r) if explain else _format_one_line(r))
    if "since" in result:
        lines.extend(_since_lines(result["since"]))
    return "\n".join(lines) + "\n"
