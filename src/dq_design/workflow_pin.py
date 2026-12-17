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
"""The pin of a generated workflow: the tagged git dependency that installs this tool (TR-D22)."""
import re

from . import package_version

REPO_URL = "https://github.com/diamondq/dq-design.git"
_VERSION = re.compile(r"\d+\.\d+\.\d+")
_PIN = re.compile(r"dq-design @ git\+" + re.escape(REPO_URL) + r"@v(\d+\.\d+\.\d+)(?![\w.])")


class PinError(ValueError):
    """The running tool is not a tagged release, so no pin that exists can be written."""


def pin_line(version=None):
    """The pin line for `version` (default: the installed tool); PinError unless it is a release `X.Y.Z`."""
    version = package_version() if version is None else version
    if not _VERSION.fullmatch(version):
        raise PinError("dq-design version %r is not a tagged release (a release version is X.Y.Z), so there is no "
                       "tag to pin a workflow to; run a released dq-design" % version)
    return "dq-design @ git+%s@v%s" % (REPO_URL, version)


def read_pin(text):
    """The version of the first pin line found in `text`, or None when it has no pin."""
    found = _PIN.search(text)
    return found.group(1) if found else None
