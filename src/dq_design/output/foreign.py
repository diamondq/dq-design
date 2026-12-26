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
"""Links to another project's ids, through its local checkout (OV-D47).

A cited `<project>-<id>` of a project with a `path` in `[projects]` (MC-D7) links to the id's definition in that
checkout: its anchor in the HTML copy the other project built itself, when that copy exists, else its Markdown file.
The links hold the checkout's path, so only the HTML pages, which are not committed, may use them (`MC-D8` (7))."""
import os
import pathlib
import urllib.parse

from ..checks.projects import Projects


class ForeignLinks:
    """Resolves `(project, id)` to a link target, reading each checkout once."""

    def __init__(self, grammar):
        self.grammar = grammar
        self.projects = Projects(grammar)

    def href(self, project, ident):
        """A `file:` link to the definition of `ident` in the checkout of `project`, or None when the project has no
        readable checkout or does not define the id (the text then stays plain)."""
        model = self.projects.model(project)
        if model is None:
            return None
        rel = model["defined"].get(ident)
        if rel is None:
            return None
        other = self.projects.grammars[project]
        anchor = None if other.whole_file_id_re.fullmatch(ident) else ident  # a change or a goal has no anchor (OV-D11, CX-D47)
        page = os.path.join(other.repo, *other.cfg.html.split("/"))
        built = os.path.join(os.path.splitext(page)[0] + ".files", *rel.split("/")) + ".html"
        if os.path.isfile(built):
            return pathlib.Path(built).as_uri() + ("#" + urllib.parse.quote(anchor) if anchor else "")
        return pathlib.Path(os.path.join(other.repo, *rel.split("/"))).as_uri()


def links(grammar):
    """The `ForeignLinks` of a run, or None when the project lists no other project; made once per grammar."""
    if not grammar.foreign_re or getattr(grammar, "site_mode", False):  # OV-D53: a checkout path is no site link
        return None
    if getattr(grammar, "foreign_links", None) is None:
        grammar.foreign_links = ForeignLinks(grammar)
    return grammar.foreign_links
