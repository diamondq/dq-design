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
"""Small git helpers used by the CLI, model staleness and checks."""
import os
import subprocess
import sys


def default_root():
    """The git top level of the current directory."""
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, encoding="utf-8")
    except OSError:
        r = None
    if r is None or r.returncode != 0 or not r.stdout.strip():
        sys.exit("error: not inside a git repository; pass --root")
    return r.stdout.strip()


def run_git(repo, *args):
    """Runs git in `repo`; returns stdout, or None when git is missing or fails."""
    try:
        r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def last_change(repo, paths):
    """Epoch seconds of the newest commit touching any of the paths, or None."""
    out = run_git(repo, "log", "-1", "--format=%ct", "--", *paths)
    return int(out.strip()) if out and out.strip() else None


def blame_times(repo, path):
    """The author time of the commit that last changed each line of a file (index 0 = line 1)."""
    # Commits listed in .git-blame-ignore-revs (a bulk rewrite of the status tags, for example) are
    # skipped, so that they do not restart the age of every line they touched.
    ignore = os.path.join(repo, ".git-blame-ignore-revs")
    extra = ["--ignore-revs-file", ignore] if os.path.exists(ignore) else []
    out = run_git(repo, "blame", "--line-porcelain", *extra, "--", path)
    if out is None:
        return []
    return [int(line.split()[1]) for line in out.split("\n") if line.startswith("author-time ")]
