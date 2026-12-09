"""L0 本期唯一实现：离线 Mock 信号源。"""
from __future__ import annotations

from collections import deque

from .base import SignalFrame

__all__ = ["MockSource"]


class MockSource:
    """确定性帧序列，支持 ``disconnect()`` 模拟硬件掉线。"""

    __slots__ = ("_alive", "_frames")

    def __init__(self, frames: tuple[SignalFrame, ...] = ()) -> None:
        self._frames: deque[SignalFrame] = deque(frames)
        self._alive = True

    def read(self) -> SignalFrame | None:
        if not self._alive or not self._frames:
            return None
        return self._frames.popleft()

    def heartbeat(self) -> bool:
        return self._alive

    def disconnect(self) -> None:
        self._alive = False

    def reconnect(self) -> None:
        self._alive = True

    def close(self) -> None:
        self._frames.clear()

    def __len__(self) -> int:
        return len(self._frames)
