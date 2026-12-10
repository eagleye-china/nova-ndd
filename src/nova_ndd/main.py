"""离线全链路 demo 入口（替换脚手架空壳）。

    python -m nova_ndd.main
    python -m nova_ndd.cli demo
    python <path>/src/nova_ndd/main.py        # 源文件直跑

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §8.1。
"""
from __future__ import annotations

import sys
from pathlib import Path

# 两种运行方式都要可用：
#   1) python -m nova_ndd.main              （有包上下文，直接绝对导入）
#   2) python <path>/src/nova_ndd/main.py   （无包上下文，先注入 src 再绝对导入）
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nova_ndd.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["demo"]))
