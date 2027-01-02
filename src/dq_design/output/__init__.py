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
"""Overview renderers (HTML, Markdown, JSON) and rendered HTML copies of the docs."""
import colorsys
import re
import time

from ..model.docs import NODE_RE, SUB_RE

# The column labels are display text, not status words: "later" counts the deferred items and "cancelled" the dropped
# implementation items. Within a group every label starts with a different letter, because a narrow HTML page shows only
# that letter (with the label and its status word as a tooltip).
COLUMNS = [
    ("Changes", [("c_open", "open"), ("c_accepted", "accepted"), ("c_done", "done"), ("c_deferred", "later"),
                 ("c_rejected", "rejected"), ("c_superseded", "superseded"),  # OV-D55
                 ("c_blocked", "blocked")]),  # OV-D49: a blocked column in each group
    ("Questions", [("q_done", "done"), ("q_todo", "todo"), ("q_deferred", "later"), ("q_superseded", "superseded"),
                   ("q_blocked", "blocked")]),
    ("Research", [("r_done", "done"), ("r_todo", "todo"), ("r_deferred", "later"), ("r_blocked", "blocked")]),
    ("Decisions", [("d_approved", "approved"), ("d_proposed", "proposed"), ("d_deferred", "later"),
                   ("d_superseded", "superseded"), ("d_blocked", "blocked")]),
    ("Implementation", [("i_done", "done"), ("i_active", "active"), ("i_todo", "todo"),
                        ("i_blocked", "blocked"), ("i_dropped", "cancelled"),
                        ("i_superseded", "superseded")]),  # CX-D65 (2)
]
# What a label that is not the status word counts, for the tooltip.
LABEL_MEANS = {"later": "deferred", "cancelled": "dropped", "active": "in progress"}
N_COLS = 2 + sum(len(f) for _, f in COLUMNS) + 3


def has_own_changes(own):
    """Whether a layer or the root row has any displayed change scoped directly to itself (OV-D26)."""
    return any(own[f] for f, _ in COLUMNS[0][1])


_CHANGE_NUM_RE = re.compile(r"(\d+)\s*$")


def live_changes(model, live_statuses):
    """The open, accepted and blocked changes, sorted by the number of the change id, ascending (OV-D56).

    The tie-breaks are the year folder of the file, then the id; the id's prefix is not part of the order.
    The model's own list keeps its order."""
    def key(c):
        m = _CHANGE_NUM_RE.search(c["id"])
        parts = c["file"].replace("\\", "/").split("/")
        year = parts[-2] if len(parts) > 1 else ""
        return (int(m.group(1)) if m else 0, year, c["id"])
    return sorted((c for c in model["changes"] if c["status"] in live_statuses), key=key)


def change_status_cell(c):
    """The status column of a listed change (OV-D71 (2)): the bare word; `blocked` never carries its ids."""
    return c["status"] if c["status"] == "blocked" else (c["status"] + " " + c["detail"]).strip()


def change_description(c):
    """The description of a listed change (OV-D71 (3)): a blocked change starts with `Blocked on <id>, <id> and <id>.`
    (the bare ids of its `Status: blocked; by ...`), then the description the other changes show."""
    if c["status"] != "blocked" or not c.get("by"):
        return c["desc"]
    by = c["by"]
    names = by[0] if len(by) == 1 else ", ".join(by[:-1]) + " and " + by[-1]
    return ("Blocked on %s. %s" % (names, c["desc"])).strip()


def revisitable_ids(model):
    """The ids of the deferred records that can be revisited (OV-D68 (2), `MI-D56` (3)): decisions, questions and
    research topics of every subsystem, and changes, sorted by id. The Markdown and the HTML overview share it."""
    found = {d["ident"] for layer in model["layers"] for s in layer["subsystems"] for d in s.get("deferred", [])
             if d.get("revisitable")}
    found |= {c["id"] for c in model["changes"] if c.get("revisitable")}
    return sorted(found)


def days_ago(epoch):
    return max(0, int((time.time() - epoch) // 86400))


def heat_color(pct):
    """Red (0%) through amber to green (100%); grey when there is nothing planned."""
    if pct is None:
        return "#e3e6ea"
    r, g, b = colorsys.hls_to_rgb(120.0 * pct / 100.0 / 360.0, 0.78, 0.65)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def pct_text(node):
    return "no implementation items" if node["pct"] is None else "%.0f%%" % node["pct"]


def heat_mermaid(diagram):
    """The README's diagram with a percentage in every box and a fill colour per box."""
    nodes = {}

    def walk(n):
        nodes[n["id"]] = n
        for ch in n.get("children", []):
            walk(ch)
    for g in diagram["groups"]:
        walk(g)
    out = []
    for line in diagram["raw"]:
        m = SUB_RE.match(line)
        if m and m.group(1) in nodes:
            line = line.replace('["%s"]' % m.group(2), '["%s · %s"]' % (m.group(2), pct_text(nodes[m.group(1)])))
        else:
            m = NODE_RE.match(line)
            if m and m.group(2) in nodes:
                line = '%s%s["%s<br/>%s"]' % (m.group(1), m.group(2), m.group(3), pct_text(nodes[m.group(2)]))
        out.append(line)
    out.append("")
    for ident, n in nodes.items():
        out.append("  style %s fill:%s,stroke:#57606a,color:#1b1f24" % (ident, heat_color(n["pct"])))
    return "\n".join(out)
