# Changelog
所有版本变更记录，遵循 [Semantic Versioning](https://semver.org/) 规范。

## [Unreleased] — 2026-12-09 · T0 NDD 治理核心首次交付（V3.0 法源落地）

### ✨ 新增
- 法源 `docs/NDD-企业级旗舰版终极落地方案.md`：合并两份原件、23 处冲突裁决、6+2 组运行时探针实测校准。
- `src/nova_ndd/core/`：`IntentVector`/`Boundary`（frozen+slots，**零治理字段**）、`GateVerdict`
  （`R0`–`R3` / 决策四态 / `G1`–`G8`）、`IntentStack`（修正四类缺陷）、GATE-4 短路引擎、
  SQLite WORM 审计链（trigger + 哈希链 + `verify()`）。
- `src/nova_ndd/adapters/`：`SignalSource` 协议 + `MockSource` + `Heartbeat` + ≤100ms 降级到 IDD。
- `src/nova_ndd/integrations/`：真实生态仓注册表；三个未立项仓列为保留名、禁止成为依赖。
- CLI：`demo` / `gate-check` / `law-check` / `verify`；`tests/` 97 条；`scripts/check_all.py` 21 项（20 静态 + 全量 pytest）
  （含**法源链 ↔ 代码枚举**校验）；CI + pre-commit 双挂载。

### 🔧 修正（原件失实）
- **P0 状态**：原件称「核心已完成 / 全链路测试通过」，实测仓为 `No commits yet`、`tests/` 空、
  `main.py` 仅 2 行 → 改为「本次 T0 首次交付」，史料原文不回改。
- **生态仓**：`nova-agentic` / `nova-orbit` / `NovaOS` 均不存在 → 移除硬依赖，仅登记保留名。
- **治理只读伪安全**：`obj._risk_level = 'R0'` 与 `object.__setattr__` 均可绕过 → 治理字段
  结构性剥离到 `GateVerdict`，执行方以审计链为唯一事实源重算 `intent_digest` 复核。
- **消歧算法四类缺陷**：噪声稀释、返回末尾噪声条目、空栈 `IndexError`、过期意图未过滤。
- **审计链无 WORM**：原件只给 DDL → 补 `BEFORE UPDATE/DELETE` trigger 与断链定位。
- **编号撞车**：`G1`–`G8`（规则）与 `R0`–`R3`（风险）分离；决策改四态。
- **依赖失实**：移除 `PySide6>=6.6` / `openai` / `markdown`，运行时依赖归零；Qt 归 `[gui]` extra
  且地板抬至 `>=6.12.0`（与工作区一致）。

### 🧹 退场
- 脚手架空壳 `src/nova_ndd/qml/main.qml` 与 `qml/` 目录删除；`main.py` 改为离线全链路 demo 入口。
- `pyproject` package-data 清空；README 中英改写为 NDD 真实定位。

### ✅ 复核
- pytest **97 passed** · `check_all` **21/21 ALL GREEN**（`--fast` 20/20）· `ruff` 全净 ·
  `mypy strict` 17 文件零问题 · CLI demo 全链路 exit=0（G1/G4/G8 + 消歧 + 降级 + 审计校验）。

### 🔧 T75 环境校准（2026-12-09 21:1x · 只追加、不回改）
- `pip install mypy` 报 `ImportError: cannot import name 'cli'` → 根因 **pip 版本混装**：
  代码/metadata 为 conda 原配 26.2.2（入口 `main`），`Scripts/pip*.exe` 却是 26.3 launcher（入口 `cli`），
  且 `pip-26.3.dist-info` 残留；`python -m pip` 可作修复入口（坑位 98）。
- 修法 `python -m pip install --ignore-installed --no-deps pip==26.2.2`（覆盖写、不卸载）
  → 三个 launcher 统一回 `import main`；26.3 dist-info 改名 `.bak` 归档（不删）；
  `pip check` 无破损、`importlib.metadata.version("pip")` 唯一。
- **mypy 2.4.1 正式装入环境**（用户原命令 `pip.exe install mypy` 已可用）；`[dev]` extra `mypy>=1.13` 满足。
- 环境内 mypy 重跑复核：strict **17 文件 Success** · pytest **97 passed** · `check_all` **21/21** ·
  ruff 全净 · CLI 3/3 · 证据脚本通过。T74 记载的「临时目录安装、未污染 conda」为当时事实，逐字保留。
- 边界：**零** commit / push / tag / PyPI；`nova-ndd` 源码与测试零改动。

### ⚠️ 边界
- **零** commit / push / tag / PyPI；`__version__` 仍 `0.1.0`（升 `0.2.0` 属发布决策，须明示）。
- 两份史料原件逐字不回改；`0.1.0` 历史条目保留。

## [0.1.0] - 2026-12-08
### ✨ Features
- 初始版本发布，搭建完整的企业级工程骨架。
- 完成 PyPI 和 GitHub 的发版流水线配置。
