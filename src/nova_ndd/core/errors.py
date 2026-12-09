"""NDD 异常族。

命名全部以 ``Error`` 结尾（ruff N818）。治理类异常独立成类，便于测试精确断言。
"""
from __future__ import annotations

__all__ = [
    "AuditTamperError",
    "ContractError",
    "GateBypassError",
    "HardwareDisconnectedError",
    "NDDContractError",
    "UnauthorizedExecutionError",
]


class NDDContractError(Exception):
    """nova-ndd 所有异常的基类。"""


class ContractError(NDDContractError, ValueError):
    """数据契约校验失败（字段越界、缺失、非法组合）。"""


class GateBypassError(NDDContractError, PermissionError):
    """试图绕过 L4 门控：伪造 verdict、自我提权、无决策执行。"""


class UnauthorizedExecutionError(NDDContractError, PermissionError):
    """执行入口未持有有效 L4 授权。"""


class AuditTamperError(NDDContractError, RuntimeError):
    """审计链校验失败：断链、seq 不连续或哈希不匹配。"""


class HardwareDisconnectedError(NDDContractError, RuntimeError):
    """L0 信号源断连（由 FallbackController 转换为 IDD 降级）。"""
