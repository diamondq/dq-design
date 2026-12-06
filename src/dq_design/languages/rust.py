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
"""Rust: a test is a `fn` under an attribute that contains `test` (`#[test]`, `#[tokio::test]`)."""
import re

from .base import Language


class Rust(Language):
    name = "rust"
    extensions = (".rs",)
    marker_tests = True
    ignored_text = "#[ignore]d"
    ignore_fix = '#[ignore = "why"]'
    FN_RE = re.compile(r"\bfn\s+([a-z][a-z0-9_]*)")
    BARE_IGNORE_RE = re.compile(r"#\[ignore(?:\s*=\s*\"\s*\")?\]")

    def functions(self, lines):
        for n, line in enumerate(lines, 1):
            if line.lstrip().startswith(self.comments):
                continue
            m = self.FN_RE.search(line)
            if not m:
                continue
            attrs, j = [line[:m.start()]], n - 2
            while j >= 0 and lines[j].strip().startswith(("#[", "//")):
                if lines[j].strip().startswith("#["):
                    attrs.append(lines[j])
                j -= 1
            is_test = any("test" in a for a in attrs)
            yield n, m.group(1), is_test, is_test and any(self.BARE_IGNORE_RE.search(a) for a in attrs)
