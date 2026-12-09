"""L2 意图编排：``IntentStack`` 消歧。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §6.1。

修正原件 MD §4.3 的四类缺陷（实测见方案 §2.2）：
1. 稀释：旧算法 ``score = 组内累计 / 窗口内全部念头数``，主导动作被噪声拖垮；
2. 错条目：旧算法 ``return recent[-1]``，会返回末尾噪声当作已确认决断；
3. 空栈：``stack[-1]`` 抛 IndexError；
4. 过期：``expires_at`` 声明了却从未参与判定。

新算法按动作分组，要求「累计 + 均值 + 主导占比」三重门限，
返回**该组置信度最高**的条目；空栈 / 无候选安全返回 ``None``。
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from .errors import ContractError
from .intent import IntentVector

__all__ = ["IntentStack", "Resolution", "Thresholds"]


@dataclass(frozen=True, slots=True)
class Thresholds:
    """P0 占位阈值；P1 必须按真机数据重新标定（法源 §6.1 / §9）。

    集中在此，禁止散落硬编码。
    """

    window_ms: int = 800
    cumulative: float = 1.7
    min_mean: float = 0.75
    min_dominance: float = 0.4
    legacy_threshold: float = 0.85  # 史料占位值，仅供对照，不参与新算法

    def __post_init__(self) -> None:
        if self.window_ms <= 0:
            raise ContractError("window_ms 必须为正")
        if not 0.0 <= self.min_mean <= 1.0 or not 0.0 <= self.min_dominance <= 1.0:
            raise ContractError("min_mean / min_dominance 必须落在 0.0–1.0")
        if self.cumulative <= 0:
            raise ContractError("cumulative 必须为正")


@dataclass(frozen=True, slots=True)
class Resolution:
    """消歧结果（含诊断信息，便于阈值标定回流）。"""

    winner: IntentVector | None
    action: str | None
    score: float
    candidates: dict[str, float]
    reason: str

    @property
    def confirmed(self) -> bool:
        return self.winner is not None


class IntentStack:
    """连续念头归栈消歧。"""

    __slots__ = ("_items", "_thresholds")

    def __init__(self, thresholds: Thresholds | None = None) -> None:
        self._items: list[IntentVector] = []
        self._thresholds = thresholds or Thresholds()

    @property
    def thresholds(self) -> Thresholds:
        return self._thresholds

    def __len__(self) -> int:
        return len(self._items)

    def push(self, intent: IntentVector) -> None:
        if not isinstance(intent, IntentVector):
            raise ContractError("IntentStack 只接受 IntentVector")
        self._items.append(intent)

    def clear(self) -> None:
        self._items.clear()

    def snapshot(self) -> tuple[IntentVector, ...]:
        return tuple(self._items)

    def resolve(self, now: datetime | None = None) -> Resolution:
        """在 ``window_ms`` 窗口内确认一次有效决断。

        ``now`` 可注入，便于离线回归与故障注入测试；缺省取栈内最新时间戳。
        """
        if not self._items:
            return Resolution(None, None, 0.0, {}, "empty_stack")  # 修正 #3

        anchor = now or max(v.created_at for v in self._items)
        if anchor.tzinfo is None:
            raise ContractError("now 必须是 aware datetime")
        window_start = anchor - timedelta(milliseconds=self._thresholds.window_ms)

        recent = [
            v
            for v in self._items
            if v.created_at >= window_start and v.expires_at > anchor  # 修正 #4
        ]
        if not recent:
            return Resolution(None, None, 0.0, {}, "empty_window")

        groups: dict[str, list[IntentVector]] = {}
        for v in recent:
            groups.setdefault(v.action, []).append(v)

        total = len(recent)
        sums: dict[str, float] = {}
        candidates: dict[str, float] = {}
        for action, items in groups.items():
            s = sum(v.confidence for v in items)
            sums[action] = s
            mean = s / len(items)
            dominance = len(items) / total
            if (
                s >= self._thresholds.cumulative
                and mean >= self._thresholds.min_mean
                and dominance >= self._thresholds.min_dominance
            ):
                candidates[action] = s  # 修正 #1：不再除以窗口总数

        if not candidates:
            return Resolution(None, None, 0.0, sums, "no_dominant_action")

        best = max(
            candidates,
            key=lambda a: (candidates[a], max(v.confidence for v in groups[a])),
        )
        # 修正 #2：返回该组置信度最高的条目，而非 recent[-1]
        winner = max(groups[best], key=lambda v: (v.confidence, v.created_at))
        return Resolution(winner, best, candidates[best], sums, "confirmed")
