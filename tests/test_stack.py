"""§6.1 消歧算法：四类缺陷的回归锁（含原件算法对照）。"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from nova_ndd import IntentStack, Thresholds, new_intent
from nova_ndd.core.intent import IntentVector

BASE = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


def mk(action: str, conf: float, offset_ms: int, *, ttl: float = 30.0) -> IntentVector:
    return new_intent(
        action=action,
        confidence=conf,
        created_at=BASE + timedelta(milliseconds=offset_ms),
        ttl_sec=ttl,
    )


def legacy_resolve(stack: list[IntentVector], window_ms: int = 800, threshold: float = 0.85):
    """逐字复刻原件 MD §4.3，仅用于回归对照。"""
    now = stack[-1].created_at
    recent = [v for v in stack if (now - v.created_at).total_seconds() * 1000 <= window_ms]
    by_action: dict[str, float] = {}
    for v in recent:
        by_action[v.action] = by_action.get(v.action, 0.0) + v.confidence
    if not by_action:
        return None
    best = max(by_action, key=by_action.get)
    score = by_action[best] / max(len(recent), 1)
    return recent[-1] if score >= threshold else None


def push_all(stack: IntentStack, items: list[IntentVector]) -> None:
    for it in items:
        stack.push(it)


def test_defect_a_dilution_legacy_fails() -> None:
    """原件：2×A(0.9)+3×B(0.3) 被稀释成 None。"""
    items = [mk("component.add", 0.9, 0), mk("component.add", 0.9, 10)] + [
        mk("noise", 0.3, 20 + i * 10) for i in range(3)
    ]
    assert legacy_resolve(items) is None


def test_defect_a_dilution_new_algorithm_confirms_dominant() -> None:
    items = [mk("component.add", 0.9, 0), mk("component.add", 0.9, 10)] + [
        mk("noise", 0.3, 20 + i * 10) for i in range(3)
    ]
    stack = IntentStack()
    push_all(stack, items)
    r = stack.resolve(now=BASE + timedelta(milliseconds=40))
    assert r.confirmed
    assert r.action == "component.add"
    assert r.score == pytest.approx(1.8)


def test_defect_b_legacy_returns_noise() -> None:
    """原件：9×A(0.95)+末尾 B(0.1)，score=0.855≥0.85，却返回噪声 B。"""
    items = [mk("component.add", 0.95, i * 10) for i in range(9)] + [mk("noise", 0.1, 90)]
    r = legacy_resolve(items)
    assert r is not None and r.action == "noise"


def test_defect_b_new_algorithm_returns_dominant_entry() -> None:
    items = [mk("component.add", 0.95, i * 10) for i in range(9)] + [mk("noise", 0.1, 90)]
    stack = IntentStack()
    push_all(stack, items)
    r = stack.resolve(now=BASE + timedelta(milliseconds=90))
    assert r.confirmed
    assert r.action == "component.add"
    assert r.winner is not None and r.winner.action == "component.add"
    assert r.winner.confidence == 0.95


def test_defect_c_empty_stack_safe() -> None:
    r = IntentStack().resolve()
    assert not r.confirmed
    assert r.reason == "empty_stack"


def test_defect_d_expired_intents_excluded() -> None:
    items = [mk("component.add", 0.9, i * 10, ttl=0.02) for i in range(3)]
    stack = IntentStack()
    push_all(stack, items)
    r = stack.resolve(now=BASE + timedelta(seconds=1))
    assert not r.confirmed
    assert r.reason == "empty_window"


def test_window_filters_old_intents() -> None:
    items = [mk("component.add", 0.9, 0), mk("component.add", 0.9, 900)]
    stack = IntentStack()
    push_all(stack, items)
    r = stack.resolve(now=BASE + timedelta(milliseconds=900))
    assert not r.confirmed, "窗口内只剩 1 条，累计不足 1.7 不应确认"


def test_custom_thresholds() -> None:
    stack = IntentStack(Thresholds(cumulative=0.8, min_mean=0.7, min_dominance=0.4))
    stack.push(mk("component.add", 0.9, 0))
    r = stack.resolve(now=BASE)
    assert r.confirmed and r.action == "component.add"


def test_no_candidate_below_cumulative() -> None:
    stack = IntentStack()
    stack.push(mk("component.add", 0.9, 0))
    r = stack.resolve(now=BASE)
    assert not r.confirmed
    assert r.reason == "no_dominant_action"
    assert r.candidates == {"component.add": 0.9}


def test_resolution_diagnostics() -> None:
    stack = IntentStack()
    push_all(stack, [mk("component.add", 0.9, 0), mk("component.add", 0.9, 10)])
    r = stack.resolve(now=BASE + timedelta(milliseconds=10))
    assert r.reason == "confirmed"
    assert r.candidates == {"component.add": 1.8}


def test_stack_snapshot_and_clear() -> None:
    stack = IntentStack()
    stack.push(mk("read.log", 0.9, 0))
    assert len(stack.snapshot()) == 1
    stack.clear()
    assert len(stack) == 0


def test_thresholds_rejects_invalid() -> None:
    from nova_ndd import ContractError

    with pytest.raises(ContractError):
        Thresholds(min_dominance=1.5)
