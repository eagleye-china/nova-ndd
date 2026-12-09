"""``nova-ndd`` 命令行：demo / verify / gate-check / law-check。

零第三方依赖，仅标准库；可在无 GUI、无网络环境运行。
"""
from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path

from .core import (
    DECISIONS,
    RISK_TIERS,
    RULES,
    AuditChain,
    Boundary,
    Decision,
    ExecutionGuard,
    Gate4,
    GateBypassError,
    GateSignals,
    IntentStack,
    RiskTier,
    UnauthorizedExecutionError,
    classify,
    new_intent,
)
from .integrations import RESERVED, IntegrationRegistry

__all__ = ["main"]


def _demo() -> int:
    """离线全链路：Mock 信号 → 意图栈 → GATE-4 → WORM 审计 → 执行守卫。"""
    from .adapters import FallbackController, MockSource, SignalFrame

    audit = AuditChain()
    gate = Gate4(audit)
    guard = ExecutionGuard(audit)
    source = MockSource(tuple(SignalFrame.mock() for _ in range(4)))
    fallback = FallbackController(source, audit=audit)

    stack = IntentStack()
    results: list[dict[str, object]] = []
    cases: tuple[tuple[str, GateSignals], ...] = (
        ("read.log", GateSignals()),
        ("component.add", GateSignals()),
        ("deploy.prod", GateSignals(is_prod=True)),
        ("db.drop", GateSignals()),
    )
    for action, signals in cases:
        frame = source.read()
        if frame is None:
            break
        intent = new_intent(
            action=action,
            confidence=frame.confidence,
            stability=frame.stability,
            urgency=frame.urgency,
            payload={"signal_digest": frame.digest},
            boundary=Boundary(allow_env=("dev", "prod"), max_resources=10),
        )
        stack.push(intent)
        verdict = gate.evaluate(intent, signals=signals)
        try:
            guard.authorize(intent, verdict)
            execution = "EXECUTED"
        except (GateBypassError, UnauthorizedExecutionError):
            execution = "HELD"
        results.append(
            {
                "action": action,
                "risk": verdict.risk_tier.value,
                "rule": verdict.rule_id,
                "decision": verdict.decision.value,
                "audit_seq": verdict.audit_seq,
                "execution": execution,
            }
        )

    mixed_resolution = stack.resolve()

    # 单独演示「同动作连续念头」的消歧成功路径
    demo_stack = IntentStack()
    for offset in range(3):
        demo_stack.push(
            new_intent(
                action="component.add",
                confidence=0.9,
                stack_id="demo-stack",
                created_at=datetime.now(timezone.utc),
                intent_id=f"demo-{offset}",
                ttl_sec=30.0,
            )
        )
    clean_resolution = demo_stack.resolve()

    # 故障注入：硬件断连 → ≤100ms 降级为 IDD，事件入审计链
    source.disconnect()
    fallback.check()
    fallback_events = fallback.events
    ok, broken = audit.verify()
    audit.close()
    print(
        json.dumps(
            {
                "mode": "offline-demo",
                "results": results,
                "mixed_stack_resolved": mixed_resolution.confirmed,
                "disambiguation": {
                    "confirmed": clean_resolution.confirmed,
                    "winner": clean_resolution.action,
                    "score": clean_resolution.score,
                    "reason": clean_resolution.reason,
                },
                "audit_nodes": len(results) + len(fallback_events),
                "audit_verify": {"ok": ok, "broken_seq": broken},
                "fallback_mode": fallback.mode,
                "fallback_events": list(fallback_events),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if ok else 1


def _verify(db: str) -> int:
    path = Path(db)
    if not path.is_file():
        print(f"audit db not found: {path}")
        return 2
    chain = AuditChain(path)
    ok, broken = chain.verify()
    count = chain.count()
    chain.close()
    print(json.dumps({"db": str(path), "nodes": count, "ok": ok, "broken_seq": broken}))
    return 0 if ok else 1


def _gate_check() -> int:
    """G1–G8 冒烟：每条规则至少命中一次，并验证短路优先级。"""
    audit = AuditChain()
    gate = Gate4(audit)
    probes: tuple[tuple[str, GateSignals, str], ...] = (
        ("db.drop", GateSignals(), "G1"),
        ("read.log", GateSignals(stack_conflict=True), "G2"),
        ("read.log", GateSignals(affected_resources=999), "G3"),
        ("deploy.prod", GateSignals(is_prod=True), "G4"),
        ("component.add", GateSignals(fatigue=0.95), "G5"),
        ("component.add", GateSignals(drift_sigma=3.5), "G6"),
        ("component.add", GateSignals(), "G7"),
        ("read.log", GateSignals(), "G8"),
    )
    lines: list[str] = []
    for action, signals, expected in probes:
        intent = new_intent(
            action=action,
            confidence=0.5 if expected == "G7" else 0.9,
            stability=0.5 if expected == "G7" else 0.9,
            boundary=Boundary(allow_env=("dev", "prod"), max_resources=10),
        )
        v = gate.evaluate(intent, signals=signals)
        lines.append(f"  {v.rule_id} {v.decision.value:8s} risk={v.risk_tier.value}  {action}")
        if v.rule_id != expected:
            print(f"rule mismatch: expected {expected}, got {v.rule_id}")
            return 1
    ok, broken = audit.verify()
    audit.close()
    print("GATE-4 rule chain:")
    print("\n".join(lines))
    print(f"audit verify: ok={ok} broken_seq={broken}")
    return 0 if ok else 1


def _law_check() -> int:
    registry = IntegrationRegistry()
    registry.assert_no_phantom_dependency()
    expected_rules = tuple(f"G{i}" for i in range(1, 9))
    expected_risks = tuple(f"R{i}" for i in range(4))
    expected_decisions = ("AUTO", "CONFIRM", "PROPOSAL", "BLOCK")
    checks = {
        "rules G1-G8": expected_rules == RULES,
        "risk R0-R3": tuple(t.value for t in RiskTier) == expected_risks,
        "decisions": all(d.value in DECISIONS for d in Decision),
        "decision_order": expected_decisions == DECISIONS,
        "risk_order": expected_risks == RISK_TIERS,
        "R3_is_block": classify("db.drop") is RiskTier.R3,
        "R0_is_readonly": classify("read.log") is RiskTier.R0,
        "ecosystem_real_only": all(n not in RESERVED for n in registry.contracts()),
    }
    for name, passed in checks.items():
        print(f"  [{'OK' if passed else 'FAIL'}] {name}")
    return 0 if all(checks.values()) else 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nova-ndd", description="NDD 企业级治理核心 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="离线全链路演示")
    p_verify = sub.add_parser("verify", help="校验 WORM 审计链")
    p_verify.add_argument("db", help="SQLite 审计库路径")
    sub.add_parser("gate-check", help="G1–G8 规则链冒烟")
    sub.add_parser("law-check", help="法源枚举一致性自检")
    args = parser.parse_args(argv)

    handlers = {
        "demo": lambda: _demo(),
        "verify": lambda: _verify(args.db),
        "gate-check": lambda: _gate_check(),
        "law-check": lambda: _law_check(),
    }
    started = datetime.now(timezone.utc)
    code = handlers[args.cmd]()
    elapsed = (datetime.now(timezone.utc) - started).total_seconds() * 1000
    print(f"[nova-ndd] {args.cmd} exit={code} elapsed={elapsed:.2f}ms")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
