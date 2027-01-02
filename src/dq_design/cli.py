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
"""Build an overview page of the design: layers, subsystems and how far each has got.

Command-line entry point for dq-design (build, check, baseline update, init, skill, ready, worktree-setup, notify, state, claim, release, start-work,
end-work).
"""
import argparse
import collections
import contextlib
import datetime
import io
import json
import math
import os
import re
import sys
from collections import OrderedDict

from . import agents as agents_mod, ci_workflow, config, git, hooks as hooks_mod, initq, instructions, migration, package_version, skill
from . import agent_hooks
from . import atomic
from . import claims as claims_mod
from . import ids as ids_mod
from . import live as live_mod
from . import project_state
from . import state as state_mod
from . import timing
from . import workrun
from . import measure as measure_mod
from . import archive_move, consolidate, consolidate_plan
from . import notify as notify_mod
from . import worktree as worktree_mod
from .checks import approval, baseline, cross
from .grammar import Grammar
from .model import ready as ready_model
from .model import listing as listing_model
from .model import searching as searching_model
from .model import show as show_model
from .model.build import DEFERRED_PAGES, build
from .output import copies
from .output import html as html_out
from .output import icon as icon_out
from .output import json as json_out
from .output import markdown as md_out
from .output import ready as ready_out

DEFAULT = object()  # "the option was given without a path"
SITE_INDEX = "index.html"  # OV-D52: the overview page of `build --site`; the deferred pages and the copies folder take its base

# The README text of TC-D27. The same sentences are in examples/minimal and in readme-format.md (a test keeps them in step).
README_INTRO = (
    "This file names the layers and subsystems that the whole tool is built on: the status overview, the id prefixes "
    "and the checks all read it. The first layer is the lowest, and a layer builds on the ones before it. A subsystem's "
    "prefix is its layer's letter plus one or two letters, and its folder holds `design.md`. The grammar is in "
    "`dq-design skill --reference readme-format.md`."
)
README_LAYER_TEXT = (
    "Replace this sentence with what this layer is for and what belongs in it, for example the parts that everything "
    "else builds on."
)
INIT_README = """# {name} design

""" + README_INTRO + """

## {layer}: {layer_name}

""" + README_LAYER_TEXT + """

| Prefix | Name | Folder |
|---|---|---|
| `{prefix}-` | {sub_name} | `{folder}/` |
"""
# The README of a project that has design documents but no README: the intro, and no starter layer (TC-D33 (2)).
INIT_README_BARE = """# {name} design

""" + README_INTRO + "\n"
INIT_DESIGN = """# {sub_name}

*Depends on:* nothing.
*Used by:* nothing.

## Decisions

- **{prefix}-D1** *(proposed)* **An example decision.**
  Replace this with a decision of your own. A decision is approved by the person who owns the design, who changes its tag to `*(approved)*`.

## Questions

- **{prefix}-Q1** *(todo)* **An example question.**
  Replace this with something you have not settled yet.
"""
INIT_CHANGE = """# {id} Example change

Summary: {id} Status: open Scope: project Desc: Replace this with an idea or request of your own.

- *Created:* {created}
- *Spawned:*
- *Outcome:*

A change records an idea or a request for later; it is open until someone takes it on. Then it becomes accepted and
Spawned names the questions, decisions and implementation items it led to. Its Scope is the project, a layer letter or a subsystem
prefix. The file sits in the folder of the year it was created; one imported from a tracker sits under that tracker's
folder and names it in a Source line.

## Questions to settle when accepted

None.
"""

COMMANDS = {
    "build": "write the HTML overview (and Markdown and JSON when asked) and print the findings",
    "check": "print the findings and write nothing but the JSON when asked",
    "baseline": "baseline update: rewrite the baseline from the current findings",
    "init": "write a starter dq-design.toml and a small docs tree",
    "skill": "print the version-matched AI usage guide (or install the skill stub)",
    "ready": "query ready, blocked or waiting work from the design without writing any file (the default when no "
             "command is given)",
    "worktree-setup": "in a new git worktree, copy the local settings and the listed ignored files from the main "
                      "checkout",
    "notify": "send a message to the [notify] URLs, now or after a delay that can be cancelled",
    "state": "get, set or delete a small piece of state kept for this agent session",
    "measure": "print the size of what an AI agent reads from dq-design, and compare it with an earlier run",
    "show": "print the definition of one or more ids (and the decisions an implementation item covers); read-only",
    "list": "print one line per decision, question, research topic, implementation item, change or goal, filtered by "
            "kind, subsystem or status (TC-D119); read-only",
    "search": "find the live records whose text matches one or more terms, ranked, with where and the matching line "
              "(TC-D120); read-only",
    "archive": "move the body of every superseded or replaced decision into archive.md and leave a stub (TC-D108, "
               "TC-D150); run it in the same step as a supersession or a replacement",
    "consolidate": "a consolidation in three calls: --plan finds the set, --check-map checks the clause map, --finalize "
                   "repoints the citations of the decisions that an approved decision supersedes (TC-D152); only the "
                   "user starts one, and the procedure is `dq-design skill --consolidate` (TC-D134, TC-D148)",
    "claim": "take an unfinished implementation item, change, research topic or goal by pushing a git ref named after "
             "it; refused, with who and since when, when someone else holds it",
    "release": "give a claim back by deleting its ref; another holder's claim needs --force",
    "next-id": "print the next free numbers of one or more series (such as TC-D, TC-I:3, P-C or P-G) and reserve them "
               "through git refs, so that no other worktree or clone gets them; a reservation is never given back",
    "live": "live refresh: drop the entries of live-status.js whose branch is merged or whose worktree is gone (TC-D127)",
    "start-work": "start an implement run for a goal, change, implementation item or research topic, or with no id "
                  "check the implementation item that returned and go on to the next",
    "end-work": "end the recorded implement run: refuse while implementation items remain, delete the run's state, list its commits "
                "and changes and send the finish notification (--abort: for a run that stopped early)",
}

# Which options each command takes (the options themselves are in add_option; ready options are in add_ready_options).
# TC-D59: top-level accepts shared options and all `ready` options, and omits `build`-only options.
COMMAND_OPTIONS = {
    None: ("root", "config", "show-config", "stale-days"),
    "build": ("root", "config", "name", "output", "site", "markdown", "json", "strict", "verbose", "stale-days", "baseline",
              "target", "claims"),
    "check": ("root", "config", "name", "json", "strict", "stale-days", "baseline", "target", "claims"),
    "baseline": ("root", "config", "name", "stale-days", "baseline", "allow-new"),
    "skill": ("root", "config"),
    "ready": ("root", "config", "stale-days"),
    "worktree-setup": ("root", "config"),
    "notify": ("root", "config", "name"),
    "state": ("root", "config"),
    "measure": (),  # its own --root (TC-D75): the repository to measure, not the project the tool runs in
    "show": ("root", "config"),
    "list": ("root", "config"),
    "search": ("root", "config"),
    "archive": ("root", "config"),
    "consolidate": ("root", "config"),
    "claim": ("root", "config"),
    "release": ("root", "config"),
    "next-id": ("root", "config"),
    "live": ("root", "config"),
    "start-work": ("root", "config"),
    "end-work": ("root", "config"),
}

TIMED_COMMANDS = (None, "ready", "build", "check")  # TC-D85 (1): the commands the timing report covers

STATE_KEY = re.compile(r"[a-z0-9._-]+")  # TC-D64 (4)


# TC-D62: the options the top-level help shows (the argparse dests of -h, -V and the shared options).
TOP_LEVEL_HELP_DESTS = ("help", "version", "root", "config", "show_config")


def write(path, text, say=True):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    atomic.write_text(path, text)  # OV-D57
    if say:
        print("wrote %s" % path)


def store_answers(root, answers, changed=()):
    """Sets the `[init]` answers of the project's dq-design.toml and says which answer changed (TC-D32 (3), (8)).

    Only the `[init]` table is touched, and nothing is written when it already holds `answers`."""
    path = os.path.join(root, config.CONFIG_NAME)
    for key, old, new in changed:
        note = "; [project] %s in %s is not changed" % (key, config.CONFIG_NAME) if key in ("name", "docs") else ""
        print("changed the answer to %s: it was %s, now %s%s" % (key, old, new, note))
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    updated = config.with_init_answers(text, answers)
    if updated != text:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(updated)
        print("updated the [init] answers in %s" % path)


def init_project(root, answers, claude=False, agents=False, changed=()):
    """Writes a starter dq-design.toml and a one-subsystem docs tree under `root`; never overwrites a file.

    `answers` holds every answer of the questions in `initq.QUESTIONS` (TC-D32), defaults included, and `changed` the
    command-line answers that differ from the project's own."""
    today = datetime.date.today()
    docs = answers["docs"].replace("\\", "/").strip("/")
    name = answers["name"]
    hooks = answers["hooks"] == initq.YES
    names = [n.strip() for n in answers["install-for"].split(",") if n.strip() and n.strip() != "none"]
    installed = [a for a in agents_mod.AGENTS if a.name in names]
    folder = initq._slug(answers["subsystem-name"])
    change_id = "%s-%s1" % (config.DEFAULTS["ids"]["project_prefix"], config.LETTERS["change"])
    # TC-D33: the examples show a new project the shape; a project that has changes or design documents is left without.
    try:
        cfg = config.load(root)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    has_changes, has_design = initq.existing_content(root, docs, cfg)
    files = [
        ("dq-design.toml", config.with_init_answers(
            'schema = 1\n\n[project]\nname = %s\ndocs = %s\n' % (json.dumps(name), json.dumps(docs)), answers)),
        (docs + "/" + config.DEFAULTS["project"]["readme"],
         INIT_README_BARE.format(name=name) if has_design else INIT_README.format(
             name=name, layer=answers["layer"], layer_name=answers["layer-name"], prefix=answers["subsystem"],
             sub_name=answers["subsystem-name"], folder=folder)),
    ]
    if has_design:
        print("left out the example design layer (the project already has design documents)")
    else:
        files.append((docs + "/" + folder + "/" + config.DEFAULTS["layout"]["design_file"],
                      INIT_DESIGN.format(sub_name=answers["subsystem-name"], prefix=answers["subsystem"])))
    if has_changes:
        print("left out the example change (the project already has changes)")
    else:
        # One open change (TC-D7): open needs nothing in Spawned or Outcome, so it can be edited or deleted freely.
        files.append((docs + "/" + config.DEFAULTS["changes"]["folder"] + "/" + today.strftime("%Y") + "/" + change_id
                      + "-example-change.md", INIT_CHANGE.format(id=change_id, created=today.isoformat())))
    os.makedirs(root, exist_ok=True)
    for rel_path, text in files:
        path = os.path.join(root, *rel_path.split("/"))
        if os.path.exists(path):
            print("kept %s (it exists)" % path)
        else:
            write(path, text)
    store_answers(root, answers, changed)  # TC-D32 (3): the answers are kept for the next run
    ignore_local_settings(root)  # TC-D34
    # TC-D28: the dq-design section goes once into the real instruction file; the other names link to it.
    instructions.sync(root, docs, installed, claude=claude, agents=agents, create_as=answers["instruction-file"])
    # TC-D20: install the skill stub for the agents named (never overwrites).
    for target in _tool_targets(root, argparse.Namespace(claude=claude, agents=agents, installed=installed)):
        dest, wrote = skill.install_stub(target, force=False, root=root)
        print(("wrote %s" if wrote else "kept %s (it exists)") % dest)
    if hooks:  # TC-D29: opt-in; the paths come from the project's settings, which may have been written before
        try:
            cfg = config.load(root)
        except config.ConfigError as e:
            print("error: %s" % e, file=sys.stderr)
            return 1  # TC-D32 (6): 2 means questions remain
        hooks_mod.install(root, cfg.docs, cfg.baseline)
    if answers["agent-hooks"] == initq.YES:  # TC-D55
        agent_hooks.install(root, names)
    print("the HTML pages get an icon from `[output] icon` in dq-design.toml (default %s/favicon.svg, .svg, .png or .ico, "
          "at most 16 KB); init writes none" % docs)  # OV-D58 (5)
    print("next: edit the README table and design.md, then run `python -m dq_design build --strict` and commit "
          "(`python -m dq_design --show-config` lists every setting)")
    return 0


def ignore_local_settings(root):
    """Adds dq-design.local.toml (MC-D8) to the project's .gitignore, unless git already ignores that name (TC-D34).

    The file is created when there is none; one line is appended and no other line is changed. A folder that is no git
    repository has no ignore rule for it, so the line is written there too."""
    name = config.LOCAL_NAME
    if (git.run_git(root, "check-ignore", "--", name) or "").strip():
        return
    path = os.path.join(root, ".gitignore")
    text = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
    if name in (line.strip() for line in text.splitlines()):  # a folder that is no repository is told so by no git
        return
    nl = "\r\n" if "\r\n" in text else "\n"
    if text and not text.endswith("\n"):
        text += nl
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text + name + nl)
    print("added %s to %s" % (name, path))


def _warn_leftover_skills(root, instruct=True):
    """Emit a stderr line for each leftover copy of the removed skill; an AI agent that calls is also told to delete it,
    unless `instruct` is False (TC-D42)."""
    tell_agent = instruct and agents_mod.calling_agent() is not None
    for msg in skill.format_leftover_skill_warnings(root, tell_agent=tell_agent):
        print(msg, file=sys.stderr)


def _tool_targets(root, args):
    """Skills folders for the installed agent tools, or forced by --claude / --agents; says so when none (TC-D20)."""
    targets = [t for _, t in skill.tool_targets(root, claude=args.claude, agents=args.agents,
                                                installed=getattr(args, "installed", None))]
    if not targets:
        print("no Claude Code, OpenCode, Antigravity or Pi found, so no skill stubs were installed; pass --claude "
              "(.claude/skills) or --agents (.agents/skills) to install anyway, or --target DIR")
    return targets


def _remember_implement_loaded(cfg, root, config_path=None, worktrees=False):
    """Set `implement=loaded` in the calling session's state, and `implement-worktrees=loaded` for the worktree guide
    or delete it for the plain one; does nothing without a session, and a failure never fails the guide (TC-D64 (6),
    TC-D66, TC-D69 (1))."""
    try:
        if cfg is None:
            cfg = config.load(root, config_path)
        layers = state_mod.find_layers(os.path.join(root, *cfg.docs.split("/")))
        if layers is not None:
            state_mod.set_value(layers, "implement", "loaded")
            if worktrees:
                state_mod.set_value(layers, "implement-worktrees", "loaded")
            else:
                state_mod.delete(layers, "implement-worktrees")
    except (OSError, config.ConfigError):
        pass


def run_skill(args):
    """Serve the bundled AI usage guide/references or install the skill stub (TC-D8, TC-D13, TC-D40)."""
    if args.root:
        root = os.path.abspath(args.root)
    else:
        top = git.run_git(os.getcwd(), "rev-parse", "--show-toplevel")
        if top and top.strip():
            root = os.path.abspath(top.strip())
        else:
            # TC-D15: fall back to walking up for dq-design.toml when git rev-parse fails.
            root = git.find_config_root(os.getcwd(), config.CONFIG_NAME) or os.getcwd()
    _warn_leftover_skills(root, instruct=args.action != "install-stub")  # TC-D42: every `skill` run
    if args.worktrees and not args.implement:
        print("error: --worktrees needs --implement", file=sys.stderr)
        return 2
    if args.action == "install-stub":
        # TC-D8, TC-D40: install the dq-design skill stub into target.
        # TC-D20: --target names one folder; otherwise the folders of the installed agent tools (or forced by flag).
        if args.target:
            targets = [args.target]
        else:
            targets = _tool_targets(root, args)
            if not targets:
                return 0
        for target in targets:
            dest, wrote = skill.install_stub(target, force=args.force, root=root)
            if wrote:
                print("wrote %s" % dest)
            else:
                print("kept %s (it exists; pass --force to overwrite)" % dest)
        return 0
    if args.section and not args.reference:
        print("error: --section needs --reference NAME", file=sys.stderr)
        return 2
    cfg = None
    if not args.no_config and (args.config or os.path.exists(os.path.join(root, config.CONFIG_NAME))):
        try:
            cfg = config.load(root, args.config)
        except config.ConfigError as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
    try:
        return _serve_skill(args, cfg, root)
    except skill.RenderError as e:  # TC-D79: a bundled text with a placeholder it cannot fill in
        print("error: %s" % e, file=sys.stderr)
        return 2


def _serve_skill(args, cfg, root):
    """The guide, the implement workflow or a reference, rendered with the settings of `cfg` (TC-D8, TC-D79)."""
    if args.references:
        for name in skill.list_references():  # TC-D74: each name, then its headings indented under it
            print(name)
            sys.stdout.write("".join("  " + line + "\n" for line in skill.format_headings(
                skill.render_reference(name, cfg, root)).splitlines()))
        return 0
    if args.reference:
        try:
            text = skill.render_reference(args.reference, cfg, root)
        except KeyError:
            print("error: unknown reference %r; available: %s"
                  % (args.reference, ", ".join(skill.list_references())), file=sys.stderr)
            return 2
        if args.section:  # TC-D74
            part = skill.reference_section(text, args.section)
            if part is None:
                print("error: --section %r matches no heading or more than one in %s; the headings are:"
                      % (args.section, skill.resolve_reference_name(args.reference)), file=sys.stderr)
                sys.stdout.write(skill.format_headings(text))
                return 2
            text = part
        sys.stdout.write(text)
        return 0
    if args.consolidate:  # TC-D134 (1): the same file as `--reference consolidating.md`
        sys.stdout.write(skill.render_reference("consolidating.md", cfg, root))
        return 0
    if args.implement:
        _remember_implement_loaded(cfg, root, args.config, worktrees=args.worktrees)  # TC-D64 (6), TC-D69 (1)
        sys.stdout.write(skill.render_implement(cfg=cfg, root=root, worktrees=args.worktrees))  # TC-D36, TC-D125
    else:
        sys.stdout.write(skill.render_guide(cfg=cfg, root=root, full=args.full))
    return 0


def run_worktree_setup(args):
    """Copy the git-ignored files a new worktree needs from the main checkout (TC-D50, TC-D58)."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        worktree_mod.setup(root, args.main, args.config, child=args.child)
    except (worktree_mod.SetupError, config.ConfigError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0


def run_notify(args):
    """Send a message to the [notify] URLs, now (TC-D52) or after a delay, cancel a delayed one (TC-D53), or skip the
    next end-of-turn hook notification (TC-D58).

    Exit 0 when the message was sent, was cancelled, was skipped or there is nowhere to send it, 1 when it could not be
    sent, 2 on a wrong command line or a bad settings file."""
    if args.skip_end:
        if any(v is not None for v in (args.summary, args.item_id, args.kind, args.delay, args.key, args.cancel)):
            problem = "--skip-end takes no message, --id, --kind, --delay, --key or --cancel"
        else:
            problem = None
    elif args.cancel is not None:
        if any(v is not None for v in (args.summary, args.item_id, args.kind, args.delay, args.key)):
            problem = "--cancel KEY takes no message, --id, --kind, --delay or --key"
        else:
            problem = None if args.cancel else "--cancel needs a key that is not empty"
    elif args.summary is None or not args.summary.strip():
        problem = "give the comment on what is needed, --cancel KEY or --skip-end"
    elif (args.delay is None) != (args.key is None):
        problem = "--delay and --key go together"
    else:
        problem = "--key needs a key that is not empty" if args.key == "" else None
    if problem:
        print("error: %s" % problem, file=sys.stderr)
        return 2
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        if args.skip_end:  # TC-D58 (1): needs no settings or configured URLs
            notify_mod.skip_end(root)
            print("next end-of-turn hook notification will be skipped")
            return 0
        if args.cancel is not None:  # needs no settings, so that a broken file does not leave a send waiting
            count = notify_mod.cancel(root, args.cancel)
            print("cancelled %d delayed send(s) of %s" % (count, args.cancel) if count
                  else "no delayed send of %s is waiting" % args.cancel)
            return 0
        try:
            cfg = config.load(root, args.config)
        except config.ConfigError as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
        urls = cfg.notify_urls
        if not urls:  # TC-D52: said, not an error, so that a workflow can always call it
            print("no URL in [notify] urls, so nothing was sent")
            return 0
        if args.delay is not None and not notify_mod.wait(root, args.key, args.delay):
            print("cancelled, so nothing was sent")
            return 0
        text = notify_mod.item_text(cfg, root, args.item_id) if args.item_id else ""  # TC-D103 (9)
        title, body = notify_mod.compose(cfg, root, args.summary, args.item_id or "", args.kind or "", text=text,
                                         name=args.name)
        problems = notify_mod.send(urls, title, body)
    except (notify_mod.NotifyError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    for line in problems:
        print("error: %s" % line, file=sys.stderr)
    print("sent to %d of %d URL(s)" % (len(urls) - len(problems), len(urls)))
    return 1 if problems else 0


def _snapshot_file(name):
    """The snapshot of the project the tool runs in (TC-D75): `name` as given, or the docs folder's file by default."""
    if name != measure_mod.SNAPSHOT_NAME:
        return name
    root = git.default_root()
    return measure_mod.snapshot_path(os.path.join(root, *config.load(root).docs.split("/")))


def run_measure(args):
    """Print the sizes of what an agent reads, or compare them with an earlier run (TC-D75). Writes no file.

    Exit 0 when it printed, 2 on a wrong command line or an unreadable `--compare` file."""
    root = getattr(args, "root", None)
    if root is not None and not os.path.isdir(root):
        print("error: %s is not a folder" % root, file=sys.stderr)
        return 2
    before = None
    if args.compare is not None:
        try:
            before = measure_mod.read_snapshot(_snapshot_file(args.compare))
        except (ValueError, OSError, SystemExit, config.ConfigError) as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
        if root is not None and args.compare == measure_mod.SNAPSHOT_NAME:
            print("error: the snapshot holds the sizes on the built-in fixture; name the file of an earlier run "
                  "(`measure --root %s --json`) to compare with" % root, file=sys.stderr)
            return 2
    try:
        after = measure_mod.collect(os.path.abspath(root) if root else None)
    except (OSError, RuntimeError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if args.measure_json:
        sys.stdout.write(measure_mod.render_snapshot(after))
    elif before is not None:
        sys.stdout.write(measure_mod.render_compare(before, after))
    else:
        sys.stdout.write(measure_mod.render_report(after))
    return 0


def run_archive(args):
    """`archive` (TC-D108, TC-D150): move the body of every superseded or replaced decision into its archive.md. Exit 0,
    or 2 on an error."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    grammar = Grammar(cfg, root)
    if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        print("error: %s/%s does not exist" % (cfg.docs, cfg.readme), file=sys.stderr)
        return 2
    return archive_move.run(grammar)


CONSOLIDATE_USAGE = ("usage: dq-design consolidate (--plan ID [ID ...] | --check-map ID [ID ...] | --finalize ID [ID ...]) "
                     "[--limit N | --all]\n  1. --plan: the set that goes together   2. --check-map: the clause map   "
                     "3. --finalize: repoint the citations")


def run_consolidate(args):
    """`consolidate` takes one parameter (TC-D152): `--plan <id>...` prints the set to consolidate together (TC-D153),
    `--check-map <new id>...` checks the clause map and edits nothing (TC-D154), `--finalize <new id>...` repoints the
    citations (TC-D110, TC-D133; exit 0 when nothing is outstanding, 1 when items remain). Exit 2 on an error, and with no
    parameter (or the old bare `consolidate <id>`), which prints the usage (TC-D152 (5))."""
    calls = [name for name in ("plan", "check_map", "finalize") if getattr(args, name)]
    if len(calls) != 1 or args.consolidate_id:
        print(CONSOLIDATE_USAGE, file=sys.stderr)
        print("error: give one of `--plan <id>...`, `--check-map <new id>...` or `--finalize <new id>...`; the bare "
              "`consolidate <id>` is gone (TC-D152)", file=sys.stderr)
        return 2
    if calls[0] != "finalize" and (args.limit is not None or args.all):
        print("error: --limit and --all go with --finalize", file=sys.stderr)
        return 2
    if args.limit is not None and args.limit < 1:
        print("error: --limit must be at least 1", file=sys.stderr)
        return 2
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    grammar = Grammar(cfg, root)
    if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        print("error: %s/%s does not exist" % (cfg.docs, cfg.readme), file=sys.stderr)
        return 2
    if args.plan:
        return consolidate_plan.run(grammar, args.plan)
    if args.check_map:
        return consolidate.check_map(grammar, args.check_map)
    return consolidate.finalize(grammar, args.finalize, limit=args.limit, show_all=args.all)


def run_claim(args):
    """`claim <id>` and `release <id>` (TC-D84): take an item through a git ref, or give it back.

    Exit 0 when it was done, 1 when someone else holds the item or the remote did not take the push, 2 on a wrong id or
    settings, and 2 with one line when `[claims] enabled` is false (TC-D84 (10))."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if not cfg.claims_enabled:
        print(CLAIMS_OFF_LINE)
        return 2
    ident = args.claim_id
    try:
        if args.command == "claim":
            grammar = Grammar(cfg, root)
            if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
                print("error: %s/%s does not exist" % (cfg.docs, cfg.readme), file=sys.stderr)
                return 2
            claims_mod.check_id(build(grammar, git_age=False), grammar, ident)
            line = claims_mod.claim(root, cfg, ident)
        else:
            if not claims_mod.ID.fullmatch(ident):
                raise claims_mod.ClaimError("%r is not an id" % ident, 2)
            line = claims_mod.release(root, cfg, ident, force=args.force)
    except claims_mod.ClaimError as e:
        print("error: %s" % e, file=sys.stderr)
        return e.code
    print(line)
    if args.command == "claim":  # TC-D127 (1): a claim or release run by hand is recorded too
        live_mod.record(root, cfg, [(ident, "started")], target=_session_target(root, cfg))
    else:
        live_mod.release_entry(root, cfg, ident)
    return 0


def _session_target(root, cfg):
    """The target of the run recorded in the calling session, or empty when there is no session or no run (TC-D127 (1))."""
    try:
        layers = state_mod.find_layers(Grammar(cfg, root).docs)
        return (state_mod.get(layers, workrun.TARGET) or "") if layers else ""
    except (OSError, ValueError):
        return ""


def run_live(args):
    """`live refresh` (TC-D127 (4)): drop the entries of the live file whose branch is merged into main or whose worktree is
    gone, for changes made outside the commands. Exit 0, 1 when the file cannot be written, 2 on settings that cannot be
    read or with `[live] enabled` false."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if not cfg.live_enabled:
        print("live status is switched off in %s ([live] enabled = false)" % config.CONFIG_NAME)
        return 2
    try:
        dropped = live_mod.refresh(root, cfg)
    except live_mod.LiveError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    print("dropped %d entr%s from %s%s" % (len(dropped), "y" if len(dropped) == 1 else "ies", live_mod.FILE,
                                           ": " + ", ".join(sorted(dropped)) if dropped else ""))
    return 0


def run_next_id(args):
    """`next-id <series>[:<count>]...` (TC-D112, TC-D126): print the next free numbers of the series, one id per line, and
    reserve them through git refs.

    Exit 0 with the ids alone on stdout, 1 when the remote cannot be read or pushed to or the reservation was refused too
    often, 2 on a bad series or settings, and 2 with one line when `[ids] enabled` is false."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if not cfg.ids_enabled:
        print(IDS_OFF_LINE)
        return 2
    grammar = Grammar(cfg, root)
    if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        print("error: %s/%s does not exist" % (cfg.docs, cfg.readme), file=sys.stderr)
        return 2
    try:
        specs = ids_mod.parse_specs(args.series)  # TC-D126 (1), (2): before the tree is built
        found = ids_mod.next_ids(root, cfg, build(grammar, git_age=False), specs)
    except ids_mod.IdError as e:
        for ident in getattr(e, "reserved", ()):  # TC-D126 (5): the ids taken before the failure
            print(ident)
        live_mod.record(root, cfg, [(i, "reserved") for i in getattr(e, "reserved", ())], target=_session_target(root, cfg))
        hint = ("; wait until the remote can be reached, or ask the user, and never number the record by looking at "
                "the tree (TC-D116)") if e.code == 1 else ""
        first, _, more = str(e).partition("\n")  # the hint goes on the first line, before what git printed
        print("error: %s%s%s" % (first, hint, "\n" + more if more else ""), file=sys.stderr)
        return e.code
    for ident in found:
        print(ident)
    live_mod.record(root, cfg, [(i, "reserved") for i in found], target=_session_target(root, cfg))  # TC-D127 (1)
    return 0


def _strict_build(root, config_path):
    """Run `build --strict` in this process and return (exit code, what it printed), for the checks of `start-work`."""
    argv = ["build", "--strict", "--root", root] + (["--config", config_path] if config_path else [])
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = main(argv)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return code, out.getvalue()


def run_start_work(args):
    """`start-work [<id>]` (TC-D97): start an implement run, or with no id check what returned and go on.

    Exit 0 with the status line and the next action, 1 when a check or a claim stops the run, and 2 on a wrong id, a
    wrong command line, settings that cannot be read or no session."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    grammar = Grammar(cfg, root)
    if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        print("error: %s/%s does not exist" % (cfg.docs, cfg.readme), file=sys.stderr)
        return 2
    layers = state_mod.find_layers(grammar.docs)
    if layers is None:
        print("error: no session identifier found: start-work needs an agent session (Claude Code, OpenCode or "
              "Antigravity) that sets one", file=sys.stderr)
        return 2
    if args.restart and not args.work_id:
        print("error: --restart needs an id", file=sys.stderr)
        return 2
    run = workrun.Run(root, cfg, grammar, layers, lambda: build(grammar, git_age=False),
                      lambda: _strict_build(root, args.config))
    try:
        if args.work_id:
            lines = workrun.start(run, args.work_id, args.commit, args.restart)
        else:
            lines = workrun.resume(run, args.commit)
    except workrun.WorkError as e:
        print("error: %s" % e, file=sys.stderr)
        return e.code
    except OSError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    for line in workrun.report_block(lines):
        print(line)
    return 0


def run_end_work(args):
    """`end-work [--abort]` (TC-D97 (5)): end the recorded run, list its commits and changes and send the finish
    notification.

    Exit 0 when the run ended (a notification that could not be sent is a warning), 1 while items remain, and 2 on a wrong
    command line, settings that cannot be read, no session or no run."""
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    grammar = Grammar(cfg, root)
    if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        print("error: %s/%s does not exist" % (cfg.docs, cfg.readme), file=sys.stderr)
        return 2
    layers = state_mod.find_layers(grammar.docs)
    if layers is None:
        print("error: no session identifier found: end-work needs an agent session (Claude Code, OpenCode or "
              "Antigravity) that sets one", file=sys.stderr)
        return 2
    run = workrun.Run(root, cfg, grammar, layers, lambda: build(grammar, git_age=False),
                      lambda: _strict_build(root, args.config))
    try:
        lines, finish = workrun.end(run, args.abort)
    except workrun.WorkError as e:
        print("error: %s" % e, file=sys.stderr)
        return e.code
    except OSError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    urls = cfg.notify_urls
    if urls:
        try:
            title, body = notify_mod.compose(cfg, root, finish.comment, finish.target, finish.kind, finish.word,
                                             finish.text)
            problems = notify_mod.send(urls, title, body)
        except (notify_mod.NotifyError, OSError) as e:
            problems = [str(e)]
        for line in problems:
            print("warning: finish notification: %s" % line, file=sys.stderr)
    return 0


def _update_sizes(path, grammar, allow_new):
    """Rewrite the size snapshot from the fixture (TC-D75 (1), TC-D86 (2)); a size above the snapshot is written and
    printed as a warning, never refused, and --allow-new does nothing for the sizes. Returns an exit code, 0 when it is
    written."""
    try:
        old = measure_mod.read_snapshot(path)
        new = measure_mod.collect()
    except (ValueError, OSError, RuntimeError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    for name in measure_mod.growth(old, new):
        print("warning: %s grew to %d bytes, the snapshot had %d" % (name, new[name], old[name]), file=sys.stderr)
    measure_mod.write_snapshot(path, new)
    print("sizes: %d outputs in %s (%d bytes in all, was %d)" % (len(new), grammar.rel(path), sum(new.values()),
                                                             sum(old.values())))
    return 0


def run_state(args):
    """Get, set or delete one key of the calling session's state (TC-D64, TC-D66).

    Exit 0 when a value was printed, set or deleted, 1 when a get found no value or a delete-if-equal did not match, 2 on
    a wrong command line, a bad settings file or no session identifier."""
    if not STATE_KEY.fullmatch(args.key):
        print("error: a key may only hold lower-case letters, digits, '.', '_' and '-' (got %r)" % args.key,
              file=sys.stderr)
        return 2
    if args.value is not None and ("\n" in args.value or "\r" in args.value):
        print("error: a value is one line", file=sys.stderr)
        return 2
    root = os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    layers = state_mod.find_layers(os.path.join(root, *cfg.docs.split("/")), scope=args.scope,
                                   parent_session=args.parent_session)
    if layers is None:  # TC-D64 (5): never fall back to the working directory
        print("error: no session identifier found: state needs an agent session (Claude Code, OpenCode or Antigravity) "
              "that sets one", file=sys.stderr)
        return 2
    try:
        if args.delete:
            if args.value is not None and state_mod.get(layers, args.key) != args.value:
                return 1
            state_mod.delete(layers, args.key)
            return 0
        if args.value is not None:
            state_mod.set_value(layers, args.key, args.value)
            return 0
    except OSError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    found = state_mod.get(layers, args.key)
    if found is None:
        return 1
    print(found)
    return 0


def _ai_context(args, grammar):
    """What `ready --ai` reads from the calling session's state for the subagent nudge (OV-D45, TC-D69), or None when
    there is no session or the state cannot be read: a failure here never fails `ready`."""
    try:
        if not grammar.docs:
            return None
        layers = state_mod.find_layers(grammar.docs, scope=args.scope, parent_session=args.parent_session)
        if layers is None:
            return None
        return {
            "agent": agents_mod.calling_agent(),
            "implement": state_mod.get(layers, "implement") == "loaded",
            "worktrees": state_mod.get(layers, "implement-worktrees") == "loaded",
            "subagent": state_mod.in_subagent(layers),
            "implementing": [v for v in (state_mod.get(layers, "implementing-change"),
                                         state_mod.get(layers, "implementing-goal")) if v],
        }
    except OSError:
        return None


def run_ready(args, model, grammar):
    """Run the read-only ready-work query and print formatted output to stdout (TC-D10, TC-D16, TC-D2)."""
    modes = [
        name for name, flag in (
            ("ready", args.ready_only),
            ("blocked", args.blocked),
            ("waiting", args.waiting),
            ("next", args.next_one),
            ("order", args.order),
            ("tracks", args.tracks),
        ) if flag
    ]
    if len(modes) > 1:
        print("error: choose at most one of --ready, --blocked, --waiting, --next, --order, --tracks", file=sys.stderr)
        return 2
    if args.all_items and args.limit is not None:
        print("error: --all cannot be combined with --limit", file=sys.stderr)
        return 2
    mode = modes[0] if modes else "combined"
    as_json = args.ready_json
    view = None
    if grammar.cfg.claims_enabled and not args.no_claims:  # TC-D84 (5): one read, unless --no-claims; none when switched off
        view = claims_mod.read_view(grammar.repo, grammar.cfg, model, grammar)
    fmt_count = sum(bool(x) for x in (as_json, args.ids, args.field))
    if fmt_count > 1:
        print("error: choose at most one of --json, --ids, --field", file=sys.stderr)
        return 2
    try:
        result = ready_model.query(
            model,
            grammar,
            mode=mode,
            layer=args.layer,
            subsystem=args.subsystem,
            kind=args.kind,
            status=args.status,
            target=args.target,
            limit=args.limit,
            worktrees=args.worktrees,
            since=args.since,
            stale_days=args.stale_days,
            claims=view,
            ai=args.ai,
        )
        with timing.span("render ready"):
            if as_json:
                sys.stdout.write(ready_out.render_json(result, ai=args.ai))
            elif args.ids or args.field:
                # stdout holds only the ids or the values; the note that the claims were not read goes to stderr
                for line in ready_out.claim_lines(result)[:1] if view is not None and view.error else ():
                    print(line, file=sys.stderr)
                sys.stdout.write(ready_out.render_ids(result) if args.ids else ready_out.render_field(result, args.field))
            else:
                sys.stdout.write(ready_out.render_text(
                    result, explain=args.explain, ai=args.ai, all_items=args.all_items,
                    ai_context=_ai_context(args, grammar) if args.ai else None))
    except ready_model.QueryError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0


def run_show(args, model, grammar):
    """Print the definition of each id (TC-D77). Exit 1 when an id is not defined; the others still print."""
    records, missing = show_model.show(args.show_ids, model, grammar, follow=not args.no_follow,
                                         history=args.history, rationale=args.rationale)
    if args.show_json:
        sys.stdout.write(show_model.render_json(records, missing, brief_form=args.brief))
    else:
        sys.stdout.write(show_model.render_text(records, brief_form=args.brief))
    for ident in missing:
        print("error: %s is not defined in any file" % ident, file=sys.stderr)
    return 1 if missing else 0


def run_list(args, model, grammar):
    """Print one line per record (TC-D119): read-only, through the model. Exit 2 for a subsystem the README does not name."""
    if args.subsystem is not None and args.subsystem not in listing_model.known_subsystems(model):
        print("error: %s is not a prefix or a layer letter of the README (or `project`)" % args.subsystem,
              file=sys.stderr)
        return 2
    recs = listing_model.records(model, grammar, kind=args.kind, subsystem=args.subsystem, status=args.status,
                                 history=args.history)
    if args.list_json:
        sys.stdout.write(listing_model.render_json(recs))
    elif args.kind is None and args.subsystem is None and not args.all:
        sys.stdout.write(listing_model.render_counts(recs))
    else:
        sys.stdout.write(listing_model.render_lines(recs))
    return 0


def run_search(args, model, grammar):
    """Print the records that match the terms (TC-D120): read-only, through the model. Exit 2 for an unknown subsystem,
    an empty term or a limit below 1."""
    if args.subsystem is not None and args.subsystem not in listing_model.known_subsystems(model):
        print("error: %s is not a prefix or a layer letter of the README (or `project`)" % args.subsystem,
              file=sys.stderr)
        return 2
    if any(not t.strip() for t in args.terms):
        print("error: a search term cannot be empty", file=sys.stderr)
        return 2
    if args.limit < 1:
        print("error: --limit must be at least 1", file=sys.stderr)
        return 2
    hits = searching_model.search(model, grammar, [t.strip() for t in args.terms], word=args.word,
                                  findings=args.findings, kind=args.kind, subsystem=args.subsystem,
                                  status=args.status, history=args.history)
    shown = hits[:args.limit]
    if args.search_json:
        sys.stdout.write(searching_model.render_json(shown))
    else:
        sys.stdout.write(searching_model.render_lines(shown, len(hits)))
    return 0


def seconds(text):
    """The value of --delay: a number of seconds, not negative."""
    try:
        value = float(text)
    except ValueError:
        value = -1.0
    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError("%r is not a number of seconds, 0 or more" % text)
    return value


def add_option(p, name, top, claims=True):
    """One option of the command line. For options also on the top-level parser, a command's own parser defaults to
    SUPPRESS so it does not overwrite what was given before the command (`--root X check`). With `claims` false (the
    project switched them off, TC-D84 (10)) the help does not describe the claim options."""
    shared = name in COMMAND_OPTIONS[None] or name == "target"

    def d(value):
        return value if (top or not shared) else argparse.SUPPRESS
    if name == "root":
        p.add_argument("--root", metavar="DIR", default=d(None),
                       help="the project root (default: the git top level of the current directory)")
    elif name == "config":
        p.add_argument("--config", metavar="PATH", default=d(None),
                       help="the settings file (default: dq-design.toml in the root; the defaults without one)")
    elif name == "show-config":
        p.add_argument("--show-config", action="store_true", default=d(False),
                       help="print the effective settings as a dq-design.toml and exit")
    elif name == "name":
        p.add_argument("--name", metavar="NAME", default=d(None),
                       help="the project name in the titles (default: [project] name, else the name of the root folder)")
    elif name == "output":
        p.add_argument("-o", "--output", default=d(None), metavar="PATH",
                       help="the HTML page (default [output] html, target/design-overview.html)")
    elif name == "site":  # OV-D52
        p.add_argument("--site", metavar="DIR", default=d(None),
                       help="write only the HTML pages, as one self-contained folder a static host serves (index.html, "
                            "the deferred pages, the copies folder, .nojekyll); nothing outside DIR is written and "
                            "any other file in DIR is removed")
    elif name == "markdown":
        p.add_argument("--markdown", nargs="?", const=DEFAULT, metavar="PATH", default=d(None),
                       help="deprecated, no longer needed: build always writes the Markdown (TC-D60); a PATH still "
                            "names where STATUS.md goes (default [output] markdown, STATUS.md in the docs folder)")
    elif name == "json":
        p.add_argument("--json", nargs="?", const=DEFAULT, metavar="PATH", default=d(None),
                       help="also write JSON (default [output] json, target/design-overview.json)")
    elif name == "strict":
        p.add_argument("--strict", action="store_true", default=d(False), help="exit 1 if any problem was found")
    elif name == "verbose":
        p.add_argument("--verbose", action="store_true", default=d(False),
                       help="list every file written (the default prints one line with the count)")
    elif name == "stale-days":
        p.add_argument("--stale-days", type=int, default=d(None),
                       help="flag a change or a waiting item older than this many days (default [project] stale_days, 14)")
    elif name == "baseline":
        p.add_argument("--baseline", default=d(None), metavar="PATH",
                       help="the ratchet: findings recorded here are tolerated, a new one fails --strict, and so does a "
                            "recorded one that is gone. A missing file is an empty baseline "
                            "(default [output] baseline, design-baseline.txt in the docs folder)")
    elif name == "allow-new":
        p.add_argument("--allow-new", action="store_true", default=d(False),
                       help="with `baseline update`: accept findings that are not in the baseline yet")
    elif name == "target":
        p.add_argument("--target", metavar="ID", default=d(None),
                       help="limit only the final `Next:` line to a change, implementation item, decision or question and what it "
                            "depends on; the checks, the findings and the exit status still cover everything")
    elif name == "claims":  # TC-D84 (6): the only way `check` and `build` touch the network
        p.add_argument("--claims", action="store_true", default=False,
                       help=("also read the claims from the remote and report the stale ones (claim-stale) and the ones "
                             "on finished items (claim-finished); without it no network call is made")
                       if claims else argparse.SUPPRESS)


HISTORY_HELP = ("print the whole text of a superseded or replaced decision, read from archive.md when it is archived (by default "
                "it prints as its first line only)")


def add_ready_options(p, top, claims=True):
    """Read-only ready-work query modes, filters, AI guidance and output formats (TC-D10, TC-D16, TC-D59). With `claims`
    false the help does not describe `--no-claims`, which is still accepted and does nothing (TC-D84 (10))."""
    def d(value):
        return value if top else argparse.SUPPRESS
    p.add_argument("--ready", action="store_true", dest="ready_only", default=d(False),
                   help="show only ready items (the default with no mode flag is the combined view)")
    p.add_argument("--blocked", action="store_true", default=d(False),
                   help="show blocked items and their blocking entries with kind and live state")
    p.add_argument("--waiting", action="store_true", default=d(False),
                   help="show items waiting on a person (approve, answer, review, close)")
    p.add_argument("--next", action="store_true", dest="next_one", default=d(False),
                   help="show only the single highest-ranked ready-to-start item")
    p.add_argument("--order", action="store_true", default=d(False),
                   help="group unfinished work by dependency wave (wave 0 ready now, wave 1 next, ...)")
    p.add_argument("--tracks", action="store_true", default=d(False),
                   help="group ready work by subsystem")
    p.add_argument("--ai", action="store_true", default=d(False),
                   help="include an AI guidance header and next-step summary (top-level 'ai' key in --json)")
    p.add_argument("--explain", action="store_true", default=d(False),
                   help="print full derivation (blockers, refinement preconditions, wave, score, unblocks)")
    p.add_argument("--worktrees", action="store_true", default=d(False),
                   help="show checkout branch/worktree and mark implementation items in progress in sibling worktrees")
    p.add_argument("--since", metavar="REF", default=d(None),
                   help="include readiness and status delta since a git ref or date")
    p.add_argument("--layer", metavar="LETTER", default=d(None),
                   help="filter by layer letter (e.g. M, C, O, T)")
    p.add_argument("--subsystem", metavar="PREFIX", default=d(None),
                   help="filter by subsystem prefix (e.g. MI, OV)")
    p.add_argument("--kind", metavar="KIND", default=d(None),
                   help="filter by kind (decision, question, research, implementation, change, goal)")
    p.add_argument("--status", metavar="STATUS", default=d(None),
                   help="filter by status or stage (todo, in-progress, blocked, ready-to-start, ready-to-refine, ...)")
    p.add_argument("--target", metavar="ID", default=d(None),
                   help="scope to the upstream subtree of an implementation item, decision, or change (shows Spawned: progress)")
    p.add_argument("--ids", action="store_true", default=d(False),
                   help="print one id per line")
    p.add_argument("--json", action="store_true", dest="ready_json", default=d(False),
                   help="print versioned query JSON to stdout")
    p.add_argument("--field", metavar="NAME", default=d(None),
                   help="print one field value per item (id, kind, status, stage, title, reason, wave, score, where, ...)")
    p.add_argument("--limit", type=int, metavar="N", default=d(None),
                   help="cap the number of items returned (per section in the combined view)")
    p.add_argument("--all", action="store_true", dest="all_items", default=d(False),
                   help="show every item of every section in the combined view (no default row budgets)")
    p.add_argument("--scope", metavar="NAME", default=d(None),
                   help="a subagent's layer of the session's state, as for `state` (tells --ai the caller is a subagent)")
    p.add_argument("--parent-session", metavar="ID", default=d(None),
                   help="OpenCode subagent: the parent's session id, as for `state`")
    p.add_argument("--history", action="store_true", default=d(False), help=HISTORY_HELP)  # TC-D107
    p.add_argument("--no-claims", action="store_true", default=d(False),
                   help=("do not read the claims from the remote (no network call, nothing marked as held)")
                   if claims else argparse.SUPPRESS)  # TC-D84 (5)


CLAIMS_OFF_LINE = "claims are switched off in %s ([claims] enabled = false)" % config.CONFIG_NAME  # TC-D84 (10)
IDS_OFF_LINE = "next-id is switched off in %s ([ids] enabled = false)" % config.CONFIG_NAME  # TC-D112 (5)
CLAIM_COMMANDS = ("claim", "release")  # TC-D84 (1): left out of the command list when claims are switched off


SCOPE_COMMANDS = ("state", "ready")  # TC-D98 (2): the commands that read --scope and --parent-session


def add_ignored_scope_options(p):
    """TC-D98: a command that does not use state still accepts --scope and --parent-session, ignores them (no warning,
    no effect on output or exit code) and hides them from its help."""
    p.add_argument("--scope", metavar="NAME", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    p.add_argument("--parent-session", metavar="ID", default=argparse.SUPPRESS, help=argparse.SUPPRESS)


def build_parser(claims=True, ids=True):
    """The command line. With `claims` false (`[claims] enabled = false`, TC-D84 (10)) the help names no claim command and
    describes no claim option; the commands and options are still accepted, and say that claims are switched off."""
    description = __doc__.split("\n")[0]
    if not claims:
        description = description.replace(", claim, release", "")
    ap = argparse.ArgumentParser(
        prog="dq-design",
        usage="%(prog)s [shared options] <command> [options]",  # TC-D62
        description=description,
        epilog="Without a command, `ready` runs (read-only). Run `%(prog)s <command> --help` for a command's options.")
    ap.add_argument("-V", "--version", action="version", version="dq-design %s" % package_version())  # TC-D9
    for name in COMMAND_OPTIONS[None]:
        add_option(ap, name, True, claims)
    add_ready_options(ap, True, claims)  # TC-D59: default command is `ready`
    # TC-D62: still accepted before the command, but the top-level help shows only the shared options.
    for action in ap._actions:
        if action.dest not in TOP_LEVEL_HELP_DESTS and action.option_strings:
            action.help = argparse.SUPPRESS
    listed = [c for c in COMMANDS if (claims or c not in CLAIM_COMMANDS) and (ids or c != "next-id")]
    sub = ap.add_subparsers(dest="command", metavar="{%s}" % ",".join(listed))
    for command, text in COMMANDS.items():
        if command == "next-id" and not ids:  # TC-D112 (5): no text about it; still accepted, and says it is off
            p = sub.add_parser(command, description="switched off in %s" % config.CONFIG_NAME)
        elif command in CLAIM_COMMANDS and not claims:
            # Not in the list (an argparse choice with no `help` is not listed), and no text about claiming.
            p = sub.add_parser(command, description="switched off in %s" % config.CONFIG_NAME)
        else:
            p = sub.add_parser(command, help=text, description=text)
        for name in COMMAND_OPTIONS.get(command, ("root",) if command == "init" else ("root", "name")):
            add_option(p, name, False, claims)
        if command not in SCOPE_COMMANDS:
            add_ignored_scope_options(p)
        if command == "baseline":
            p.add_argument("action", choices=["update"], help="update: rewrite the baseline file")
        if command == "init":
            add_init_options(p)
        if command == "worktree-setup":
            p.add_argument("main", nargs="?", metavar="MAIN",
                           help="the project root in the main checkout (default: from git's list of worktrees)")
            p.add_argument("--child", action="store_true",
                           help="accepted and does nothing (a plain worktree-setup; kept for older task texts)")
        if command == "consolidate":
            p.add_argument("consolidate_id", nargs="*", metavar="ID", help=argparse.SUPPRESS)  # the bare form: usage, exit 2
            p.add_argument("--plan", nargs="+", metavar="ID", default=None,
                           help="call 1: print the set of decisions that must be consolidated together with the "
                                "decisions named, and the instruction (TC-D153); writes nothing")
            p.add_argument("--check-map", dest="check_map", nargs="+", metavar="ID", default=None,
                           help="call 2: check the clause map of the new decision and its parts (a head and every part "
                                "that says `part of` it; proposed or approved); edits nothing, exit 0 when complete "
                                "(TC-D152, TC-D154)")
            p.add_argument("--finalize", nargs="+", metavar="ID", default=None,
                           help="call 3: repoint the citations of the decisions that the approved head supersedes, by "
                                "the clause map, and list the outstanding work; refuses an unapproved decision, no "
                                "`supersedes` clause, a failing map and a group that lacks a part (TC-D152 (3))")
            batch = p.add_mutually_exclusive_group()
            batch.add_argument("--limit", type=int, metavar="N", default=None,
                               help="show N outstanding items (default: [consolidate] batch, 5; TC-D133)")
            batch.add_argument("--all", action="store_true", help="show every outstanding item")
        if command in CLAIM_COMMANDS:
            p.add_argument("claim_id", metavar="ID", help="the id: an implementation item, a change, a research topic "
                           "or a goal" + (" that is not finished" if command == "claim" else ""))
        if command == "next-id":
            p.add_argument("series", nargs="+", metavar="SERIES[:COUNT]",
                           help="a series: an id prefix and a kind letter, such as TC-D (a decision of the subsystem TC), "
                                "TC-I (an implementation item), P-C (a change) or P-G (a goal), with an optional count (TC-D:3, default 1); "
                                "give every series of a change in one call (at most 100 numbers in all)")
        if command == "live":
            p.add_argument("action", choices=["refresh"], help="refresh: drop the entries whose branch is merged into main "
                                                              "or whose worktree is gone")
        if command == "release":
            p.add_argument("--force", action="store_true",
                           help="release a claim that another holder took (also how a stale claim is reclaimed)")
        if command == "start-work":
            p.add_argument("work_id", nargs="?", metavar="ID",
                           help="a goal, change, implementation item or research topic that is not finished; without "
                                "it the recorded run goes on")
            p.add_argument("--commit", choices=list(workrun.COMMIT_ANSWERS),
                           help="the user's answer to whether to commit after each implementation item, recorded for the run; with "
                                "[work] commit_per_implementation_item on the run starts with yes, and --commit no wins")
            p.add_argument("--restart", action="store_true",
                           help="with an id: clear the run that is recorded and start this one")
        if command == "end-work":
            p.add_argument("--abort", action="store_true",
                           help="end a run that stopped early: do not refuse while implementation items remain")
        if command == "notify":
            add_notify_options(p)
        if command == "state":
            add_state_options(p)
        if command == "measure":
            add_measure_options(p)
        if command == "skill":
            p.add_argument("action", nargs="?", choices=["get", "install-stub"], default="get",
                           help="get (default): print the guide; install-stub: write the SKILL.md stub")
            p.add_argument("--references", action="store_true",
                           help="list the bundled reference document names and exit")
            p.add_argument("--reference", metavar="NAME",
                           help="print one bundled reference document (e.g. conventions.md)")
            p.add_argument("--section", metavar="HEADING",
                           help="with --reference: print only the section whose heading starts with HEADING")
            p.add_argument("--full", action="store_true",
                           help="print the guide followed by every bundled reference")
            p.add_argument("--implement", action="store_true",
                           help="print the workflow for implementing a change or a goal")
            p.add_argument("--consolidate", action="store_true",
                           help="print the procedure for consolidating decisions (the reference consolidating.md)")
            p.add_argument("--worktrees", action="store_true",
                           help="with --implement: the variant that implements each implementation item in a child git worktree")
            p.add_argument("--no-config", action="store_true",
                           help="omit the effective project settings header")
            p.add_argument("--target", metavar="DIR",
                           help="for install-stub: skills directory to write dq-design/SKILL.md into "
                                "(default: the folders of the installed agent tools, see --claude and --agents)")
            p.add_argument("--force", action="store_true",
                           help="for install-stub: overwrite existing SKILL.md files")
            add_tool_flags(p)
        if command == "ready":
            add_ready_options(p, False, claims)
        if command == "list":
            p.add_argument("--kind", type=listing_model.kind_arg, choices=listing_model.KINDS, help="only this kind of record")
            p.add_argument("--subsystem", metavar="XX", help="only the records of this subsystem prefix (a change at "
                           "a layer or at the project: the layer letter or `project`)")
            p.add_argument("--status", metavar="WORD", help="only the records with this status word")
            p.add_argument("--all", action="store_true",
                           help="with no --kind and no --subsystem: print every record instead of the counts")
            p.add_argument("--history", action="store_true", default=False,
                           help="also list the superseded, replaced and dropped records, which are left out otherwise")
            p.add_argument("--json", action="store_true", dest="list_json",
                           help="print a flat JSON list (id, kind, subsystem, status, summary) of the records the "
                                "filters select, whatever the filters")
        if command == "search":
            p.add_argument("terms", nargs="+", metavar="TERM",
                           help="a case-insensitive substring (quote a phrase); several terms match any of them; an "
                                "id such as TC-D10 matches as a whole token")
            p.add_argument("--word", action="store_true", help="match the terms as whole words")
            p.add_argument("--kind", type=listing_model.kind_arg, choices=listing_model.KINDS, help="only this kind of record")
            p.add_argument("--subsystem", metavar="XX", help="only the records of this subsystem prefix (a change at "
                           "a layer or at the project: the layer letter or `project`)")
            p.add_argument("--status", metavar="WORD", help="only the records with this status word")
            p.add_argument("--history", action="store_true", default=False,
                           help="also search the superseded, replaced and dropped records, which are left out otherwise")
            p.add_argument("--findings", action="store_true",
                           help="also search the findings files of the research topics")
            p.add_argument("--limit", type=int, default=searching_model.DEFAULT_LIMIT, metavar="N",
                           help="the number of hits to print (default %d)" % searching_model.DEFAULT_LIMIT)
            p.add_argument("--json", action="store_true", dest="search_json",
                           help="print a flat JSON list (id, kind, subsystem, status, file, line, end_line, match)")
        if command == "show":
            p.add_argument("show_ids", nargs="+", metavar="ID", help="the ids to print (decision, question, research topic, "
                           "implementation item, change or goal)")
            p.add_argument("--brief", action="store_true",
                           help="print only the header, the heading and the first paragraph of each id")
            p.add_argument("--no-follow", action="store_true",
                           help="print only the ids asked for (by default an implementation item also prints the decisions it covers, "
                                "and a decision the decisions that replace or change it)")
            p.add_argument("--json", action="store_true", dest="show_json", help="print JSON instead of text")
            p.add_argument("--history", action="store_true", default=False, help=HISTORY_HELP)
            p.add_argument("--rationale", action="store_true", default=False,
                           help="also print the rationale file of a decision that has one (TC-D117); without it only "
                                "a `Rationale: <path>` line follows the decision")
    return ap


def _use_utf8_output():
    """TC-D19: write UTF-8 to stdout and stderr, whatever the platform's console code page."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8")


def add_tool_flags(p):
    """--claude and --agents force the .claude/skills and .agents/skills installs (TC-D20)."""
    p.add_argument("--claude", action="store_true",
                   help="install the skill stub into <root>/.claude/skills even if Claude Code is not found")
    p.add_argument("--agents", action="store_true",
                   help="install the skill stub into <root>/.agents/skills even if OpenCode, Antigravity or Pi is not found")


def add_notify_options(p):
    """The message of `notify` (TC-D52) and its delay and cancel (TC-D53)."""
    p.add_argument("summary", nargs="?", metavar="COMMENT",
                   help="a short comment on what is needed, sent as markdown below the item text; it goes through a "
                        "third-party service, so never code or file contents")
    p.add_argument("--id", dest="item_id", metavar="ID",
                   help="the id the message is about; it is shown on the first line, with the item's own text as a quote")
    p.add_argument("--kind", choices=notify_mod.KINDS, metavar="KIND",
                   help="the event of the message, which puts its glyph on the first line: %s" % ", ".join(notify_mod.KINDS))
    p.add_argument("--delay", type=seconds, metavar="SECONDS",
                   help="wait this long in this process, then send, unless --cancel comes first; needs --key")
    p.add_argument("--key", metavar="KEY", help="the name under which a delayed send can be cancelled")
    p.add_argument("--cancel", metavar="KEY", help="cancel the delayed sends of this project that wait under KEY")
    p.add_argument("--skip-end", action="store_true",
                   help="suppress the next end-of-turn agent hook notification for this project")


def add_measure_options(p):
    """The options of `measure` (TC-D75)."""
    p.add_argument("--root", metavar="DIR", default=argparse.SUPPRESS,
                   help="measure a copy of this repository instead of the built-in fixture (nothing is written in it)")
    p.add_argument("--compare", nargs="?", const=measure_mod.SNAPSHOT_NAME, metavar="BEFORE",
                   help="print the sizes before (a file written by `measure --json`; by default the project's "
                        "%s, which holds the fixture's sizes) and after, and the saving" % measure_mod.SNAPSHOT_NAME)
    p.add_argument("--json", action="store_true", dest="measure_json",
                   help="print the sizes as the JSON of the snapshot, to keep for a later --compare")


def add_state_options(p):
    """The key, value and layer options of `state` (TC-D64, TC-D66)."""
    p.add_argument("key", metavar="KEY", help="the key: lower-case letters, digits, '.', '_' and '-'")
    p.add_argument("value", nargs="?", metavar="VALUE",
                   help="one line: set the key to it (with --delete: delete only when the key equals it); "
                        "without it the key is printed (exit 1 when missing or deleted)")
    p.add_argument("--delete", action="store_true", help="delete the key")
    p.add_argument("--scope", metavar="NAME",
                   help="a subagent layer of this session: sets and deletes stay in it, gets also see the session's layer")
    p.add_argument("--parent-session", metavar="ID",
                   help="OpenCode subagent: the parent's session id, whose layer sits below this session's")


def add_init_options(p):
    """The options of `init`: one per question of `initq.QUESTIONS` (TC-D32), then the flags that are not answers."""
    for q in initq.QUESTIONS:
        by = initq.BY_ID[q.id]
        text = "%s Default: %s." % (by.ask, "the detected agents, else none" if q.id == "install-for" else
                                    "the name of the root folder" if q.id == "name" else "see the prompt")
        if q.id in initq.FLAGS:
            p.add_argument("--" + q.id, action=argparse.BooleanOptionalAction, default=argparse.SUPPRESS, dest=q.dest,
                           help="%s Answer with --%s or --no-%s (%s)" % (q.ask, q.id, q.id, initq.FLAGS[q.id]))
        else:
            p.add_argument(q.option, dest=q.dest, metavar=q.metavar, default=argparse.SUPPRESS, help=text)
    add_tool_flags(p)
    p.add_argument("--yes", action="store_true", default=argparse.SUPPRESS,
                   help="take the default for every question not answered, so init writes at once instead of asking")
    p.add_argument("--force-human", action="store_true", default=argparse.SUPPRESS,
                   help="write even though no AI agent started init (for a person, a script, CI or the tests); without "
                        "it a caller that is not an agent gets the full command to run instead")
    p.add_argument("--json", action="store_true", dest="init_json", default=argparse.SUPPRESS,
                   help="print the open questions as JSON instead of text")
    p.add_argument("--done", action="append", dest="init_done", metavar="MIGRATION-STEP-ID", default=argparse.SUPPRESS,
                   help="on an existing project: record that the Migration Step with this id is done; only for a step "
                        "that has no check (TC-D144 (3))")
    p.add_argument("--ci", choices=ci_workflow.ENGINES, default=argparse.SUPPRESS,
                   help="instead of the project, write the CI workflow that checks the design and builds the site "
                        "(%s) and nothing else (TC-D92)" % ci_workflow.WORKFLOW_PATH)
    p.add_argument("--public", action="store_true", default=argparse.SUPPRESS,
                   help="with --ci: the workflow also deploys the site to GitHub Pages from the default branch")
    p.add_argument("--force", action="store_true", default=argparse.SUPPRESS,
                   help="with --ci: overwrite an existing workflow file")
    p.add_argument("--from-source", action="store_true", default=argparse.SUPPRESS,
                   help="with --ci: install the checkout (pip install .) instead of a tagged git dependency; only for the "
                        "dq-design repository itself (TC-D96)")


def run_init(args):
    """One turn of the init loop: ask while an answer is missing, write the project when none is (TC-D32).

    A project that already has a dq-design.toml supplies the answers it holds; the command line overrides them.
    Exit 0 when the work is done, 1 on an error, 2 while questions remain."""
    root = os.path.abspath(args.root if args.root else os.getcwd())
    if getattr(args, "ci", None):  # TC-D92: a mode of its own, no questions and no project files
        code, message = ci_workflow.write(root, public=getattr(args, "public", False), force=getattr(args, "force", False),
                                          from_source=getattr(args, "from_source", False))
        print(message, file=sys.stderr if code else sys.stdout)
        return code
    for flag in ("public", "force", "from_source"):
        if getattr(args, flag, False):
            print("error: --%s needs --ci" % flag.replace("_", "-"), file=sys.stderr)
            return 1
    done_request = getattr(args, "init_done", None) or []
    known = {}
    if os.path.exists(os.path.join(root, config.CONFIG_NAME)):
        try:
            lenient, problems = config.load_lenient(root)
        except config.ConfigSyntaxError as e:  # TC-D144 (4): a syntax error stops init
            print("error: %s" % e, file=sys.stderr)
            return 2
        except config.ConfigError as e:
            print("error: %s" % e, file=sys.stderr)
            return 1
        if os.path.isfile(os.path.join(root, *lenient.docs.split("/"), lenient.readme)):  # TC-D144 (1): a design tree
            try:
                current = project_state.read(root)
                behind = (not current.present or current.target is not None
                          or not project_state.is_release(current.version) or current.version != package_version())
            except project_state.StateError:
                behind = True
            # A project already at the running version has nothing to migrate: init then keeps its earlier job, the
            # questions of the new answers and the files that are missing (TC-D32, TC-D33).
            if behind or done_request:
                return run_migrate_project(root, lenient, problems, done_request)
        try:
            known = initq.known_answers(root, config.load(root))
        except config.ConfigError as e:
            print("error: %s" % e, file=sys.stderr)
            return 1
    if done_request:
        print("error: --done needs a project that already has a design tree", file=sys.stderr)
        return 1
    ctx = initq.Context(root)
    turn = initq.read_turn(args, ctx, yes=getattr(args, "yes", False), known=known)
    # TC-D31: only an AI agent writes. Any other caller still goes through the whole loop, then gets the command to run.
    human = not getattr(args, "force_human", False) and agents_mod.calling_agent() is None
    if not turn.done:
        sys.stdout.write(initq.render_json(turn) if getattr(args, "init_json", False)
                         else initq.render_text(turn, human=human))
        return 2
    if human:
        print(initq.NOT_AN_AGENT, file=sys.stderr)
        sys.stdout.write(initq.render_command(turn, root, claude=args.claude, agents=args.agents))
        return 1
    code = init_project(root, turn.answers, claude=args.claude, agents=args.agents, changed=turn.changed)
    if code == 0:  # TC-D144 (1): a new project is at the running version
        project_state.write(root, project_state.ProjectState(version=package_version(), present=True))
    return code


def run_migrate_project(root, cfg, problems, done_request):
    """`init` on a project that has a design tree (TC-D144 (2)): the pending Migration Steps, then `check`.

    Exit 0 with every step clean, 1 otherwise. The state file is updated before `check` runs, and `check` never changes
    the exit code."""
    try:
        state, state_error = project_state.read(root), None
    except project_state.StateError as e:
        state, state_error = project_state.ProjectState(), str(e)
    ctx = migration.Context(root, cfg, problems, state, state_error)
    code = migration.migrate(ctx, package_version(), done_request)
    if code == 0:
        print("a finding that `check` reports as new is yours to fix; only the user baselines or disables a finding "
              "(`baseline update`, `[checks] disable_kinds`)")
        sys.stdout.flush()
        try:
            _run(build_parser(claims=False, ids=False).parse_args(["check", "--root", root]))
        except (Exception, SystemExit):  # noqa: BLE001 - the state is written; a failing check must not change the result
            pass
    return code


def _prune_state(args):
    """Remove state files last written more than 7 days ago, at the start of every call (TC-D65 (3)). It never fails
    the call: a missing folder, a bad settings file or a file that cannot be removed is ignored here."""
    if args.command == "init":
        return
    try:
        root = os.path.abspath(args.root if args.root else git.default_root())
        cfg = config.load(root, args.config)
        state_mod.prune(os.path.join(root, *cfg.docs.split("/")))
    except (Exception, SystemExit):  # noqa: BLE001 - housekeeping must not fail a call (default_root exits outside git)
        pass


def _feature_on(argv, attr):
    """The setting `attr` ([claims] enabled or [ids] enabled) of the project that the command line names, for the help texts
    only (TC-D84 (10), TC-D112 (5)); true when the project or its settings cannot be read, so that the help is never worse
    than before."""
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--root")
    pre.add_argument("--config")
    known = pre.parse_known_args(argv)[0]
    try:
        root = os.path.abspath(known.root if known.root else git.default_root())
        return getattr(config.load(root, known.config), attr)
    except (Exception, SystemExit):  # noqa: BLE001 - the help must still print outside a project (default_root exits)
        return True


def _claims_on(argv):
    return _feature_on(argv, "claims_enabled")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv[:1] == [agent_hooks.COMMAND]:  # internal, for the hooks `init` writes: not in --help, never fails (TC-D54)
        return agent_hooks.main(argv[1:])
    _use_utf8_output()
    helping = bool({"-h", "--help"} & set(argv))
    ap = build_parser(claims=_claims_on(argv) if helping else True, ids=_feature_on(argv, "ids_enabled") if helping else True)
    args = ap.parse_args(argv)
    if args.command in TIMED_COMMANDS and not getattr(args, "show_config", False):
        timing.enable_from_env()  # TC-D85 (1): read at the start, so that every git call is counted
    try:
        return _run(args)
    finally:
        timing.finish(args.command or "ready")  # prints on stderr and writes the JSON; does nothing with the switch off


GATE_EXIT = 3  # TC-D143 (1): a code of its own; 1 is a finding and 2 an error
UNGATED_COMMANDS = ("init", "skill", "notify")  # TC-D143 (3): with `--version`, `--help` and `agent-hook`, which never reach `_run`


def _gate(args):
    """Compares the version of the project state file with the running version, before any settings are read
    (TC-D143). Returns None when they match, else the message to print; the exit code is `GATE_EXIT`.

    A project with no state file, with an older version, or with a version that is not a dotted release (or a file that
    cannot be read) is told to run `dq-design init`; a project with a newer version is told the minimum tool version,
    which is that version. The release numbers are compared as numbers, so `0.3.10` is after `0.3.9`."""
    try:
        root = os.path.abspath(args.root if args.root else git.default_root())
    except SystemExit:  # no project here: nothing to compare, and the command reports its own error (or needs none)
        return None
    running = package_version()
    try:
        state = project_state.read(root)
    except project_state.StateError as e:
        return "error: %s; run `dq-design init`" % e
    if not project_state.is_release(state.version):
        return "error: the version %r in %s is not a dotted release; run `dq-design init`" % (
            state.version, project_state.FILE_NAME)
    if not project_state.is_release(running):
        return "error: the running dq-design version %r is not a dotted release" % running
    if project_state.release_key(state.version) > project_state.release_key(running):
        return "error: this project needs dq-design %s or later (this is %s); install that release or a newer one" % (
            state.version, running)
    if project_state.release_key(state.version) < project_state.release_key(running):
        where = "%s says %s" % (project_state.FILE_NAME, state.version) if state.present else "%s is missing" % project_state.FILE_NAME
        return "error: this project is not at dq-design %s (%s); run `dq-design init`" % (running, where)
    return None


def _run(args):
    if args.command not in UNGATED_COMMANDS:  # TC-D143: before `_prune_state` and every other read of the settings
        problem = _gate(args)
        if problem:
            print(problem, file=sys.stderr)
            return GATE_EXIT
    _prune_state(args)
    if args.command == "init":
        return run_init(args)
    if args.command == "skill":
        return run_skill(args)
    if args.command == "worktree-setup":
        return run_worktree_setup(args)
    if args.command == "notify":
        return run_notify(args)
    if args.command == "state":
        return run_state(args)
    if args.command == "measure":
        return run_measure(args)
    if args.command == "archive":
        return run_archive(args)
    if args.command == "consolidate":
        return run_consolidate(args)
    if args.command in ("claim", "release"):
        return run_claim(args)
    if args.command == "next-id":
        return run_next_id(args)
    if args.command == "live":
        return run_live(args)
    if args.command == "start-work":
        return run_start_work(args)
    if args.command == "end-work":
        return run_end_work(args)
    root =os.path.abspath(args.root if args.root else git.default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if args.show_config:
        print(config.dump(cfg, root), end="")
        # TC-D21: comments, so the output stays valid TOML.
        print("# agents installed: %s" % (", ".join(a.name for a in agents_mod.installed_agents()) or "none"))
        print("# calling agent: %s" % (agents_mod.calling_agent() or "none"))
        for key, value in skill.render_mod.lookup(cfg, root).items():  # TC-D79: what the guides' placeholders read
            print("# {{%s}}: %s" % (key, value))
        return 0
    if getattr(args, "claims", False) and not cfg.claims_enabled:  # TC-D84 (10)
        print(CLAIMS_OFF_LINE)
        return 2
    if args.command in TIMED_COMMANDS:
        timing.enable_from_config(cfg, root)  # TC-D85 (1): [perf] timings, unless the variable already started it
    if getattr(args, "name", None):
        cfg.data["project"]["name"] = args.name
    if args.stale_days is None:
        args.stale_days = cfg.stale_days
    grammar = Grammar(cfg, root)
    try:
        grammar.icon = icon_out.load(cfg, grammar.repo)  # OV-D58: a named icon that cannot be used stops the run
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if not os.path.isfile(os.path.join(grammar.docs, cfg.readme)):
        print("error: %s/%s does not exist; [project] docs in %s names the design-docs folder (default %s; it was "
              "docs before 0.3.0)" % (cfg.docs, cfg.readme, config.CONFIG_NAME, config.DEFAULTS["project"]["docs"]),
              file=sys.stderr)
        return 2

    def at(rel_path):
        return os.path.join(grammar.repo, *rel_path.split("/"))

    if args.command != "baseline":  # TC-D42 (1): `build`, `check` and `ready`
        _warn_leftover_skills(root)
    # TC-D87 (5): `check` asks git for no age unless a result needs it: the columns are written by `build` and the review
    # flag belongs to `ready`; `check --json` writes the columns, and the Next: line asks again where a flag could change it.
    ages = args.command != "check" or bool(getattr(args, "json", None))
    with timing.span("model"):
        model = build(grammar, git_age=ages)
    timing.record_model(model, grammar)
    if args.command in (None, "ready"):  # TC-D59: omitting the subcommand defaults to `ready` (read-only)
        return run_ready(args, model, grammar)
    if args.command == "show":  # TC-D77: read-only
        return run_show(args, model, grammar)
    if args.command == "list":  # TC-D119: read-only
        return run_list(args, model, grammar)
    if args.command == "search":  # TC-D120: read-only
        return run_search(args, model, grammar)

    writes = args.command == "build"  # `check` and `baseline update` leave the pages alone (TC-D2, TC-D60)
    output_path = getattr(args, "output", None)
    given_output = output_path is not None
    if output_path is None:
        output_path = at(cfg.html)
    markdown_path = getattr(args, "markdown", None)
    site_dir = getattr(args, "site", None)
    if site_dir:  # OV-D52: the pages of one folder, named from it and not from [output] html; nothing tracked is written
        site_dir = os.path.abspath(site_dir)
        if given_output:
            print("error: --site names the pages itself; do not combine it with -o/--output", file=sys.stderr)
            return 2
        if markdown_path is not None:
            print("error: --site writes no Markdown; do not combine it with --markdown", file=sys.stderr)
            return 2
        repo_abs = os.path.normcase(os.path.abspath(grammar.repo))
        if os.path.normcase(site_dir) == repo_abs or repo_abs.startswith(os.path.normcase(site_dir) + os.sep):
            print("error: --site would remove files of the repository; name a folder inside it or elsewhere",
                  file=sys.stderr)
            return 2
        if writes and cfg.status_git_age and git.is_shallow(grammar.repo):  # OV-D54: no ages from a truncated history
            print("error: --site would write the age and heat columns from a shallow clone, whose history is cut off; "
                  "fetch the full history first (`git fetch --unshallow`; `fetch-depth: 0` on GitHub Actions), or "
                  "turn the columns off with `[status] git_age = false` (OV-D50)", file=sys.stderr)
            return 2
        grammar.site_mode = True  # OV-D53: a cited id of another project is plain text, not a link into a checkout
        output_path = os.path.join(site_dir, SITE_INDEX)
    if writes and not site_dir:
        if markdown_path is not None:  # TC-D60: --markdown is deprecated, build always writes the Markdown
            print("warning: --markdown is deprecated and no longer needed: build always writes the Markdown "
                  "(it will be removed in a later release)", file=sys.stderr)
        if markdown_path is None or markdown_path is DEFAULT:
            markdown_path = at(cfg.markdown)
    json_path = getattr(args, "json", None)
    if json_path is DEFAULT:
        json_path = at(cfg.json)
    baseline_path = getattr(args, "baseline", None)
    if baseline_path is None:
        baseline_path = at(cfg.baseline)
    update_baseline = args.command == "baseline"
    allow_new = getattr(args, "allow_new", False)
    strict = getattr(args, "strict", False)

    # TC-D23: --target scopes only the Next: line; an unknown id is an error, as for `ready`.
    target = args.target if args.command in ("check", "build") else None
    scoped = None
    if target:
        try:
            scoped = ready_model.query(model, grammar, mode="combined", target=target, stale_days=args.stale_days,
                                       git_age=ages)
        except ready_model.QueryError as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
    status_path = at(cfg.markdown)
    index_rel = cfg.docs + "/" + config.CHANGES_INDEX
    index_path = at(index_rel)
    goals_rel = cfg.docs + "/" + config.GOALS_INDEX
    goals_path = at(goals_rel)
    model["goal_summaries"] = ready_model.goal_summaries(model, grammar)
    # OV-D39: the goals index exists only in a project that has goals (or had them, so it does not go stale).
    goals_index = bool(model["goal_files"]) or os.path.exists(goals_path)
    if writes:
        verbose = getattr(args, "verbose", False)
        said = []  # TC-D72: the files written, printed as one line unless --verbose

        def put(path, text):
            write(path, text, say=verbose)
            said.append(path)
        if markdown_path:
            with timing.span("render markdown"):
                put(markdown_path, md_out.render_markdown(model, markdown_path, grammar))
                put(index_path, md_out.render_changes_index(model, index_path, grammar))
                if goals_index:
                    put(goals_path, md_out.render_goals_index(model, goals_path, grammar))
        with timing.span("render html"):
            # OV-D63: the live overlay is in the overview page only, not in site mode and not with [live] enabled false
            live_minutes = None if site_dir or not cfg.live_enabled else cfg.live_stale_minutes
            put(output_path, html_out.render_html(model, output_path, args.stale_days, grammar, live_minutes))
            for field, name, noun in DEFERRED_PAGES:  # OV-D15
                put(html_out.deferred_path(output_path, name),
                    html_out.render_deferred(model, output_path, field, name, noun, grammar))
            # OV-D59 (3): the page of the archived decisions, rewritten only when its text changed
            archive_page = html_out.archive_path(output_path)
            archive_text = html_out.render_archive(model, output_path, grammar)
            try:
                with open(archive_page, encoding="utf-8", newline="") as fh:
                    unchanged = fh.read() == archive_text
            except OSError:
                unchanged = False
            if unchanged:
                said.append(archive_page)
            else:
                put(archive_page, archive_text)
        with timing.span("html copies"):
            copied = html_out.write_copies(output_path, model["defined"], grammar, say=verbose,
                                           archive=html_out.archive_files(model))
        if site_dir:  # OV-D52 (1), (4)
            put(os.path.join(site_dir, ".nojekyll"), "")
            gone = copies.prune_folder(site_dir, set(said), html_out.copies_dir(output_path))
            if gone and verbose:
                print("removed %d other files from %s" % (gone, site_dir))
        if site_dir and not verbose:
            print("wrote %d files into %s (the HTML pages and .nojekyll); %d HTML copies written"
                  % (len(said), site_dir, copied))
        elif not verbose:
            print("wrote %d files (STATUS.md, the changes index, the HTML pages); %d HTML copies written"
                  % (len(said), copied))
    with timing.span("cross-file checks"):
        findings = cross.run(model, grammar, config_path=args.config)
    if getattr(args, "claims", False):  # TC-D84 (6): the only network read of `check` and `build`; nothing is written
        view = claims_mod.read_view(grammar.repo, cfg, model, grammar)
        if view.error:
            print("note: claims were not checked (%s)" % view.error, file=sys.stderr)
        findings += claims_mod.findings(view)
    id_notices = []
    if cfg.ids_enabled and "id-unreserved" not in cfg.disabled_kinds():  # TC-D116: on while [ids] is enabled
        with timing.span("id reservations"):
            id_findings, id_notices = ids_mod.unreserved(grammar.repo, cfg, model, grammar)
        findings += id_findings
    written = markdown_path and os.path.abspath(markdown_path) == os.path.abspath(status_path)
    with timing.span("render markdown"):  # to compare with the files on disk
        if not written and cross.status_stale(status_path, md_out.render_markdown(model, status_path, grammar)):
            findings.append(("status-stale", "%s is out of date; run python -m dq_design build" % cfg.markdown))
        if not markdown_path and cross.index_stale(index_path, md_out.render_changes_index(model, index_path, grammar)):
            findings.append(("changes-stale", "%s is out of date; run python -m dq_design build" % index_rel))
        if not markdown_path and goals_index and cross.index_stale(
                goals_path, md_out.render_goals_index(model, goals_path, grammar)):
            findings.append(("goals-stale", "%s is out of date; run python -m dq_design build" % goals_rel))
    # The approved decisions against HEAD. [approval] bypass_env set to 1 (by the person who commits, never an agent)
    # turns these findings into notices.
    if cfg.enabled("approval_guard"):
        with timing.span("approval guard"):
            guard, notices = approval.approval_guard(grammar, model["seen"], config_path=args.config)
    else:
        guard, notices = [], []
    notices = notices + id_notices
    notices = notices + cross.modification_chain_notices(model, grammar)  # CX-D38 (2): a notice, never a finding
    if os.environ.get(cfg.bypass_env) == "1":
        notices, guard = notices + guard, []
    findings += guard
    off = cfg.disabled_kinds()  # a group switched off in [checks], and single kinds in disable_kinds
    findings = [f for f in findings if f[0] not in off]
    # A missing baseline is an empty one: every finding is then new.
    if os.path.exists(baseline_path):
        version, old = baseline.read_baseline(baseline_path)
    else:
        version, old = baseline.BASELINE_FORMAT, collections.Counter()
    if version > baseline.BASELINE_FORMAT:
        print("error: %s is baseline format %d; this dq-design reads up to format %d (upgrade dq-design)"
              % (grammar.rel(baseline_path), version, baseline.BASELINE_FORMAT), file=sys.stderr)
        return 2
    if version < baseline.BASELINE_FORMAT and old:
        notices.append(("baseline-format", "%s is baseline format %d, entries are matched the old way; run "
                        "python -m dq_design baseline update to write format %d"
                        % (grammar.rel(baseline_path), version, baseline.BASELINE_FORMAT)))
    new, known, fixed = baseline.partition(findings, old, version, grammar)
    if update_baseline:
        baselined = [f for f in findings if not approval.is_ephemeral(*f)]
        added = [f for f in new if not approval.is_ephemeral(*f)]
        if added and not allow_new:
            for kind, msg in added:
                print("check[%s]: %s" % (kind, msg), file=sys.stderr)
            print("refusing to add %d finding(s) to the baseline; fix them, or pass --allow-new" % len(added),
                  file=sys.stderr)
            return 1
        sizes_file = measure_mod.snapshot_path(grammar.docs)  # TC-D75 (1): a project that keeps the snapshot updates it
        if os.path.isfile(sizes_file):
            code = _update_sizes(sizes_file, grammar, allow_new)
            if code:
                return code
        baseline.write_baseline(baseline_path, [baseline.fingerprint(k, m, grammar=grammar) for k, m in baselined])
        print("baseline: %d entries (%d added, %d removed)" % (len(baselined), len(added), len(fixed)))
        new = [f for f in new if approval.is_ephemeral(*f)]
        fixed = []
    for kind, msg in sorted(new, key=lambda f: f[0] != "blocked-by-finished"):  # TC-D123 (5): stable, that finding first
        print("check[%s]: %s" % (kind, msg), file=sys.stderr)
    for kind, msg in notices:
        print("notice[%s]: %s" % (kind, msg), file=sys.stderr)
    for fp in fixed:
        print("check[baseline-fixed]: %s is gone; run python -m dq_design baseline update" % fp,
              file=sys.stderr)
    by_kind = OrderedDict()
    for kind, _ in new:
        by_kind[kind] = by_kind.get(kind, 0) + 1
    # TC-D123 (5): `blocked-by-finished` is printed first, so the agent sees the records left to unblock before the rest.
    for kind, n in sorted(by_kind.items(), key=lambda kv: (kv[0] != "blocked-by-finished", kv[0])):
        print("  %-22s %d" % (kind, n))
    # TC-D22: a run that ends with no new findings says what to do next, from the model built above.
    clean = not (model["problems"] or new or fixed)
    step = None
    if clean and args.command in ("check", "build"):
        result = scoped or ready_model.query(model, grammar, mode="combined", stale_days=args.stale_days,
                                             git_age=ages)
        step = ready_out.next_step(result, target=target)
        if not ages and step["state"] != "implement":
            # Only a review flag of an old in-progress implementation item can change the step, and only when nothing is ready to
            # implement, so the ages are read now (TC-D87 (5)).
            result = ready_model.query(model, grammar, mode="combined", target=target, stale_days=args.stale_days)
            step = ready_out.next_step(result, target=target)
    if json_path:
        with timing.span("render json"):
            write(json_path, json_out.render_json(model, findings, next_step=step))
    print("%d problems; findings: %d new, %d known (in %s), %d fixed; %d notices"
          % (len(model["problems"]), len(new), len(known), grammar.rel(baseline_path), len(fixed), len(notices)))
    if args.command in ("check", "build"):
        for line in baseline.growth_notice(grammar, baseline_path):  # CR-D5: not a finding, never changes the exit status
            print(line)
    if step:
        print(step["text"])
    return 1 if (strict and not clean) else 0
