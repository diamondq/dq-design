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
"""HTML copies of the design docs, for the overview page to link to (OV-D11, OV-D12).

Every Markdown file of the docs folder is rendered to HTML with markdown-it-py (TR-D13): CommonMark with tables, raw
HTML shown as text (the docs write placeholders such as `<id>`). The copies go into a folder next to the page, each at
its path in the repository with `.html` added. Each id gets an anchor on the element that defines it: the list item of a
decision, question or research topic (`- **XX-Dn** ...`) and the heading of an implementation item (`### XX-In ...`);
every other heading gets a GitHub-style slug. A link to another Markdown file of the docs folder opens that file's copy;
any other relative link opens the original file.

A copy is rewritten only when its source or the renderer changed: its first line holds a stamp made from both, and a
copy whose stamp still matches is left alone. Copies whose source is gone are removed.
"""
import hashlib
import html
import os
import posixpath
import re
import urllib.parse

import markdown_it
from markdown_it import MarkdownIt

CSS = """
body{font:14px/1.5 system-ui,sans-serif;margin:0;color:#1b1f24;background:#fff}
.src{padding:.45rem 1rem;color:#59636e;background:#f6f8fa;border-bottom:1px solid #d1d9e0;font-size:13px}
main{max-width:60rem;padding:.5rem 1.5rem 3rem}
h1,h2,h3,h4{line-height:1.25;margin:1.4rem 0 .6rem}h1{font-size:1.6rem}h2{font-size:1.3rem;padding-bottom:.25rem;
border-bottom:1px solid #d1d9e0}h3{font-size:1.1rem}h4{font-size:1rem}
p,ul,ol,table,pre{margin:0 0 .8rem}ul,ol{padding-left:1.6rem}li>ul,li>ol{margin:.15rem 0}li+li{margin-top:.15rem}
code{font:12.5px ui-monospace,SFMono-Regular,Consolas,monospace;background:#eff1f3;padding:.1rem .3rem;border-radius:4px}
pre{background:#f6f8fa;padding:.7rem 1rem;border-radius:6px;overflow-x:auto}pre code{background:none;padding:0}
table{border-collapse:collapse;display:block;overflow-x:auto;max-width:100%;font-size:13px}
th,td{border:1px solid #d1d9e0;padding:.3rem .6rem;text-align:left;vertical-align:top}th{background:#f6f8fa}
a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}
[id]{scroll-margin-top:30vh}:target{background:#fff3b0;outline:4px solid #fff3b0}
"""

_MD = None


def renderer():
    global _MD
    if _MD is None:
        _MD = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])
    return _MD


def slug(text, used):
    """A heading's anchor the way GitHub makes it: lower case, punctuation dropped, spaces to dashes; -1, -2 for a
    repeat."""
    base = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    name, n = base, 0
    while name in used:
        n += 1
        name = "%s-%d" % (base, n)
    return name


def _href(href, path, docs, back):
    """A relative link of the file `path` (repository-relative), made to work from its copy: a link to a Markdown file
    of the docs folder opens that file's copy, any other relative link the original file. `back` is the way from the
    copy's folder to the folder of the original."""
    parts = urllib.parse.urlsplit(href)
    if parts.scheme or parts.netloc or not parts.path or href.startswith("/"):
        return href
    frag = "#" + parts.fragment if parts.fragment else ""
    target = posixpath.normpath(posixpath.join(posixpath.dirname(path), urllib.parse.unquote(parts.path)))
    in_docs = docs in ("", ".") or target.startswith(docs.rstrip("/") + "/")
    if target.endswith(".md") and in_docs and not target.startswith("../"):
        return urllib.parse.quote(posixpath.relpath(target, posixpath.dirname(path) or ".")) + ".html" + frag
    return urllib.parse.quote(posixpath.join(back, parts.path)) + frag


def render(text, path, docs, back, def_re, item_head_re):
    """The body of one copy: `text` (the Markdown of `path`) as HTML, with the anchors and links described above.
    `def_re` matches the start of a definition's list item (`**XX-Dn**`), `item_head_re` an item's heading."""
    md = renderer()
    tokens = md.parse(text)
    used = set()
    for i, t in enumerate(tokens):
        name = None
        if t.type == "heading_open":
            content = tokens[i + 1].content
            m = item_head_re.match(content)
            name = m.group(1) if m and m.group(1) not in used else slug(content, used)
        elif t.type == "list_item_open":
            j = i + 1
            while j < len(tokens) and tokens[j].type == "paragraph_open":
                j += 1
            if j < len(tokens) and tokens[j].type == "inline":
                m = def_re.match(tokens[j].content)
                if m and m.group(1) not in used:
                    name = m.group(1)
        if name:
            used.add(name)
            t.attrSet("id", name)
        if t.type == "inline" and t.children:
            for c in t.children:
                if c.type == "link_open" and c.attrGet("href"):
                    c.attrSet("href", _href(c.attrGet("href"), path, docs, back))
    return md.renderer.render(tokens, md.options, {})


def stamp_base(docs, folder, def_re, item_head_re):
    """What every copy depends on besides its own source: this renderer (its code and markdown-it-py's version), the
    docs folder, where the copies live, and the id patterns."""
    with open(__file__, "rb") as fh:
        h = hashlib.sha256(fh.read())
    for part in (markdown_it.__version__, docs, folder, def_re.pattern, item_head_re.pattern):
        h.update(b"\0" + part.encode("utf-8"))
    return h


def write_copies(repo, docs, folder, def_re, item_head_re):
    """Brings the copies folder up to date with every Markdown file under the docs folder (`docs`, relative to `repo`):
    writes the copies that are missing or stale, removes those whose source is gone. Returns (written, kept, removed)."""
    base = stamp_base(docs, folder, def_re, item_head_re)
    want = {}
    for dirpath, dirnames, filenames in os.walk(os.path.join(repo, *docs.split("/"))):
        dirnames.sort()
        for name in sorted(filenames):
            if name.endswith(".md"):
                src = os.path.join(dirpath, name)
                rel = os.path.relpath(src, repo).replace("\\", "/")
                target = os.path.join(folder, *rel.split("/")) + ".html"
                want[os.path.normcase(target)] = (rel, src, target)
    written = kept = removed = 0
    for rel, src, target in sorted(want.values()):
        with open(src, "rb") as fh:
            raw = fh.read()
        h = base.copy()
        h.update(b"\0" + raw)
        first = "<!DOCTYPE html><!-- dq-design copy %s -->" % h.hexdigest()[:24]
        if os.path.exists(target):
            with open(target, encoding="utf-8") as fh:
                if fh.readline().rstrip("\n") == first:
                    kept += 1
                    continue
        text = raw.decode("utf-8").replace("\r\n", "\n")
        back = os.path.relpath(os.path.dirname(src), os.path.dirname(target)).replace("\\", "/")
        original = posixpath.join(back, posixpath.basename(rel))
        page = ("%s\n<html lang=en><meta charset=utf-8><meta name=viewport content=\"width=device-width\">"
                "<title>%s</title><style>%s</style><body>\n"
                '<div class="src"><a href="%s">%s</a> &mdash; rendered by dq-design for the design overview; edit '
                "the file itself</div>\n<main>\n%s</main>\n</body></html>\n" % (
                    first, html.escape(rel), CSS, html.escape(urllib.parse.quote(original)), html.escape(rel),
                    render(text, rel, docs, back, def_re, item_head_re)))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page)
        written += 1
    if os.path.isdir(folder):
        for dirpath, dirnames, filenames in os.walk(folder, topdown=False):
            for name in filenames:
                path = os.path.join(dirpath, name)
                if os.path.normcase(path) not in want:
                    os.remove(path)
                    removed += 1
            if dirpath != folder and not os.listdir(dirpath):
                os.rmdir(dirpath)
    return written, kept, removed
