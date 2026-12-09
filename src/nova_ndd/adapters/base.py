"""L0 信号源抽象：协议、帧结构、心跳。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §6.4 / §7。
本期唯一实现是 ``MockSource``；Muse EEG / EMG 腕带属 P1，只留接口。
"""
from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Protocol

__all__ = ["Heartbeat", "SignalFrame", "SignalSource"]


@dataclass(frozen=True, slots=True)
class SignalFrame:
    """端侧输出的信号摘要帧（原始神经数据不出端、不入库）。"""

    source: str
    digest: str
    confidence: float
    stability: float
    urgency: float
    created_at: datetime

    @classmethod
    def mock(
        cls,
        *,
        confidence: float = 0.9,
        stability: float = 0.9,
        urgency: float = 0.5,
        created_at: datetime | None = None,
    ) -> SignalFrame:
        import hashlib
        import uuid

        stamp = created_at or datetime.now(timezone.utc)
        digest = hashlib.sha256(uuid.uuid4().bytes).hexdigest()
        return cls("mock", digest, confidence, stability, urgency, stamp)


class SignalSource(Protocol):
    """L0 硬件适配器协议。"""

    def read(self) -> SignalFrame | None:
        """读取下一帧；无数据返回 ``None``。"""
        ...

    def heartbeat(self) -> bool:
        """心跳是否存活。"""
        ...

    def close(self) -> None:
        """释放资源。"""
        ...


@dataclass(slots=True)
class Heartbeat:
    """可注入时钟的心跳检测器（便于故障注入测试，无需真 sleep）。

    检测周期 ``period_ms``（默认 50ms）；超时阈值取 ``period_ms * 2``，
    即最坏 100ms 内发现断连，与「≤100ms 降级」验收口径一致。
    """

    period_ms: int = 50
    clock: Callable[[], float] = field(default=time.monotonic)
    last_ok: float = field(default_factory=lambda: time.monotonic())

    @property
    def timeout_ms(self) -> int:
        return self.period_ms * 2

    def observe(self, ok: bool, *, now: float | None = None) -> None:
        stamp = self.clock() if now is None else now
        if ok:
            self.last_ok = stamp

    def timed_out(self, *, now: float | None = None) -> bool:
        stamp = self.clock() if now is None else now
        return (stamp - self.last_ok) * 1000.0 > self.timeout_ms
