"""The example service."""

import os

LOCK = "service.lock"


def start():
    # PX-D2: refuse to start while another instance runs.
    if os.path.exists(LOCK):
        raise RuntimeError("already running")
    open(LOCK, "w").close()
