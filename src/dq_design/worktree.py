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
"""`worktree-setup`: a new git worktree gets the git-ignored files it needs from the main checkout (TC-D50)."""
import glob
import os
import shutil
import sys

from . import config, git, notify as notify_mod


class SetupError(Exception):
    """The command cannot run; the message says why."""


def main_checkout(root):
    """The folder in the main checkout that corresponds to the project root `root`, from git's list of worktrees
    (TC-D50 (1))."""
    trees = git.worktree_list(root)
    prefix = git.run_git(root, "rev-parse", "--show-prefix")
    if not trees or prefix is None:
        raise SetupError("git cannot list the worktrees of %s; name the main checkout on the command line" % root)
    if trees[0]["bare"]:  # git lists the main worktree first
        raise SetupError("the repository is bare, so it has no main checkout; name a checkout to copy from on the "
                         "command line")
    return os.path.normpath(os.path.join(trees[0]["path"], prefix.strip()))


def _matches(main, entry):
    """The files of the main checkout that an entry of [worktree] copy names, relative and with / as the separator."""
    if os.path.isfile(os.path.join(main, entry)):  # a file whose name holds pattern characters
        return [entry]
    found = glob.glob(entry, root_dir=main, recursive=True)
    return sorted(p.replace(os.sep, "/") for p in found if os.path.isfile(os.path.join(main, p)))


def _copy(root, main, rel):
    """Copies one file into the worktree, unless it is there or git would not ignore it (TC-D50 (2), (3))."""
    source = os.path.join(main, rel)
    dest = os.path.join(root, rel)
    if os.path.lexists(dest):
        print("kept %s (it exists)" % rel)
    # Asked of the worktree, where an unignored copy could be committed.
    elif not (git.run_git(root, "check-ignore", "--", rel) or "").strip():
        print("skipped %s (git does not ignore it)" % rel)
    else:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(source, dest)
        print("copied %s" % rel)


def _warn_project_paths(root, main, cfg):
    """A relative [projects] path of the local file is relative to the project root (MC-D8), so it can lead elsewhere
    from a worktree (TC-D50 (5))."""
    for name, entry in cfg.projects.items():
        path = entry.get("path")
        if not path or os.path.isabs(path) or ("projects", name, "path") not in cfg.local_keys:
            continue
        there = os.path.normpath(os.path.join(main, path))
        here = os.path.normpath(os.path.join(root, path))
        if os.path.isdir(there) and not os.path.isdir(here):
            print("warning: [projects.%s] path %s leads to %s from the main checkout, but to no folder from this "
                  "worktree (%s)" % (name, path, there, here), file=sys.stderr)


def setup(root, main=None, config_path=None, child=False):
    """Copies the local settings file and the files of [worktree] copy from the main checkout into `root` (TC-D50);
    with `child`, mutes end-of-turn hook notifications in this worktree (TC-D58)."""
    main = os.path.abspath(main) if main else main_checkout(root)
    if not os.path.isdir(main):
        raise SetupError("%s is not a folder" % main)
    if os.path.isdir(root) and os.path.samefile(root, main):
        raise SetupError("%s is the main checkout; run this in a new worktree, with --root or from inside it" % root)
    # The local file comes first: it is copied whether or not it is listed, and it may itself add to the list.
    folder = os.path.dirname(os.path.abspath(config_path)) if config_path else root
    try:
        local = os.path.relpath(os.path.join(folder, config.LOCAL_NAME), root).replace(os.sep, "/")
    except ValueError:  # another Windows drive: outside the project, and read where it is (MC-D8)
        local = None
    if local and not local.startswith("../") and os.path.isfile(os.path.join(main, local)):
        _copy(root, main, local)
    cfg = config.load(root, config_path)
    done = {local}
    for entry in cfg.worktree_copy:
        found = _matches(main, entry)
        if not found:
            print("no file matches %s" % entry)  # TC-D50 (4): reported, not a failure
        for rel in found:
            if rel not in done:
                done.add(rel)
                _copy(root, main, rel)
    _warn_project_paths(root, main, cfg)
    if child:  # TC-D58 (2): mute end-of-turn hook notifications in a child worktree
        notify_mod.skip_end(root, permanent=True)
        print("muted end-of-turn hook notifications in this worktree")
