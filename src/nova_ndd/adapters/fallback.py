"""断连降级：NDD → IDD，≤100ms，降级事件写审计链。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §6.4。
实测降级逻辑 0.0407ms（方案 §2.2 P6），瓶颈仅在心跳发现周期。
"""
from __future__ import annotations

import time
from collections.abc import Callable

from ..core.audit import AuditChain
from ..core.errors import HardwareDisconnectedError
from .base import Heartbeat, SignalSource

__all__ = ["FallbackController"]


class FallbackController:
    """监控信号源心跳；断连时切换为纯键盘/鼠标的 IDD 模式。"""

    __slots__ = ("_audit", "_events", "_heartbeat", "_mode", "_source")

    def __init__(
        self,
        source: SignalSource,
        *,
        heartbeat_ms: int = 50,
        clock: Callable[[], float] = time.monotonic,
        audit: AuditChain | None = None,
    ) -> None:
        self._source = source
        self._heartbeat = Heartbeat(period_ms=heartbeat_ms, clock=clock)
        self._audit = audit
        self._mode = "NDD"
        self._events: list[str] = []

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def events(self) -> tuple[str, ...]:
        return tuple(self._events)

    def check(self) -> str:
        """一次心跳巡检；返回当前模式。断连时同步完成降级与审计。"""
        ok = self._source.heartbeat()
        self._heartbeat.observe(ok)
        if not ok or self._heartbeat.timed_out():
            self._degrade("心跳超时或信号源断连")
        return self._mode

    def _degrade(self, reason: str) -> None:
        if self._mode == "IDD":
            return  # 幂等，避免重复写审计
        self._mode = "IDD"
        self._events.append(reason)
        if self._audit is not None:
            self._audit.append_event(
                "hardware_disconnect", f"NDD -> IDD: {reason}", actor="fallback"
            )

    def guard_new_intent(self) -> None:
        """降级态下拒绝新意念意图（可改走 IDD 键盘/鼠标通道）。"""
        if self._mode == "IDD":
            raise HardwareDisconnectedError("硬件断连：请改用 IDD 通道")
