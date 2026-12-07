"""Stop Windows from going to sleep by itself while Orbit has work to do.

Orbit needs the computer awake from shortly before each US open until after the evening decisions
(the SPY rule and Gold AI decide about 15 minutes after the close). Outside that window the computer
may sleep as normal. This only blocks *idle* sleep: closing the lid, pressing the power button or
choosing Sleep still sleeps the computer. On other systems this does nothing.
"""
from __future__ import annotations

import logging
import sys
from datetime import datetime, timedelta

log = logging.getLogger("orbit.keep_awake")

BEFORE_OPEN = timedelta(minutes=20)
AFTER_CLOSE = timedelta(minutes=60)

_ES_CONTINUOUS = 0x80000000
_ES_SYSTEM_REQUIRED = 0x00000001


def needed(cal, now: datetime) -> bool:
    """True from 20 minutes before a US session opens until 60 minutes after it closes."""
    return any(s.open_utc - BEFORE_OPEN <= now <= s.close_utc + AFTER_CLOSE for s in cal.sessions)


class KeepAwake:
    """Holds or releases the 'system required' flag. Call update() from the worker's own loop thread."""

    def __init__(self):
        self.active = False
        self._kernel32 = None
        if sys.platform == "win32":
            try:
                import ctypes
                self._kernel32 = ctypes.windll.kernel32
            except Exception as exc:  # noqa: BLE001 - keeping awake is a convenience, never a reason to stop
                log.warning("keep-awake unavailable: %s", exc)

    def _set(self, on: bool) -> bool:
        if self._kernel32 is None:
            return False
        flags = _ES_CONTINUOUS | (_ES_SYSTEM_REQUIRED if on else 0)
        return bool(self._kernel32.SetThreadExecutionState(flags))

    def update(self, cal, now: datetime) -> bool:
        want = needed(cal, now)
        if want != self.active:
            if self._set(want) or self._kernel32 is None:
                self.active = want
                log.info("keep-awake %s", "ON: stopping idle sleep during trading hours" if want else "OFF: the computer may sleep")
        return self.active

    def release(self) -> None:
        if self.active:
            self._set(False)
            self.active = False
