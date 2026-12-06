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
