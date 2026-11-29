import pytest

from core.keepawake import ES_CONTINUOUS, ES_SYSTEM_REQUIRED, keep_awake


class FakeKernel32:
    def __init__(self):
        self.calls = []

    def SetThreadExecutionState(self, flags):
        self.calls.append(flags)


def test_does_nothing_off_windows():
    kernel = FakeKernel32()
    with keep_awake("linux", kernel) as asked:
        assert asked is False
    assert kernel.calls == []


def test_asks_windows_to_stay_awake_then_lets_it_sleep():
    kernel = FakeKernel32()
    with keep_awake("win32", kernel) as asked:
        assert asked is True
        assert kernel.calls == [ES_CONTINUOUS | ES_SYSTEM_REQUIRED]
    assert kernel.calls[-1] == ES_CONTINUOUS


def test_lets_windows_sleep_even_after_an_error():
    kernel = FakeKernel32()
    with pytest.raises(RuntimeError):
        with keep_awake("win32", kernel):
            raise RuntimeError("recorder stopped")
    assert kernel.calls[-1] == ES_CONTINUOUS
