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
"""dq-design: manages a project's design (status overview and consistency checks over a design-docs tree)."""
from importlib import metadata


def package_version():
    """Installed dq-design version string, or 'dev' if package metadata is unavailable (TC-D9)."""
    try:
        return metadata.version("dq-design")
    except metadata.PackageNotFoundError:
        return "dev"
