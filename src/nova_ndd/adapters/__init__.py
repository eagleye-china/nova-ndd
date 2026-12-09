"""nova_ndd.adapters —— L0 信号源与断连降级。"""
from __future__ import annotations

from .base import Heartbeat, SignalFrame, SignalSource
from .fallback import FallbackController
from .mock import MockSource

__all__ = ["FallbackController", "Heartbeat", "MockSource", "SignalFrame", "SignalSource"]
