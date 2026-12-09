"""L4 治理门控：GATE-4 规则引擎（G1–G8 短路）+ 执行守卫。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §4 / §6.2。

- 规则自上而下短路、命中即返回，**禁止加权平均**；G8 是兜底，不存在「无决策」出口；
- 风险分级由 L4 独占推导（``classify``），上游不得传入；
- 每个决策立即写 WORM 审计链，返回绑定 ``audit_seq/audit_hash`` 的权威 verdict；
- ``ExecutionGuard.authorize`` 以**审计链为唯一事实源**重算校验，
  伪造 verdict / 改 payload / 无决策执行一律拒绝。
"""
from __future__ import annotations

import dataclasses
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

from .audit import AuditChain, digest_of
from .errors import GateBypassError, UnauthorizedExecutionError
from .intent import IntentVector
from .verdict import RULES, Decision, GateVerdict, RiskTier

__all__ = [
    "ExecutionGuard",
    "Gate4",
    "GateSignals",
    "GATE_RULE_IDS",
    "IRREVERSIBLE_ACTIONS",
    "READ_ONLY_PREFIXES",
    "RuleHit",
    "classify",
]

GATE_RULE_IDS: tuple[str, ...] = RULES

IRREVERSIBLE_ACTIONS: frozenset[str] = frozenset(
    {
        "db.drop",
        "prod.publish",
        "fund.transfer",
        "batch.delete",
        "format.disk",
        "destroy.resource",
        "transact",
    }
)
READ_ONLY_PREFIXES: tuple[str, ...] = ("read.", "query.", "view.", "log.", "inspect.")
_PROD_ACTIONS: frozenset[str] = frozenset(
    {"deploy.prod", "data.update", "device.actuate", "config.production"}
)


def classify(action: str) -> RiskTier:
    """L4 独占的风险分级（治理字段不由上游提供）。"""
    if action in IRREVERSIBLE_ACTIONS or action.startswith(("destroy.", "transact.")):
        return RiskTier.R3
    if action.startswith(READ_ONLY_PREFIXES):
        return RiskTier.R0
    if action in _PROD_ACTIONS or action.startswith("deploy."):
        return RiskTier.R2
    return RiskTier.R1


@dataclass(frozen=True, slots=True)
class GateSignals:
    """L4 内部上下文（L1/L3 **不可注入**）。"""

    fatigue: float = 0.0
    attention_drop_frames: int = 0
    drift_sigma: float = 0.0
    stack_conflict: bool = False
    affected_resources: int = 1
    budget_used: float = 0.0
    is_prod: bool = False
    confirmations: tuple[str, ...] = ()
    cooldown_active: bool = False


@dataclass(frozen=True, slots=True)
class RuleHit:
    rule_id: str
    risk_tier: RiskTier
    decision: Decision
    reason: str
    confirmed_by: str | None = None


def _g1(intent: IntentVector, tier: RiskTier, _s: GateSignals) -> RuleHit | None:
    """G1 不可逆硬拦截：R3 一律 BLOCK，不设确认后放行。"""
    if tier is RiskTier.R3 or intent.action in IRREVERSIBLE_ACTIONS:
        return RuleHit("G1", tier, Decision.BLOCK, "不可逆操作：L4 硬拦截，无绕过路径")
    if intent.boundary.allow_side_effect and intent.action.startswith(("destroy.", "transact.")):
        return RuleHit("G1", tier, Decision.BLOCK, "声明了不可逆副作用：硬拦截")
    return None


def _g2(_intent: IntentVector, tier: RiskTier, s: GateSignals) -> RuleHit | None:
    if s.stack_conflict:
        return RuleHit("G2", tier, Decision.BLOCK, "意图栈语义冲突：拦截并清栈")
    return None


def _g3(intent: IntentVector, tier: RiskTier, s: GateSignals) -> RuleHit | None:
    b = intent.boundary
    if s.affected_resources > b.max_resources:
        return RuleHit("G3", tier, Decision.BLOCK, "影响资源数超出 Boundary 配额")
    if s.budget_used > b.budget_ceiling:
        return RuleHit("G3", tier, Decision.BLOCK, "预算超出 budget_ceiling")
    if s.is_prod and "prod" not in b.allow_env:
        return RuleHit("G3", tier, Decision.BLOCK, "目标环境不在 allow_env 白名单")
    return None


def _g4(intent: IntentVector, tier: RiskTier, s: GateSignals) -> RuleHit | None:
    if not s.is_prod or "prod" not in intent.boundary.allow_env:
        return None
    who = s.confirmations[-1] if s.confirmations else None
    reason = "生产环境操作：需人类二次确认" + ("" if who else "（当前为待确认态）")
    return RuleHit("G4", tier, Decision.CONFIRM, reason, who)


def _g5(_intent: IntentVector, tier: RiskTier, s: GateSignals) -> RuleHit | None:
    if s.fatigue > 0.8 or s.attention_drop_frames >= 3:
        return RuleHit("G5", tier, Decision.CONFIRM, "生理状态熔断：强制冷却 60s 并二次确认")
    return None


def _g6(_intent: IntentVector, tier: RiskTier, s: GateSignals) -> RuleHit | None:
    if s.drift_sigma > 3.0:
        return RuleHit("G6", tier, Decision.PROPOSAL, "偏离个人校准基线 > 3σ：仅生成提议并触发重校准")
    return None


def _g7(intent: IntentVector, tier: RiskTier, _s: GateSignals) -> RuleHit | None:
    if intent.confidence < 0.75 or intent.stability < 0.60:
        return RuleHit("G7", tier, Decision.PROPOSAL, "低置信 / 低稳定：仅生成提议，不自动执行")
    return None


def _g8(_intent: IntentVector, tier: RiskTier, _s: GateSignals) -> RuleHit | None:
    """兜底：R0 直通；其余一律默认保守 CONFIRM（待确认），不存在无决策出口。"""
    if tier is RiskTier.R0:
        return RuleHit("G8", tier, Decision.AUTO, "只读白名单：直通")
    return RuleHit("G8", tier, Decision.CONFIRM, "未命中前置规则：默认保守，待人类确认")


_RULE_CHAIN: tuple[Callable[[IntentVector, RiskTier, GateSignals], RuleHit | None], ...] = (
    _g1,
    _g2,
    _g3,
    _g4,
    _g5,
    _g6,
    _g7,
    _g8,
)


class Gate4:
    """GATE-4 引擎。每个实例持有一条审计链（可注入）。"""

    __slots__ = ("_audit",)

    def __init__(self, audit: AuditChain | None = None) -> None:
        self._audit = audit if audit is not None else AuditChain()

    @property
    def audit(self) -> AuditChain:
        return self._audit

    def evaluate(self, intent: IntentVector, *, signals: GateSignals | None = None) -> GateVerdict:
        """自上而下求值 → 写审计链 → 返回绑定审计序号的权威 verdict。"""
        tier = classify(intent.action)
        ctx = signals if signals is not None else GateSignals()
        hit: RuleHit | None = None
        for rule in _RULE_CHAIN:
            hit = rule(intent, tier, ctx)
            if hit is not None:
                break
        if hit is None:  # pragma: no cover - G8 恒定兜底
            raise AssertionError("G8 是兜底规则，不可达")

        provisional = GateVerdict(
            intent_id=intent.intent_id,
            risk_tier=tier,
            decision=hit.decision,
            rule_id=hit.rule_id,
            reason=hit.reason,
            confirmed_by=hit.confirmed_by,
            decided_at=datetime.now(timezone.utc),
            intent_digest=digest_of(intent),
        )
        rec = self._audit.append(
            intent,
            provisional,
            signal_digest=str(intent.payload.get("signal_digest", "")),
        )
        return dataclasses.replace(provisional, audit_seq=rec.seq, audit_hash=rec.curr_hash)


class ExecutionGuard:
    """L3 执行入口守卫：审计链是唯一事实源，不信任传入对象。"""

    __slots__ = ("_audit",)

    def __init__(self, audit: AuditChain) -> None:
        self._audit = audit

    def authorize(self, intent: IntentVector, verdict: GateVerdict) -> None:
        """校验通过则返回；任一环不符即抛异常（无静默放行分支）。"""
        if verdict.intent_id != intent.intent_id:
            raise GateBypassError("verdict 与 intent 主键不匹配")
        if digest_of(intent) != verdict.intent_digest:
            raise GateBypassError("意图快照已变更（payload 可能被篡改）")
        row = self._audit.lookup(intent.intent_id)
        if row is None:
            raise GateBypassError("审计链无此意图的 L4 决策：禁止执行")
        if row["decision"] != verdict.decision.value or row["rule_id"] != verdict.rule_id:
            raise GateBypassError("verdict 与审计链权威记录不一致")
        if row["curr_hash"] != verdict.audit_hash:
            raise GateBypassError("verdict 未绑定审计链节点（疑似伪造）")
        if verdict.risk_tier is RiskTier.R3:
            raise GateBypassError("R3 意图不存在任何执行路径")
        if not verdict.executable:
            raise UnauthorizedExecutionError(
                f"决策 {verdict.decision.value} 不可执行"
                + ("（待人类二次确认）" if verdict.pending_confirmation else "")
            )

    def confirm(self, intent: IntentVector, verdict: GateVerdict, *, by: str) -> GateVerdict:
        """人类二次确认：生成新的权威 verdict 并**再写一条**审计记录。"""
        if verdict.decision is not Decision.CONFIRM:
            raise GateBypassError("只有 CONFIRM 决策可被确认")
        if not by:
            raise GateBypassError("确认主体不得为空")
        updated = dataclasses.replace(
            verdict, confirmed_by=by, decided_at=datetime.now(timezone.utc)
        )
        rec = self._audit.append(intent, updated)
        return dataclasses.replace(updated, audit_seq=rec.seq, audit_hash=rec.curr_hash)
