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
"""Language adapters for the source scan, one module per language (rust.py, python.py, wit.py, java.py). An adapter
(a subclass of base.Language) knows, for one language:

  extensions     the file extensions it reads
  comments       prefixes of a line that is only a comment (such a line holds no function, but its ids still count)
  functions()    the functions of a file: (line number, name, is_test, ignored) in order of appearance
  marker_tests   True when a test is marked by an attribute or annotation, so that a function named after a decision but
                 without the marker can be reported (`test-not-a-test`); False otherwise (Python, whose tests are
                 told by name: `[source] python_tests`)
  ignored_text, ignore_fix
                 how the language writes "skipped with no reason" and how to give one, for the `test-ignored` message

An adapter with no `functions()` (WIT) is scanned for ids only. The decision id of a test is taken from its name by
`DECISION_FN_RE` in impl_checks.py, built from `[source] test_name`, for every language alike (one rule for the project,
not one per language).
`[source] languages` in dq-design.toml picks the adapters; the default is rust, python and wit. To add a language, write
a module with a subclass and list it in ADAPTERS below.
"""
from .base import Language
from .java import Java
from .python import Python
from .rust import Rust
from .wit import Wit

ADAPTERS = {c.name: c() for c in (Rust, Python, Wit, Java)}
DEFAULT_LANGUAGES = ["rust", "python", "wit"]


def by_extension(names):
    """{extension: adapter} for the named adapters; an extension claimed twice is an error (ValueError)."""
    out = {}
    for name in names:
        for ext in ADAPTERS[name].extensions:
            if ext in out:
                raise ValueError("the extension %s belongs to both %s and %s" % (ext, out[ext].name, name))
            out[ext] = ADAPTERS[name]
    return out
