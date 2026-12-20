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
"""The icon of the generated HTML pages (OV-D58, P-C108).

`[output] icon` names a file (`.svg`, `.png` or `.ico`, at most 16 KB). `load` reads it once per run; `link` is the one
`<link rel=icon>` tag, with the bytes as a `data:` URI, that the overview, the deferred pages and the HTML copies all
carry in their heads.
"""
import base64
import os

from .. import config

MAX_BYTES = 16 * 1024
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon"}


def mime_of(rel):
    """The MIME type of an icon path from its extension, or None for an extension that is not allowed."""
    return MIME.get(os.path.splitext(rel)[1].lower())


def load(cfg, repo):
    """OV-D58 (1), (2), (3): (mime, bytes) of the icon, None when there is none. A default file that is absent means no
    icon; a named file that is absent, an unknown type or a file above 16 KB is a config error that names the file."""
    rel = cfg.icon
    if not rel:
        return None
    mime = mime_of(rel)
    if mime is None:
        raise config.ConfigError("[output] icon %s must be a .svg, .png or .ico file" % rel)
    path = os.path.join(repo, *rel.split("/"))
    if not os.path.isfile(path):
        if cfg.icon_given:
            raise config.ConfigError("[output] icon names %s, which does not exist" % rel)
        return None
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise config.ConfigError("[output] icon %s is %d bytes; the most is %d (16 KB)" % (rel, len(data), MAX_BYTES))
    return mime, data


def link(icon):
    """The `<link rel=icon>` tag for a loaded icon, or "" when there is none."""
    if not icon:
        return ""
    mime, data = icon
    return '<link rel=icon href="data:%s;base64,%s">' % (mime, base64.b64encode(data).decode("ascii"))
