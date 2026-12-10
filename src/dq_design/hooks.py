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
"""The git pre-commit hook that `init --hooks` writes (TC-D29).

The hook is a POSIX `sh` script generated from the project's settings: it runs `check --strict` only when the commit
stages a file under the docs folder, the baseline file or `dq-design.toml`.
"""
import os
import re

HOOK_PATH = ".githooks/pre-commit"
ENABLE_COMMAND = "git config core.hooksPath .githooks"
INSTALL_COMMAND = "python -m pip install dq-design"


def _bre(text):
    """A path as a basic regular expression that matches it literally, inside single quotes of `sh`."""
    return re.sub(r"([.\[\]*^$\\])", r"\\\1", text).replace("'", "'\\''")


def _patterns(docs, baseline):
    docs = docs.strip("/")
    pats = ["^" + _bre(docs) + "/", "^dq-design\\.toml$"]
    if not baseline.startswith(docs + "/"):
        pats.append("^" + _bre(baseline) + "$")
    return pats


def body(docs, baseline):
    """The lines that do the work: skip unless a design file is staged, then run the check."""
    greps = " ".join("-e '%s'" % p for p in _patterns(docs, baseline))
    return "\n".join([
        'if ! git diff --cached --name-only | grep -q %s; then' % greps,
        "    exit 0",
        "fi",
        'root=$(git rev-parse --show-toplevel) && cd "$root" || exit 1',
        "py=",
        "for candidate in .venv/bin/python .venv/Scripts/python; do",
        '    if [ -x "$candidate" ]; then py=$candidate; break; fi',
        "done",
        'if [ -z "$py" ]; then py=$(command -v python || command -v python3); fi',
        'if [ -z "$py" ] || ! "$py" -c "import dq_design" 2>/dev/null; then',
        '    echo "dq-design is not installed; install it with: %s" >&2' % INSTALL_COMMAND,
        "    exit 1",
        "fi",
        'exec "$py" -m dq_design check --strict',
        ""])


def script(docs, baseline):
    """The whole hook file, with LF line endings."""
    return "\n".join([
        "#!/bin/sh",
        "# dq-design pre-commit hook, written by `dq-design init --hooks`. Enable it once per clone with:",
        "#   %s" % ENABLE_COMMAND,
        "# Generated from dq-design.toml: docs folder %s, baseline %s." % (docs.strip("/"), baseline),
        "# After moving either, delete this file and run `dq-design init --hooks` again.",
        body(docs, baseline)])


def install(root, docs, baseline):
    """Writes .githooks/pre-commit unless it exists; prints one line, and the enabling command (TC-D29 (2), (3), (7))."""
    path = os.path.join(root, *HOOK_PATH.split("/"))
    if os.path.exists(path):
        print("kept %s (it exists); add these lines to it, or delete it and run `init --hooks` again:" % HOOK_PATH)
        print(body(docs, baseline), end="")
    else:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(script(docs, baseline))
        if os.name != "nt":
            os.chmod(path, os.stat(path).st_mode | 0o111)
        print("wrote %s" % HOOK_PATH)
    print("enable it once per clone: %s" % ENABLE_COMMAND)
