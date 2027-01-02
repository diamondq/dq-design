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
import os

__version__ = "0.3.18"  # TC-D142: the one version; `pyproject.toml` reads it as its dynamic version

VERSION_ENV = "DQ_DESIGN_VERSION"  # TC-D142: makes the tool act as that version, for the gate and for `init`


def package_version():
    """The version of the running tool (TC-D142): the override `DQ_DESIGN_VERSION` when it is set and not empty, else
    `__version__`. The package metadata is not read, and there is no `dev` value. This is the only reader of the
    override."""
    return os.environ.get(VERSION_ENV) or __version__
