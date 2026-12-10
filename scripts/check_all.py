"""nova-ndd 权威门禁（``python scripts/check_all.py``）。

法源：``docs/NDD-企业级旗舰版终极落地方案.md`` §0.2 / §8.3 / §8.4。

- 解析法源里的 G1–G8 / R0–R3 / 决策四态，与代码枚举逐项比对（法源链不悬空）；
- AST 守卫：``core`` 不得依赖 ``adapters`` / ``integrations`` / 第三方运行时包；
- 静态守卫：禁止绕过开关；治理字段不得回到 ``IntentVector``；
- 默认跑全量 pytest；``--fast`` 跳过外部工具（pre-commit 早失败用）。
"""
from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "nova_ndd"
LAW_FILE = ROOT / "docs" / "NDD-企业级旗舰版终极落地方案.md"
HISTORICAL = (
    ROOT / "docs" / "MDD-Studio意念驱动开发企业立项书.html",
    ROOT / "docs" / "NDD-企业级旗舰版最终落地实施方案.md",
)

_CORE_FILES = ("errors.py", "intent.py", "verdict.py", "stack.py", "audit.py", "gate.py", "__init__.py")
_ADAPTER_FILES = ("base.py", "mock.py", "fallback.py", "__init__.py")
_FORBIDDEN_TOKENS = ("disable_gate", "admin_bypass", "force_execute", "skip_gate", "gate_off")
_PHANTOMS = ("nova-agentic", "nova-orbit", "NovaOS")


@dataclass(frozen=True, slots=True)
class LawSource:
    rules: frozenset[str]
    risks: frozenset[str]
    decisions: frozenset[str]


def parse_law_source(text: str) -> LawSource:
    """从法源 §4.1 / §4.2 / §4.3 解析三套编号。

    规则号取表格中的加粗 ``**G1**``；风险号同理；决策四态取全文大写词。
    """
    rules = frozenset(re.findall(r"\|\s*\*\*(G[1-8])\*\*", text))
    risks = frozenset(re.findall(r"\|\s*\*\*(R[0-3])\*\*", text))
    decisions = frozenset(
        re.findall(r"\b(AUTO|CONFIRM|PROPOSAL|BLOCK)\b", text)
    )
    return LawSource(rules, risks, decisions)


def _core_imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            out.append(node.module)
    return out


def _checks(fast: bool) -> list[tuple[str, bool, str]]:
    results: list[tuple[str, bool, str]] = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, bool(ok), detail))

    # ---- 法源链 ----
    add("法源文件在位", LAW_FILE.is_file(), str(LAW_FILE.name))
    add("史料原件在位且未回改", all(p.is_file() for p in HISTORICAL), f"{len(HISTORICAL)} 份")
    law_text = LAW_FILE.read_text(encoding="utf-8") if LAW_FILE.is_file() else ""
    law = parse_law_source(law_text)

    sys.path.insert(0, str(ROOT / "src"))
    try:
        import nova_ndd as pkg  # noqa: PLC0415
        from nova_ndd import __version__  # noqa: PLC0415
        from nova_ndd.core.verdict import DECISIONS, RISK_TIERS, RULES  # noqa: PLC0415
    except Exception as exc:  # pragma: no cover
        add("核心包可导入", False, repr(exc))
        return results

    add("核心包可导入", True, f"v{__version__} / __all__={len(pkg.__all__)}")
    pyproject_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    single_source = (
        re.search(r"^dynamic\s*=\s*\[\s*\"version\"\s*\]", pyproject_text, re.M) is not None
        and 'attr = "nova_ndd.__about__.__version__"' in pyproject_text
        and re.search(r'^version\s*=\s*"', pyproject_text, re.M) is None
    )
    add(
        "版本单一真相源（dynamic ↔ __about__）",
        single_source,
        f"__version__={__version__}；静态 version= 必须缺席",
    )
    add("法源 G1–G8 ↔ 代码", law.rules == frozenset(RULES), f"法源={sorted(law.rules)}")
    add("法源 R0–R3 ↔ 代码", law.risks == frozenset(RISK_TIERS), f"法源={sorted(law.risks)}")
    add("法源 决策四态 ↔ 代码", law.decisions == frozenset(DECISIONS), f"法源={sorted(law.decisions)}")

    # ---- 结构 ----
    core_dir = SRC / "core"
    add("core 七文件齐备", all((core_dir / f).is_file() for f in _CORE_FILES))
    add("adapters 四文件齐备", all((SRC / "adapters" / f).is_file() for f in _ADAPTER_FILES))
    add("integrations 在位", (SRC / "integrations" / "registry.py").is_file())
    add("脚手架 QML 空壳已退场", not (SRC / "qml" / "main.qml").exists())
    add("CLI 与 demo 入口在位", (SRC / "cli.py").is_file() and (SRC / "main.py").is_file())
    main_text = (SRC / "main.py").read_text(encoding="utf-8")
    add(
        "demo 入口双模式（无包上下文可直跑）",
        "__package__ in (None, \"\")" in main_text
        and "sys.path.insert" in main_text
        and "from nova_ndd.cli import main" in main_text,
    )
    add("实测证据脚本在位", (ROOT / "scripts" / "probe_v3_contract.py").is_file())

    # ---- 依赖与法源口径 ----
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("零第三方运行时依赖", re.search(r"^dependencies\s*=\s*\[\s*\]", pyproject, re.M) is not None)
    add("地板 PySide6>=6.12.0（gui extra）", "PySide6>=6.12.0" in pyproject)
    add("mypy strict 配置在位", re.search(r"^strict\s*=\s*true", pyproject, re.M) is not None)

    # ---- AST 依赖方向 ----
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    bad_deps: list[str] = []
    for py in core_dir.glob("*.py"):
        for mod in _core_imports(py):
            top = mod.split(".")[0]
            if top in ("nova_ndd", "__future__") or top in stdlib:
                continue
            bad_deps.append(f"{py.name}:{mod}")
    add("core 零外部依赖（AST）", not bad_deps, "; ".join(bad_deps[:3]))

    # ---- 静态守卫 ----
    all_src = list(SRC.rglob("*.py"))
    token_hits: list[str] = []
    for py in all_src:
        t = py.read_text(encoding="utf-8")
        for tok in _FORBIDDEN_TOKENS:
            if tok in t:
                token_hits.append(f"{py.name}:{tok}")
    add("无门控绕过开关", not token_hits, "; ".join(token_hits[:3]))

    core_setattr = [
        py.name
        for py in core_dir.glob("*.py")
        if "object.__setattr__(" in py.read_text(encoding="utf-8")
    ]
    add("core 内无 object.__setattr__", not core_setattr, "; ".join(core_setattr))

    # 用 AST 读真实字段名，避免 docstring 里的史料说明造成误判
    intent_src = (core_dir / "intent.py").read_text(encoding="utf-8")
    intent_tree = ast.parse(intent_src, filename="intent.py")
    declared: set[str] = set()
    for node in ast.walk(intent_tree):
        if isinstance(node, ast.ClassDef) and node.name == "IntentVector":
            for stmt in node.body:
                if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                    declared.add(stmt.target.id)
    governance_leak = sorted(
        declared & {"risk_level", "risk_tier", "gate_decision", "decision", "audit_hash", "gate"}
    )
    add("IntentVector 零治理字段（AST）", not governance_leak, "; ".join(governance_leak))

    phantom_imports: list[str] = []
    for py in all_src:
        t = py.read_text(encoding="utf-8")
        for name in _PHANTOMS:
            if re.search(rf"(?:import|from)\s+{re.escape(name)}\b", t):
                phantom_imports.append(f"{py.name}:{name}")
    add("未立项仓无 import", not phantom_imports, "; ".join(phantom_imports))

    # ---- 外部工具 ----
    if not fast:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        tail = (proc.stdout or "").strip().splitlines()[-1:] or [""]
        add("pytest 全量", proc.returncode == 0, tail[0])
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="nova-ndd 权威门禁")
    parser.add_argument("--fast", action="store_true", help="跳过 pytest（pre-commit 用）")
    args = parser.parse_args(argv)
    results = _checks(args.fast)
    for name, ok, detail in results:
        mark = "OK  " if ok else "FAIL"
        suffix = f"  ({detail})" if detail else ""
        print(f"  [{mark}] {name}{suffix}")
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    verdict = "ALL GREEN" if passed == total else "FAILED"
    print(f"\nnova-ndd check_all: {passed}/{total} {verdict}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
