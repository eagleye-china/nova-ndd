"""§6.3 WORM 审计链：篡改拒绝、断链定位、确定性哈希。"""
from __future__ import annotations

import sqlite3

import pytest

from nova_ndd import AuditChain, Gate4, GateVerdict, canonical_json, new_intent
from nova_ndd.core.audit import GENESIS, digest_of


def seed(chain: AuditChain, n: int = 3) -> list[str]:
    gate = Gate4(chain)
    ids: list[str] = []
    for i in range(n):
        intent = new_intent(action="read.log", intent_id=f"iv-{i}")
        gate.evaluate(intent)
        ids.append(intent.intent_id)
    return ids


def test_genesis_and_empty_chain() -> None:
    chain = AuditChain()
    assert chain.tail == GENESIS
    assert chain.count() == 0
    assert chain.verify() == (True, 0)
    chain.close()


def test_append_builds_hash_chain() -> None:
    chain = AuditChain()
    ids = seed(chain, 3)
    assert chain.count() == 3
    assert chain.tail != GENESIS and len(chain.tail) == 64
    ok, broken = chain.verify()
    assert ok and broken == 0
    assert chain.lookup(ids[0]) is not None
    chain.close()


def test_worm_blocks_update() -> None:
    chain = AuditChain()
    seed(chain, 1)
    with pytest.raises(sqlite3.IntegrityError, match="WORM"):
        chain._con.execute("UPDATE audit_chain SET decision='AUTO' WHERE seq=1")
    chain.close()


def test_worm_blocks_delete() -> None:
    chain = AuditChain()
    seed(chain, 1)
    with pytest.raises(sqlite3.IntegrityError, match="WORM"):
        chain._con.execute("DELETE FROM audit_chain WHERE seq=1")
    chain.close()


def test_verify_detects_payload_tamper() -> None:
    """模拟攻击者先摘掉 trigger 再改库：verify 仍应定位断链。"""
    chain = AuditChain()
    seed(chain, 3)
    chain._con.executescript("DROP TRIGGER audit_no_update; DROP TRIGGER audit_no_delete;")
    chain._con.execute("UPDATE audit_chain SET payload='{\"tampered\":true}' WHERE seq=2")
    chain._con.commit()
    ok, seq = chain.verify()
    assert not ok and seq == 2
    chain.close()


def test_verify_detects_seq_gap() -> None:
    chain = AuditChain()
    seed(chain, 3)
    chain._con.executescript("DROP TRIGGER audit_no_update; DROP TRIGGER audit_no_delete;")
    chain._con.execute("DELETE FROM audit_chain WHERE seq=2")
    chain._con.commit()
    ok, seq = chain.verify()
    assert not ok and seq == 2
    chain.close()


def test_lookup_returns_latest_record() -> None:
    chain = AuditChain()
    (intent_id,) = seed(chain, 1)
    intent = new_intent(action="read.log", intent_id=intent_id)
    v = Gate4(chain).evaluate(intent)
    row = chain.lookup(intent_id)
    assert row is not None and int(row["seq"]) == 2
    assert row["curr_hash"] == v.audit_hash
    chain.close()


def test_append_event_writes_system_node() -> None:
    chain = AuditChain()
    rec = chain.append_event("hardware_disconnect", "NDD -> IDD")
    assert rec.seq == 1 and len(rec.curr_hash) == 64
    assert chain.verify() == (True, 0)
    chain.close()


def test_canonical_json_is_deterministic() -> None:
    a = {"b": 1, "a": {"y": 2, "x": 3}}
    b = {"a": {"x": 3, "y": 2}, "b": 1}
    assert canonical_json(a) == canonical_json(b)
    assert canonical_json(a) == '{"a":{"x":3,"y":2},"b":1}'


def test_digest_of_is_stable_and_sensitive() -> None:
    from datetime import datetime, timezone

    stamp = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
    i1 = new_intent(action="read.log", payload={"k": 1}, intent_id="fixed", created_at=stamp)
    i2 = new_intent(action="read.log", payload={"k": 1}, intent_id="fixed", created_at=stamp)
    assert digest_of(i1) == digest_of(i2)
    i2.payload["k"] = 2
    assert digest_of(i1) != digest_of(i2)


def test_verdict_append_requires_matching_intent() -> None:
    from nova_ndd import ContractError

    chain = AuditChain()
    gate = Gate4(chain)
    intent = new_intent(action="read.log")
    v = gate.evaluate(intent)
    other = new_intent(action="read.log")
    with pytest.raises(ContractError):
        chain.append(other, v)
    chain.close()


def test_verdict_snapshot_contains_no_audit_loop() -> None:
    """快照不含 audit_seq/hash，避免哈希自引用循环。"""
    chain = AuditChain()
    v = Gate4(chain).evaluate(new_intent(action="read.log"))
    snap = v.to_snapshot()
    assert "audit_hash" not in snap and "audit_seq" not in snap
    assert snap["intent_digest"] == v.intent_digest
    assert isinstance(v, GateVerdict)
    chain.close()
