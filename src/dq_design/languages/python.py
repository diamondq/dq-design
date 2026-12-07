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
"""Python: a `def` is a test when its name matches one of the glob patterns of `[source] python_tests` (CS-D7);
checks.source.scan_source sets `test_patterns` from the config."""
import fnmatch
import re

from .base import Language


class Python(Language):
    name = "python"
    extensions = (".py",)
    comments = ("#",)
    FN_RE = re.compile(r"\bdef\s+([a-z][a-z0-9_]*)")
    test_patterns = ("test_*",)

    def functions(self, lines):
        for n, line in enumerate(lines, 1):
            if line.lstrip().startswith(self.comments):
                continue
            m = self.FN_RE.search(line)
            if m:
                name = m.group(1)
                yield n, name, any(fnmatch.fnmatchcase(name, p) for p in self.test_patterns), False
