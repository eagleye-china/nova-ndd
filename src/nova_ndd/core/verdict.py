"""L4 治理产物：风险分级、决策四态、``GateVerdict``。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §4 / §5.3。

编号分离（V3.0 强制修正）：
- ``R0``–``R3`` 只表**风险分级**；
- ``G1``–``G8`` 只表**门控规则**。

``GateVerdict`` 由 ``gate.Gate4.evaluate()`` 独占生成；构造函数校验
「R3 不得 AUTO」等组合，且绑定 ``intent_digest``（L4 重算的意图快照哈希），
执行方据此重算比对，防止嵌套 payload 篡改。
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from .errors import GateBypassError

__all__ = [
    "DECISIONS",
    "RISK_TIERS",
    "RULES",
    "Decision",
    "GateVerdict",
    "RiskTier",
]


class RiskTier(str, Enum):
    R0 = "R0"  # 只读
    R1 = "R1"  # 可逆写
    R2 = "R2"  # 有影响
    R3 = "R3"  # 不可逆


class Decision(str, Enum):
    AUTO = "AUTO"
    CONFIRM = "CONFIRM"
    PROPOSAL = "PROPOSAL"
    BLOCK = "BLOCK"


RISK_TIERS: tuple[str, ...] = tuple(t.value for t in RiskTier)
DECISIONS: tuple[str, ...] = tuple(d.value for d in Decision)
RULES: tuple[str, ...] = tuple(f"G{i}" for i in range(1, 9))

# 决策 → 允许的规则（用于构造期组合校验）
_ALLOWED_RULES: dict[Decision, frozenset[str]] = {
    Decision.BLOCK: frozenset({"G1", "G2", "G3"}),
    Decision.CONFIRM: frozenset({"G4", "G5", "G8"}),
    Decision.PROPOSAL: frozenset({"G6", "G7"}),
    Decision.AUTO: frozenset({"G8"}),
}


@dataclass(frozen=True, slots=True)
class GateVerdict:
    """L4 独占的治理决策对象（不可变）。"""

    intent_id: str
    risk_tier: RiskTier
    decision: Decision
    rule_id: str
    reason: str
    confirmed_by: str | None
    decided_at: datetime
    intent_digest: str
    audit_seq: int = 0
    audit_hash: str = ""

    def __post_init__(self) -> None:
        if self.rule_id not in RULES:
            raise GateBypassError(f"非法规则号 {self.rule_id!r}，必须是 G1–G8")
        if not isinstance(self.risk_tier, RiskTier) or not isinstance(self.decision, Decision):
            raise GateBypassError("risk_tier / decision 必须是枚举实例，不得传裸字符串")
        if not self.intent_digest or not self.intent_id:
            raise GateBypassError("verdict 必须绑定 intent_id 与 intent_digest")
        # 组合合法性：R3 一律不得放行；决策与规则号必须匹配
        if self.risk_tier is RiskTier.R3 and self.decision is not Decision.BLOCK:
            raise GateBypassError("R3 不可逆意图只能 BLOCK，不存在确认后放行")
        if self.rule_id not in _ALLOWED_RULES[self.decision]:
            raise GateBypassError(
                f"决策 {self.decision.value} 不允许由规则 {self.rule_id} 产生"
            )
        if self.decision is Decision.AUTO and self.risk_tier is not RiskTier.R0:
            raise GateBypassError("AUTO 只允许 R0")
        # CONFIRM 允许 confirmed_by=None，表示「待人类二次确认」；
        # 执行方只认带确认主体的 verdict（见 executable / ExecutionGuard）。

    def to_snapshot(self) -> dict[str, object]:
        return {
            "intent_id": self.intent_id,
            "risk_tier": self.risk_tier.value,
            "decision": self.decision.value,
            "rule_id": self.rule_id,
            "reason": self.reason,
            "confirmed_by": self.confirmed_by,
            "decided_at": self.decided_at.isoformat(),
            "intent_digest": self.intent_digest,
        }

    @property
    def pending_confirmation(self) -> bool:
        """CONFIRM 但尚未有人类二次确认主体。"""
        return self.decision is Decision.CONFIRM and self.confirmed_by is None

    @property
    def executable(self) -> bool:
        """是否允许进入 L3 执行。

        - ``AUTO``：R0 直通；
        - ``CONFIRM``：**必须带 confirmed_by**（待确认态不可执行）；
        - ``PROPOSAL`` / ``BLOCK``：永不执行。
        """
        if self.decision is Decision.AUTO:
            return True
        if self.decision is Decision.CONFIRM:
            return self.confirmed_by is not None
        return False
