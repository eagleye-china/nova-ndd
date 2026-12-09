"""离线全链路 demo 入口（替换脚手架空壳）。

    python -m nova_ndd.main
    python -m nova_ndd.cli demo

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §8.1。
"""
from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main(["demo"]))
