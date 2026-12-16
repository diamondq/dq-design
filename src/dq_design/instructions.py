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
"""The agent instruction files of a project: one real file and links to it (TC-D28).

`init` writes the dq-design section once, into the real file (the first of `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` that
is a real file), and makes the other names links to it. A link is a symbolic link when one can be made; otherwise a
short pointer file that imports the real file with `@`. Reading a link, making a link and finding the installed agents
are separate functions, so that a test can replace each.
"""
import os
import re

from . import git

NAMES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")
BEGIN = "<!-- dq-design:begin -->"
END = "<!-- dq-design:end -->"
# TC-D33 (4): a hand-written section names the skill, with or without backticks round the name.
NAMES_SKILL = re.compile(r"dq-design`?\s+skill")
POINTER_LEAD = "The instructions for this project are in "
POINTER_IMPORT = re.compile(r"^@(%s)$" % "|".join(re.escape(n) for n in NAMES))

REAL, LINK, CHECKOUT, POINTER, MISSING = "real", "link", "checkout", "pointer", "missing"


def section(docs):
    """The text written between the markers (TC-D27 (3)): it names no rule that belongs to one project."""
    return "\n".join([
        BEGIN,
        "## Design (dq-design)",
        "",
        "This project keeps its design with dq-design. Use the `dq-design` skill for every design query and rule: run "
        "`dq-design skill` to load it, `dq-design ready --next --ai` for what to do next, and `dq-design build --strict` "
        "before every commit. `%s/README.md` names the layers and subsystems." % docs,
        "",
        "Rules that belong to this project alone (which installation of dq-design to run, where a map of old ids is) "
        "go outside the markers of this section.",
        END,
        "",
    ])


def pointer_text(target):
    """The file written where a symbolic link cannot be made (TC-D28 (4))."""
    return "%s%s.\n\n@%s\n" % (POINTER_LEAD, target, target)


def read_state(path):
    """What `path` is: (state, target). `target` is the name it leads to for a link, a checkout or a pointer (TC-D28 (5)).

    A symbolic link, a file that git checked out in place of one (its whole content is the target path) and a pointer
    file of `pointer_text` all count as links. Nothing is written."""
    if os.path.islink(path):
        return LINK, os.path.basename(os.path.realpath(path))
    if not os.path.exists(path):
        return MISSING, None
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read(4096)
    except (OSError, UnicodeDecodeError):
        return REAL, None
    name = text.strip().replace("\\", "/")
    if name.startswith("./"):
        name = name[2:]
    if name in NAMES:
        return CHECKOUT, name
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) == 2 and lines[0].startswith(POINTER_LEAD):
        m = POINTER_IMPORT.match(lines[1])
        if m:
            return POINTER, m.group(1)
    return REAL, None


def make_symlink(link_path, target):
    """A symbolic link at `link_path` with the relative `target`; raises OSError (or NotImplementedError) when it fails."""
    os.symlink(target, link_path)


def write_pointer(link_path, target):
    with open(link_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(pointer_text(target))


def symlinks_allowed(root):
    """False when git is set not to use symbolic links here (`core.symlinks` off), so a pointer is written instead."""
    out = git.run_git(root, "config", "--type=bool", "--get", "core.symlinks")
    return not (out and out.strip() == "false")


def instruction_names(installed, claude=False, agents=False):
    """The names of the instruction files the installed agents read, in `NAMES` order (TC-D28 (1))."""
    wanted = {a.instructions for a in installed if getattr(a, "instructions", None)}
    if claude:
        wanted.add("CLAUDE.md")
    if agents:
        wanted.add("AGENTS.md")
    return [n for n in NAMES if n in wanted]


def sync(root, docs, installed, claude=False, agents=False, symlink=make_symlink, pointer=write_pointer,
         allowed=symlinks_allowed, say=print, create_as=None):
    """Writes the section once into the real file and links the other names to it; says one line per file (TC-D28).

    Never replaces a real file and never changes text outside the markers, so a second run changes nothing. A real file
    that has the markers, or names the `dq-design` skill, already has the section and is left as it is (TC-D33)."""
    states = {n: read_state(os.path.join(root, n)) for n in NAMES}
    reals = [n for n in NAMES if states[n][0] == REAL]
    real = reals[0] if reals else (create_as if create_as in NAMES else NAMES[0])  # TC-D32: the answer names the new file
    real_path = os.path.join(root, real)
    if not reals:
        with open(real_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Agent instructions\n\n" + section(docs))
        say("created %s with the dq-design section" % real)
    else:
        with open(real_path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        if BEGIN in text and END in text:
            say("kept %s (it has the dq-design section)" % real)
        elif NAMES_SKILL.search(text):  # TC-D33 (4), (5): a section written by hand is left alone
            say("kept %s (it already names the dq-design skill, so no section was added; put the markers %s and %s "
                "round that text to let init keep it up to date)" % (real, BEGIN, END))
        else:
            sep = "" if not text or text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
            with open(real_path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text + sep + section(docs))
            say("wrote the dq-design section into %s" % real)
    others = [n for n in NAMES if n != real and (n in instruction_names(installed, claude, agents) or states[n][0] != MISSING)]
    use_symlink = None
    for name in others:
        state, target = states[name]
        path = os.path.join(root, name)
        if state == REAL:
            with open(path, "rb") as fh1, open(real_path, "rb") as fh2:
                same = fh1.read() == fh2.read()
            say("left %s as a separate real file%s" % (
                name, "" if same else " (its text differs from %s: merge it into %s and run init again)" % (real, real)))
        elif state != MISSING:
            say("kept %s (%s)" % (name, "already linked to %s" % real if target == real else "it links to %s" % target))
        else:
            if use_symlink is None:
                use_symlink = allowed(root)
            made = False
            if use_symlink:
                try:
                    symlink(path, real)
                    made = True
                except (OSError, NotImplementedError):
                    made = False
            if made:
                say("linked %s -> %s" % (name, real))
            else:
                pointer(path, real)
                say("wrote %s as a pointer to %s, not a link (a symbolic link could not be made: turn on Developer Mode "
                    "on Windows, or run `git config core.symlinks true`, delete %s and run init again)"
                    % (name, real, name))
