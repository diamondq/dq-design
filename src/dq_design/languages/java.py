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
"""Java: a test is a method under a JUnit annotation (`@Test`, `@ParameterizedTest`, ...); `@Disabled` / `@Ignore` with no
reason is a bare skip. A method is a declaration line with a return type before the name."""
import re

from .base import Language, annotation_block


class Java(Language):
    name = "java"
    extensions = (".java",)
    marker_tests = True
    ignored_text = "@Disabled"
    ignore_fix = '@Disabled("why")'
    METHOD_RE = re.compile(
        r"^\s*(?:@[\w.]+(?:\([^)]*\))?\s+)*(?:(?:public|protected|private|static|final|abstract|synchronized|default)\s+)*"
        r"(?:<[^>]+>\s+)?([\w.<>\[\],?]+)\s+([a-z][A-Za-z0-9_]*)\s*\([^;]*$")
    NOT_A_TYPE = {"return", "new", "else", "throw", "case", "assert", "yield", "goto"}
    TEST_RE = re.compile(r"@(?:[\w.]+\.)?(?:Test|ParameterizedTest|RepeatedTest|TestFactory)\b")
    BARE_IGNORE_RE = re.compile(r"@(?:[\w.]+\.)?(?:Disabled|Ignore)(?:\s*\(\s*(?:\"\s*\")?\s*\)|(?!\s*\())")

    def functions(self, lines):
        for n, line in enumerate(lines, 1):
            if line.lstrip().startswith(self.comments + ("*", "/*")):
                continue
            m = self.METHOD_RE.match(line)
            if not m or m.group(1) in self.NOT_A_TYPE:
                continue
            block = annotation_block(lines, n - 1, line, self.comments)  # CS-D11: annotations may span lines
            is_test = bool(self.TEST_RE.search(block))
            yield n, m.group(2), is_test, is_test and bool(self.BARE_IGNORE_RE.search(block))
