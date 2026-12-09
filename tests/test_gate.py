"""§4 / §6.2 GATE-4：G1–G8 分支 + 绕过攻击回归锁。"""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from nova_ndd import (
    Boundary,
    Decision,
    ExecutionGuard,
    Gate4,
    GateBypassError,
    GateSignals,
    GateVerdict,
    RiskTier,
    UnauthorizedExecutionError,
    classify,
    new_intent,
)
from nova_ndd.core.audit import AuditChain, digest_of


def wide_boundary() -> Boundary:
    return Boundary(allow_env=("dev", "prod"), budget_ceiling=1000.0, max_resources=10)


@pytest.mark.parametrize(
    ("action", "tier"),
    [
        ("read.log", RiskTier.R0),
        ("query.status", RiskTier.R0),
        ("component.add", RiskTier.R1),
        ("deploy.prod", RiskTier.R2),
        ("db.drop", RiskTier.R3),
        ("fund.transfer", RiskTier.R3),
    ],
)
def test_classify(action: str, tier: RiskTier) -> None:
    assert classify(action) is tier


def test_g1_blocks_r3_without_any_confirmation_path() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="db.drop", boundary=wide_boundary())
    v = gate.evaluate(intent)
    assert v.rule_id == "G1" and v.decision is Decision.BLOCK
    assert v.risk_tier is RiskTier.R3
    assert not v.executable
    with pytest.raises(GateBypassError):
        ExecutionGuard(chain).authorize(intent, v)
    chain.close()


def test_short_circuit_g1_before_g7() -> None:
    """低置信不能把 R3 洗成 PROPOSAL：G1 优先于 G7。"""
    gate = Gate4()
    v = gate.evaluate(
        new_intent(action="db.drop", confidence=0.2, stability=0.2, boundary=wide_boundary())
    )
    assert v.rule_id == "G1" and v.decision is Decision.BLOCK
    gate.audit.close()


def test_g2_stack_conflict() -> None:
    gate = Gate4()
    v = gate.evaluate(
        new_intent(action="read.log"), signals=GateSignals(stack_conflict=True)
    )
    assert v.rule_id == "G2" and v.decision is Decision.BLOCK
    gate.audit.close()


@pytest.mark.parametrize(
    "signals",
    [
        GateSignals(affected_resources=999),
        GateSignals(budget_used=9999.0),
        GateSignals(is_prod=True),
    ],
)
def test_g3_boundary_violations(signals: GateSignals) -> None:
    gate = Gate4()
    # allow_env 只给 dev：is_prod 且不含 prod 时 G3 拦截
    v = gate.evaluate(new_intent(action="read.log"), signals=signals)
    assert v.rule_id == "G3" and v.decision is Decision.BLOCK
    gate.audit.close()


def test_g4_prod_confirm_pending() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="deploy.prod", boundary=wide_boundary())
    v = gate.evaluate(intent, signals=GateSignals(is_prod=True))
    assert v.rule_id == "G4" and v.decision is Decision.CONFIRM
    assert v.pending_confirmation and not v.executable
    with pytest.raises(UnauthorizedExecutionError):
        ExecutionGuard(chain).authorize(intent, v)
    chain.close()


def test_g4_confirm_then_execute() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="deploy.prod", boundary=wide_boundary())
    v = gate.evaluate(intent, signals=GateSignals(is_prod=True))
    guard = ExecutionGuard(chain)
    confirmed = guard.confirm(intent, v, by="alice")
    assert confirmed.executable and confirmed.confirmed_by == "alice"
    guard.authorize(intent, confirmed)  # 不抛异常
    assert chain.count() == 2  # 决策 + 确认各一条
    assert chain.verify() == (True, 0)
    chain.close()


def test_g5_physiological_fuse() -> None:
    gate = Gate4()
    v = gate.evaluate(new_intent(action="component.add"), signals=GateSignals(fatigue=0.95))
    assert v.rule_id == "G5" and v.decision is Decision.CONFIRM
    assert "冷却" in v.reason
    gate.audit.close()


def test_g6_drift_proposal() -> None:
    gate = Gate4()
    v = gate.evaluate(new_intent(action="component.add"), signals=GateSignals(drift_sigma=3.5))
    assert v.rule_id == "G6" and v.decision is Decision.PROPOSAL
    assert not v.executable
    gate.audit.close()


def test_g7_low_confidence_proposal() -> None:
    gate = Gate4()
    v = gate.evaluate(new_intent(action="component.add", confidence=0.5, stability=0.5))
    assert v.rule_id == "G7" and v.decision is Decision.PROPOSAL
    gate.audit.close()


def test_g8_auto_for_r0_and_conservative_fallback() -> None:
    gate = Gate4()
    ro = gate.evaluate(new_intent(action="read.log"))
    assert ro.rule_id == "G8" and ro.decision is Decision.AUTO and ro.executable
    r1 = gate.evaluate(new_intent(action="component.add"))
    assert r1.rule_id == "G8" and r1.decision is Decision.CONFIRM
    assert r1.pending_confirmation
    gate.audit.close()


def test_every_decision_writes_audit_node() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    for action in ("read.log", "component.add", "db.drop"):
        v = gate.evaluate(new_intent(action=action, boundary=wide_boundary()))
        assert v.audit_seq > 0 and len(v.audit_hash) == 64
    assert chain.count() == 3
    assert chain.verify() == (True, 0)
    chain.close()


def test_authorize_executes_only_r0_auto() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="read.log")
    v = gate.evaluate(intent)
    ExecutionGuard(chain).authorize(intent, v)
    chain.close()


def test_forged_verdict_rejected() -> None:
    """伪造 R0/AUTO verdict 冒充 L4 决策：审计链记录对不上，必拒。"""
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="db.drop", boundary=wide_boundary())
    gate.evaluate(intent)
    forged = GateVerdict(
        intent_id=intent.intent_id,
        risk_tier=RiskTier.R0,
        decision=Decision.AUTO,
        rule_id="G8",
        reason="forged",
        confirmed_by=None,
        decided_at=datetime.now(timezone.utc),
        intent_digest=digest_of(intent),
    )
    with pytest.raises(GateBypassError):
        ExecutionGuard(chain).authorize(intent, forged)
    chain.close()


def test_payload_tamper_rejected() -> None:
    """嵌套 payload 被改 → digest 重算不一致 → 拒绝。"""
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="read.log", payload={"a": 1})
    v = gate.evaluate(intent)
    intent.payload["a"] = 2
    with pytest.raises(GateBypassError, match="意图快照已变更"):
        ExecutionGuard(chain).authorize(intent, v)
    chain.close()


def test_no_audit_record_rejected() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="read.log")
    v = gate.evaluate(intent)
    other_guard = ExecutionGuard(AuditChain())
    with pytest.raises(GateBypassError, match="审计链无此意图"):
        other_guard.authorize(intent, v)
    chain.close()


def test_mismatched_audit_hash_rejected() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="read.log")
    v = gate.evaluate(intent)
    tampered = GateVerdict(
        intent_id=v.intent_id,
        risk_tier=v.risk_tier,
        decision=v.decision,
        rule_id=v.rule_id,
        reason=v.reason,
        confirmed_by=v.confirmed_by,
        decided_at=v.decided_at,
        intent_digest=v.intent_digest,
        audit_seq=v.audit_seq,
        audit_hash="deadbeef" * 8,
    )
    with pytest.raises(GateBypassError, match="疑似伪造"):
        ExecutionGuard(chain).authorize(intent, tampered)
    chain.close()


def test_proposal_and_block_never_executable() -> None:
    gate = Gate4()
    p = gate.evaluate(new_intent(action="component.add"), signals=GateSignals(drift_sigma=4.0))
    b = gate.evaluate(new_intent(action="db.drop", boundary=wide_boundary()))
    assert not p.executable and not b.executable
    gate.audit.close()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"risk_tier": RiskTier.R3, "decision": Decision.AUTO, "rule_id": "G8"},
        {"risk_tier": RiskTier.R0, "decision": Decision.AUTO, "rule_id": "G9"},
        {"risk_tier": RiskTier.R0, "decision": Decision.AUTO, "rule_id": "G1"},
        {"risk_tier": RiskTier.R1, "decision": Decision.AUTO, "rule_id": "G8"},
    ],
)
def test_verdict_rejects_illegal_combinations(kwargs: dict[str, object]) -> None:
    base = {
        "intent_id": "iv-1",
        "reason": "test",
        "confirmed_by": None,
        "decided_at": datetime.now(timezone.utc),
        "intent_digest": "a" * 64,
    }
    base.update(kwargs)
    with pytest.raises(GateBypassError):
        GateVerdict(**base)  # type: ignore[arg-type]


def test_confirm_rejects_non_confirm_decision() -> None:
    chain = AuditChain()
    gate = Gate4(chain)
    v = gate.evaluate(new_intent(action="read.log"))
    with pytest.raises(GateBypassError):
        ExecutionGuard(chain).confirm(new_intent(action="read.log", intent_id=v.intent_id), v, by="alice")
    chain.close()
