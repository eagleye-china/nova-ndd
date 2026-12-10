# nova-ndd

> **NDD（Nova-Driven Development，意念驱动开发）**：把尚未言明的决断，变成可治理、可审计的企业级意图链。

[English](README.md) | **简体中文**

[![PyPI version](https://img.shields.io/pypi/v/nova-ndd?color=blue&label=PyPI)](https://pypi.org/project/nova-ndd/)
[![Python Version](https://img.shields.io/pypi/pyversions/nova-ndd)](https://pypi.org/project/nova-ndd/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **在四层范式中的位置**：**NDD=念头** · IDD（`nova-idd`）=任务 · CDD（`nova-gui`）=规则 ·
> `pyside-orbit`=像素。NDD 是决定「一个念头能否变为行动」的治理核心。

## 这是什么

`nova-ndd` 是 NDD 范式的**治理核心**，不是脑机解码器，也不是 GUI 外壳：

```text
L0 信号 → IntentVector → IntentStack 消歧 → L4 GATE-4 门控 → WORM 审计链 → L3 执行
```

意念解码为 `IntentVector`；`IntentStack` 对连续念头消歧；**只有 L4（GATE-4）有权决定能否执行**；
每次决策写入只增不改不删的哈希链；L3 必须持有效 `GateVerdict` 才能执行，且以审计链为唯一事实源复核。

唯一法源：[`docs/NDD-企业级旗舰版终极落地方案.md`](docs/NDD-企业级旗舰版终极落地方案.md)（V3.0 Ultimate）。
两份早期方案作为史料原样保留，逐字不回改。

## 设计铁律（V3.0）

| 项 | 口径 |
| :--- | :--- |
| 命名 | **NDD** 是唯一范式名；`MDD-Studio` 是产品名，不再是第二套范式 |
| 风险分级 | `R0` 只读 · `R1` 可逆写 · `R2` 有影响 · `R3` 不可逆 |
| 门控规则 | `G1`–`G8`，自上而下短路、命中即返回，**禁止加权平均** |
| 决策四态 | `AUTO` · `CONFIRM` · `PROPOSAL` · `BLOCK` |
| 治理隔离 | `IntentVector` **零治理字段**；`GateVerdict` 由 L4 独占并绑定意图快照哈希 |
| 不可绕过 | R3 一律 `BLOCK`；执行方复核审计链而非信任传入对象 |
| 审计 | SQLite `BEFORE UPDATE/DELETE` trigger（WORM）+ SHA-256 哈希链 + `verify()` |
| 依赖 | **零第三方运行时依赖**；纯 Python，可在无 GUI / 无网络 CI 运行 |

`G` 只表规则、`R` 只表风险等级——早期两份方案把两套编号混用，V3.0 强制分离。

## 安装

```bash
pip install nova-ndd                 # 纯 Python 治理核心
pip install -e ".[dev]"              # pytest / ruff / mypy
pip install -e ".[gui]"              # 可选 L5 反馈（PySide6>=6.12.0）
```

> Qt 运行时归 `pyside-orbit`；本包运行时**不 import** PySide6、openai 或任何网络客户端。

## 快速开始

```bash
python -m nova_ndd.main              # 离线全链路 demo
python -m nova_ndd.cli gate-check    # G1–G8 规则链冒烟
python src/nova_ndd/main.py          # 源文件直跑（无需包上下文 / PYTHONPATH）
nova-ndd demo                        # 控制台脚本同款
nova-ndd gate-check                  # G1–G8 规则链冒烟
nova-ndd law-check                   # 法源 ↔ 代码枚举自检
nova-ndd verify path/to/audit.db     # 校验 WORM 审计链
```

```python
from nova_ndd import AuditChain, ExecutionGuard, Gate4, new_intent

chain = AuditChain()
gate = Gate4(chain)
guard = ExecutionGuard(chain)

intent = new_intent(action="read.log")
verdict = gate.evaluate(intent)      # G8 / AUTO / R0，同步落审计链
guard.authorize(intent, verdict)     # 重算 digest + 复核审计链权威记录
print(verdict.rule_id, verdict.decision.value, chain.verify())
chain.close()
```

`db.drop`（R3）永远拦截；`deploy.prod` 需人类二次确认；低置信意图只生成提议、绝不执行。

## 质量门禁

```bash
python scripts/check_all.py           # 23 项权威门禁 + 全量 pytest
python scripts/check_all.py --fast    # pre-commit 早失败路径
ruff check src tests scripts
mypy src/nova_ndd                     # strict
```

`check_all` 会解析法源文档中的 `G1`–`G8` / `R0`–`R3` / 决策四态，与代码枚举逐项比对——法源链不许悬空。

## 范围

**本期已交付**：IntentVector / Boundary / GateVerdict、IntentStack、GATE-4、WORM 审计链、Mock 信号源、
断连降级到 IDD、生态集成注册表、CLI、测试与门禁。

**非目标（P1+）**：真机 EEG/EMG 硬件、个人神经基线标定、PostgreSQL/Merkle 锚定、`nova-gate` 独立服务、
Agent 实装、自动改写兄弟仓。未立项仓（`nova-agentic`、`nova-orbit`、`NovaOS`）仅登记为保留名，
**禁止成为依赖**。

## 版本说明

`0.1.0` 是历史脚手架版本；`0.2.0`（2026-12-09）是首个 NDD 治理核心版，已发 PyPI + tag `v0.2.0`。
**当前版本 `0.3.0`** —— 由维护者决定跳过从未发布的 `0.2.1` 直接升版。
版本号由 `src/nova_ndd/__about__.py` 经 `setuptools.dynamic` 单点提供，不与 `pyproject` 各写一份。

> **已发布 0.2.0 产物的已知缺陷**：wheel/sdist 内 `__about__.py` 仍是 `0.1.0`
>（发布时只改了 `pyproject` 静态版本）。PyPI 同版本不可重传，须以新版本修正；
> 工作树已校准，发布属决策、须维护者明示。

0.3.0 实测：pytest 98 passed · ruff 净 · mypy strict 17 文件净 · `check_all` 23/23。

## 开源协议

MIT License，见 [LICENSE](LICENSE)。
