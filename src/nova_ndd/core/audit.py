"""L4 审计链：SQLite WORM + SHA-256 哈希链。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §6.3。

原件只给 DDL 就宣称「不可篡改」；实测必须加两个 ``BEFORE`` trigger 才能
让 ``UPDATE`` / ``DELETE`` 抛 ``IntegrityError``。本模块同时提供
``verify()``（seq 连续 + prev/curr 双校验）与 ``lookup()``（执行方权威校验用）。

**诚实边界**：SQLite trigger 是「数据库层 WORM」，能挡常规 SQL 篡改；
直接改库文件仍可绕过，故 P2 需 Merkle 周期锚定（本期不做）。
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any

from .errors import AuditTamperError, ContractError
from .intent import IntentVector
from .verdict import GateVerdict

__all__ = ["AuditChain", "AuditRecord", "SYSTEM_INTENT_ID", "canonical_json", "digest_of"]

GENESIS = "0" * 64
SYSTEM_INTENT_ID = "system"

_DDL = """
CREATE TABLE IF NOT EXISTS audit_chain (
    seq          INTEGER PRIMARY KEY AUTOINCREMENT,
    intent_id    TEXT NOT NULL,
    decision     TEXT NOT NULL,
    rule_id      TEXT NOT NULL,
    prev_hash    TEXT NOT NULL,
    curr_hash    TEXT NOT NULL,
    actor        TEXT NOT NULL,
    payload      TEXT NOT NULL,
    created_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_intent ON audit_chain(intent_id);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_chain
BEGIN SELECT RAISE(ABORT, 'WORM: UPDATE forbidden'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_chain
BEGIN SELECT RAISE(ABORT, 'WORM: DELETE forbidden'); END;
"""


def _json_default(obj: object) -> object:
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"不可序列化的类型: {type(obj).__name__}")


def canonical_json(obj: object) -> str:
    """确定性序列化：排序键、紧凑分隔、保留 UTF-8，避免哈希输入歧义。"""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=_json_default
    )


def digest_of(intent: IntentVector) -> str:
    """L4 重算的意图快照哈希（``GateVerdict.intent_digest``）。"""
    return hashlib.sha256(canonical_json(intent.to_snapshot()).encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class AuditRecord:
    seq: int
    intent_id: str
    prev_hash: str
    curr_hash: str
    created_at: str


class AuditChain:
    """只增不改不删的审计链。``path=None`` 使用内存库（测试用）。"""

    __slots__ = ("_actor", "_closed", "_con", "_tail", "_path")

    def __init__(self, path: str | Path | None = None, *, actor: str = "gate-4") -> None:
        self._path = str(path) if path is not None else ":memory:"
        self._con = sqlite3.connect(self._path)
        self._con.row_factory = sqlite3.Row
        self._con.executescript(_DDL)
        self._con.commit()
        self._tail = GENESIS
        self._actor = actor
        self._closed = False

    @property
    def tail(self) -> str:
        return self._tail

    @property
    def actor(self) -> str:
        return self._actor

    def _ensure_open(self) -> None:
        if self._closed:
            raise ContractError("AuditChain 已关闭")

    def append(
        self,
        intent: IntentVector,
        verdict: GateVerdict,
        *,
        receipt: dict[str, Any] | None = None,
        signal_digest: str = "",
        actor: str | None = None,
    ) -> AuditRecord:
        """追加一笔意图的 4 类记录（信号摘要 / 意图快照 / 决策树 / 执行回执）。"""
        self._ensure_open()
        if verdict.intent_id != intent.intent_id:
            raise ContractError("verdict.intent_id 与 intent 不匹配")
        created = datetime.now(timezone.utc).isoformat()
        who = actor or self._actor
        payload = {
            "kind": "intent",
            "signal_digest": signal_digest,
            "intent": intent.to_snapshot(),
            "verdict": verdict.to_snapshot(),
            "actor": who,
            "created_at": created,
            "receipt": dict(receipt or {}),
        }
        return self._write(
            intent_id=intent.intent_id,
            decision=verdict.decision.value,
            rule_id=verdict.rule_id,
            payload=payload,
            actor=who,
            created=created,
        )

    def append_event(self, event: str, detail: str, *, actor: str = "system") -> AuditRecord:
        """系统事件（如硬件断连降级）同样入链，保证审计无空档。"""
        self._ensure_open()
        created = datetime.now(timezone.utc).isoformat()
        payload = {
            "kind": "event",
            "event": event,
            "detail": detail,
            "actor": actor,
            "created_at": created,
        }
        return self._write(
            intent_id=SYSTEM_INTENT_ID,
            decision="EVENT",
            rule_id="SYSTEM",
            payload=payload,
            actor=actor,
            created=created,
        )

    def _write(
        self,
        *,
        intent_id: str,
        decision: str,
        rule_id: str,
        payload: dict[str, Any],
        actor: str,
        created: str,
    ) -> AuditRecord:
        body = canonical_json(payload)
        prev = self._tail
        curr = hashlib.sha256((prev + body).encode("utf-8")).hexdigest()
        cur = self._con.execute(
            "INSERT INTO audit_chain"
            "(intent_id,decision,rule_id,prev_hash,curr_hash,actor,payload,created_at) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (intent_id, decision, rule_id, prev, curr, actor, body, created),
        )
        seq = int(cur.lastrowid or 0)
        self._con.commit()
        self._tail = curr
        return AuditRecord(seq, intent_id, prev, curr, created)

    def count(self) -> int:
        self._ensure_open()
        row = self._con.execute("SELECT COUNT(*) AS n FROM audit_chain").fetchone()
        return int(row["n"])

    def lookup(self, intent_id: str) -> dict[str, Any] | None:
        """按意图主键取**最新**权威记录（ExecutionGuard 用，不信任传入 verdict）。"""
        self._ensure_open()
        row = self._con.execute(
            "SELECT * FROM audit_chain WHERE intent_id=? ORDER BY seq DESC LIMIT 1",
            (intent_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def verify(self) -> tuple[bool, int]:
        """校验 seq 连续性 + prev/curr 哈希链。返回 ``(是否完好, 首个断链 seq)``。"""
        self._ensure_open()
        rows = self._con.execute(
            "SELECT seq,prev_hash,curr_hash,payload FROM audit_chain ORDER BY seq"
        ).fetchall()
        prev = GENESIS
        expected = 1
        for row in rows:
            seq = int(row["seq"])
            if seq != expected:
                return False, expected
            if row["prev_hash"] != prev:
                return False, seq
            recomputed = hashlib.sha256(
                (prev + str(row["payload"])).encode("utf-8")
            ).hexdigest()
            if recomputed != row["curr_hash"]:
                return False, seq
            prev = row["curr_hash"]
            expected += 1
        return True, 0

    def verify_or_raise(self) -> None:
        ok, seq = self.verify()
        if not ok:
            raise AuditTamperError(f"审计链在 seq={seq} 处断裂")

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._con.close()
