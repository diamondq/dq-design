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
import concurrent.futures
import io
import os
import posixpath
import re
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


def is_shallow(repo):
    """True when `repo` is a shallow clone (`git rev-parse --is-shallow-repository`, OV-D54); False when it is not or
    git cannot say."""
    out = run_git(repo, "rev-parse", "--is-shallow-repository")
    return out is not None and out.strip() == "true"


def run_git(repo, *args):
    """Runs git in `repo`; returns stdout, or None when git is missing or fails (TC-D14)."""
    out, _ = run_git_result(repo, *args)
    return out


def parallel(calls, workers=8):
    """Runs independent read-only git calls side by side (TC-D87 (1)). `calls` is a list of (function, args); the
    results come back in the same order as the calls."""
    if len(calls) < 2:
        return [fn(*args) for fn, args in calls]
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, len(calls))) as pool:
        futures = [pool.submit(fn, *args) for fn, args in calls]
        return [f.result() for f in futures]


def last_change(repo, paths):
    """Epoch seconds of the newest commit touching any of the paths, or None."""
    out = run_git(repo, "log", "-1", "--format=%ct", "--", *paths)
    return int(out.strip()) if out and out.strip() else None


def _plain(path):
    """True for a path that `git log --name-only` prints as it is (no quoting of a quote, a backslash or a control)."""
    return all(c.isprintable() and c not in '"\\' for c in path)


def last_changes(repo, groups):
    """`last_change` for each group of paths, from one `git log --name-only` pass instead of one `git log` per group
    (TC-D87 (2)). The first commit of the pass that touches a path of the group is the one `git log -1` names; merges are
    read with `-c`, so a merge that differs from every parent counts, as it does for `log -1`. A group that is empty or
    has a path that git would quote, and every group when the pass fails, is asked with `last_change`."""
    result = [None] * len(groups)
    owners = {}  # path -> the indexes of the groups that hold it
    asked = []
    for i, paths in enumerate(groups):
        if paths and all(_plain(p) for p in paths):
            for p in paths:
                owners.setdefault(p, []).append(i)
        else:
            asked.append(i)
    out = None
    if owners:
        dirs = {posixpath.dirname(p) or "." for p in owners}
        dirs = sorted(d for d in dirs if d == "." or not any(o != d and (o == "." or d.startswith(o + "/")) for o in dirs))
        out = run_git(repo, "-c", "core.quotepath=false", "log", "-c", "--relative", "--name-only", "--format=%x01%ct",
                      "--", *dirs)
        if out is None:
            asked = list(range(len(groups)))
    if out is not None:
        stamp = None
        for line in out.split("\n"):
            line = line.rstrip("\r")
            if line.startswith("\x01"):
                stamp = int(line[1:])
            elif line and stamp is not None:
                for i in owners.get(line, ()):
                    if result[i] is None:
                        result[i] = stamp
    for i in asked:
        result[i] = last_change(repo, groups[i])
    return result


def blame_lines(repo, path, lines):
    """The author time of the commit that last changed each of the given lines of a file, as {line: time} with the first
    line numbered 1 (TC-D87 (3)). Only those lines are blamed (`git blame -L`); a line past the end of the file is left
    out, and a failed `blame` gives {}. The commits of `.git-blame-ignore-revs` are skipped, as in `blame_times`."""
    try:
        with open(os.path.join(repo, *path.split("/")), "rb") as fh:
            data = fh.read()
    except OSError:
        return {}
    total = data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
    wanted = sorted({n for n in lines if 1 <= n <= total})
    if not wanted:
        return {}
    ranges, start = [], wanted[0]
    for prev, n in zip(wanted, wanted[1:] + [None]):
        if n != prev + 1:
            ranges += ["-L", "%d,%d" % (start, prev)]
            start = n
    out = run_git(repo, "blame", "--line-porcelain", *_ignore_revs(repo), *ranges, "--", path)
    if out is None:
        return {}
    times, line = {}, None
    for text in out.split("\n"):
        m = _BLAME_HEADER.match(text)
        if m:
            line = int(m.group(1))
        elif line is not None and text.startswith("author-time "):
            times[line] = int(text.split()[1])
    return times


_BLAME_HEADER = re.compile(r"^[0-9a-f]{40} \d+ (\d+)")


def _ignore_revs(repo):
    # Commits listed in .git-blame-ignore-revs (a bulk rewrite of the status tags, for example) are
    # skipped, so that they do not restart the age of every line they touched.
    ignore = os.path.join(repo, ".git-blame-ignore-revs")
    return ["--ignore-revs-file", ignore] if os.path.exists(ignore) else []


def blame_times(repo, path):
    """The author time of the commit that last changed each line of a file (index 0 = line 1)."""
    out = run_git(repo, "blame", "--line-porcelain", *_ignore_revs(repo), "--", path)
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


CLAIM_EMAIL = "claims@dq-design.invalid"  # TC-D84 (1): the only address a claim commit holds; never the user's own
CLAIM_PUSH_TIMEOUT = 30  # seconds for a push or a delete (about 2 s on GitHub, TC-I69)
CLAIM_READ_TIMEOUT = 5  # seconds for an ls-remote (about 0.5 s on GitHub, TC-I69)


def _claim_git(repo, args, timeout, env=None, stdin=None):
    """One git call of the claim commands: (returncode, stdout, stderr), returncode None on a timeout or when git is
    missing. Never prompts for a password (`GIT_TERMINAL_PROMPT=0`), so that a call that needs one fails at once."""
    full = os.environ.copy()
    full["GIT_TERMINAL_PROMPT"] = "0"
    full.update(env or {})
    try:
        r = _run(["git", "-C", repo] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace",
                 timeout=timeout, env=full, input=stdin)
    except subprocess.TimeoutExpired:
        return None, "", "timed out after %d seconds" % timeout
    except OSError as e:
        return None, "", str(e)
    return r.returncode, r.stdout, r.stderr.strip()


def user_name(repo):
    """The git user name of the repository (never the email address), or None when none is set (TC-D84 (1))."""
    out = run_git(repo, "config", "user.name")
    return " ".join(out.split()) if out and out.strip() else None


def toplevel(repo):
    """The git top level folder of `repo`, or None outside a repository."""
    out = run_git(repo, "rev-parse", "--show-toplevel")
    return os.path.normpath(out.strip()) if out and out.strip() else None


def remote_names(repo):
    """The names of the remotes of the repository."""
    out = run_git(repo, "remote")
    return out.split() if out else []


def make_claim_commit(repo, holder, message):
    """The hash of a new commit on the empty tree with no parent, made with `git commit-tree` and signing off, so the
    working tree, the index and the current branch are untouched and no passphrase is asked for (TC-D84 (1)). Author and
    committer are the holder's name and `CLAIM_EMAIL`. Returns (sha, error)."""
    rc, tree, err = _claim_git(repo, ["hash-object", "-t", "tree", "--stdin"], CLAIM_PUSH_TIMEOUT, stdin="")
    if rc != 0:
        return None, err or "git hash-object failed"
    env = {"GIT_AUTHOR_NAME": holder, "GIT_COMMITTER_NAME": holder, "GIT_AUTHOR_EMAIL": CLAIM_EMAIL,
           "GIT_COMMITTER_EMAIL": CLAIM_EMAIL}
    rc, out, err = _claim_git(repo, ["-c", "commit.gpgsign=false", "commit-tree", tree.strip(), "-m", message],
                              CLAIM_PUSH_TIMEOUT, env=env)
    if rc != 0 or not out.strip():
        return None, err or "git commit-tree failed"
    return out.strip(), None


def read_commit(repo, sha):
    """(message, committer epoch seconds) of a commit that is in the repository, or None."""
    rc, out, _ = _claim_git(repo, ["cat-file", "commit", sha], CLAIM_PUSH_TIMEOUT)
    if rc != 0:
        return None
    head, _, message = out.partition("\n\n")
    when = None
    for line in head.split("\n"):
        if line.startswith("committer "):
            parts = line.rsplit(" ", 2)
            if len(parts) == 3 and parts[1].isdigit():
                when = int(parts[1])
    return message, when


def ls_remote(repo, remote, pattern, timeout=CLAIM_READ_TIMEOUT):
    """({ref: sha} of the refs of the remote that match the pattern, error). The error is None on success."""
    rc, out, err = _claim_git(repo, ["ls-remote", remote, pattern], timeout)
    if rc != 0:
        return {}, err or "git ls-remote failed"
    refs = {}
    for line in out.splitlines():
        sha, _, ref = line.partition("\t")
        if sha and ref:
            refs[ref.strip()] = sha.strip()
    return refs, None


def fetch_commits(repo, remote, refs, timeout=CLAIM_PUSH_TIMEOUT):
    """Bring the commits that `refs` of the remote point to into the repository, without making a ref, FETCH_HEAD or any
    change to the working tree. Returns the error, or None."""
    rc, _, err = _claim_git(repo, ["fetch", "--quiet", "--no-write-fetch-head", remote] + list(refs), timeout)
    return None if rc == 0 else (err or "git fetch failed")


def has_object(repo, sha):
    rc, _, _ = _claim_git(repo, ["cat-file", "-e", sha + "^{commit}"], CLAIM_PUSH_TIMEOUT)
    return rc == 0


def push_ref(repo, remote, sha, ref, expect=None):
    """Push `sha` to `ref` of the remote, without force (TC-D84 (2)); with `expect` (the commit that was seen), replace
    that value only, `--force-with-lease`. Returns the error, or None when the push was accepted."""
    args = ["push", "--quiet"]
    if expect is not None:
        args.append("--force-with-lease=%s:%s" % (ref, expect))
    rc, _, err = _claim_git(repo, args + [remote, "%s:%s" % (sha, ref)], CLAIM_PUSH_TIMEOUT)
    return None if rc == 0 else (err or "git push failed")


def delete_remote_ref(repo, remote, ref, expect=None):
    """Delete `ref` of the remote; with `expect`, only while it still holds that commit. Returns the error, or None."""
    args = ["push", "--quiet"]
    if expect is not None:
        args.append("--force-with-lease=%s:%s" % (ref, expect))
    rc, _, err = _claim_git(repo, args + ["--delete", remote, ref], CLAIM_PUSH_TIMEOUT)
    return None if rc == 0 else (err or "git push --delete failed")


def default_branch_ref(repo, remote):
    """The ref of the default branch (TC-D116 (2)): the remote's `HEAD`, else its `main`, else its `master`, then the same
    two local branches (a repository with no remote). None when there is none."""
    candidates = []
    if remote:
        head = run_git(repo, "symbolic-ref", "-q", "refs/remotes/%s/HEAD" % remote)
        if head and head.strip():
            candidates.append(head.strip())
        candidates += ["refs/remotes/%s/%s" % (remote, name) for name in ("main", "master")]
    candidates += ["refs/heads/main", "refs/heads/master"]
    for ref in candidates:
        if run_git(repo, "rev-parse", "--verify", "-q", ref + "^{commit}"):
            return ref
    return None


def merge_base(repo, ref):
    """(the merge base of `HEAD` and `ref`, error); the base is None when there is none (a shallow clone, an unborn HEAD)."""
    out, err = run_git_result(repo, "merge-base", "HEAD", ref)
    if out is None or not out.strip():
        return None, err or "no common commit"
    return out.strip(), None


ID_DEFINITION = re.compile(r"[A-Z][A-Za-z0-9]*-[A-Z][0-9]+")


def ids_defined_at(repo, rev, timeout=30):
    """(the set of ids that the Markdown files define at `rev`, error). An id is defined by a line that starts `- **ID` or
    `### ID`, or by the name of a change or goal file (`ID-slug.md`); the error is None on success (TC-D116 (2)). Every
    Markdown file is read, not only those of the docs folder, so that a branch that moves the folder does not add every id."""
    pattern = r"^(- \*\*|### )[A-Z][A-Za-z0-9]*-[A-Z][0-9]+"
    rc, out, err = _claim_git(repo, ["grep", "-h", "-o", "-E", pattern, rev, "--", "*.md"], timeout)
    if rc not in (0, 1):  # 1 is "no match"
        return set(), err or "git grep failed"
    found = set(ID_DEFINITION.findall(out))
    rc, out, err = _claim_git(repo, ["ls-tree", "-r", "--name-only", rev], timeout)
    if rc != 0:
        return set(), err or "git ls-tree failed"
    for line in out.splitlines():
        m = re.match(r"(%s)-.*\.md$" % ID_DEFINITION.pattern, line.rsplit("/", 1)[-1])
        if m:
            found.add(m.group(1))
    return found, None


def local_refs(repo, prefix):
    """{ref: sha} of the local refs under `prefix` (a claim kept in the repository itself)."""
    rc, out, _ = _claim_git(repo, ["for-each-ref", "--format=%(objectname) %(refname)", prefix], CLAIM_PUSH_TIMEOUT)
    refs = {}
    for line in (out or "").splitlines():
        sha, _, ref = line.partition(" ")
        if sha and ref:
            refs[ref] = sha
    return refs


def update_local_ref(repo, ref, sha, old):
    """Set a local ref to `sha` only while it holds `old` ('' for: it does not exist yet). Returns the error or None."""
    rc, _, err = _claim_git(repo, ["update-ref", ref, sha, old], CLAIM_PUSH_TIMEOUT)
    return None if rc == 0 else (err or "git update-ref failed")


def delete_local_ref(repo, ref, old):
    """Delete a local ref only while it holds `old`. Returns the error or None."""
    rc, _, err = _claim_git(repo, ["update-ref", "-d", ref, old], CLAIM_PUSH_TIMEOUT)
    return None if rc == 0 else (err or "git update-ref -d failed")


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
