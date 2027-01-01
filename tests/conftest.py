"""Make the parallel test run gentle on a shared machine.

Several agents often work on one box, and `pytest -n auto` otherwise starts one worker per logical core at normal
priority, which starves everything else. This file does two things:

- Every pytest process (the controller and each xdist worker) drops to below-normal priority. The git subprocesses the
  tests start inherit it. Set `DQ_DESIGN_TEST_NICE=0` to turn that off.
- `-n auto` uses half the logical cores (at least 1) instead of all of them. An explicit `-n 8` is still honoured, and
  `DQ_DESIGN_TEST_WORKERS=<n>` overrides the automatic count.
"""

import os
import sys

import pytest


def _lower_priority() -> None:
    if os.environ.get("DQ_DESIGN_TEST_NICE", "1") == "0":
        return
    try:
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes

            below_normal = 0x00004000  # BELOW_NORMAL_PRIORITY_CLASS
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            # Without these types ctypes passes the process handle as a 32-bit int, and the call fails with
            # ERROR_INVALID_HANDLE (6) on 64-bit Windows, so the priority was never lowered.
            kernel32.GetCurrentProcess.restype = wintypes.HANDLE
            kernel32.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
            kernel32.SetPriorityClass.restype = wintypes.BOOL
            kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), below_normal)
        else:
            os.nice(10)
    except Exception:  # priority is a courtesy; never fail the run over it
        pass


def pytest_configure(config) -> None:
    _lower_priority()


def pytest_itemcollected(item) -> None:
    """Puts a test that reads `Checks.case_runs()` into one xdist group, so those tests run on one worker.

    `case_runs()` makes about 200 runs of the tool and caches them per process. Without the group every worker that
    receives one of these tests makes all 200 runs again, which was a large part of the suite's time. The mark is added
    as the item is collected.

    xdist's `loadgroup` mode sorts tests by an `@<group>` suffix on the node id, which it adds by assigning
    `item._nodeid`. Since pytest 9.2 the node id is derived from `item._id`, so that assignment does nothing and every
    test is its own group (xdist 3.8.0). The suffix is therefore added to `_id` here, only when a `loadgroup` run is
    on, so that a plain run keeps the plain ids."""
    import inspect

    from _pytest.nodeid import coerce_node_id

    config = item.config
    if not (getattr(config.option, "loadgroup", False) or getattr(config.option, "dist", "no") == "loadgroup"):
        return
    function = getattr(item, "function", None)
    if function is None or "@" in item.nodeid:
        return
    try:
        source = inspect.getsource(function)
    except (OSError, TypeError):
        return
    if "case_runs(" in source:
        item._id = coerce_node_id(item.nodeid + "@case_runs")


def pytest_xdist_auto_num_workers(config) -> int:
    override = os.environ.get("DQ_DESIGN_TEST_WORKERS")
    if override and override.isdigit() and int(override) > 0:
        return int(override)
    return max(1, (os.cpu_count() or 2) // 2)
