"""L0–L2 数据契约：``Boundary`` 与 ``IntentVector``。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §5.2。

**结构性铁律**：本模块**不含任何治理字段**（risk / decision / audit）。
治理产物在 ``verdict.GateVerdict``，由 L4 独占生成。这样 Agent 侧拿到的对象
根本没有可提权的字段——比原件的「私有命名 + 无 setter」可靠得多
（实测 ``obj._risk_level = 'R0'`` 与 ``object.__setattr__`` 都能绕过）。

``frozen=True, slots=True`` 只保证属性绑定不可变，**不**被当作安全边界；
嵌套 ``payload`` 的可变风险由 ``GateVerdict.intent_digest``（L4 重算快照哈希）
+ ``ExecutionGuard`` 执行前重算比对来兜底。
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from .errors import ContractError

SOURCES: tuple[str, ...] = ("eeg", "emg", "eye", "mock")

__all__ = ["Boundary", "IntentVector", "SOURCES", "new_intent"]


@dataclass(frozen=True, slots=True)
class Boundary:
    """意图影响半径。L2 写入；L4 只读校验。"""

    allow_env: tuple[str, ...] = ("dev",)
    budget_ceiling: float = 0.0
    time_window_sec: int = 30
    data_class: str = "L1"
    allow_side_effect: bool = False
    max_resources: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.allow_env, tuple) or not self.allow_env:
            raise ContractError("allow_env 必须是非空 tuple[str, ...]")
        if self.budget_ceiling < 0:
            raise ContractError("budget_ceiling 不得为负")
        if self.time_window_sec <= 0:
            raise ContractError("time_window_sec 必须为正")
        if self.max_resources < 0:
            raise ContractError("max_resources 不得为负")
        if self.data_class not in ("L1", "L2", "L3", "L4"):
            raise ContractError("data_class 必须是 L1–L4")

    def to_snapshot(self) -> dict[str, Any]:
        return {
            "allow_env": list(self.allow_env),
            "budget_ceiling": self.budget_ceiling,
            "time_window_sec": self.time_window_sec,
            "data_class": self.data_class,
            "allow_side_effect": self.allow_side_effect,
            "max_resources": self.max_resources,
        }


@dataclass(frozen=True, slots=True)
class IntentVector:
    """机器可读意图向量（零治理字段）。

    字段写入权限见法源 §5.1；治理字段不存在于此对象，是 V3.0 对
    「L4 独占写入」的结构性实现。
    """

    intent_id: str
    volition_owner: str
    source: str
    action: str
    target_ref: str
    payload: dict[str, Any]
    boundary: Boundary
    confidence: float
    stability: float
    urgency: float
    stack_id: str
    created_at: datetime
    expires_at: datetime

    def __post_init__(self) -> None:
        if not self.intent_id or not self.volition_owner or not self.action:
            raise ContractError("intent_id / volition_owner / action 不得为空")
        if self.source not in SOURCES:
            raise ContractError(f"source 必须是 {SOURCES} 之一")
        for name in ("confidence", "stability", "urgency"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ContractError(f"{name} 必须落在 0.0–1.0")
        if self.created_at.tzinfo is None or self.expires_at.tzinfo is None:
            raise ContractError("时间戳必须是 aware datetime（UTC）")
        if self.expires_at <= self.created_at:
            raise ContractError("expires_at 必须晚于 created_at")
        if not isinstance(self.boundary, Boundary):
            raise ContractError("boundary 必须是 Boundary 实例")

    def to_snapshot(self) -> dict[str, Any]:
        """L4 用于重算 digest 的规范快照。

        显式复制 ``payload``，避免调用方持有内部 dict 引用后篡改。
        """
        return {
            "intent_id": self.intent_id,
            "volition_owner": self.volition_owner,
            "source": self.source,
            "action": self.action,
            "target_ref": self.target_ref,
            "payload": dict(self.payload),
            "boundary": self.boundary.to_snapshot(),
            "confidence": self.confidence,
            "stability": self.stability,
            "urgency": self.urgency,
            "stack_id": self.stack_id,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
        }


def new_intent(
    *,
    action: str,
    owner: str = "dev-001",
    source: str = "mock",
    target_ref: str = "local://sandbox",
    payload: dict[str, Any] | None = None,
    boundary: Boundary | None = None,
    confidence: float = 0.9,
    stability: float = 0.9,
    urgency: float = 0.5,
    stack_id: str = "stack-0",
    created_at: datetime | None = None,
    ttl_sec: float = 30.0,
    intent_id: str | None = None,
) -> IntentVector:
    """构造意图的工厂：统一 UUID、UTC 时间戳与过期时间，避免散落硬编码。"""
    import uuid
    from datetime import timedelta

    now = created_at or datetime.now(timezone.utc)
    return IntentVector(
        intent_id=intent_id or str(uuid.uuid4()),
        volition_owner=owner,
        source=source,
        action=action,
        target_ref=target_ref,
        payload=dict(payload or {}),
        boundary=boundary or Boundary(),
        confidence=confidence,
        stability=stability,
        urgency=urgency,
        stack_id=stack_id,
        created_at=now,
        expires_at=now + timedelta(seconds=ttl_sec),
    )
