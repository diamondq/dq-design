"""Writes a generated file whole or not at all (OV-D57, P-C105)."""

import os
import tempfile
import time

RETRIES = 5  # OV-D57: the rename is tried this many times
RETRY_PAUSE = 0.05  # seconds between two tries


def write_text(path, text):
    """Writes `text` (UTF-8, LF line endings) to a temporary file next to `path` and renames it over `path` (OV-D57).

    A rename that fails (on Windows a viewer holding the target open can cause a sharing violation) is retried
    briefly, then the target is written in place. No temporary file is left behind."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".dq-design-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        for attempt in range(RETRIES):
            try:
                os.replace(tmp, path)
                return
            except OSError:
                if attempt + 1 < RETRIES:
                    time.sleep(RETRY_PAUSE)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
