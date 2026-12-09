"""NDD · Nova-Driven Development（意念驱动开发）企业级核心包。

法源：``docs/NDD-企业级旗舰版终极落地方案.md``（V3.0 Ultimate）。

定位：研发期 / 治理工具链，**零第三方运行时依赖**，可在纯 Python、无 GUI、
无网络 CI 中运行；Qt 运行时归 ``pyside-orbit``，本包只在可选 ``[gui]`` extra 使用。

公开面按 L0→L4 分层导出；治理字段结构性剥离在 ``core.verdict.GateVerdict``。
"""
from __future__ import annotations

from .__about__ import __version__
from .adapters import FallbackController, Heartbeat, MockSource, SignalFrame, SignalSource
from .core import (
    DECISIONS,
    RISK_TIERS,
    RULES,
    AuditChain,
    AuditRecord,
    AuditTamperError,
    Boundary,
    ContractError,
    Decision,
    ExecutionGuard,
    Gate4,
    GateBypassError,
    GateSignals,
    GateVerdict,
    HardwareDisconnectedError,
    IntentStack,
    IntentVector,
    NDDContractError,
    Resolution,
    RiskTier,
    RuleHit,
    Thresholds,
    UnauthorizedExecutionError,
    canonical_json,
    classify,
    digest_of,
    new_intent,
)
from .integrations import (
    ECOSYSTEM,
    RESERVED,
    Integration,
    IntegrationRegistry,
    NullAdapter,
)

__all__ = [
    "DECISIONS",
    "ECOSYSTEM",
    "RESERVED",
    "RISK_TIERS",
    "RULES",
    "AuditChain",
    "AuditRecord",
    "AuditTamperError",
    "Boundary",
    "ContractError",
    "Decision",
    "ExecutionGuard",
    "FallbackController",
    "Gate4",
    "GateBypassError",
    "GateSignals",
    "GateVerdict",
    "HardwareDisconnectedError",
    "Heartbeat",
    "IntentStack",
    "IntentVector",
    "Integration",
    "IntegrationRegistry",
    "MockSource",
    "NDDContractError",
    "NullAdapter",
    "Resolution",
    "RiskTier",
    "RuleHit",
    "SignalFrame",
    "SignalSource",
    "Thresholds",
    "UnauthorizedExecutionError",
    "__version__",
    "canonical_json",
    "classify",
    "digest_of",
    "new_intent",
]
