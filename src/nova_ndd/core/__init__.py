"""nova_ndd.core —— L0–L4 核心（纯标准库，零内部依赖）。"""
from __future__ import annotations

from .audit import AuditChain, AuditRecord, canonical_json, digest_of
from .errors import (
    AuditTamperError,
    ContractError,
    GateBypassError,
    HardwareDisconnectedError,
    NDDContractError,
    UnauthorizedExecutionError,
)
from .gate import ExecutionGuard, Gate4, GateSignals, RuleHit, classify
from .intent import Boundary, IntentVector, new_intent
from .stack import IntentStack, Resolution, Thresholds
from .verdict import DECISIONS, RISK_TIERS, RULES, Decision, GateVerdict, RiskTier

__all__ = [
    "DECISIONS",
    "RISK_TIERS",
    "RULES",
    "AuditChain",
    "AuditRecord",
    "AuditTamperError",
    "Boundary",
    "ContractError",
    "Decision",
    "ExecutionGuard",
    "Gate4",
    "GateBypassError",
    "GateSignals",
    "GateVerdict",
    "HardwareDisconnectedError",
    "IntentStack",
    "IntentVector",
    "NDDContractError",
    "Resolution",
    "RiskTier",
    "RuleHit",
    "Thresholds",
    "UnauthorizedExecutionError",
    "canonical_json",
    "classify",
    "digest_of",
    "new_intent",
]
