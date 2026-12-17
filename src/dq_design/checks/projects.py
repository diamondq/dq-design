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
"""Another project's ids (MI-D20, CX-D20): the ones cited as `<project>-<id>` and the ones with a prefix nobody knows."""
import contextlib
import io
import os

from .. import config
from ..grammar import Grammar
from ..model.build import build


class Projects:
    """The design trees of the listed projects that have a local checkout, each read once and only when it is cited.

    A project with no `path`, a folder that is missing, or a folder with no design tree is not checked (CX-D20 (2))."""

    def __init__(self, grammar):
        self.grammar = grammar
        self.models = {}
        self.grammars = {}  # project -> the Grammar of its checkout, for a project whose model was read (OV-D47)

    def model(self, project):
        """The model of a project's design tree, or None when it cannot be checked."""
        if project in self.models:
            return self.models[project]
        self.models[project] = None
        root = self.grammar.cfg.project_checkout(project, self.grammar.repo)
        if not root or not os.path.isdir(root):
            return None
        try:
            other = Grammar(config.load(root), root)
            if not os.path.isfile(os.path.join(other.docs, other.cfg.readme)):
                return None
            with contextlib.redirect_stderr(io.StringIO()):  # its own warnings are not ours to print
                self.models[project] = build(other, git_age=False)  # only its ids are read (TC-D87 (5))
            self.grammars[project] = other
        except Exception:  # a checkout that this version cannot read is not checked
            self.models[project] = None
        return self.models[project]

    def problem(self, project, ident):
        """Why `ident` cannot be cited in `project`, or None when it can, or when the project is not checked."""
        model = self.model(project)
        if model is None:
            return None
        if ident not in model["defined"]:
            return "does not exist in the checkout of %s" % project
        if model["tags"].get(ident, {}).get("word") == "superseded by":
            return "is superseded in the checkout of %s" % project
        return None


def skipped(grammar, rel):
    """True when the file `rel` lies under a folder of [checks] unknown_prefix_skip (CX-D21), by whole path segments."""
    return any(rel == d or rel.startswith(d.rstrip("/") + "/") for d in grammar.cfg.data["checks"]["unknown_prefix_skip"])


def check_lines(grammar, projects, prefixes, rel, lines, adv):
    """The findings about other projects' ids in the lines of one file (CX-D20 (1), (3)); each id once per file."""
    seen = set()
    unknown = not skipped(grammar, rel)
    for n, line in enumerate(lines, 1):
        if grammar.foreign_re:
            for project, ident in grammar.foreign_refs(line):
                if (project, ident) in seen:
                    continue
                seen.add((project, ident))
                why = projects.problem(project, ident)
                if why:
                    adv("project-id-unresolved", "%s:%d: %s-%s %s" % (rel, n, project, ident, why))
        for m in grammar.id_re.finditer(line if unknown else ""):
            ident = "%s-%s%s" % m.groups()
            if m.group(1) in prefixes or ident in seen:
                continue
            seen.add(ident)
            adv("id-unknown-prefix", "%s:%d: %s has the prefix %s, which is no subsystem of this project; if it is "
                "another project's id, list the project in [projects] and write <project>-%s" % (
                    rel, n, ident, m.group(1), ident))
