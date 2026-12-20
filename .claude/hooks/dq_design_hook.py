# dq-design notification hook (TC-D54), written by `dq-design init --agent-hooks`. Commit it with the project.
#
# The agent runs it as `python <this file> AGENT EVENT`, with the event as JSON on stdin. It hands the event to the
# installed dq-design (`dq-design agent-hook AGENT EVENT ROOT`), which starts or cancels the delayed notification.
# It always exits 0 and prints nothing but the reply the agent requires, which never changes a permission. Without
# dq-design, or without a URL in [notify] urls, nothing happens. The file sits two folders below the project root.
import os
import shutil
import subprocess
import sys

# Antigravity reads a JSON reply. "allow" leaves the call to the default permission policy.
REPLIES = {
    ("antigravity", "PreToolUse"): '{"decision":"allow"}',
    ("antigravity", "PostToolUse"): "{}",
    ("antigravity", "PreInvocation"): "{}",
    ("antigravity", "Stop"): "{}",
}


def commands(root):
    """The ways to run dq-design, the project's own virtual environment first."""
    for parts in (("bin", "python"), ("Scripts", "python.exe")):
        python = os.path.join(root, ".venv", *parts)
        if os.path.isfile(python):
            yield [python, "-P", "-m", "dq_design"]
    yield [sys.executable, "-P", "-m", "dq_design"]
    for name in ("python3", "python"):
        python = shutil.which(name)
        if python:
            yield [python, "-P", "-m", "dq_design"]
    installed = shutil.which("dq-design")  # installed with pipx or as a uv tool: no python here can import it
    if installed:
        yield [installed]


def forward(agent, event):
    data = sys.stdin.buffer.read()
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for command in commands(root):
        try:
            done = subprocess.run(command + ["agent-hook", agent, event, root], input=data, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, timeout=20)
        except subprocess.TimeoutExpired:
            return b""
        except (OSError, ValueError):
            continue
        if done.returncode == 0:
            return done.stdout  # one JSON line for the event that shows a message (TC-D102), else nothing
    return b""


def main():
    if sys.version_info[0] < 3:
        sys.exit(1)  # the shell then tries python3
    agent, event = (sys.argv[1:] + ["", ""])[:2]
    shown = b""
    try:
        shown = forward(agent, event)
    except BaseException:  # a hook never fails
        pass
    if shown and agent == "claude":
        sys.stdout.buffer.write(shown)
        sys.stdout.buffer.flush()
        return
    reply = REPLIES.get((agent, event))
    if reply:
        print(reply)


if __name__ == "__main__":
    main()
