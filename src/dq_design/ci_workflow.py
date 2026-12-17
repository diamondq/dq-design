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
"""The GitHub Actions workflow of `init --ci github` (TC-D92): check, build the site, upload, optionally deploy."""
import os

from . import workflow_pin

WORKFLOW_PATH = ".github/workflows/design-site.yml"
ENGINES = ("github",)
SITE_FOLDER = "_site"
DEFAULT_BRANCH_ONLY = ("github.event_name == 'push' && "
                       "github.ref == format('refs/heads/{0}', github.event.repository.default_branch)")

_HEAD = """# Written by `dq-design init --ci github`: checks the design on every push and pull request, builds the site and
# uploads it as an artifact.
name: design-site

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install dq-design
        run: {install}
      - name: Check the design
        run: dq-design check --strict
      - name: Build the site
        run: dq-design build --site {site}
      - uses: actions/upload-artifact@v4
        with:
          name: design-site
          path: {site}
"""

_PAGES_UPLOAD = """      - uses: actions/upload-pages-artifact@v3
        with:
          path: {site}
"""

_DEPLOY = """
  deploy:
    needs: build
    if: {condition}
    runs-on: ubuntu-latest
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{{{ steps.deployment.outputs.page_url }}}}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
"""


INSTALL_PIN = 'pip install "{pin}"'
INSTALL_SOURCE = "pip install ."
_SOURCE_NOTE = """# This file installs the checkout itself (`--from-source`, TC-D96), so the run tests the tool of the commit it checks
# out. It is for the dq-design repository only: a project that is not the tool itself should not use it.
"""


def render(public=False, version=None, from_source=False):
    """The text of the workflow; `public` adds the Pages deployment, `from_source` installs the checkout with no pin
    (TC-D96). PinError when the tool is not a tagged release and `from_source` is off."""
    install = INSTALL_SOURCE if from_source else INSTALL_PIN.format(pin=workflow_pin.pin_line(version))
    text = _HEAD.format(install=install, site=SITE_FOLDER)
    if from_source:
        first, rest = text.split("\n", 1)
        head, rest = rest.split("name: design-site", 1)
        text = first + "\n" + head + _SOURCE_NOTE + "name: design-site" + rest
    if public:
        text += _PAGES_UPLOAD.format(site=SITE_FOLDER) + _DEPLOY.format(condition=DEFAULT_BRANCH_ONLY)
    return text


def write(root, public=False, force=False, from_source=False):
    """Write the workflow under `root`; return (exit code, message). An existing file stays unless `force`."""
    if from_source and not os.path.isfile(os.path.join(root, "pyproject.toml")):
        return 1, "error: --from-source needs a pyproject.toml at the repository root (%s has none)" % root
    try:
        text = render(public, from_source=from_source)
    except workflow_pin.PinError as e:
        return 1, "error: %s" % e
    path = os.path.join(root, *WORKFLOW_PATH.split("/"))
    if os.path.exists(path) and not force:
        return 1, "error: %s already exists; give --force to overwrite it" % WORKFLOW_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return 0, "wrote %s%s" % (WORKFLOW_PATH, " (GitHub Pages deployment on the default branch)" if public else "")
