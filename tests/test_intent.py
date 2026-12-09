"""§5 数据契约：IntentVector / Boundary / 治理字段结构性剥离。"""
from __future__ import annotations

import dataclasses
from datetime import datetime, timedelta, timezone

import pytest

from nova_ndd import Boundary, ContractError, IntentVector, new_intent
from nova_ndd.core.audit import digest_of

BASE = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


def test_intent_vector_has_zero_governance_fields() -> None:
    """V3.0 核心修正：治理字段结构上不在上游对象里。"""
    names = {f.name for f in dataclasses.fields(IntentVector)}
    for forbidden in ("risk_level", "risk_tier", "gate_decision", "decision", "audit_hash", "gate"):
        assert forbidden not in names, f"治理字段 {forbidden} 泄漏回 IntentVector"


def test_governance_fields_live_in_verdict_module() -> None:
    from nova_ndd.core import verdict as v

    assert set(v.RISK_TIERS) == {"R0", "R1", "R2", "R3"}
    assert set(v.DECISIONS) == {"AUTO", "CONFIRM", "PROPOSAL", "BLOCK"}
    assert len(v.RULES) == 8


def test_boundary_defaults() -> None:
    b = Boundary()
    assert b.allow_env == ("dev",)
    assert b.allow_side_effect is False
    assert b.max_resources == 1


@pytest.mark.parametrize(
    "kwargs",
    [
        {"allow_env": []},
        {"budget_ceiling": -1},
        {"time_window_sec": 0},
        {"max_resources": -1},
        {"data_class": "L9"},
    ],
)
def test_boundary_rejects_invalid(kwargs: dict[str, object]) -> None:
    with pytest.raises(ContractError):
        Boundary(**kwargs)  # type: ignore[arg-type]


def test_intent_frozen_blocks_normal_assignment() -> None:
    iv = new_intent(action="component.add", created_at=BASE)
    with pytest.raises(dataclasses.FrozenInstanceError):
        iv.action = "read.log"  # type: ignore[misc]


def test_object_setattr_can_bypass_frozen_is_documented() -> None:
    """实测事实：frozen 不是安全边界（方案 §2.2 P1b）。

    因此安全根是「治理字段不在本对象」，而不是 frozen 本身。
    """
    iv = new_intent(action="component.add", created_at=BASE)
    object.__setattr__(iv, "action", "read.log")
    assert iv.action == "read.log"


def test_snapshot_copies_payload() -> None:
    iv = new_intent(action="component.add", payload={"a": 1}, created_at=BASE)
    snap = iv.to_snapshot()
    assert snap["payload"] == {"a": 1}
    assert snap["payload"] is not iv.payload
    snap["payload"]["a"] = 999
    assert iv.payload["a"] == 1


def test_digest_changes_when_payload_mutated() -> None:
    """嵌套 dict 可变，靠 digest 重算比对来兜底。"""
    iv = new_intent(action="component.add", payload={"a": 1}, created_at=BASE)
    before = digest_of(iv)
    iv.payload["a"] = 2
    assert digest_of(iv) != before


def test_new_intent_defaults() -> None:
    iv = new_intent(action="read.log", created_at=BASE)
    assert iv.source == "mock"
    assert 0.0 <= iv.confidence <= 1.0
    assert iv.created_at.tzinfo is not None
    assert iv.expires_at > iv.created_at
    assert len(iv.intent_id) == 36


@pytest.mark.parametrize("conf", [-0.1, 1.1])
def test_confidence_bounds(conf: float) -> None:
    with pytest.raises(ContractError):
        new_intent(action="component.add", confidence=conf, created_at=BASE)


def test_invalid_source_rejected() -> None:
    with pytest.raises(ContractError):
        new_intent(action="component.add", source="telepathy", created_at=BASE)


def test_naive_datetime_rejected() -> None:
    with pytest.raises(ContractError):
        new_intent(action="component.add", created_at=datetime(2026, 12, 9, 12, 0))


def test_expires_before_created_rejected() -> None:
    with pytest.raises(ContractError):
        IntentVector(
            intent_id="x",
            volition_owner="dev",
            source="mock",
            action="read.log",
            target_ref="local://x",
            payload={},
            boundary=Boundary(),
            confidence=0.9,
            stability=0.9,
            urgency=0.5,
            stack_id="s",
            created_at=BASE,
            expires_at=BASE - timedelta(seconds=1),
        )
