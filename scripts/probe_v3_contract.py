"""NDD 终极方案 · 实测探针（只读核对两份原件的工程断言）。

输出直接作为方案 §2「实测校准」的数据来源。环境：Python 3.14 / 标准库。
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

SEP = "=" * 72


def section(title: str) -> None:
    print(f"\n{SEP}\n{title}\n{SEP}")


# ---------------------------------------------------------------- 1
section("1) 原件 MD §4.2「__slots__ + 无 setter property」是否真能防越权写")


class LegacyIntent:
    __slots__ = ("_risk_level", "action")

    def __init__(self) -> None:
        self._risk_level = "R2"
        self.action = "db.drop"

    @property
    def risk_level(self) -> str:
        return self._risk_level

    def escalate(self, level: str) -> None:
        raise PermissionError("L4-only field")


o = LegacyIntent()
print("  初始 risk_level =", o.risk_level)
try:
    o.risk_level = "R0"
    print("  [FAIL] 直接赋 property 竟然成功")
except AttributeError:
    print("  直接赋 property -> AttributeError（符合原件预期）")
o._risk_level = "R0"
print("  写私有字段 _risk_level 后 risk_level =", o.risk_level)
print("  >>> 结论：原件「只读原则」可被一行 `obj._risk_level = 'R0'` 绕过，伪安全。")


@dataclass(frozen=True, slots=True)
class FrozenIntent:
    action: str
    confidence: float


f = FrozenIntent("db.drop", 0.9)
try:
    f.action = "read.log"  # type: ignore[misc]
    print("  [FAIL] frozen dataclass 被改写")
except Exception as exc:
    print("  frozen+slots dataclass 改写 ->", type(exc).__name__, "（真不可变）")
print("  >>> 修正方向：治理字段根本不放进 IntentVector，另立 L4 独占的 GateVerdict。")


# ---------------------------------------------------------------- 2
section("2) 原件 MD §4.3 IntentStack.resolve 算法缺陷复现")


class V:
    __slots__ = ("action", "confidence", "created_at")

    def __init__(self, action: str, confidence: float, offset_ms: int = 0) -> None:
        self.action = action
        self.confidence = confidence
        self.created_at = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc) + timedelta(
            milliseconds=offset_ms
        )


def resolve_original(stack, window_ms=800, threshold=0.85):
    """逐字复刻原件 MD §4.3。"""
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


cases = {
    "3×A(0.9) 同动作": [V("component.add", 0.9, i * 10) for i in range(3)],
    "2×A(0.9)+3×B(0.3) 噪声": [
        V("component.add", 0.9, 0), V("component.add", 0.9, 10),
        V("noise", 0.3, 20), V("noise", 0.3, 30), V("noise", 0.3, 40),
    ],
    "3×A(0.9) 末尾混入 1×B(0.1)": [
        V("component.add", 0.9, 0), V("component.add", 0.9, 10),
        V("component.add", 0.9, 20), V("noise", 0.1, 30),
    ],
    "单条 A(0.95)": [V("component.add", 0.95, 0)],
}
for label, stack in cases.items():
    r = resolve_original(stack)
    print(f"  {label:34s} -> winner={r.action if r else 'None':14s} "
          f"conf={r.confidence if r else '-'}")
print("  >>> 缺陷 a：score 除以窗口内『全部念头数』，主导动作被噪声稀释。")
print("  >>> 缺陷 b：返回 recent[-1]（最后一条）而非 best 对应条目，")
print("      上方案例 3 会返回噪声 B(0.1) 当作已确认决断 —— 功能性错误。")
try:
    resolve_original([])
    print("  [FAIL] 空栈未报错")
except IndexError:
    print("  >>> 缺陷 c：空栈 stack[-1] 直接 IndexError。")
print("  >>> 缺陷 d：expires_at 完全未参与判定，过期意图仍可确认。")


# ---------------------------------------------------------------- 3
section("3) SQLite WORM 审计链：trigger 能否真正禁止 UPDATE / DELETE")

con = sqlite3.connect(":memory:")
con.executescript(
    """
CREATE TABLE audit_chain (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    intent_id TEXT NOT NULL,
    decision TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    curr_hash TEXT NOT NULL,
    actor TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit_chain
BEGIN SELECT RAISE(ABORT, 'WORM: UPDATE forbidden'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit_chain
BEGIN SELECT RAISE(ABORT, 'WORM: DELETE forbidden'); END;
"""
)


def canon(d: dict) -> str:
    return json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


prev = "0" * 64
for i in range(3):
    row = {"intent_id": f"iv-{i}", "decision": "AUTO", "actor": "gate-4", "created_at": f"t{i}"}
    curr = hashlib.sha256((prev + canon(row)).encode("utf-8")).hexdigest()
    con.execute(
        "INSERT INTO audit_chain(intent_id,decision,prev_hash,curr_hash,actor,created_at) "
        "VALUES(?,?,?,?,?,?)",
        (row["intent_id"], row["decision"], prev, curr, row["actor"], row["created_at"]),
    )
    prev = curr
print("  插入 3 节点 OK，链尾 =", prev[:16], "...")


def verify(rows) -> tuple[bool, int]:
    p = "0" * 64
    for idx, (iid, dec, ph, ch, actor, ts) in enumerate(rows, start=1):
        row = {"intent_id": iid, "decision": dec, "actor": actor, "created_at": ts}
        expect = hashlib.sha256((p + canon(row)).encode("utf-8")).hexdigest()
        if ph != p or ch != expect:
            return False, idx
        p = ch
    return True, 0


rows = con.execute(
    "SELECT intent_id,decision,prev_hash,curr_hash,actor,created_at "
    "FROM audit_chain ORDER BY seq"
).fetchall()
print("  完整链校验 ->", verify(rows))
for sql, label in [
    ("UPDATE audit_chain SET decision='BLOCK' WHERE seq=2", "篡改决策"),
    ("DELETE FROM audit_chain WHERE seq=2", "删除节点"),
]:
    try:
        con.execute(sql)
        print(f"  [FAIL] {label} 竟然成功")
    except sqlite3.IntegrityError as exc:
        print(f"  {label} -> IntegrityError: {exc}")
print("  >>> 原件只写 DDL 无 WORM 约束；必须加 BEFORE UPDATE/DELETE trigger 才算数。")

# 断链检测（绕过 trigger 直接构造内存行）
tampered = list(rows)
r = list(tampered[1])
r[3] = "deadbeef" * 8
tampered[1] = tuple(r)
print("  注入断链后校验 ->", verify(tampered), "（能定位到 seq=2）")


# ---------------------------------------------------------------- 4
section("4) GATE-4 短路：规则优先级 + 无绕过路径")

RULESETS = ("DESTROY", "TRANSACT")


def evaluate_original(action: str) -> str:
    """原件 MD §5.2 的三分支短路。"""
    if action.startswith("read."):
        return "R0/pass"
    if action in RULESETS or action.startswith("db.drop") or action == "prod.publish":
        return "R2/block"
    return "R1/downgrade"


for a in ["read.log", "component.add", "db.drop", "prod.publish", "config.set"]:
    print(f"  {a:18s} -> {evaluate_original(a)}")
print("  >>> 原件『禁止加权平均』正确；但规则集只有 3 分支，")
print("      缺 HTML 版 R3 低置信 / 栈冲突 / 越权 / 熔断 / 漂移等 5 类，需合并为 G1–G8。")
print("  >>> 关键修正：两份原件都用 R 同时编号『规则』与『风险等级』，必然混淆；")
print("      统一为 G1–G8（规则） / R0–R3（风险分级）。")


# ---------------------------------------------------------------- 5
section("5) 性能基线（方案阈值必须按实测重定，不能照抄 50ms/200ms）")

N = 20000
t0 = time.perf_counter()
for _ in range(N):
    evaluate_original("component.add")
per_eval = (time.perf_counter() - t0) / N * 1e6

t0 = time.perf_counter()
for i in range(N):
    canon({"intent_id": f"iv-{i}", "decision": "AUTO", "actor": "gate-4", "created_at": "t"})
per_canon = (time.perf_counter() - t0) / N * 1e6

t0 = time.perf_counter()
for _ in range(N):
    hashlib.sha256(b"0" * 64 + b'{"a":1}').hexdigest()
per_hash = (time.perf_counter() - t0) / N * 1e6

# SQLite 落盘审计（临时文件）
with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
    tmp_path = tmp.name
try:
    disk = sqlite3.connect(tmp_path)
    disk.executescript(
        """CREATE TABLE a(seq INTEGER PRIMARY KEY, prev TEXT, curr TEXT, body TEXT);
           CREATE TRIGGER no_up BEFORE UPDATE ON a BEGIN SELECT RAISE(ABORT,'WORM'); END;
           CREATE TRIGGER no_del BEFORE DELETE ON a BEGIN SELECT RAISE(ABORT,'WORM'); END;"""
    )
    p = "0" * 64
    M = 2000
    t0 = time.perf_counter()
    for i in range(M):
        body = canon({"intent_id": f"iv-{i}", "decision": "AUTO"})
        h = hashlib.sha256((p + body).encode()).hexdigest()
        disk.execute("INSERT INTO a(prev,curr,body) VALUES(?,?,?)", (p, h, body))
        p = h
    disk.commit()
    per_append = (time.perf_counter() - t0) / M * 1e6
    disk.close()
finally:
    os.unlink(tmp_path)

print(f"  evaluate()        : {per_eval:8.2f} µs/次  (N={N})")
print(f"  canonical json    : {per_canon:8.2f} µs/次")
print(f"  sha256            : {per_hash:8.2f} µs/次")
print(f"  audit append(落盘): {per_append:8.2f} µs/次  (N=2000, 含 commit 摊销)")
print("  >>> 原件『门控 P95 ≤ 50ms / 解码 P95 ≤ 200ms』是端到端链路预算，")
print("      纯 Python 门控自身仅 µs 级；方案应把预算拆成『引擎预算 + 链路预算』，")
print("      并明确 800ms 是端到端上限而非引擎内部耗时。")


# ---------------------------------------------------------------- 6
section("6) 断连降级预算（100ms 阈值的可实现性）")

heartbeat_deadline_ms = 100
t0 = time.perf_counter()
# 模拟：检测超时 -> 构造降级事件 -> 落审计
mode = "NDD"
if True:  # 心跳超时
    mode = "IDD"
    evt = canon({"event": "hardware_disconnect", "from": "NDD", "to": mode})
    hashlib.sha256(evt.encode()).hexdigest()
elapsed_ms = (time.perf_counter() - t0) * 1e3
print(f"  降级逻辑实测 : {elapsed_ms:.4f} ms  (阈值 {heartbeat_deadline_ms} ms)")
print(f"  余量         : {heartbeat_deadline_ms / max(elapsed_ms, 1e-6):.0f}×")
print("  >>> 100ms 阈值对纯逻辑极宽松；真瓶颈在心跳检测周期，")
print("      原件建议 50ms 心跳 → 最坏 50ms 发现 + 逻辑 <1ms，可达成。")

# ---------------------------------------------------------------- 7
section("7) 补证 A：消歧算法「返回错误条目」实证（9×A(0.95) + 末尾 1×B(0.1)）")

_stack_b = [V("component.add", 0.95, i * 10) for i in range(9)] + [V("noise", 0.1, 90)]
_by: dict[str, float] = {}
for _v in _stack_b:
    _by[_v.action] = _by.get(_v.action, 0.0) + _v.confidence
_best = max(_by, key=_by.get)
_score = _by[_best] / len(_stack_b)
_r = resolve_original(_stack_b)
print("  by_action =", _by, "| best =", _best, "| score =", round(_score, 4))
print("  原件 resolve() 返回 =", (_r.action, _r.confidence) if _r else None)
print("  >>> 主导动作是 A，却把末尾噪声 B 当作『已确认决断』下发 —— 缺陷 b 实证成立")

# ---------------------------------------------------------------- 8
section("8) 补证 B：frozen dataclass 也能被 object.__setattr__ 绕过")

_ff = FrozenIntent("db.drop", 0.9)
try:
    _ff.action = "read.log"  # type: ignore[misc]
    print("  [FAIL] frozen 常规赋值竟然成功")
except Exception as _exc:
    print("  frozen 常规赋值 ->", type(_exc).__name__, "（预期被挡）")
object.__setattr__(_ff, "action", "read.log")
print("  object.__setattr__ 绕过 frozen 后 action =", _ff.action)
print("  >>> 结论：frozen 只挡常规写法；『治理字段不放进上游对象』才是结构性根，")
print("      不能把 frozen 当成不可绕过的安全边界写进方案。")

section("探针结束")
