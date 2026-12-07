"""Keep-awake window: on from 20 minutes before the open until 60 minutes after the close, off otherwise."""
from datetime import timedelta

from orbit import keep_awake
from orbit.keep_awake import KeepAwake
from tests.conftest import at
from tests.test_engine import D1


class FakeKernel:
    def __init__(self):
        self.calls = []

    def SetThreadExecutionState(self, flags):  # noqa: N802 - mirrors the Windows API name
        self.calls.append(flags)
        return 1


def test_window_covers_open_to_evening_decisions(env):
    cal = env["cal"]
    s = next(x for x in cal.sessions if x.day == D1)
    assert not keep_awake.needed(cal, s.open_utc - timedelta(minutes=21))
    assert keep_awake.needed(cal, s.open_utc - timedelta(minutes=20))
    assert keep_awake.needed(cal, at(D1, 18, 0))
    assert keep_awake.needed(cal, s.close_utc + timedelta(minutes=60))
    assert not keep_awake.needed(cal, s.close_utc + timedelta(minutes=61))


def test_switches_flag_only_on_change_and_releases(env):
    cal = env["cal"]
    s = next(x for x in cal.sessions if x.day == D1)
    k = KeepAwake()
    k._kernel32 = FakeKernel()
    assert k.update(cal, s.open_utc) is True
    k.update(cal, s.open_utc + timedelta(minutes=1))
    assert k._kernel32.calls == [0x80000001]
    assert k.update(cal, s.close_utc + timedelta(hours=3)) is False
    assert k._kernel32.calls[-1] == 0x80000000
    k.update(cal, s.open_utc)
    k.release()
    assert k.active is False and k._kernel32.calls[-1] == 0x80000000
