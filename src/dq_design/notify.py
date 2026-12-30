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
"""`notify`: sends a message to the [notify] URLs through Apprise (TC-D52), now or after a delay (TC-D53).

A URL holds a token, so no message of this module repeats one, and nothing Apprise (or a library it uses) logs, prints
or raises is passed on. Apprise is a required dependency (TR-D23) and is imported only when a message is sent.

A delayed send that is waiting is a file in a folder of the user's temporary directory, named from a hash of the
project root and the key. Cancelling removes the files of the key; the waiting process sends only when it can remove its
own file, so a cancel and a send cannot both win. A send that is held (TC-D57) is dropped unless it was released first.
"""
import contextlib
import hashlib
import io
import logging
import os
import re
import tempfile
import time
import warnings

from . import config

POLL_SECONDS = 0.5  # how often a waiting send looks whether it was cancelled
HELD, RELEASED = b"?", b"!"  # what the marker of a held send holds, before and after its release

NOT_INSTALLED = "Apprise is not installed; reinstall dq-design"  # a broken install (TR-D23)


class NotifyError(Exception):
    """Nothing could be sent; the message says why."""


@contextlib.contextmanager
def _quiet():
    """Silences logging, warnings, stdout and stderr, where Apprise and its libraries may write a URL."""
    level = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            warnings.simplefilter("ignore")
            yield
    finally:
        logging.disable(level)


def _load_apprise():
    """The apprise module (TR-D23: imported here, lazily, and nowhere else)."""
    try:
        with _quiet():
            import apprise
    except ImportError:
        raise NotifyError(NOT_INSTALLED)
    except Exception as e:  # a broken installation; the text of the error is not repeated
        raise NotifyError("Apprise cannot be imported (%s)" % type(e).__name__)
    return apprise


KIND_GLYPHS = {"question": "❓", "permission": "\U0001F514", "finished": "✅", "aborted": "\U0001F6D1"}  # TC-D103 (7)
KINDS = tuple(KIND_GLYPHS)
BODY_FORMAT = "markdown"  # Apprise's NotifyFormat.MARKDOWN: every message goes to every service as markdown (TC-D103 (2))

_ESCAPED = re.compile(r"([\\`*_\[\]])")
_LINE_START = re.compile(r"^([#>])")


def escape(text):
    """`text` as data in markdown (TC-D103 (5)): backslash, backtick, asterisk, underscore and square brackets, and a `#`
    or `>` at the start."""
    return _LINE_START.sub(r"\\\1", _ESCAPED.sub(r"\\\1", " ".join(text.split())))


def title_of(cfg, root, name=None):
    """The title given to Apprise (TC-D103 (3)): the project name, preceded by the project glyph (MC-D13) when there is
    one. Matrix turns it into the heading."""
    project = name or cfg.name or os.path.basename(root) or root
    glyph = cfg.notify_glyph(root)
    return "%s %s" % (glyph, project) if glyph else project


def compose(cfg, root, comment, ident="", kind="", word="", text="", name=None):
    """The title and the markdown body of a message (TC-D103). The lead line is the event glyph of `kind`, the event
    `word` and the id, each only when there is one; under it the item `text` as a block quote, when the id was found;
    then a blank line and the `comment` as the caller wrote it. A lead line that would be only the event glyph, with no
    word and no id, is not left alone: the comment follows it on the same line (TC-D104)."""
    lead = " ".join(p for p in (KIND_GLYPHS.get(kind, ""), word, escape(ident) if ident else "") if p)
    top = [lead] if lead else []
    if lead and ident and text and text.strip():
        top.append("> " + escape(text))
    comment = comment if comment and comment.strip() else ""
    if comment and lead and lead == KIND_GLYPHS.get(kind, ""):
        return title_of(cfg, root, name), "%s %s" % (lead, comment)
    return title_of(cfg, root, name), "\n\n".join(p for p in ("\n".join(top), comment) if p)


def item_text(cfg, root, ident):
    """The `Desc:` text of the goal, change or implementation item `ident`, else its title, or "" when the design does
    not have it or cannot be read (TC-D103 (9)): a message is never lost to a slow or broken build."""
    try:
        from .grammar import Grammar
        from .model import ready as ready_model
        from .model.build import build
        from .workrun import summary_of
        grammar = Grammar(cfg, root)
        return summary_of(ready_model.run_analysis(build(grammar, git_age=False), grammar), ident)
    except Exception:
        return ""


def _send_one(apprise, url, title, body):
    """Sends to one URL; returns None, or why it failed."""
    try:
        with _quiet():
            target = apprise.Apprise()
            if not target.add(url):
                return "Apprise does not accept this URL"
            if not target.notify(body=body, title=title, body_format=BODY_FORMAT):
                return "the send failed"
    except Exception as e:  # the text of the error may hold the URL
        return "the send failed (%s)" % type(e).__name__
    return None


def send(urls, title, body):
    """Sends to every URL, whether or not an earlier one failed; returns one line, without the URL, for each failure."""
    apprise = _load_apprise()
    problems = []
    for number, url in enumerate(urls, 1):
        why = _send_one(apprise, url, title, body)
        if why:
            problems.append("[notify] urls entry %d (%s): %s" % (number, config.mask_url(url), why))
    return problems


def state_dir():
    """The folder of the waiting sends, one per user; created when missing."""
    uid = os.getuid() if hasattr(os, "getuid") else None  # Windows has a temporary directory per user
    path = os.path.join(tempfile.gettempdir(), "dq-design-notify" if uid is None else "dq-design-notify-%d" % uid)
    os.makedirs(path, mode=0o700, exist_ok=True)
    if uid is not None and os.stat(path).st_uid != uid:
        raise OSError("%s belongs to another user" % path)
    return path


def digest(text):
    """A hash of `text` as hex, safe in a file name."""
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def prefix(root, key):
    """The start of the file names of the waiting sends of `key` in the project at `root`."""
    return digest(os.path.normcase(os.path.realpath(root)) + "\0" + key)[:32] + "-"


def _remove(path):
    """Removes a marker; False when another process already has."""
    try:
        os.remove(path)
    except FileNotFoundError:
        return False
    except PermissionError:
        if os.path.exists(path):  # Windows may refuse while another process is removing it
            raise
        return False
    return True


def mark(root, key, tag=""):
    """Records a waiting send of `key` and returns its marker file; a `tag` (hex) lets `cancel` pick it out. A hook
    marks before it starts the process that waits, so that a cancel right after it is not lost."""
    handle, marker = tempfile.mkstemp(prefix=prefix(root, key) + tag, dir=state_dir())
    os.close(handle)
    return marker


def hold(marker):
    """Makes the send of `marker` wait for `release` as well as for its time (TC-D57)."""
    with open(marker, "wb") as fh:
        fh.write(HELD)


def release(root, key):
    """Releases every held send of `key` that is waiting in the project at `root`."""
    folder = state_dir()
    start = prefix(root, key)
    for name in os.listdir(folder):
        if name.startswith(start):
            # "r+b" does not create: a send that was cancelled meanwhile stays cancelled.
            with contextlib.suppress(FileNotFoundError, PermissionError), open(os.path.join(folder, name), "r+b") as fh:
                if fh.read(1) == HELD:
                    fh.seek(0)
                    fh.write(RELEASED)


def _held(marker):
    try:
        with open(marker, "rb") as fh:
            return fh.read(1) == HELD
    except OSError:  # cancelled: the removal that follows says so
        return False


def wait(root, key, seconds):
    """Waits `seconds` as a delayed send of `key`; True when it is still to be sent, False when it was cancelled
    (TC-D53)."""
    return wait_for(mark(root, key), seconds)


def wait_for(marker, seconds):
    """`wait` for a send that `mark` has recorded."""
    deadline = time.monotonic() + seconds
    try:
        while os.path.exists(marker):
            left = deadline - time.monotonic()
            if left <= 0:
                break
            time.sleep(min(left, POLL_SECONDS))
    except BaseException:  # stopped while waiting: leave no marker behind
        _remove(marker)
        raise
    held = _held(marker)
    return _remove(marker) and not held


def cancel(root, key, tag=""):
    """Cancels every send of `key` that is waiting in the project at `root`, or only those whose tag starts with `tag`;
    returns how many (TC-D53)."""
    folder = state_dir()
    start = prefix(root, key) + tag
    return sum(_remove(os.path.join(folder, name)) for name in os.listdir(folder) if name.startswith(start))


SUBAGENT_AGE = 3600  # seconds after which a subagent marker is ignored: a subagent or shell that dies leaves no event (TC-D101)
SUBAGENT_KINDS = ("run", "wait")  # running; waiting on a background shell


def _subagent_path(root, key, kind, agent, task=None):
    """The running marker of an agent, or with `task` one waiting marker of one shell of it (TC-D105)."""
    name = "sub-%s-%s%s" % (kind, prefix(root, key), digest(agent)[:16])
    return os.path.join(state_dir(), name if task is None else "%s-%s" % (name, digest(task)[:16]))


def subagent_mark(root, key, kind, agent, task=None):
    """Records that subagent `agent` of session `key` is running, or (with `task`, the id of a background shell) waiting
    on that shell; touching an old marker renews it (TC-D101, TC-D105)."""
    with open(_subagent_path(root, key, kind, agent, task), "wb"):
        pass


def subagent_clear(root, key, kind, agent):
    """Removes the running marker of `subagent_mark`; none is not an error (TC-D101)."""
    _remove(_subagent_path(root, key, kind, agent))


def subagent_clear_oldest(root, key, agent):
    """Removes the oldest waiting marker (by modification time) of `agent`, if any; returns whether one was removed
    (TC-D105)."""
    folder = state_dir()
    start = os.path.basename(_subagent_path(root, key, "wait", agent)) + "-"
    found = []
    for name in os.listdir(folder):
        if name.startswith(start):
            try:
                found.append((os.path.getmtime(os.path.join(folder, name)), name))
            except OSError:
                continue
    return bool(found) and _remove(os.path.join(folder, min(found)[1]))


def subagent_active(root, key, age=SUBAGENT_AGE, now=None):
    """Whether some subagent of session `key` has a running or waiting marker younger than `age` seconds. An older marker
    is removed (TC-D101)."""
    now = time.time() if now is None else now
    folder = state_dir()
    active = False
    for kind in SUBAGENT_KINDS:
        start = "sub-%s-%s" % (kind, prefix(root, key))
        for name in os.listdir(folder):
            if not name.startswith(start):
                continue
            try:
                old = now - os.path.getmtime(os.path.join(folder, name)) > age
            except OSError:
                continue
            if old:
                with contextlib.suppress(OSError):
                    _remove(os.path.join(folder, name))
            else:
                active = True
    return active


def _suppress_path(root, permanent=False):
    return os.path.join(state_dir(), ("mute-end-" if permanent else "skip-end-") + prefix(root, "end"))


def skip_end(root):
    """Suppresses the next end-of-turn hook notification for `root` (TC-D58 (1))."""
    with open(_suppress_path(root), "wb"):
        pass


def clear_skip_end(root):
    """Clears a pending one-turn end-of-turn suppression for `root` (TC-D58)."""
    _remove(_suppress_path(root, permanent=False))


def end_suppressed(root, consume=True):
    """True when the next end-of-turn hook notification for `root` is suppressed; consumes a one-turn skip (TC-D58).
    A `mute-end-*` marker of an earlier release is deleted and not honoured (TC-D129 (3))."""
    with contextlib.suppress(OSError):
        _remove(_suppress_path(root, permanent=True))
    path = _suppress_path(root, permanent=False)
    return _remove(path) if consume else os.path.exists(path)
