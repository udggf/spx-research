"""Keep the computer awake while the recorder runs on a Windows laptop through the US session.

Windows only, through SetThreadExecutionState; elsewhere it does nothing (a server does not sleep; on a Mac, run
the recorder under `caffeinate -i`). It stops idle sleep, not sleep from closing the lid.
"""
from __future__ import annotations

import sys
from contextlib import contextmanager
from typing import Any, Iterator

# Windows API flags for SetThreadExecutionState.
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


@contextmanager
def keep_awake(platform: str = sys.platform, kernel32: Any = None) -> Iterator[bool]:
    """Yield True while Windows is asked to stay awake, False where there is nothing to ask."""
    if platform != "win32":
        yield False
        return
    if kernel32 is None:
        import ctypes

        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
    kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
    try:
        yield True
    finally:
        kernel32.SetThreadExecutionState(ES_CONTINUOUS)
