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
"""JSON overview output rendering."""
import json
import time
from collections import OrderedDict

from ..model.build import CHANGE_FIELDS, percent
from . import days_ago

# The JSON output's format. A reader checks it; a change that removes or renames a key or changes what a value means
# raises it, an added key does not (readers ignore keys they do not know).
JSON_FORMAT = 3  # OV-D51: q_open and q_settled became q_todo and q_done, and q_superseded was added;
# OV-D55: c_folded became c_superseded. The `archive` key of each subsystem (OV-D59) is an added key (OV-D60), as is
# the `title` key of a blocker (MI-D54 (2); `show --json` carries it for each decision, question and research topic).
# MI-D56: the `until` and `revisitable` keys of each change and the `deferred` list (id, status, until, revisitable) are
# added keys too


def iso(epoch):
    return None if epoch is None else time.strftime("%Y-%m-%d", time.localtime(epoch))


def stale_json(stale, git_age=True):
    if not git_age:  # OV-D50: left out, not null
        return {}
    oldest = stale["oldest"]
    return {"last_change": iso(stale["last"]),
            "oldest_waiting": None if oldest is None else
            {"id": oldest[1], "date": iso(oldest[0]), "age_days": days_ago(oldest[0])}}


def counts_json(c):
    d = OrderedDict(c)
    pct = percent(c)
    d["implemented_pct"] = None if pct is None else round(pct, 1)
    return d


def own_json(own):
    """The change counters of the changes scoped to a layer or the project itself (counts holds the roll-up)."""
    return OrderedDict((f, own[f]) for f in CHANGE_FIELDS)


def render_json(model, checks=(), next_step=None):
    def box(n):
        d = {"id": n["id"], "label": n["label"], "counts": counts_json(n["c"])}
        if "children" in n:
            d["children"] = [box(ch) for ch in n["children"]]
        return d
    git_age = model.get("git_age", True)
    layers = []
    for layer in model["layers"]:
        subs = []
        for s in layer["subsystems"]:
            subs.append({"prefix": s["prefix"], "name": s["name"], "folder": s["folder"],
                         "design": s["design"], "implementation": s["impl"], "archive": s["archive"], "counts": counts_json(s["c"]),
                         "blocked": s["blocked"], **stale_json(s["stale"], git_age)})
        layers.append({"letter": layer["letter"], "name": layer["name"], "counts": counts_json(layer["total"]),
                       "own_changes": own_json(layer["own"]), **stale_json(layer["stale"], git_age), "subsystems": subs})
    return json.dumps({
        "format": JSON_FORMAT,
        "generated": time.strftime("%Y-%m-%d"),
        "root": {"counts": counts_json(model["root"]), "own_changes": own_json(model["root_own"]),
                 **stale_json(model["root_stale"], git_age)},
        "layers": layers,
        "changes": [{"id": c["id"], "title": c["title"], "file": c["file"], "status": c["status"],
                     "detail": c["detail"], "scope": c["scope"], "spawned": c["spawned"], "description": c["desc"],
                     "until": c["until"], "revisitable": c["revisitable"]}  # MI-D56: added keys
                    for c in model["changes"]],
        # MI-D56: an added key: each deferred decision, question and research topic with the ids of its `until` clause
        # and whether it is revisitable (every record it names has left `deferred`)
        "deferred": [{"id": d["ident"], "status": "deferred", "until": d["until"], "revisitable": d["revisitable"]}
                     for layer in model["layers"] for s in layer["subsystems"] for d in s["deferred"]],
        "goals": model.get("goal_summaries", []),  # OV-D39: an added key
        "blockers": model["blockers"],
        "diagram": {"boxes": [box(g) for g in model["diagram"]["groups"]], "edges": model["diagram"]["edges"]},
        "problems": model["problems"],
        "checks": [{"kind": k, "message": m} for k, m in checks],
        "next": next_step,  # TC-D22: the next step after a run with no new findings, else null
    }, indent=2) + "\n"
