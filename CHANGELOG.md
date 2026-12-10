# Changelog
所有版本变更记录，遵循 [Semantic Versioning](https://semver.org/) 规范。

## [0.3.0] - 2026-12-10 · 入口双模式修复 + 门面文档完善

> 版本说明：0.2.0 已发 PyPI（但其产物内 `__about__` 误留 0.1.0，不可重传）；
> 原定 0.2.1 修正该缺陷，CSA 明示统一升版，直接到 0.3.0。0.2.1 从未发布，无重传问题。

### 🔧 修正
- `src/nova_ndd/main.py` 源文件直跑原报相对导入错误（坑位 104）——改为检测 `__package__` 为空时注入 `src` + 绝对导入；check_all 增双模式守卫（22→23），测试增无 PYTHONPATH/任意 cwd 直跑回归。
- README.md / README_zh.md 双语对齐并完善：四层范式定位、入口双模式、质量门禁实测、0.2.0 产物缺陷与 0.3.0 版本说明。
- 版本由 `__about__.py` 单点提供（dynamic），从 0.2.1 升 0.3.0。
- 判据沿用入口修复段：pytest 98 passed · ruff 净 · mypy strict 17 文件净 · check_all 23/23 · `gate-check`/`law-check` exit=0。
- **零 commit / push / tag / PyPI**（由 CSA 分别发布）。

## [Unreleased] — 2026-12-10 · 入口双模式修复

### 🔧 修正
- `src/nova_ndd/main.py` 原用 `from .cli import main`，源文件绝对路径直跑时报 `ImportError: attempted relative import with no known parent package`（坑位 104 复现）。
  改为检测 `__package__` 为空时先注入 `src` 到 `sys.path`，再走绝对导入；`python -m nova_ndd.main` 与源文件直跑均可用。
- `scripts/check_all.py` 增「demo 入口双模式」静态守卫（防止改回相对导入），门禁 **22 → 23**；`tests/test_cli.py` 增无包上下文、无 `PYTHONPATH`、任意 cwd 的直跑回归。
- README 中英双文档补直跑用法。判据：pytest **98 passed** · ruff 净 · mypy strict 17 文件净 · check_all **23/23** · `gate-check` / `law-check` 子命令 exit=0。

## [Unreleased] — 2026-12-09 · T0 NDD 治理核心首次交付（V3.0 法源落地）

### ✨ 新增
- 法源 `docs/NDD-企业级旗舰版终极落地方案.md`：合并两份原件、23 处冲突裁决、6+2 组运行时探针实测校准。
- `src/nova_ndd/core/`：`IntentVector`/`Boundary`（frozen+slots，**零治理字段**）、`GateVerdict`
  （`R0`–`R3` / 决策四态 / `G1`–`G8`）、`IntentStack`（修正四类缺陷）、GATE-4 短路引擎、
  SQLite WORM 审计链（trigger + 哈希链 + `verify()`）。
- `src/nova_ndd/adapters/`：`SignalSource` 协议 + `MockSource` + `Heartbeat` + ≤100ms 降级到 IDD。
- `src/nova_ndd/integrations/`：真实生态仓注册表；三个未立项仓列为保留名、禁止成为依赖。
- CLI：`demo` / `gate-check` / `law-check` / `verify`；`tests/` 97 条；`scripts/check_all.py` 22 项（21 静态 + 全量 pytest）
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

### 🔧 T76 版本账实校准（2026-12-09 21:2x · 会话间 0.2.0 已发布）
- **既成事实**（会话间由伙伴完成，非本轮）：`pyproject version=0.2.0`、`dist/` 内
  `nova_ndd-0.2.0` wheel/sdist、commit `ea35b49 chore(release): v0.2.0` + tag `v0.2.0`
  （→ `6079111`）、已 push `origin/main`、**PyPI 已上传 0.2.0**（wheel 30,430 B / sdist 33,131 B）。
  T74/T75 段所记「零 commit/push/tag/PyPI」「升 0.2.0 须明示」为**当时事实，逐字不回改**。
- **缺陷**：PyPI 0.2.0 产物 `METADATA Version: 0.2.0`，但包内 `__about__.py` 仍是
  `__version__ = "0.1.0"`（`import nova_ndd; nova_ndd.__version__` 返回旧值）；
  根因是静态 `version` 与 `__about__` 双真相源漏改。PyPI 同版本不可重传，
  **须 `0.2.1` 修正**（发布决策，须明示）。
- **工作树校准（本轮，未发布）**：`__about__.py` → `0.2.0`；`pyproject` 改
  `dynamic = ["version"]` + `[tool.setuptools.dynamic] version = {attr = "nova_ndd.__about__.__version__"}`
  消除双真相源；`check_all` 新增「版本单一真相源」反向锁（**22/22**，`--fast` 21/21）；
  README 中英 / HOW_TO_PUBLISH / project_structure / 法源 §13.6 同步现行口径。
- **复核**：重建 wheel `METADATA Version: 0.2.0` 且包内 `__version__ = "0.2.0"`；
  pytest 97 / check_all 22/22 / ruff 净 / mypy strict 17 文件 Success / CLI 3/3。
- **边界**：**零**新 commit / push / tag / PyPI；改动全在工作树；`0.2.1` 待明示。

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
