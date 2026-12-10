"""nova-ndd 版本锚点 —— **唯一真相源**。

``pyproject.toml`` 通过 ``[tool.setuptools.dynamic]`` 的 ``attr`` 读取本文件的
``__version__``，不再保留静态 ``version =`` 字面量。双真相源曾导致 0.2.0 发布时
包内版本停留在 0.1.0（见法源 ``§13.6``）。

版本沿革：
- ``0.1.0`` 桌面脚手架（2026-12-08，已发 PyPI）。
- ``0.2.0`` NDD 治理核心（2026-12-09，已发 PyPI + tag ``v0.2.0``）。
  **注意**：已上传的 0.2.0 wheel/sdist 内本文件仍是 ``0.1.0``；PyPI 同版本不可重传，
  该缺陷原定由 ``0.2.1`` 修正；CSA 明示统一升版，直接跳到 ``0.3.0``
  （0.2.1 从未发布，不存在 PyPI 同版本重传问题）。
"""
from __future__ import annotations

__version__ = "0.3.0"

__all__ = ["__version__"]
