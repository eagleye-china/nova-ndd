"""nova_ndd.integrations —— 生态契约登记（占位，不硬依赖）。"""
from __future__ import annotations

from .registry import ECOSYSTEM, RESERVED, Integration, IntegrationRegistry, NullAdapter

__all__ = [
    "ECOSYSTEM",
    "RESERVED",
    "Integration",
    "IntegrationRegistry",
    "NullAdapter",
]
