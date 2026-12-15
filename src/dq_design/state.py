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
"""Small pieces of state kept per agent session, with a layer for each subagent (TC-D65, TC-D66).

State lives in `<docs>/state/`, one JSON file per agent and session id, next to a `.gitignore` holding `*`. A file holds
`{"keys": {...}, "scopes": {"<name>": {...}}}`; a value of `null` is a tombstone (a deleted key). A layer is the `keys`
of a file (the session layer) or one of its `scopes` (a subagent layer inside the session's own file). A call reads the
layers innermost first and writes only the innermost one.
"""
import json
import os
import re
import tempfile
import time

from . import agents

STATE_DIR = "state"
MAX_AGE_SECONDS = 7 * 24 * 60 * 60  # TC-D65 (3): in the code, not a setting
SCOPE_VARIABLE = "DQ_DESIGN_SCOPE"  # TC-D66 (2): never mentioned in the guide
_UNSAFE = re.compile(r"[^A-Za-z0-9._-]")


def state_dir(docs_path):
    return os.path.join(docs_path, STATE_DIR)


def safe_name(agent, session_id):
    """The file name for an agent and session id: only characters that are safe in a file name (TC-D65 (2))."""
    return "%s-%s.json" % (_UNSAFE.sub("_", agent), _UNSAFE.sub("_", session_id))


class Layer:
    """One layer: the session layer of a file (`scope` None) or a named subagent layer inside it."""

    def __init__(self, path, scope=None):
        self.path = path
        self.scope = scope

    def _load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def read(self):
        """The layer's mapping: key to value, or to None for a tombstone."""
        data = self._load()
        if self.scope is None:
            mapping = data.get("keys")
        else:
            scopes = data.get("scopes")
            mapping = scopes.get(self.scope) if isinstance(scopes, dict) else None
        return mapping if isinstance(mapping, dict) else {}

    def write(self, key, value):
        data = self._load()
        if self.scope is None:
            mapping = data.setdefault("keys", {})
        else:
            mapping = data.setdefault("scopes", {}).setdefault(self.scope, {})
        mapping[key] = value
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        ignore = os.path.join(os.path.dirname(self.path), ".gitignore")
        if not os.path.exists(ignore):
            with open(ignore, "w", encoding="utf-8", newline="\n") as f:
                f.write("*\n")
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(self.path), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                json.dump(data, f, sort_keys=True)
                f.write("\n")
            os.replace(tmp, self.path)
        except BaseException:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise


def find_layers(docs_path, environ=None, scope=None, parent_session=None):
    """The layers for the calling session, innermost first, or None when no session identifier is found (TC-D65 (1)).

    Antigravity finds its own layers from its two conversation variables; Claude Code names a subagent layer with
    `scope` (or `DQ_DESIGN_SCOPE`); OpenCode does the same and `parent_session` adds the parent's session layer below
    (TC-D66 (2)).
    """
    env = os.environ if environ is None else environ
    found = agents.session_of(env)
    if found is None:
        return None
    agent, sid = found
    folder = state_dir(docs_path)

    def session_file(session):
        return os.path.join(folder, safe_name(agent, session))

    if agent == "antigravity":
        root = (env.get(agents.ANTIGRAVITY_ROOT_VARIABLE) or "").strip()
        if root and root != sid:
            return [Layer(session_file(sid)), Layer(session_file(root))]
        return [Layer(session_file(sid))]
    scope = scope or (env.get(SCOPE_VARIABLE) or "").strip() or None
    layers = []
    if scope:
        layers.append(Layer(session_file(sid), scope))
    layers.append(Layer(session_file(sid)))
    if agent == "opencode" and parent_session:
        layers.append(Layer(session_file(parent_session)))
    return layers


def in_subagent(layers):
    """True when the layers include a subagent layer: a scope was given, or there is more than the session's own layer
    (OpenCode with a parent session, Antigravity with a root conversation) (TC-D69 (3))."""
    return bool(layers) and (layers[0].scope is not None or len(layers) > 1)


def get(layers, key):
    """The value of a key, or None when it is missing or deleted: the first layer that has the key decides (TC-D66 (1))."""
    for layer in layers:
        mapping = layer.read()
        if key in mapping:
            return mapping[key]
    return None


def set_value(layers, key, value):
    """Write the value into the innermost layer only (TC-D66 (1))."""
    layers[0].write(key, value)


def delete(layers, key):
    """Write a tombstone into the innermost layer, so a parent's value does not show through (TC-D66 (1))."""
    layers[0].write(key, None)


def prune(docs_path, now=None, max_age=MAX_AGE_SECONDS):
    """Remove the state files last written more than 7 days ago; a failure never fails the call (TC-D65 (3)).

    Returns the number of files removed."""
    folder = state_dir(docs_path)
    cutoff = (time.time() if now is None else now) - max_age
    removed = 0
    try:
        names = os.listdir(folder)
    except OSError:
        return 0
    for name in names:
        if not name.endswith(".json"):
            continue
        path = os.path.join(folder, name)
        try:
            if os.path.getmtime(path) < cutoff:
                os.remove(path)
                removed += 1
        except OSError:
            pass
    return removed
