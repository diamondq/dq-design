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
"""The notification hooks of Claude Code, OpenCode and Antigravity: what `init` writes (TC-D55) and what a hook does
with an event (TC-D54).

The written files are small and stable: each runs `agent_files/dq_design_hook.py`, a copy in the project, which calls
the internal command

    dq-design agent-hook AGENT EVENT ROOT        (the event as JSON on stdin)

so that what a hook does comes with the installed release and not with the committed files. That command starts a
detached `dq-design agent-hook send ROOT MARKER SECONDS SUMMARY ID` for a delayed message. It prints nothing, except one
JSON object with a `systemMessage` for the `PostToolUseShow` event of Claude Code (TC-D102), and always exits 0. A message carries the project name, an id named in the question and a fixed summary, never the question's text.
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time
from collections import namedtuple
from importlib import resources

from . import config, notify as notify_mod
from .grammar import Grammar

COMMAND = "agent-hook"
DELAY = 60  # seconds without an answer before the user is notified (TC-D54)

AGENTS = ("claude", "opencode", "antigravity")
NAMES = {"claude": "Claude Code", "opencode": "OpenCode", "antigravity": "Antigravity"}
KINDS = {"question": "question", "permission": "permission", "end": "finished"}  # the event glyph of each (TC-D103 (7))
SUMMARIES = {
    "question": "%s has a question for you",
    "permission": "%s needs your permission",
    "end": "%s finished its turn and is waiting for you",
}

LAUNCHER = "dq_design_hook.py"
LAUNCHERS = {a: "%s/hooks/%s" % (folder, LAUNCHER)
             for a, folder in (("claude", ".claude"), ("opencode", ".opencode"), ("antigravity", ".agents"))}
CLAUDE_SETTINGS = ".claude/settings.json"
ANTIGRAVITY_HOOKS = ".agents/hooks.json"
ANTIGRAVITY_ALLOW = ".agents/dq_design_allow.json"
ANTIGRAVITY_KEY = "dq-design-notify"
OPENCODE_PLUGIN = ".opencode/plugins/dq-design-notify.js"

# Claude Code's events, each with its matcher (None for every call).
CLAUDE_EVENTS = (("PreToolUse", "AskUserQuestion"), ("PermissionRequest", None), ("PostToolUse", None),
                 ("PostToolUseFailure", None), ("UserPromptSubmit", None), ("Stop", None), ("SubagentStart", None),
                 ("SubagentStop", None), ("Notification", "idle_prompt|permission_prompt"))
SHOW = "PostToolUseShow"  # the synchronous PostToolUse hook that shows the block of `start-work` (TC-D102)
SHOW_MATCHER = "Bash|PowerShell"
SHELL_TOOLS = ("Bash", "PowerShell")  # a background call of these by a subagent leaves a waiting marker (TC-D101, TC-R9)


# ---- what a hook does (TC-D54) ----

# kind "cancel": the waiting sends of `key` whose tag starts with `tag`. kind "send": after `delay` seconds, the summary
# `what`, replacing the waiting sends of the same tag. kind "note": keeps the id of a question for a later event that
# does not carry the text; `item` "" forgets it. kind "release": lets the held sends of `key` be sent (TC-D57).
# kind "clear_skip": clears a pending one-turn end-of-turn suppression for the project root (TC-D58).
Action = namedtuple("Action", "kind key tag delay what item", defaults=("", 0, "", ""))


def _digest(value):
    return notify_mod.digest(str(value or ""))[:8]


def _strings(value, depth=0):
    """Every string in a question's structure, in order."""
    if isinstance(value, str):
        yield value
    elif depth < 8 and isinstance(value, (dict, list)):
        for part in value.values() if isinstance(value, dict) else value:
            yield from _strings(part, depth + 1)


def _id_in(values, id_re):
    """The first design id named in the strings of a question, or ""."""
    for text in _strings(values):
        found = id_re.search(text)
        if found:
            return found.group(0)
    return ""


def _id_asked(text, id_re):
    """The id in the question that ends a turn: in the last paragraph that asks anything, or ""."""
    if not isinstance(text, str):
        return ""
    for paragraph in reversed(re.split(r"\n\s*\n", text)):
        if "?" in paragraph:
            return _id_in(paragraph, id_re)
    return ""


_ENV = re.compile(r"^[A-Za-z_]\w*=\S*\s+")
_START_WORK = re.compile(r"^(?:\S*[\\/])?(?:dq-design(?:\.exe)?|\S*python[\w.]*\s+(?:-\S+\s+)*-m\s+dq_design)\s+"
                         r"(?:-\S+(?:\s+[^-\s]\S*)?\s+)*start-work(?:\s|$)")
_BLOCK = re.compile(r"```text\r?\n(.*?)\r?\n```", re.DOTALL)


def _runs_start_work(command):
    """Whether a shell command runs `dq-design start-work`, and does not only mention it: one of its parts (split at
    `;`, `|`, `&&`, `||` and a new line) begins with the tool, after environment assignments (TC-D102 (2))."""
    if not isinstance(command, str):
        return False
    for part in re.split(r"&&|\|\||;|\||\r?\n", command):
        part = part.strip().removeprefix("&").strip()
        while _ENV.match(part):
            part = _ENV.sub("", part, count=1)
        if _START_WORK.match(part):
            return True
    return False


def _status_block(data):
    """The fenced `text` block in the output of a `start-work` run (TC-D100), without its fences, or None."""
    options = data.get("tool_input")
    if not isinstance(options, dict) or not _runs_start_work(options.get("command")):
        return None
    response = data.get("tool_response")
    text = response.get("stdout") if isinstance(response, dict) else response
    found = _BLOCK.search(text) if isinstance(text, str) else None
    return found.group(1) if found else None


def _claude(event, data, id_re):
    key = data.get("session_id")
    if not isinstance(key, str) or not key:
        return []
    if event == SHOW:
        block = _status_block(data) if data.get("tool_name") in SHELL_TOOLS else None
        return [Action("message", key, what=block)] if block else []
    agent = data.get("agent_id")  # set in a subagent
    tool = data.get("tool_name")
    if event in ("PreToolUse", "PermissionRequest"):
        # A question is taken from PreToolUse only: the hooks run in the background, and two sends for it could cross.
        if not isinstance(tool, str) or (event == "PreToolUse") != (tool == "AskUserQuestion"):
            return []
        tag = _digest(agent) + _digest(tool)
        if event == "PreToolUse":
            return [Action("send", key, tag, DELAY, "question", _id_in(data.get("tool_input"), id_re))]
        return [Action("send", key, tag, DELAY, "permission")]
    if event in ("PostToolUse", "PostToolUseFailure"):  # a tool that fails raises only the second
        if not isinstance(tool, str):
            return []
        actions = [Action("cancel", key, _digest(agent) + _digest(tool))]
        options = data.get("tool_input")
        if (event == "PostToolUse" and agent and isinstance(agent, str) and tool in SHELL_TOOLS
                and isinstance(options, dict) and options.get("run_in_background") is True):
            # A subagent's shell runs on: one marker per shell, named by its task id, else by its own event (TC-D105).
            response = data.get("tool_response")
            task = response.get("backgroundTaskId") if isinstance(response, dict) else None
            if not isinstance(task, str) or not task:
                task = "event-%s-%s" % (data.get("tool_use_id") or "", time.time_ns())
            actions.append(Action("sub_wait", key, _digest(agent), what=agent, item=task))
        return actions
    if event == "SubagentStart":
        return [Action("sub_run", key, _digest(agent), what=agent)] if agent and isinstance(agent, str) else []
    if event == "SubagentStop":
        if not agent:
            return []
        return [Action("cancel", key, _digest(agent))] + (
            [Action("sub_stop", key, _digest(agent), what=agent)] if isinstance(agent, str) else [])
    if event == "UserPromptSubmit":
        return [Action("cancel", key), Action("note", key), Action("clear_skip", key)]
    if event == "Stop" and not agent:
        # The main agent's own sends only: a subagent in the background may still be waiting for the user.
        return [Action("cancel", key, _digest(None)),
                Action("note", key, item=_id_asked(data.get("last_assistant_message"), id_re))]
    if event == "Notification" and not agent and data.get("notification_type") == "idle_prompt":
        return [Action("cancel", key), Action("send", key, "", 0, "end", None)]  # None: the noted id
    # A prompt is still open. A subagent's counts too.
    if event == "Notification" and data.get("notification_type") == "permission_prompt":
        return [Action("release", key)]
    return []


def _antigravity(event, data, id_re):
    key = data.get("conversationId")
    if not isinstance(key, str) or not key:
        return []
    call = data.get("toolCall")
    call = call if isinstance(call, dict) else {}
    if event == "PreToolUse":
        if call.get("name") != "ask_question":
            return []
        return [Action("send", key, _digest("question"), DELAY, "question", _id_in(call.get("args"), id_re))]
    if event in ("PostToolUse", "PreInvocation"):
        return [Action("cancel", key)]
    if event == "Stop" and data.get("fullyIdle") is True:
        root = data.get("rootConversationId")
        if root and root != key:  # a subagent's turn
            return [Action("cancel", key)]
        return [Action("cancel", key), Action("send", key, "", DELAY, "end")]
    return []


def _opencode(event, payload, id_re):
    data = payload.get("data")
    if not isinstance(data, dict):
        return []
    form = data.get("form") if isinstance(data.get("form"), dict) else {}
    key = data.get("sessionID") or form.get("sessionID")
    if not isinstance(key, str) or not key:
        return []
    if event == "form.created" and form.get("id"):
        return [Action("send", key, _digest(form["id"]), DELAY, "question",
                       _id_in([form.get("title"), form.get("fields")], id_re))]
    if event in ("form.replied", "form.cancelled") and data.get("id"):
        return [Action("cancel", key, _digest(data["id"]))]
    if event == "permission.asked" and data.get("id"):
        return [Action("send", key, _digest(data["id"]), DELAY, "permission")]
    if event == "permission.replied" and data.get("requestID"):
        return [Action("cancel", key, _digest(data["requestID"]))]
    if event == "session.execution.started":
        return [Action("cancel", key), Action("clear_skip", key)]
    if event.startswith("session.execution."):
        actions = [Action("cancel", key)]
        # An interrupt by the user, a shutdown or a newer prompt leaves nobody to tell.
        stopped = event == "session.execution.interrupted" and data.get("reason") != "inactivity"
        if payload.get("subagent") is False and not stopped:
            actions.append(Action("send", key, "", DELAY, "end", _id_asked(payload.get("text"), id_re)))
        return actions
    return []


TRANSLATE = {"claude": _claude, "opencode": _opencode, "antigravity": _antigravity}


def _note_path(root, key):
    return os.path.join(notify_mod.state_dir(), "note-" + notify_mod.prefix(root, key))


def _spawn(args, **options):
    """Starts a process that outlives the hook and holds none of its handles."""
    options.update(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    if os.name != "nt":
        return subprocess.Popen(args, start_new_session=True, **options)
    flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    try:  # out of the job of the agent's hook runner, where the job allows it
        return subprocess.Popen(args, creationflags=flags | subprocess.CREATE_BREAKAWAY_FROM_JOB, **options)
    except OSError:
        return subprocess.Popen(args, creationflags=flags, **options)


def _start(root, marker, delay, what, item, kind=""):
    try:
        _spawn([sys.executable, "-P", "-m", "dq_design", COMMAND, "send", root, marker, str(delay), what, item, kind],
               cwd=os.path.dirname(marker))  # not the project: a waiting process must not hold its folder
    except OSError:
        with contextlib.suppress(OSError):
            os.remove(marker)


def _print_json(value):
    sys.stdout.write(json.dumps(value) + "\n")
    sys.stdout.flush()


def handle(agent, event, root, payload, start=_start, out=_print_json):
    """Does what one event of one agent asks for; `start` begins a delayed send and `out` prints the one JSON object a
    hook answers with (TC-D102), both replaced by the tests."""
    translate = TRANSLATE.get(agent)
    if translate is None or not isinstance(payload, dict):
        return
    try:
        cfg = config.load(root)
    except (config.ConfigError, OSError):
        cfg = None
    # Without settings or a URL nothing is started; a cancel needs neither.
    on = cfg is not None and bool(cfg.notify_urls)
    id_re = Grammar(cfg, root).id_link_re if on else re.compile(r"(?!)")
    for action in translate(event, payload, id_re):
        key = "hook:%s:%s" % (agent, action.key)
        if action.kind == "message":
            out({"systemMessage": action.what})
        elif action.kind == "cancel":
            notify_mod.cancel(root, key, action.tag)
        elif action.kind == "release":
            notify_mod.release(root, key)
        elif action.kind == "clear_skip":
            notify_mod.clear_skip_end(root)
        elif action.kind == "sub_run":  # the first start, or the end of the shell the subagent waited on
            notify_mod.subagent_clear_oldest(root, key, action.what)  # one shell ended: the oldest marker (TC-D105)
            notify_mod.subagent_mark(root, key, "run", action.what)
        elif action.kind == "sub_stop":  # the waiting markers stay: the shells may still run
            notify_mod.subagent_clear(root, key, "run", action.what)
        elif action.kind == "sub_wait":
            notify_mod.subagent_mark(root, key, "wait", action.what, action.item)
        elif action.kind == "note":
            path = _note_path(root, key)
            if on and action.item:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(action.item)
            else:
                with contextlib.suppress(FileNotFoundError):
                    os.remove(path)
        elif action.kind == "send":
            # End-of-turn suppression is checked and consumed even without a URL so a skip never leaks to a later turn (TC-D58).
            if action.what == "end" and notify_mod.end_suppressed(root):
                continue
            # A subagent runs, or waits on a background shell: the message is dropped, not held (TC-D101).
            if action.what == "end" and agent == "claude" and notify_mod.subagent_active(root, key):
                continue
            if not on:
                continue
            item = action.item
            if item is None:
                try:
                    with open(_note_path(root, key), encoding="utf-8") as fh:
                        item = fh.read()
                except OSError:
                    item = ""
            notify_mod.cancel(root, key, action.tag)  # a second send does not replace the first
            marker = notify_mod.mark(root, key, action.tag)
            # Claude Code raises nothing when a prompt is refused, so its prompts wait to be seen still open (TC-D57).
            if agent == "claude" and action.what != "end":
                notify_mod.hold(marker)
            start(root, marker, action.delay, SUMMARIES[action.what] % NAMES[agent], item, KINDS[action.what])


def send(root, marker, delay, comment, item, kind=""):
    """The waiting process of one delayed send. It looks the item text up in the design, and on any failure sends the bare
    id, so a message is never lost to a slow or broken build (TC-D103 (9))."""
    if not notify_mod.wait_for(marker, float(delay)):
        return
    cfg = config.load(root)
    if cfg.notify_urls:
        text = notify_mod.item_text(cfg, root, item) if item else ""
        title, body = notify_mod.compose(cfg, root, comment, item, kind, text=text)
        notify_mod.send(cfg.notify_urls, title, body)


def main(argv):
    """`dq-design agent-hook`, internal: prints nothing and returns 0 whatever it is given."""
    try:
        if argv[:1] == ["send"]:
            send(*argv[1:])
        else:
            agent, event, root = argv
            payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
            handle(agent, event, os.path.abspath(root), payload)
    except Exception:
        pass
    return 0


# ---- what `init` writes (TC-D55) ----

def _resource(name):
    return resources.files(__package__).joinpath("agent_files", name).read_text(encoding="utf-8")


def claude_command(event):
    """The command line of one Claude Code hook: POSIX sh (Git Bash on Windows)."""
    run = '"$CLAUDE_PROJECT_DIR/%s" claude %s 2>/dev/null' % (LAUNCHERS["claude"], event)
    return "python %s || python3 %s || exit 0" % (run, run)


def antigravity_command(event):
    """The command line of one Antigravity hook, for `sh -c` and for `cmd`, run in the folder of hooks.json.

    The last part answers when no python runs the launcher."""
    run = "hooks/%s antigravity %s" % (LAUNCHER, event)
    name = os.path.basename(ANTIGRAVITY_ALLOW)
    last = "cat %s || type %s" % (name, name) if event == "PreToolUse" else "echo {}"
    return "python %s || python3 %s || %s" % (run, run, last)


def claude_entries():
    """The `hooks` table of .claude/settings.json: {event: [matcher group]}."""
    entries = {}
    for event, matcher in CLAUDE_EVENTS:
        group = {} if matcher is None else {"matcher": matcher}
        group["hooks"] = [{"type": "command", "command": claude_command(event), "timeout": 30, "async": True}]
        entries[event] = [group]
    # The block of `start-work` is shown by a synchronous hook: the message of an async one is not shown (TC-R8).
    entries["PostToolUse"].append({"matcher": SHOW_MATCHER,
                                   "hooks": [{"type": "command", "command": claude_command(SHOW), "timeout": 30}]})
    return entries


def antigravity_entry():
    """The entry of .agents/hooks.json."""
    def handler(event):
        return {"type": "command", "command": antigravity_command(event), "timeout": 30}

    tools = {event: [{"matcher": "ask_question", "hooks": [handler(event)]}]
             for event in ("PreToolUse", "PostToolUse")}
    return dict(tools, **{event: [handler(event)] for event in ("PreInvocation", "Stop")})


def _merge_claude(data):
    """Adds the hooks each event does not have yet; returns whether anything was added, None for an odd shape."""
    hooks = data.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        return None
    added = False
    for event, groups in claude_entries().items():
        have = hooks.setdefault(event, [])
        if not isinstance(have, list):
            return None
        for number, group in enumerate(groups):
            command = group["hooks"][0]["command"]
            # The first group is there when any hook runs the launcher; a later one only when its own command is.
            if not (_names_launcher(have) if number == 0 else any(command in text for text in _strings(have))):
                have.append(group)
                added = True
    return added


def _names_launcher(value):
    """Whether a hook table, or part of one, runs the launcher."""
    return any(LAUNCHER in text for text in _strings(value))


def _has_antigravity(data):
    return ANTIGRAVITY_KEY in data


def _merge_antigravity(data):
    if _has_antigravity(data):
        return False
    data[ANTIGRAVITY_KEY] = antigravity_entry()
    return True


def _path(root, rel):
    return os.path.join(root, *rel.split("/"))


def _write(root, rel, text, newline="\n"):
    path = _path(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=newline) as fh:
        fh.write(text)


def _add_file(root, rel, text):
    if os.path.exists(_path(root, rel)):
        print("kept %s (it exists)" % rel)
    else:
        _write(root, rel, text)
        print("wrote %s" % rel)


def _add_json(root, rel, merge, wanted):
    """Adds the hooks to a JSON file that may hold other things; a file that cannot be added to is left as it is."""
    path = _path(root, rel)
    existed = os.path.exists(path)
    text = ""
    if existed:
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8", "replace")
    try:
        data = json.loads(text.lstrip("﻿")) if text.strip("﻿ \t\r\n") else {}
        added = merge(data) if isinstance(data, dict) else None
    except ValueError:
        added = None
    if added is None:
        print("kept %s (dq-design cannot add to it); add these hooks to it:" % rel)
        print(json.dumps(wanted, indent=2))
        return
    if not added:
        print("kept %s (it has the hooks)" % rel)
        return
    indent = re.search(r"\n([ \t]+)\S", text)
    new = json.dumps(data, indent=indent.group(1) if indent else 2, ensure_ascii=False) + "\n"
    if text.startswith("﻿"):
        new = "﻿" + new
    _write(root, rel, new, newline="\r\n" if "\r\n" in text else "\n")
    print("%s %s" % ("added the hooks to" if existed else "wrote", rel))


def installed(root):
    """Whether `init` has written agent hooks in this project (TC-D32 (4))."""
    return any(os.path.exists(_path(root, rel)) for rel in LAUNCHERS.values())


def _read_object(root, rel):
    """A JSON file's top-level object, or None when it is missing, unreadable or not an object."""
    try:
        with open(_path(root, rel), "rb") as fh:
            data = json.loads(fh.read().decode("utf-8", "replace").lstrip("﻿"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def present(agent, root):
    """Whether the project has the hooks of one agent, with the same tests as the merges of `install` (TC-D70).

    The launcher copy must exist, and the agent's own file must hold the hooks: for Claude Code, a settings file that
    names the launcher in any event; for OpenCode, the plugin file; for Antigravity, the `dq-design-notify` entry.
    Anything unreadable counts as not present, and so does an agent with no hooks."""
    if agent not in AGENTS or not root or not os.path.isfile(_path(root, LAUNCHERS[agent])):
        return False
    if agent == "opencode":
        return os.path.isfile(_path(root, OPENCODE_PLUGIN))
    if agent == "claude":
        data = _read_object(root, CLAUDE_SETTINGS)
        return data is not None and _names_launcher(data.get("hooks"))
    data = _read_object(root, ANTIGRAVITY_HOOKS)
    return data is not None and _has_antigravity(data)


def _same_text(a, b):
    """Whether two texts are equal apart from the line endings (a checkout may have changed them)."""
    return a.replace("\r\n", "\n") == b.replace("\r\n", "\n")


def _launcher_lines(root, agent):
    """What is wrong with one agent's launcher copy, as lines (empty when it is the bundled one)."""
    try:
        with open(_path(root, LAUNCHERS[agent]), "rb") as fh:
            have = fh.read().decode("utf-8", "replace")
    except OSError as e:
        return ["%s cannot be read: %s" % (LAUNCHERS[agent], e)]
    if _same_text(have.lstrip("﻿"), _resource(LAUNCHER)):
        return []
    return ["%s differs from the launcher bundled with this release" % LAUNCHERS[agent]]


def stale(root):
    """The installed agent hooks that differ from what `install` writes now, as lines (TC-D146 (3)): a launcher that
    is not the bundled one, a Claude Code settings file that lacks an event (`SubagentStart`, `PostToolUseShow` or
    any other of `claude_entries`), an OpenCode plugin or an Antigravity entry that is missing. A project with no
    launcher copy has no hooks and is clean. Reads the files and changes nothing."""
    lines = []
    for agent in AGENTS:
        if not os.path.isfile(_path(root, LAUNCHERS[agent])):
            continue
        lines += _launcher_lines(root, agent)
        if agent == "claude":
            data = _read_object(root, CLAUDE_SETTINGS)
            if data is None:
                lines.append("%s is missing, unreadable or not an object, and lacks the hooks" % CLAUDE_SETTINGS)
                continue
            have = data.get("hooks", {})
            for event, groups in claude_entries().items():
                current = have.get(event, []) if isinstance(have, dict) else []
                for number, group in enumerate(groups):
                    command = group["hooks"][0]["command"]
                    ok = isinstance(current, list) and (_names_launcher(current) if number == 0 else
                                                        any(command in text for text in _strings(current)))
                    if not ok:
                        lines.append("%s lacks the %s hook" % (CLAUDE_SETTINGS, SHOW if number else event))
        elif agent == "opencode":
            if not os.path.isfile(_path(root, OPENCODE_PLUGIN)):
                lines.append("%s is missing" % OPENCODE_PLUGIN)
        else:
            data = _read_object(root, ANTIGRAVITY_HOOKS)
            if data is None or not _has_antigravity(data):
                lines.append("%s lacks the %s entry" % (ANTIGRAVITY_HOOKS, ANTIGRAVITY_KEY))
    return lines


def refresh(root):
    """Rewrites what `stale` finds: the launcher copies that differ, and the hooks a settings file lacks (TC-D146 (3)).
    It reuses the writers of `install`, so what is already right is kept. A file that cannot be added to is left, and
    `stale` goes on finding it."""
    for agent in AGENTS:
        if not os.path.isfile(_path(root, LAUNCHERS[agent])):
            continue
        if _launcher_lines(root, agent):
            _write(root, LAUNCHERS[agent], _resource(LAUNCHER))
    names = [a for a in AGENTS if os.path.isfile(_path(root, LAUNCHERS[a]))]
    with contextlib.redirect_stdout(io.StringIO()):  # the steps report through their own lines
        install(root, names)


def install(root, names):
    """Writes the project files of the hooks of the agents in `names`, keeping what they hold (TC-D55)."""
    chosen = [a for a in AGENTS if a in names]
    other = [n for n in names if n not in AGENTS]
    if other:
        print("no agent hooks for %s" % ", ".join(other))
    if not chosen:
        print("no agent hooks written: the agents to install for name none of %s" % ", ".join(AGENTS))
        return
    for agent in chosen:
        _add_file(root, LAUNCHERS[agent], _resource(LAUNCHER))
        if agent == "claude":
            _add_json(root, CLAUDE_SETTINGS, _merge_claude, {"hooks": claude_entries()})
        elif agent == "opencode":
            _add_file(root, OPENCODE_PLUGIN, _resource(os.path.basename(OPENCODE_PLUGIN)))
        else:
            _add_file(root, ANTIGRAVITY_ALLOW, '{"decision":"allow"}\n')
            _add_json(root, ANTIGRAVITY_HOOKS, _merge_antigravity, {ANTIGRAVITY_KEY: antigravity_entry()})
    print("the hooks notify the URLs in [notify] urls (usually in %s)"
          % config.LOCAL_NAME)
