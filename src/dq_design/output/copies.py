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
"""HTML copies of the design docs, for the overview page to link to (OV-D11, OV-D12, OV-D22).

Every Markdown file of the docs folder, and a CHANGELOG.md at the repository root (OV-D40), is rendered to HTML with
markdown-it-py (TR-D13): CommonMark with tables, raw HTML shown as text (the docs write placeholders such as `<id>`). The copies go into a folder next to the page, each at
its path in the repository with `.html` added. Each id gets an anchor on the element that defines it: the list item of a
decision, question or research topic (`- **XX-Dn** ...`) and the heading of an implementation item (`### XX-In ...`);
every other heading gets a GitHub-style slug. A link to another Markdown file of the docs folder opens that file's copy;
any other relative link opens the original file. Every defined id in prose and inline code links to its definition
(OV-D22), except on its own definition, inside an existing link, or in a code block.

A copy is rewritten only when its source, the renderer, or the targets of the ids it mentions changed: its first line
holds a stamp made from them, and a copy whose stamp still matches is left alone. Copies whose source is gone are
removed.
"""
import hashlib
import html
import os
import posixpath
import re
import urllib.parse

import markdown_it
from markdown_it import MarkdownIt
from markdown_it.token import Token

from .. import atomic
from ..grammar import STUB_TEXT
from . import icon as icon_out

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

CHANGELOG = "CHANGELOG.md"  # OV-D40: the one file outside the docs folder that gets a copy, at the repository root


def has_changelog(repo):
    """Whether the repository root holds a CHANGELOG.md, spelled so, on any file system (OV-D40)."""
    return CHANGELOG in os.listdir(repo) and os.path.isfile(os.path.join(repo, CHANGELOG))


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


def _href(href, path, docs, back, sources=None):
    """A relative link of the file `path` (repository-relative), made to work from its copy: a link to a Markdown file
    of the docs folder, or to the changelog when it has a copy (OV-D40; it is then in `sources`), opens that file's
    copy, any other relative link the original file. `back` is the way from the copy's folder to the folder of the
    original."""
    parts = urllib.parse.urlsplit(href)
    if parts.scheme or parts.netloc or not parts.path or href.startswith("/"):
        return href
    frag = "#" + parts.fragment if parts.fragment else ""
    target = posixpath.normpath(posixpath.join(posixpath.dirname(path), urllib.parse.unquote(parts.path)))
    in_docs = docs in ("", ".") or target.startswith(docs.rstrip("/") + "/")
    copied = in_docs or (target == CHANGELOG and target in (sources or ()))
    if target.endswith(".md") and copied and not target.startswith("../"):
        return urllib.parse.quote(posixpath.relpath(target, posixpath.dirname(path) or ".")) + ".html" + frag
    return urllib.parse.quote(posixpath.join(back, parts.path)) + frag


def _id_href(ident, target, path, whole_file_id_re):
    """The relative link from the copy of `path` to the definition of `ident` in `target` (OV-D22): `#<id>` when in the
    same file, `<rel>.html#<id>` otherwise, and without an anchor for a change or a goal (CX-D47)."""
    anchor = None if (whole_file_id_re and whole_file_id_re.fullmatch(ident)) else ident
    if target == path and anchor:
        return "#" + anchor
    rel = posixpath.relpath(target, posixpath.dirname(path) or ".")
    return urllib.parse.quote(rel) + ".html" + ("#" + anchor if anchor else "")


# OV-D23: a relative path of a Markdown file in the docs folder, in prose or inline code, links to its copy. The
# lookbehind keeps it out of a URL or an absolute path; at least one folder before the file name keeps a bare file name.
_PATH_RE = re.compile(r"(?<![\w./\\-])((?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+\.md)(?![\w-])")


def _split_paths(content, path, docs, back, sources):
    """Splits `content` into text and link tokens for every relative path of a Markdown file in `sources` (paths
    relative to the repository; OV-D23). Returns (tokens, changed)."""
    out, pos, changed = [], 0, False
    for m in _PATH_RE.finditer(content):
        rel = m.group(1)
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), rel))
        if target not in sources:
            continue
        if m.start() > pos:
            t = Token("text", "", 0)
            t.content = content[pos:m.start()]
            out.append(t)
        a = Token("link_open", "a", 1)
        a.attrSet("href", _href(rel, path, docs, back, sources))
        lbl = Token("text", "", 0)
        lbl.content = rel
        out.extend([a, lbl, Token("link_close", "a", -1)])
        pos = m.end()
        changed = True
    if not changed:
        return None, False
    if pos < len(content):
        t = Token("text", "", 0)
        t.content = content[pos:]
        out.append(t)
    return out, True


def _link_paths(children, path, docs, back, sources):
    """OV-D23 for a token list: link each relative docs path in text and inline code, skipping an existing link."""
    out, depth = [], 0
    for c in children:
        if c.type == "link_open":
            depth += 1
            out.append(c)
        elif c.type == "link_close":
            depth = max(0, depth - 1)
            out.append(c)
        elif depth == 0 and c.type in ("text", "code_inline"):
            pieces, changed = _split_paths(c.content, path, docs, back, sources)
            if not changed:
                out.append(c)
            elif c.type == "code_inline":
                out.extend([Token("code_open", "code", 1)])
                out.extend(pieces)
                out.append(Token("code_close", "code", -1))
            else:
                out.extend(pieces)
        else:
            out.append(c)
    return out


def _split_ids(content, path, defined, id_link_re, whole_file_id_re, skip_first=None, foreign_re=None, foreign=None):
    """Splits `content` into text and link tokens for every defined id it contains, skipping the first match of
    `skip_first` (the id's own definition). A `<project>-<id>` that `foreign` resolves links into that project's
    checkout (OV-D47). Returns (tokens, changed, skip_remaining)."""
    out, pos, changed = [], 0, False
    found = [(m, False) for m in id_link_re.finditer(content)]
    if foreign_re and foreign:
        found = sorted(found + [(m, True) for m in foreign_re.finditer(content)], key=lambda pair: pair[0].start())
    for m, other in found:
        if m.start() < pos:
            continue
        ident = m.group(0)
        if other:
            href = foreign.href(m.group(1), m.group(2))
            if href is None:
                continue
        else:
            if skip_first == ident:
                skip_first = None
                continue
            target = defined.get(ident)
            if target is None:
                continue
            href = _id_href(ident, target, path, whole_file_id_re)
        if m.start() > pos:
            t = Token("text", "", 0)
            t.content = content[pos:m.start()]
            out.append(t)
        a = Token("link_open", "a", 1)
        a.attrSet("href", href)
        lbl = Token("text", "", 0)
        lbl.content = ident
        out.extend([a, lbl, Token("link_close", "a", -1)])
        pos = m.end()
        changed = True
    if not changed:
        return None, False, skip_first
    if pos < len(content):
        t = Token("text", "", 0)
        t.content = content[pos:]
        out.append(t)
    return out, True, skip_first


def _link_stub(children, ident, path, archive):
    """OV-D59 (1): the text `Archived: see archive.md.` of the stub of `ident` becomes a link to the entry of that id in the
    copy of its archive.md. `archive` maps an id to the archive.md that holds its entry; a stub with no entry stays text."""
    target = archive.get(ident)
    if not target:
        return children
    out = []
    for c in children:
        pos = c.content.find(STUB_TEXT) if c.type == "text" else -1
        if pos < 0:
            out.append(c)
            continue
        href = urllib.parse.quote(posixpath.relpath(target, posixpath.dirname(path) or ".")) + ".html#" + ident
        for part, kind in ((c.content[:pos], "text"), (STUB_TEXT, "link"), (c.content[pos + len(STUB_TEXT):], "text")):
            if kind == "link":
                a = Token("link_open", "a", 1)
                a.attrSet("href", href)
                lbl = Token("text", "", 0)
                lbl.content = part
                out.extend([a, lbl, Token("link_close", "a", -1)])
            elif part:
                t = Token("text", "", 0)
                t.content = part
                out.append(t)
    return out


def _break_after_title(children):
    """OV-D61: in the inline tokens of a definition's list item (`**XX-Dn** *(tag)* **Title.** text`), a hard line break
    follows the bold title (MI-D54), whether the text is on the next line (MI-D55) or on the same one. The tokens are
    returned as they were when the line has no title."""
    strongs = [i for i, c in enumerate(children) if c.type == "strong_open" or c.type == "strong_close"]
    if len(strongs) < 4 or children[strongs[0]].type != "strong_open" or children[strongs[1]].type != "strong_close":
        return children
    open_i, close_i = strongs[2], strongs[3]
    if children[open_i].type != "strong_open" or children[close_i].type != "strong_close":
        return children
    between = children[strongs[1] + 1:open_i]
    in_em = False
    for c in between:  # only the tag, in emphasis, sits between the id and the title
        if c.type == "em_open" and not in_em:
            in_em = True
        elif c.type == "em_close" and in_em:
            in_em = False
        elif c.type != "text" or not (in_em or not c.content.strip()):
            return children
    inner = "".join(c.content for c in children[open_i + 1:close_i])
    if not inner.endswith(".") or not inner.strip(". "):
        return children
    rest = [c for c in children[close_i + 1:close_i + 3] if c.type != "text" or c.content] + children[close_i + 3:]
    if not rest:
        return children
    if rest[0].type in ("softbreak", "hardbreak"):
        return children[:close_i + 1] + [Token("hardbreak", "br", 0)] + rest[1:]
    if rest[0].type == "text" and rest[0].content.startswith(" "):
        rest[0].content = rest[0].content.lstrip(" ")
        return children[:close_i + 1] + [Token("hardbreak", "br", 0)] + rest
    return children


def render(text, path, docs, back, def_re, item_head_re, defined=None, id_link_re=None, whole_file_id_re=None,
           sources=None, foreign_re=None, foreign=None, archive=None):
    """The body of one copy: `text` (the Markdown of `path`) as HTML, with the anchors and links described above.
    `def_re` matches the start of a definition's list item (`**XX-Dn**`), `item_head_re` an implementation item's heading. When
    `defined` and `id_link_re` are given, every defined id in prose and inline code becomes a link to its definition
    (OV-D22). `sources`, when given, is the set of Markdown files that have a copy (relative to the repository): a
    relative path of one of them in prose or inline code becomes a link to its copy (OV-D23). The changelog defines
    nothing, so every id in it links (OV-D40). `archive` maps each archived id to the archive.md that holds its entry
    (OV-D59): the stub of such an id links to the entry, and in that archive.md the `## <id>` heading of each entry
    carries the anchor, which is not a definition (MI-D48 (1))."""
    md = renderer()
    archive = archive or {}
    entries = {i for i, f in archive.items() if f == path}
    tokens = md.parse(text)
    used = set()
    skip_def = {}  # index of an inline token -> the id it defines, which must not link to itself
    defines = path != CHANGELOG and not entries
    for i, t in enumerate(tokens):
        name = None
        if t.type == "heading_open":
            content = tokens[i + 1].content
            m = item_head_re.match(content) if defines else None
            if content.strip() in entries:
                name = content.strip()
            elif m:
                skip_def[i + 1] = m.group(1)
                name = m.group(1) if m.group(1) not in used else slug(content, used)
            else:
                name = slug(content, used)
                if defined and whole_file_id_re:
                    cm = whole_file_id_re.match(content.lstrip())
                    if cm and defined.get(cm.group(0)) == path:
                        skip_def[i + 1] = cm.group(0)
        elif t.type == "list_item_open":
            j = i + 1
            while j < len(tokens) and tokens[j].type == "paragraph_open":
                j += 1
            if j < len(tokens) and tokens[j].type == "inline":
                m = def_re.match(tokens[j].content) if defines else None
                if m:
                    skip_def[j] = m.group(1)
                    if m.group(1) not in used:
                        name = m.group(1)
        if name:
            used.add(name)
            t.attrSet("id", name)
        if t.type == "inline" and t.children:
            skip_first = skip_def.get(i)
            link_depth = 0
            new_children = []
            if skip_first and tokens[i - 1].type != "heading_open" and defines:
                t.children = _break_after_title(t.children)
            for c in t.children:
                if c.type == "link_open":
                    if c.attrGet("href"):
                        c.attrSet("href", _href(c.attrGet("href"), path, docs, back, sources))
                    link_depth += 1
                    new_children.append(c)
                elif c.type == "link_close":
                    link_depth = max(0, link_depth - 1)
                    new_children.append(c)
                elif defined and id_link_re and link_depth == 0 and c.type in ("text", "code_inline"):
                    pieces, changed, skip_first = _split_ids(
                        c.content, path, defined, id_link_re, whole_file_id_re, skip_first, foreign_re, foreign)
                    if not changed:
                        new_children.append(c)
                    elif c.type == "code_inline":
                        new_children.append(Token("code_open", "code", 1))
                        new_children.extend(pieces)
                        new_children.append(Token("code_close", "code", -1))
                    else:
                        new_children.extend(pieces)
                else:
                    new_children.append(c)
            t.children = new_children
            if archive and skip_def.get(i) in archive:
                t.children = _link_stub(t.children, skip_def[i], path, archive)
            if sources:
                t.children = _link_paths(t.children, path, docs, back, sources)
    return md.renderer.render(tokens, md.options, {})


def prune_folder(folder, keep, copies_folder):
    """OV-D52 (4): removes every file under `folder` that the run did not write, and the folders left empty. `keep` is the
    paths the run wrote; everything under `copies_folder` was just brought up to date by `write_copies`. Returns the count."""
    keep = {os.path.normcase(os.path.abspath(p)) for p in keep}
    inside = os.path.normcase(os.path.abspath(copies_folder)) + os.sep
    removed = 0
    for dirpath, dirnames, filenames in os.walk(folder, topdown=False):
        for name in filenames:
            path = os.path.normcase(os.path.abspath(os.path.join(dirpath, name)))
            if path not in keep and not path.startswith(inside):
                os.remove(os.path.join(dirpath, name))
                removed += 1
        if os.path.abspath(dirpath) != os.path.abspath(folder) and not os.listdir(dirpath):
            os.rmdir(dirpath)
    return removed


def stamp_base(docs, folder, def_re, item_head_re, id_link_re=None, whole_file_id_re=None, foreign_re=None, icon=None):
    """What every copy depends on besides its own source: this renderer (its code and markdown-it-py's version), the
    docs folder, where the copies live, the id patterns and, when there is one, the icon (OV-D58 (4))."""
    with open(__file__, "rb") as fh:
        h = hashlib.sha256(fh.read())
    parts = [markdown_it.__version__, docs, folder, def_re.pattern, item_head_re.pattern]
    if id_link_re is not None:
        parts.append(id_link_re.pattern)
    if whole_file_id_re is not None:
        parts.append(whole_file_id_re.pattern)
    if foreign_re is not None:
        parts.append(foreign_re.pattern)
    for part in parts:
        h.update(b"\0" + part.encode("utf-8"))
    if icon:  # no icon leaves the stamp as it was
        h.update(b"\0icon " + icon[0].encode("ascii") + b"\0" + icon[1])
    return h


def write_copies(repo, docs, folder, def_re, item_head_re, defined=None, id_link_re=None, whole_file_id_re=None,
                 foreign_re=None, foreign=None, icon=None, archive=None):
    """Brings the copies folder up to date with every Markdown file under the docs folder (`docs`, relative to `repo`)
    and the changelog at the root of `repo` (OV-D40): writes the copies that are missing or stale, removes those whose source is gone. Returns (written, kept, removed).
    `foreign_re` and `foreign` (`foreign.py`) link another project's ids through its checkout (OV-D47)."""
    base = stamp_base(docs, folder, def_re, item_head_re, id_link_re, whole_file_id_re, foreign_re, icon)
    want = {}
    for dirpath, dirnames, filenames in os.walk(os.path.join(repo, *docs.split("/"))):
        dirnames.sort()
        for name in sorted(filenames):
            if name.endswith(".md"):
                src = os.path.join(dirpath, name)
                rel = os.path.relpath(src, repo).replace("\\", "/")
                target = os.path.join(folder, *rel.split("/")) + ".html"
                want[os.path.normcase(target)] = (rel, src, target)
    if has_changelog(repo):
        target = os.path.join(folder, CHANGELOG) + ".html"
        want[os.path.normcase(target)] = (CHANGELOG, os.path.join(repo, CHANGELOG), target)
    sources = {rel for rel, _, _ in want.values()}
    written = kept = removed = 0
    for rel, src, target in sorted(want.values()):
        with open(src, "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-8").replace("\r\n", "\n")
        h = base.copy()
        h.update(b"\0" + raw)
        if defined is not None and id_link_re is not None:
            # OV-D12, OV-D22: track the target of every id this file mentions so adding, moving or removing a
            # definition refreshes the copies that need it.
            for ident in sorted(set(id_link_re.findall(text))):
                h.update(("\0%s=%s" % (ident, defined.get(ident) or "")).encode("utf-8"))
                if archive and ident in archive:  # OV-D59: a stub gains or loses its entry, an archive its anchors
                    h.update(("\0archive %s=%s" % (ident, archive[ident])).encode("utf-8"))
        if foreign_re is not None and foreign:  # OV-D47: where each cited id of another project now links
            for project, ident in sorted({(m.group(1), m.group(2)) for m in foreign_re.finditer(text)}):
                h.update(("\0%s-%s=%s" % (project, ident, foreign.href(project, ident) or "")).encode("utf-8"))
        # OV-D12, OV-D23: a path named here that gets, or loses, a copy changes the copy.
        for ref in sorted({m.group(1) for m in _PATH_RE.finditer(text)}):
            found = posixpath.normpath(posixpath.join(posixpath.dirname(rel), ref)) in sources
            h.update(("\0path %s=%d" % (ref, found)).encode("utf-8"))
        first = "<!DOCTYPE html><!-- dq-design copy %s -->" % h.hexdigest()[:24]
        if os.path.exists(target):
            with open(target, encoding="utf-8") as fh:
                if fh.readline().rstrip("\n") == first:
                    kept += 1
                    continue
        back = os.path.relpath(os.path.dirname(src), os.path.dirname(target)).replace("\\", "/")
        original = posixpath.join(back, posixpath.basename(rel))
        page = ("%s\n<html lang=en><meta charset=utf-8><meta name=viewport content=\"width=device-width\">%s"
                "<title>%s</title><style>%s</style><body>\n"
                '<div class="src"><a href="%s">%s</a> &mdash; rendered by dq-design for the design overview; edit '
                "the file itself</div>\n<main>\n%s</main>\n</body></html>\n" % (
                    first, icon_out.link(icon), html.escape(rel), CSS, html.escape(urllib.parse.quote(original)), html.escape(rel),
                    render(text, rel, docs, back, def_re, item_head_re, defined, id_link_re, whole_file_id_re, sources,
                           foreign_re, foreign, archive)))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        atomic.write_text(target, page)  # OV-D57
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
