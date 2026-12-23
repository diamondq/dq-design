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
"""The one strict renderer for the bundled Markdown, and the lookup of the settings it fills in (TC-D79).

A placeholder is `{{kind.key}}`:

- `setting.<key>`: a setting of the project (`lookup`), in place.
- `agent.<key>`: the calling agent, in place.
- `text.<key>`: a value the caller gives (a sentence that depends on the agent, the hooks line, the worktree rules). On a
  line of its own, an empty value takes the line away, and the blank line after it.
- `shared.<heading>`: on a line of its own, the section of the implement workflow with that heading, rendered in turn.
- `if.<key>`: on a line of its own, keeps what is under it when the condition holds and drops it otherwise. What is under
  it is the bullet, or, when the next line is a heading, the whole section of that heading (up to the next heading of the
  same or a higher level).

`{{{{` writes a literal `{{`. An unknown placeholder, or a `{{` that starts none, is an error (`RenderError`), so the
text of a bundled file never reaches the user with a marker left in it.

The guide's settings block and `--show-config` read the settings through `lookup`, the same one the placeholders use."""
import os
import re

MAX_DEPTH = 5  # a `shared` section may name another; this stops a cycle


class RenderError(Exception):
    """A placeholder that cannot be filled in, or a `{{` that starts none."""


_TOKEN = re.compile(r"\{\{\{\{|\{\{(\w[\w-]*)\.([^{}\n]+?)\}\}|\{\{")
# The bullet that `{{if.<key>}}` governs: its first line (which may be indented) and the lines indented further under it.
_BULLET = re.compile(r"( *)- .*\n(?:\1  .*\n)*")


_HEADING = re.compile(r"(#{1,6})[ \t]+\S")
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")


def _section_end(text, pos):
    """Where the section that starts with the heading at `pos` ends: at the next heading of the same or a higher level
    (a `#` line inside a fenced code block is code), at a `{{shared.<heading>}}` or `{{if.<key>}}` line (the next section of
    the guide, or the next conditional one), or
    at the end of the text. None when `pos` is no heading."""
    first = _HEADING.match(text, pos)
    if first is None:
        return None
    level, fence, at = len(first.group(1)), None, text.find("\n", pos) + 1
    if at == 0:
        return len(text)
    while at < len(text):
        stop = text.find("\n", at)
        stop = len(text) if stop == -1 else stop + 1
        row = text[at:stop]
        m = _FENCE.match(row)
        if m and fence is None:
            fence = m.group(1)[0]
        elif m and m.group(1)[0] == fence:
            fence = None
        elif fence is None:
            h = _HEADING.match(row)
            if (h and len(h.group(1)) <= level) or row.startswith(("{{shared.", "{{if.")):
                return at
        at = stop
    return len(text)


def lookup(cfg, root=None):
    """The settings the placeholders `setting.<key>` read, as `{"setting.<key>": text}`, in a fixed order."""
    docs = cfg.docs.strip("/")
    return {
        "setting.project": cfg.name or (os.path.basename(os.path.abspath(root)) if root else "(default)"),
        "setting.docs": docs,
        "setting.readme": cfg.readme,
        "setting.changes": "%s/%s" % (docs, cfg.changes_folder.strip("/")),
        "setting.goals": "%s/%s" % (docs, cfg.goals_folder.strip("/")),
        "setting.overview": cfg.markdown,
        "setting.baseline": cfg.baseline,
        "setting.bypass-env": cfg.bypass_env,
        "setting.manual": cfg.manual_folder.strip("/"),
        "setting.covers": cfg.covers_keyword,
    }


def render(text, values, sections=None, conditions=None, where="text", depth=0):
    """`text` with every placeholder filled in from `values` (`kind.key` -> text), `sections` (heading -> raw text of
    the implement workflow) and `conditions` (key -> bool)."""
    if depth > MAX_DEPTH:
        raise RenderError("%s: shared sections nest more than %d deep" % (where, MAX_DEPTH))
    sections = sections or {}
    conditions = conditions or {}
    out, pos, scan = [], 0, 0
    while True:
        m = _TOKEN.search(text, scan)
        if m is None:
            break
        out.append(text[pos:m.start()])
        pos = scan = m.end()
        if m.group(0) == "{{{{":
            out.append("{{")
            continue
        line = text.count("\n", 0, m.start()) + 1
        if m.group(1) is None:
            raise RenderError("%s:%d: a '{{' that starts no placeholder; write '{{{{' for a literal '{{'" % (where, line))
        kind, key = m.group(1), m.group(2).strip()
        alone = (m.start() == 0 or text[m.start() - 1] == "\n") and text[m.end():m.end() + 1] in ("", "\n")
        if kind == "if":
            if key not in conditions or not alone:
                raise RenderError("%s:%d: unknown or misplaced placeholder {{%s.%s}}" % (where, line, kind, key))
            pos += 1  # the marker's own line
            end = _section_end(text, pos)  # a heading under the marker: the section, up to the next heading of its level
            if end is None:
                bullet = _BULLET.match(text, pos)
                if bullet is None:
                    raise RenderError("%s:%d: {{if.%s}} has no bullet or heading under it" % (where, line, key))
                end = bullet.end()
            if conditions[key]:
                scan = pos  # keep what it governs, which is read on from here
            else:
                pos = scan = end
            continue
        if kind == "shared":
            if key not in sections or not alone:
                raise RenderError("%s:%d: no shared section %r, or it is not on a line of its own" % (where, line, key))
            value = render(sections[key], values, sections, conditions, "%s > %s" % (where, key), depth + 1)
        elif kind in ("setting", "agent", "text"):
            if "%s.%s" % (kind, key) not in values:
                raise RenderError("%s:%d: unknown placeholder {{%s.%s}}" % (where, line, kind, key))
            value = values["%s.%s" % (kind, key)]
        else:
            raise RenderError("%s:%d: unknown placeholder kind in {{%s.%s}}" % (where, line, kind, key))
        if value == "" and alone:
            pos = scan = m.end()
            if text[pos:pos + 1] == "\n":  # the line goes, and one blank line after it
                pos = scan = pos + 1
                if text[pos:pos + 1] == "\n":
                    pos = scan = pos + 1
            continue
        out.append(value.rstrip("\n") if alone else value)
    out.append(text[pos:])
    return "".join(out)
