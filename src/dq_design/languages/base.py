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
"""The interface of a language adapter (see the package docstring)."""
import re

STRING_RE = re.compile(r'"(?:[^"\\]|\\.)*"')


def blank_strings(text):
    """CS-D11: the contents of each string literal become `_` (white space stays, so `""` and `" "` still read as an
    empty reason), so a `"@Test"` in a value is no annotation."""
    return STRING_RE.sub(lambda m: re.sub(r"\S", "_", m.group(0)[1:-1]).join('""'), text)


def annotation_block(lines, index, head, comments, skip_comments=False):
    """CS-D11: the text of the annotations of the declaration on lines[index]: `head` (the part of that line before the
    declaration) plus the lines above it, up to a blank line, a comment (skipped instead when `skip_comments`) or the
    end of the previous statement or member (`;`, `{`, `}`), joined, with string contents blanked. A line inside open
    parentheses is part of the block whatever it ends with (`@CsvSource({` ... `})`)."""
    parts, depth, j = [blank_strings(head)], 0, index - 1
    while j >= 0:
        raw = lines[j].strip()
        if raw.startswith(comments + ("*", "/*")) and (skip_comments or depth > 0):
            j -= 1
            continue
        if not raw or raw.startswith(comments + ("*", "/*")):
            break
        text = blank_strings(raw)
        if depth <= 0 and text.endswith((";", "{", "}")):
            break
        parts.append(text)
        depth += text.count(")") - text.count("(")
        j -= 1
    return " ".join(reversed(parts))


class Language:
    name = ""
    extensions = ()
    comments = ("//",)
    marker_tests = False
    ignored_text = ""
    ignore_fix = ""

    def functions(self, lines):
        """Yields (line number, name, is_test, ignored) for each function of a file, in order of appearance."""
        return iter(())
