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
"""The project state file `.dq-design-state.toml` (TC-D141, P-C143).

The file sits at the project root, beside `dq-design.toml`. The place is fixed, so this module finds it from the root
alone and reads no settings. It holds `version` (the release the project was last fully migrated to) and, while a
migration is in progress, `target` (the release being migrated to) and `done` (the ids of the Migration Steps finished
toward it). It holds no dates; git holds them. A project with no file is unversioned and reads as `UNVERSIONED`."""

import os
import re
import tomllib
from dataclasses import dataclass, field

from . import atomic

FILE_NAME = ".dq-design-state.toml"  # TC-D141: the place is the project root, whatever `[layout]` says
UNVERSIONED = "0.3.9"  # TC-D141: a project with no state file is treated as being at the oldest release in use
KEYS = ("version", "target", "done")  # TC-D141: the only keys the file holds
RELEASE_RE = re.compile(r"^\d+(\.\d+)*$")  # TC-D143: a dotted release; anything else is not a version


class StateError(Exception):
    """The state file cannot be used: it is not valid TOML, holds another key or holds a value of the wrong shape."""


@dataclass
class ProjectState:
    """What the state file holds. `present` is false for a project with no file (unversioned)."""

    version: str = UNVERSIONED
    target: str | None = None
    done: list = field(default_factory=list)
    present: bool = False


def state_path(root):
    """The state file of the project at `root` (TC-D141). No settings are read."""
    return os.path.join(str(root), FILE_NAME)


def is_release(text):
    """True when `text` is a dotted release such as `0.3.17` (TC-D143)."""
    return isinstance(text, str) and RELEASE_RE.match(text) is not None


def release_key(text):
    """The numeric key of a dotted release, so `0.3.10` is after `0.3.9` (TC-D143). Raises ValueError otherwise."""
    if not is_release(text):
        raise ValueError("not a dotted release: %r" % (text,))
    return tuple(int(part) for part in text.split("."))


def _validate(data):
    unknown = sorted(key for key in data if key not in KEYS)
    if unknown:
        raise StateError("unknown key %s (the file holds only %s)" % (", ".join(unknown), ", ".join(KEYS)))
    if "version" not in data:
        raise StateError("missing key version")
    if not isinstance(data["version"], str):
        raise StateError("version must be a string")
    target = data.get("target")
    if "target" in data and not isinstance(target, str):
        raise StateError("target must be a string")
    done = data.get("done", [])
    if not isinstance(done, list) or not all(isinstance(entry, str) for entry in done):
        raise StateError("done must be a list of strings")
    return ProjectState(version=data["version"], target=target, done=list(done), present=True)


def read(root):
    """Reads the state file of the project at `root` (TC-D141). A missing file reads as `UNVERSIONED`, `present` false.

    Raises `StateError` for a file that is not valid TOML, holds another key or holds a value of the wrong shape. A
    `version` that is not a dotted release is not an error here: the gate refuses it (TC-D143)."""
    path = state_path(root)
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except FileNotFoundError:
        return ProjectState()
    except OSError as e:
        raise StateError("cannot read %s: %s" % (FILE_NAME, e)) from e
    try:
        data = tomllib.loads(raw.decode("utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise StateError("%s is not valid TOML: %s" % (FILE_NAME, e)) from e
    return _validate(data)


def _quote(text):
    return '"%s"' % text.replace("\\", "\\\\").replace('"', '\\"')


def render(state):
    """The text of the file for `state`: LF line endings, no dates (TC-D141). `target` and `done` appear only while a
    migration is in progress."""
    lines = ["version = %s" % _quote(state.version)]
    if state.target is not None:
        lines.append("target = %s" % _quote(state.target))
        lines.append("done = [%s]" % ", ".join(_quote(entry) for entry in state.done))
    return "\n".join(lines) + "\n"


def write(root, state):
    """Writes the state file atomically (TC-D141) and returns True when the file changed. A second write of the same
    content changes nothing."""
    path = state_path(root)
    text = render(state)
    try:
        with open(path, "rb") as fh:
            if fh.read() == text.encode("utf-8"):
                return False
    except OSError:
        pass
    atomic.write_text(path, text)
    return True
