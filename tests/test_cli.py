"""CLI 四子命令 + 法源链一致性（§0.2 / §8.3）。"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from check_all import HISTORICAL, LAW_FILE, ROOT, parse_law_source

from nova_ndd import AuditChain, Gate4, new_intent
from nova_ndd.cli import main
from nova_ndd.core.verdict import DECISIONS, RISK_TIERS, RULES


def test_cli_demo() -> None:
    assert main(["demo"]) == 0


def test_cli_gate_check() -> None:
    assert main(["gate-check"]) == 0


def test_cli_law_check() -> None:
    assert main(["law-check"]) == 0


def test_cli_verify_existing_chain(tmp_path: Path) -> None:
    db = tmp_path / "audit.db"
    chain = AuditChain(db)
    Gate4(chain).evaluate(new_intent(action="read.log"))
    chain.close()
    assert main(["verify", str(db)]) == 0


def test_cli_verify_missing_db(tmp_path: Path) -> None:
    assert main(["verify", str(tmp_path / "nope.db")]) == 2


def test_law_source_parses_all_three_numbering_schemes() -> None:
    law = parse_law_source(LAW_FILE.read_text(encoding="utf-8"))
    assert law.rules == frozenset(RULES)
    assert law.risks == frozenset(RISK_TIERS)
    assert law.decisions == frozenset(DECISIONS)


def test_law_file_is_v3_ultimate() -> None:
    text = LAW_FILE.read_text(encoding="utf-8")
    assert "V3.0 Ultimate" in text
    assert "MDD-Studio" in text and "NDD" in text


def test_historical_documents_preserved_verbatim() -> None:
    for path in HISTORICAL:
        assert path.is_file(), f"史料原件不得删除: {path.name}"
        assert path.stat().st_size > 10_000


def test_entry_point_runs_as_plain_script(tmp_path: Path) -> None:
    """源文件绝对路径直跑必须可用（无包上下文、无 PYTHONPATH、任意 cwd）。"""
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    proc = subprocess.run(
        [sys.executable, str(ROOT / "src" / "nova_ndd" / "main.py")],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert '"mode": "offline-demo"' in proc.stdout
    assert "[nova-ndd] demo exit=0" in proc.stdout
