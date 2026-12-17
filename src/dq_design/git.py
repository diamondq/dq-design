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
import io
import os
import subprocess
import sys
import tarfile
import time

from . import timing


def _isolated_env():
    """Environment for config-isolated read-only git retries (TC-D14)."""
    env = os.environ.copy()
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def _decode_err(raw):
    if raw is None:
        return ""
    if isinstance(raw, bytes):
        return raw.decode("utf-8", errors="replace").strip()
    return raw.strip()


def _run(cmd, **kwargs):
    """`subprocess.run`, counted and timed when the timing report is on (TC-D85 (2)); one `is None` test when it is off."""
    if not timing.active():
        return subprocess.run(cmd, **kwargs)
    start = time.perf_counter()
    try:
        return subprocess.run(cmd, **kwargs)
    finally:
        timing.git_call(cmd[1:], time.perf_counter() - start)


def _run_git_raw(cmd, text=True):
    """Runs a read-only git command; on non-zero exit, retries isolated from global/system git config (TC-D14).

    Returns (stdout, stderr) where stdout is str/bytes on success or None on failure, and stderr is '' on success.
    """
    kwargs = {"capture_output": True, "text": text}
    if text:
        kwargs["encoding"] = "utf-8"
        kwargs["errors"] = "replace"
    try:
        r = _run(cmd, **kwargs)
    except OSError as e:
        return None, str(e)
    if r.returncode == 0:
        return r.stdout, ""
    first_err = _decode_err(r.stderr)
    retry_cmd = [cmd[0], "-c", "safe.directory=*"] + list(cmd[1:])
    try:
        r2 = _run(retry_cmd, env=_isolated_env(), **kwargs)
    except OSError as e:
        return None, str(e)
    if r2.returncode == 0:
        return r2.stdout, ""
    retry_err = _decode_err(r2.stderr)
    return None, retry_err or first_err or ("git exited with code %d" % r2.returncode)


def find_config_root(start=None, config_name="dq-design.toml"):
    """Walk up from `start` (default cwd) looking for `config_name`; return its directory or None (TC-D15)."""
    cur = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.isfile(os.path.join(cur, config_name)):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def default_root():
    """The git top level of the current directory, falling back to dq-design.toml walk-up (TC-D4, TC-D14, TC-D15)."""
    out, err = _run_git_raw(["git", "rev-parse", "--show-toplevel"])
    if out is not None and out.strip():
        return out.strip()
    cfg_root = find_config_root()
    if cfg_root is not None:
        return cfg_root
    detail = " (git: %s)" % err if err else ""
    sys.exit("error: not inside a git repository; pass --root%s" % detail)


def run_git_result(repo, *args):
    """Runs git in `repo`; returns (stdout, stderr) with stdout None on failure (TC-D14)."""
    return _run_git_raw(["git", "-C", repo] + list(args))


def run_git(repo, *args):
    """Runs git in `repo`; returns stdout, or None when git is missing or fails (TC-D14)."""
    out, _ = run_git_result(repo, *args)
    return out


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


def current_branch(repo):
    """The current git branch name (or 'HEAD' when detached), or None when git is unavailable (MI-D18)."""
    out = run_git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    return out.strip() if out and out.strip() else None


def worktree_list(repo):
    """Local git worktrees as [{path, branch, head, bare}] from `git worktree list --porcelain` (MI-D18)."""
    out = run_git(repo, "worktree", "list", "--porcelain")
    if out is None:
        return []
    trees, cur = [], None
    for line in out.replace("\r\n", "\n").split("\n"):
        if not line.strip():
            if cur is not None:
                trees.append(cur)
                cur = None
            continue
        key, _, val = line.partition(" ")
        if key == "worktree":
            if cur is not None:
                trees.append(cur)
            cur = {"path": os.path.abspath(val), "branch": None, "head": None, "bare": False}
        elif cur is not None:
            if key == "HEAD":
                cur["head"] = val
            elif key == "branch":
                cur["branch"] = val[len("refs/heads/"):] if val.startswith("refs/heads/") else val
            elif key == "detached":
                cur["branch"] = "HEAD"
            elif key == "bare":
                cur["bare"] = True
    if cur is not None:
        trees.append(cur)
    return trees


def resolve_since(repo, spec):
    """Resolves a git ref or date string to a full commit hash, or None when it cannot be resolved (MI-D18)."""
    out = run_git(repo, "rev-parse", "--verify", "--quiet", "%s^{commit}" % spec)
    if out and out.strip():
        return out.strip()
    # Only fall back to `--before` for strings that look like a date (ISO date/timestamp or relative date),
    # because git's approxidate parser otherwise treats arbitrary unknown words as "now".
    import re
    if re.match(r"^\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:?\d{2})?)?$", spec) or re.match(
        r"^(?:yesterday|today|\d+\s+(?:second|minute|hour|day|week|month|year)s?\s+ago)$", spec, re.I
    ):
        out = run_git(repo, "rev-list", "-1", "--before=%s" % spec, "HEAD")
        if out and out.strip():
            return out.strip()
    return None


def extract_tree(repo, commit, rel_paths, dest_dir):
    """Extracts `rel_paths` from `commit` into `dest_dir` without touching the working tree (MI-D18, TC-D2, TC-D14)."""
    out, _ = _run_git_raw(["git", "-C", repo, "archive", "--format=tar", commit, "--"] + list(rel_paths), text=False)
    if not out:
        return False
    with tarfile.open(fileobj=io.BytesIO(out), mode="r:") as tf:
        try:
            tf.extractall(dest_dir, filter="data")
        except TypeError:
            tf.extractall(dest_dir)
    return True
