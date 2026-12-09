"""§6.4 L0 适配器与断连降级：≤100ms、幂等、审计事件。"""
from __future__ import annotations

import time

import pytest

from nova_ndd import (
    AuditChain,
    FallbackController,
    HardwareDisconnectedError,
    Heartbeat,
    MockSource,
    SignalFrame,
)


def test_mock_source_reads_frames() -> None:
    frames = tuple(SignalFrame.mock(confidence=0.8) for _ in range(2))
    src = MockSource(frames)
    assert len(src) == 2
    assert src.read() is frames[0]
    assert src.read() is frames[1]
    assert src.read() is None


def test_mock_source_disconnect() -> None:
    src = MockSource((SignalFrame.mock(),))
    assert src.heartbeat() is True
    src.disconnect()
    assert src.heartbeat() is False
    assert src.read() is None
    src.reconnect()
    assert src.heartbeat() is True


def test_heartbeat_timeout_with_injected_clock() -> None:
    hb = Heartbeat(period_ms=50, clock=lambda: 100.0)
    hb.observe(True, now=100.0)
    assert hb.timeout_ms == 100
    assert not hb.timed_out(now=100.05)
    assert hb.timed_out(now=100.2)


def test_fallback_degrades_within_100ms() -> None:
    src = MockSource((SignalFrame.mock(),))
    chain = AuditChain()
    fb = FallbackController(src, clock=lambda: 0.0, audit=chain)
    src.disconnect()
    t0 = time.perf_counter()
    fb.check()
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert elapsed_ms < 100
    assert fb.mode == "IDD"
    assert chain.count() == 1
    assert chain.verify() == (True, 0)
    chain.close()


def test_fallback_is_idempotent() -> None:
    src = MockSource()
    chain = AuditChain()
    fb = FallbackController(src, audit=chain)
    src.disconnect()
    fb.check()
    fb.check()
    fb.check()
    assert len(fb.events) == 1
    assert chain.count() == 1
    chain.close()


def test_guard_new_intent_raises_in_idd() -> None:
    src = MockSource()
    fb = FallbackController(src)
    fb.guard_new_intent()  # NDD 态不抛
    src.disconnect()
    fb.check()
    with pytest.raises(HardwareDisconnectedError):
        fb.guard_new_intent()


def test_fallback_writes_system_event() -> None:
    src = MockSource()
    chain = AuditChain()
    fb = FallbackController(src, audit=chain)
    src.disconnect()
    fb.check()
    row = chain.lookup("system")
    assert row is not None and row["decision"] == "EVENT"
    assert "NDD -> IDD" in str(row["payload"])
    chain.close()


def test_mock_frame_digest_is_hex() -> None:
    f = SignalFrame.mock()
    assert len(f.digest) == 64
    assert f.source == "mock"
