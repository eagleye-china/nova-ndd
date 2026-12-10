# NDD 企业级旗舰版终极落地方案

**Nova-Driven Development · 意念驱动开发**
**文档版本**：V3.0 Ultimate（合并定稿 / 法源 / 已落地）
**生效日期**：2026-12-09
**法源地位**：`nova-ndd` 仓唯一工程法源；两份历史原件降级为史料，**逐字不回改**
**合并来源**：
- `docs/MDD-Studio意念驱动开发企业立项书.html`（V1.0 立项评审稿，战略/投资/组织/合规）
- `docs/NDD-企业级旗舰版最终落地实施方案.md`（V1.0.0 Final，工程契约/WBS/KPI）
**适用范围**：Nova 框架核心团队、平台架构组、安全治理组、P0–P3 交付团队
**文档 Owner**：Nova 架构委员会（AI 协同架构师：小诺）
**密级**：内部公开——概念与接口规范可对外；阈值基线、审计密钥、个人神经基线仅限授权人员

> **本版性质**：不是「把两份文档拼起来」，而是**消解冲突 + 实测校准 + 收敛为单一法源 + 落地为可运行代码**。
> 原件共查出 **23 处冲突/失实**（§2），其中 3 处属致命级：仓是空脚手架却声称 P0 已完成、引用了不存在的生态仓、治理只读原则可被一行代码绕过。
> 全部修正均以 `scripts/probe_v3_contract.py` 的 6 组运行时探针 + 2 组补证为据，**不照抄任何未经实测的断言**。

---

## 0. 文档控制

### 0.1 修订记录

| 版本 | 日期 | 主要变更 | 作者 |
| :--- | :--- | :--- | :--- |
| v0.9 | 2026-11 | P0 沙盒验证（Mock 数据） | 核心团队 |
| v1.0-draft | 2026-12-03 | 战略定位、六层架构、GATE-4、18 个月路线图 | 小诺 |
| v1.0.0 Final | 2026-12-05 | 修正层数矛盾；补工程契约、WBS、审计、合规、KPI | 小诺 / 架构委员会 |
| V1.0 立项书 | 2026-12-09 | MDD-Studio 旗舰立项：IVS 1.0、R1–R8 规则、投资测算、组织治理 | 小诺 XIAONUO LABS |
| **V3.0 Ultimate** | **2026-12-09** | **合并两份原件；统一命名/规则/字段/枚举；实测校准 23 处；修正 3 处致命失实；范围收缩为「本次可交付的 P0」；同步落地为 `nova_ndd` 核心包 + 测试 + 门禁** | 小诺 |

### 0.2 法源声明（三条铁律）

1. **单一法源**：本文件是 `nova-ndd` 的唯一工程法源。两份原件的概念、投资、组织内容以「立项口径」收入附录，**不得作为工程验收依据**。
2. **史料不回改**：两份原件保留在 `docs/` 原样，冲突以本文件 §2 修订对照表显式裁決，不修改原件文字。
3. **法源链不悬空**：`scripts/check_all.py` 会解析本文件中的 `G1`–`G8` / `R0`–`R3` / 决策四态，与代码枚举逐项比对；任一侧漂移即门禁红。

### 0.3 审批与发布

| 角色 | 职责 | 签署要求 |
| :--- | :--- | :--- |
| 架构委员会 | 架构与接口规范最终裁决 | 必须 |
| 安全治理负责人 | G1–G8 规则、审计链 WORM、合规条款 | 必须 |
| 产品负责人 | 阶段范围与验收指标 | 必须 |
| 开源运营 | 品牌命名、PyPI/GitHub 发布 | P3 阶段必须 |

---

## 1. 执行摘要

### 1.1 一句话定义

**NDD（Nova-Driven Development，意念驱动开发）** 是一种以「意念/决断（Volition）」为输入介质的软件工程范式：将尚未言明的决断解码为机器可读的 **IntentVector**，经 **IntentStack** 消歧后由 **L4 治理门控（GATE-4）** 作出不可绕过的决策，再由执行层生成代码/GUI/工具调用，全链写入 **WORM 审计链**。

### 1.2 命名统一（V3.0 裁决）

两份原件各用一套范式名，必须收敛：

| 历史代号 | 出处 | V3.0 裁决 |
| :--- | :--- | :--- |
| **NDD** / Nova-Driven Development | 实施方案 MD | ✅ **唯一范式名**（与包名 `nova-ndd`、姊妹仓 `nova-idd` 一致） |
| **MDD** / Mind·Volition-Driven Development | 立项书 HTML | ⛔ 废止为范式名；保留为历史代号，仅出现在史料与修订表 |
| **MDD-Studio** | 立项书 HTML | ✅ **产品/工作台名**：NDD 范式的旗舰工作台实现，**不再是范式名** |
| **IVS 1.0** | 立项书 HTML | ✅ 保留为「意图向量契约版本」标签，字段按 §5 统一 |

**与 IDD 的关系**：IDD（`nova-idd`）处理「说出口的意图」，NDD 处理「尚未说出口的意念」。**NDD 是 IDD 的上游认知层演进，不是替代**；两者共存，硬件断连时 NDD 降级为 IDD 模式（§6.4）。
**与纯 BCI 的切割**：物理层（怎么采信号）可替换，认知层（意念如何转化为工程）不可替换。护城河在后者；侵入式电极、LMM、VLA/BAM 等属研究展望，**不进本期工程契约**（§3.2）。

### 1.3 成功标准（最终验收口径）

| 维度 | P0（本次交付 · 离线可验） | P1（真机） | P2（扩面） |
| :--- | :--- | :--- | :--- |
| GATE-4 短路正确率 | **100%**，含绕过攻击用例 | 100% | 100% |
| 审计链 WORM + 校验 | **100% 落盘 / 篡改被拒 / 断链可定位** | 每日校验 | Merkle 锚定 |
| 消歧算法 | **4 类缺陷全部回归锁死** | 真机阈值标定 | 个性化基线 |
| 意图确认准确率 | Mock 契约用例 100% | ≥ 92% | ≥ 95% |
| 意念误触率 | 契约用例 0 | ≤ 1% | ≤ 0.5% |
| 端到端延迟 | 引擎预算 µs 级（§2.3 实测） | P95 ≤ 800ms | P95 ≤ 200ms |
| 硬件断连降级 | **≤ 100ms（故障注入）** | ≤ 100ms | ≤ 100ms |
| R3 拦截率 | **100%，无任何绕过路径** | 100% | ≥ 99.5% |

---

## 2. 原件合并与实测校准

### 2.1 冲突消解对照表（23 处）

| # | 冲突/失实 | 原件 A（立项书 HTML） | 原件 B（实施方案 MD） | V3.0 裁决 |
| :- | :--- | :--- | :--- | :--- |
| 1 | **范式名分裂** | MDD / MDD-Studio | NDD | 统一 NDD；MDD-Studio 降为产品名（§1.2） |
| 2 | **规则编号撞车** | R1–R8 共 8 条规则 | R0/R1/R2 共 3 条规则 | `G1`–`G8` 表规则，`R0`–`R3` 表风险分级，**前缀分离**（§4） |
| 3 | **「R1」含义相反** | R1 = 不可逆硬拦截 | R1 = 中风险降级提议 | 作废；按 §4 重定义 |
| 4 | **风险分级数** | R0/R1/R2/R3 四级 | R0/R1/R2 三级 | 采用四级 R0–R3（语义更完整） |
| 5 | **决策枚举** | AUTO/CONFIRM/PROPOSAL/BLOCK | pass/downgrade/block | 采用四态，覆盖「人类二次确认」（§4.3） |
| 6 | **IntentVector 字段** | IVS 1.0：16 字段 + Boundary 子消息 | 10 字段（id/source/action/payload/...） | 统一为 §5 的 14 字段 + 独立 Boundary；治理字段剥离 |
| 7 | **治理字段位置** | 在 IntentVector 内（`risk_tier`/`gate`） | 在 IntentVector 内（`_risk_level` 私有） | **结构性剥离**到 `GateVerdict`（§5.3），上游对象零治理字段 |
| 8 | **只读原则伪安全** | 权限矩阵称「L4 独占写入」 | `__slots__` + 无 setter property | 实测 `obj._risk_level='R0'` 可绕过；改为结构分离（§2.2） |
| 9 | **消歧算法稀释** | 未给算法 | `score = 组内累计 / 窗口总数` | 实测：2×A(0.9)+3×B(0.3) → 整个窗口无决断（§2.2） |
| 10 | **消歧返回错条目** | 未给算法 | `return recent[-1]` | 实测：9×A(0.95)+末尾 B(0.1) → 返回噪声 B（§2.2） |
| 11 | **空栈崩溃** | — | `stack[-1]` | 实测 IndexError；新实现空栈安全返回 None |
| 12 | **过期意图未过滤** | `time_window_sec` 在 Boundary | `expires_at` 字段声明但未使用 | 新实现 `expires_at <= now` 一律剔除 |
| 13 | **审计链无 WORM** | 称「不可篡改」但只给哈希公式 | 只给 DDL，无约束 | 实测 SQLite `BEFORE UPDATE/DELETE` trigger 可拒篡改（§2.2） |
| 14 | **哈希输入不明** | 5 段拼接（含 executor_receipt） | `SHA256(prev_hash + payload)` | 统一为 canonical JSON 拼接（§6.3），避免歧义与碰撞面 |
| 15 | **P0 状态失实** | P0 = 2027 Q2 才启动 | 称「核心已完成 / 全链路测试通过」 | **实测仓为 `No commits yet`、`tests/` 空、`main.py` 仅 2 行**；改为「T0 本次首次交付」（§9） |
| 16 | **生态仓不存在** | 未引用 | `nova-agentic` / `nova-orbit` / `NovaOS` | 实测三者**均不存在**；只登记真实仓，未立项者以占位适配器（§7.2） |
| 17 | **时间线冲突** | 2027 Q2 → 2028 Q3（18 个月） | 2026-12-05 生效、P0 1–3 月 | 改相对月份 + T0=2026-12-09；绝对日期以立项批复为准（§9） |
| 18 | **阈值口径** | 0.75 置信 / 0.60 稳定 / 3σ / 60s 冷却 | 0.85 累计 / 800ms 窗口 | 分层保留：消歧 0.85+800ms（占位）、门控 0.75/0.60、漂移 3σ、冷却 60s（§6） |
| 19 | **延迟口径** | 意念鸿沟 120–300ms / P95<400ms | 端到端 ≤800ms / 解码 ≤200ms / 门控 ≤50ms | 拆成「引擎预算（µs）」与「链路预算（ms）」，互不混用（§2.3） |
| 20 | **误触率口径** | < 1/千次（0.1%） | ≤ 1% | P1 采用 ≤1%（更可达成），P2 ≤0.5%；HTML 千分口径列为愿景 |
| 21 | **依赖失实** | 未提 | `mypy strict + ruff` | 仓 `pyproject` 确有配置，但**硬依赖 openai/markdown/PySide6>=6.6 与治理核心无关**，且与工作区地板 `PySide6>=6.12.0` 冲突 → 归零（§8.2） |
| 22 | **双因子确认自相矛盾** | R1 说「BLOCK 除非双因子意念确认」，callout 又说「R2/R3 不存在 L4 之外路径」 | 称「无绕过路径」 | 明确：**双因子确认是 L4 内部流程**，不是旁路；任何确认事件同样入审计链（§4.2） |
| 23 | **投资口径混入工程验收** | 5,680 万 / 回收期 / ROI 2.6× | 无 | 收入附录 A，标注「立项口径、需 P0 实测校准」，**不进工程验收** |

### 2.2 实测校准（探针 `scripts/probe_v3_contract.py`）

环境：Windows 11 / Python 3.14.7 / 标准库 / 无 GUI。

| 探针 | 原件断言 | 实测结果 | 修正 |
| :--- | :--- | :--- | :--- |
| P1 只读原则 | `__slots__` + 无 setter = L4 独占 | `obj._risk_level = "R0"` **成功**，风险等级被篡改 | 治理字段移出 IntentVector |
| P1b frozen 边界 | — | `frozen+slots` 挡常规赋值，但 `object.__setattr__` **仍可绕过** | 不把 frozen 当安全边界，只当数据 hygiene |
| P2 消歧稀释 | 累计超 0.85 即确认 | 2×A(0.9)+3×B(0.3) → `score=1.8/5=0.36` → **None** | 按动作分组算均值 + 主导占比 |
| P2b 返回错条目 | `return recent[-1]` | 9×A(0.95)+B(0.1) → `score=0.855≥0.85` → **返回噪声 B(0.1)** | 返回该组置信度最高的条目 |
| P2c 空栈 | — | `IndexError` | 空栈返回 None |
| P3 WORM | DDL 即「不可篡改」 | 加 trigger 后 `UPDATE`/`DELETE` 均抛 `IntegrityError: WORM` | 两个 `BEFORE` trigger 为强制项 |
| P3b 断链检测 | 每日校验 | 注入篡改后 `verify → (False, seq=2)` 可定位 | 双校验 prev/curr + seq 连续 |
| P4 规则短路 | 禁止加权平均 | 三分支短路正确 | 保留短路；扩为 G1–G8 |
| P6 降级预算 | ≤100ms | 逻辑 **0.0407 ms**，余量 **2457×** | 阈值成立；瓶颈在心跳周期 |

### 2.3 性能基线（µs 级，N=20000 / 落盘 N=2000）

| 操作 | 实测 | 说明 |
| :--- | ---: | :--- |
| `evaluate()` 门控短路 | **0.27 µs** | 纯 Python 规则判定 |
| canonical JSON | **4.82 µs** | 审计链序列化 |
| SHA-256 | **1.29 µs** | 单节点哈希 |
| 审计 append（SQLite 落盘） | **14.78 µs** | 含 trigger + commit 摊销 |
| 断连降级逻辑 | **0.0407 ms** | 不含心跳等待 |

> **口径修正**：原件的「门控 P95 ≤ 50ms」「解码 P95 ≤ 200ms」「端到端 ≤ 800ms」都是**链路预算**（含信号采集、解码模型、跨进程、GUI 渲染），不是纯 Python 引擎耗时。V3.0 规定：引擎侧预算 ≤ 1ms（实测有 3 个数量级余量），链路预算按上表分阶段验收；**不得拿引擎实测去证明真机链路达标**。

---

## 3. 范围与边界

### 3.1 本期范围（T0 · 本次落地）

1. `nova_ndd` 核心包：IntentVector / Boundary / GateVerdict / IntentStack / GATE-4 / WORM 审计链 / L0 适配器抽象 / 断连降级 / 集成注册表 / CLI。
2. 与**真实存在**的 Nova 生态仓的标准接口契约（占位，不硬依赖）。
3. 企业级工程规范：零第三方运行时依赖、质量门禁、CI 双挂载、法源链校验。
4. 全量 pytest 覆盖（含绕过攻击、WORM 篡改、断链、降级故障注入）。

### 3.2 非目标（Out of Scope）

| 不做的事 | 原因 |
| :--- | :--- |
| 自研 EEG/EMG 硬件、侵入式电极、LMM 大型运动单元模型 | 属研究展望；硬件走适配器层，交由生态伙伴 |
| 通用脑机接口 / VLA·BAM 具身模型研究 | NDD 只研究「意念到工程」的转化层 |
| 真机阈值标定、个人神经基线建档 | 需 P1 真机数据与知情同意流程 |
| 直接群发/发布到生产环境 | 所有执行经 L4；最终发布权保留在人类 |
| 替代 IDD | NDD 是上游认知层；硬件断连时反而降级回 IDD |
| `nova-agentic` / `nova-orbit` 的实装 | **两仓不存在**（§7.2），接口以占位适配器登记 |
| PostgreSQL / Merkle 锚定 / `nova-gate` 独立服务 | P2 范围 |
| 自动改写 Pinia/IDD 或其它仓代码 | 只提供契约与对照，不越界改兄弟仓 |

---

## 4. 统一法源：风险分级、门控规则、决策

### 4.1 风险分级 `R0`–`R3`（只表风险，不表规则）

| 级别 | 名称 | 典型操作 | 默认处置 |
| :--- | :--- | :--- | :--- |
| **R0** | 只读 | 查询、导航、日志检索、只读分析 | AUTO |
| **R1** | 可逆写 | 草稿编辑、非生产配置、测试用例/代码生成 | AUTO（全程可回滚） |
| **R2** | 有影响 | 生产部署、数据变更、设备动作 | CONFIRM |
| **R3** | 不可逆 | 资金划转、批量删除、物理高危、删库、格式化 | BLOCK |

### 4.2 门控规则 `G1`–`G8`（自上而下短路，命中即返回，禁止加权平均）

> 规则编号用 `G`（Gate Rule），风险等级用 `R`（Risk Tier），**前缀分离**是 V3.0 对原件编号撞车的强制修正。

| # | 规则 | 触发条件 | 决策 |
| :-- | :--- | :--- | :--- |
| **G1** | 不可逆硬拦截 | `risk_tier == R3` ∨ `action ∈ {DESTROY, TRANSACT, db.drop, prod.publish, ...}` ∨ `boundary.allow_side_effect == True` 且动作不可逆 | **BLOCK**（一律拦截，不设确认后放行） |
| **G2** | 栈冲突 | 同一 `stack_id` 窗口内出现语义相反顶层意图 | BLOCK + 清栈 |
| **G3** | 越权影响半径 | 影响资源数 > `boundary.max_resources` ∨ 预算 > `budget_ceiling` ∨ 环境不在 `allow_env` | BLOCK + 安全工单 |
| **G4** | 生产升级 | `target_ref` 位于 prod ∧ `boundary.allow_env` 含 prod | CONFIRM（二次确认 + 口令/手势） |
| **G5** | 生理状态熔断 | 疲劳指数超阈值 ∨ 注意力骤降（连续 3 帧） | CONFIRM + 强制冷却 60s |
| **G6** | 漂移异常 | 与个人校准基线偏差 > 3σ | PROPOSAL + 触发重校准 |
| **G7** | 低置信降级 | `confidence < 0.75` ∨ `stability < 0.60` | PROPOSAL（仅生成提议，不执行） |
| **G8** | 白名单直通 + 保守兜底 | `risk_tier == R0` ∧ 前述全部未命中 → **AUTO**；其余（R1/R2）→ **CONFIRM**（待确认） | AUTO / CONFIRM |

**不可绕过性（Human-Intent Final Switch）**：
- R2/R3 意图在 **L4 之外不存在执行路径**，包括运维后门、紧急通道、AI 自愈、管理员开关；
- 配置中**禁止**出现 `disable_gate` / `admin_bypass` / `force_execute` 类开关（由 §8.4 静态守卫扫描）；
- 「双因子意念确认」是 **G4（R2 生产场景）在 L4 内部发起的确认流程**，不是绕过 L4 的旁路；确认事件同样写入审计链；**G1（R3）一律 BLOCK，不存在任何确认后放行**；
- 所有 L3 执行入口必须校验 `GateVerdict.decision ∈ {AUTO, CONFIRM(已确认)}`，无有效 verdict 直接拒绝；执行方以**审计链为唯一事实源**重算 `intent_digest` 并比对 `audit_hash`，伪造 verdict 一律拒绝。

### 4.3 决策四态

| 决策 | 含义 | 可执行 | 审计 |
| :--- | :--- | :--- | :--- |
| `AUTO` | 直通执行 | ✅ | 记录 |
| `CONFIRM` | 人类二次确认后执行 | ✅（确认后） | 记录 + 确认因子 |
| `PROPOSAL` | 仅生成提议，不执行 | ❌ | 记录 + 否决理由 |
| `BLOCK` | 拦截 | ❌ | 记录 + 告警 |

> 取代原件的 `pass/downgrade/block` 三态：原件缺少「人类确认后可执行」这一态，导致 R2 生产操作只能被拦或被迫降级，语义不完整。

---

## 5. 数据契约（唯一事实源）

### 5.1 写入权限矩阵（结构性修正）

| 字段组 | L0 信号 | L1 解码 | L2 编排 | L3 执行 | L4 治理 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 身份 / 意图本体 / Boundary | 产生 | 建议 | **写入** | 只读 | 只读 |
| 置信度 / 稳定性 / 紧急度 / 信号摘要 | 产生 | **写入** | 只读 | 只读 | 只读 |
| 风险等级 / 决策 / 规则号 / 审计哈希 | — | **无此字段** | **无此字段** | **无此字段** | **独占生成** |
| 执行回执 / 延迟 | — | — | — | 上报 | 封存 |

> **V3.0 核心修正**：治理字段**不在 `IntentVector` 里**，而是 L4 独立产出的 `GateVerdict`。
> 原件把 `risk_level` 放进 IntentVector 再用「私有命名 + 无 setter」防写，实测一行 `_risk_level = 'R0'` 即篡改（§2.2 P1）；
> `frozen` 也挡不住 `object.__setattr__`（§2.2 P1b）。**结构上没有字段，才是不可提权的根**。

### 5.2 `IntentVector`（frozen + slots，零治理字段）

| 字段 | 类型 | 写入方 | 约束 |
| :--- | :--- | :--- | :--- |
| `intent_id` | str (UUID) | L1 | 全链追溯主键，非空 |
| `volition_owner` | str | L1 | 员工 ID + 校准基线版本 |
| `source` | enum | L0 | `eeg` / `emg` / `eye` / `mock` |
| `action` | str | L2 | 如 `component.add`；与 `intent_class` 对齐 |
| `target_ref` | str | L2 | 服务/资源/API/设备 URN |
| `payload` | dict | L2 | 已脱敏动作参数 |
| `boundary` | `Boundary` | L2 | 影响半径、预算、时间窗、数据等级 |
| `confidence` | float | L1 | 0.0–1.0 |
| `stability` | float | L1 | 0.0–1.0，抖动/伪迹抑制后 |
| `urgency` | float | L1 | 0.0–1.0，影响排队与超时 |
| `stack_id` | str | L1 | 连续念头归栈 |
| `created_at` | datetime(UTC) | L1 | 不可为空 |
| `expires_at` | datetime(UTC) | L2 | **过期意图不得进入消歧**（修正 #12） |

`Boundary`（frozen）：`allow_env: tuple[str,...]`、`budget_ceiling: float`、`time_window_sec: int`、`data_class: str`、`allow_side_effect: bool`、`max_resources: int`。
原始神经/生理上下文**不出端、不入库**，只以 `signal_digest`（端侧 SHA-256 摘要）进入审计链。

### 5.3 `GateVerdict`（frozen，L4 独占产物）

| 字段 | 说明 |
| :--- | :--- |
| `intent_id` | 关联的意图主键 |
| `risk_tier` | `R0`/`R1`/`R2`/`R3` |
| `decision` | `AUTO`/`CONFIRM`/`PROPOSAL`/`BLOCK` |
| `rule_id` | 命中的 `G1`–`G8` |
| `reason` | 人类可读否决/确认理由 |
| `confirmed_by` | 二次确认主体（无则 `None`） |
| `decided_at` | UTC 时间 |
| `intent_digest` | **L4 重算的意图快照 SHA-256**；执行方重算比对，防嵌套 `payload` 篡改 |
| `audit_seq` / `audit_hash` | 审计链节点序号与哈希（L4 落链后回填，执行方据此核验权威性） |

`GateVerdict` **只能由 `Gate4.evaluate()` 构造**；构造函数校验 `rule_id`/`decision` 组合合法性，禁止外部伪造 `AUTO` 放行 R3。`ExecutionGuard.authorize()` 不信任传入对象，改以审计链记录为准（§6.2）。

---

## 6. 核心算法与实现规格

### 6.1 IntentStack 消歧（修正 §2.2 四类缺陷）

```
输入: 窗口内意图序列、window_ms=800（占位）、cum_threshold=1.7、
      min_mean=0.75、min_dominance=0.4
1. 过滤 expires_at <= now 的条目                      ← 修正 #12
2. 按 action 分组，计算 sum_conf / count / max_conf
3. 候选 = sum_conf >= 1.7 且 mean >= 0.75 且 count/窗口总数 >= 0.4
                                                      ← 修正 #9（不再被噪声稀释）
4. 多候选时取 sum_conf 最大者；平手取 max_conf 最大者
5. 返回该组 max_conf 对应的 IntentVector             ← 修正 #10（不再返回 recent[-1]）
6. 空栈 / 无候选 → None，不抛异常                    ← 修正 #11
```

阈值 `0.85 / 800ms / 1.7 / 0.75 / 0.4` 均为 **P0 占位值**，P1 必须按真机数据重新标定（§9 P1 出口准则）；标定参数集中在 `Thresholds` 数据类，禁止散落硬编码。

### 6.2 GATE-4 短路求值

```python
def evaluate(intent, *, risk_tier, signals) -> GateVerdict:
    for rule in (G1, G2, G3, G4, G5, G6, G7, G8):   # 顺序即优先级
        verdict = rule(intent, risk_tier, signals)
        if verdict is not None:
            return verdict                            # 命中即返回，无加权平均
    raise AssertionError("G8 是兜底，不可达")          # 不存在「无决策」出口
```

- 每条规则返回 `None`（未命中）或 `GateVerdict`；**没有 else 分支可绕过**；
- `signals` 承载疲劳/注意力/漂移/栈冲突等上下文，由 L4 内部提供，L1/L3 不可注入；
- 求值结果立即写审计链，返回给调用方的是**只读副本**。

### 6.3 WORM 审计链（强制 trigger）

```sql
CREATE TABLE audit_chain (
    seq          INTEGER PRIMARY KEY AUTOINCREMENT,
    intent_id    TEXT NOT NULL,
    decision     TEXT NOT NULL,
    rule_id      TEXT NOT NULL,
    prev_hash    TEXT NOT NULL,
    curr_hash    TEXT NOT NULL,
    actor        TEXT NOT NULL,
    payload      TEXT NOT NULL,     -- canonical JSON：意图快照+verdict+执行回执
    created_at   TEXT NOT NULL
);
CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit_chain
BEGIN SELECT RAISE(ABORT, 'WORM: UPDATE forbidden'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit_chain
BEGIN SELECT RAISE(ABORT, 'WORM: DELETE forbidden'); END;
```

```python
curr_hash = SHA256(prev_hash ‖ canonical_json({
    "intent": 意图快照, "verdict": 决策快照, "actor": ..., "created_at": ...
}))
```

- 每笔意图落 **4 类记录**：① 端侧信号摘要（原始神经数据不出端）② 意图向量快照 ③ L4 决策树（命中规则号/理由/确认因子）④ 执行回执；
- `verify_chain()` 同时校验 `seq` 连续性、`prev_hash` 链、`curr_hash` 重算，返回 `(ok, broken_seq)`；
- 实测篡改 `UPDATE`/`DELETE` 均被 trigger 拒绝，注入断链可定位到 `seq=2`（§2.2 P3/P3b）；
- 保留期 ≥ 3 年（金融/医疗 ≥ 5 年）由归档策略执行；SQLite 层**只增不改不删**；
- P2 起引入 Merkle 周期锚定（本期不做）。

### 6.4 L0 适配器与断连降级

- `SignalSource` 协议（`read()` / `heartbeat()` / `close()`）；本期唯一实现 `MockSource`；
- `Heartbeat` 周期 **50ms**（可注入时钟以便故障注入测试）；
- 心跳超时 → `FallbackController` 在 **≤100ms** 内切到 `IDD` 模式，写 `hardware_disconnect` 审计事件；
- 实测降级逻辑 **0.0407ms**，100ms 阈值余量 2457×；瓶颈仅在心跳发现周期；
- 禁止因信号悬停导致 UI 假死；降级状态下所有新意图标记为 `source=mock` 或直接拒绝执行。

### 6.5 集成注册表（对真实生态，占位不硬依赖）

`IntegrationRegistry` 以字符串登记契约，**不 import 兄弟仓**：

| 仓 | 真实存在 | 契约角色 | 本期状态 |
| :--- | :--- | :--- | :--- |
| `nova-forge` | ✅ | 生成式 GUI / 代码生成 | 占位 `NullAdapter` |
| `nova-idd` | ✅ | 意图门禁工具链、降级目标 | 占位 |
| `pyside-orbit` | ✅ | 运行时 / 生态插件 | 占位 |
| `pyside-nova` | ✅ | QML 组件库 | 占位 |
| `pyside-quasar` / `nova-gui` / `nova-book` | ✅ | 外围生态 | 登记不接入 |
| `nova-agentic` | ❌ **不存在** | ~~Agent 执行~~ | **禁止写依赖**，仅保留 `reserved` 标记 |
| `nova-orbit` | ❌ **不存在** | ~~插件生态~~ | 同上（真实仓名为 `pyside-orbit`） |
| `NovaOS` | ❌ **不存在** | ~~桌面壳~~ | 同上（仅 pip editable 元数据指向该路径，属历史残留） |

> 修正 #16：原件把三个不存在的仓写进「接口契约」与「协同矩阵」，会导致法源链悬空。V3.0 规定：**未立项仓不得出现在依赖、import 或 CI 里**。

---

## 7. 总体架构（六层 L0–L5）

| 层 | 名称 | 职责 | 本期落地 |
| :-- | :--- | :--- | :--- |
| **L0** | 生物信号层 | 采集原始信号、硬件抽象、端侧摘要 | `adapters/`（Mock + 心跳 + 降级） |
| **L1** | 意图解码层 | 信号 → IntentVector、置信度 | `core/intent.py`（契约层，不实现解码模型） |
| **L2** | 意图编排层 | 意图富化、IntentStack 消歧 | `core/stack.py` + `Boundary` |
| **L3** | Agent 执行层 | 接收已授权 verdict，生成代码/调用工具 | 仅边界校验 + 执行回执（不实装 Agent） |
| **L4** | 治理与门控层 | **GATE-4、GateVerdict、WORM 审计** | `core/gate.py` / `core/audit.py`（旗舰核心） |
| **L5** | 反馈闭环 | AR/UI 回灌、意念鸿沟 SLO | 可选 `gui` extra，本期不实装 |

**分层铁律**：人脑只出 Volition；解码层只出 What & Why；Agent 层只做 How；**治理层握有 Boundary & Audit**。L0–L4 为核心层，L5 为增强层。
**依赖方向**：`core` ← `adapters` ← `integrations` ← `cli`；`core` 零内部依赖（纯标准库），由 `scripts/check_all.py` 的 AST 守卫守护。

---

## 8. 企业级工程规约

### 8.1 包结构（本次实际落地）

```text
nova-ndd/
├── src/nova_ndd/
│   ├── __init__.py            # 公开面 __all__
│   ├── __about__.py           # 版本（保持 0.1.0，升版归发布决策）
│   ├── core/
│   │   ├── intent.py          # IntentVector / Boundary（frozen+slots）
│   │   ├── verdict.py         # GateVerdict（L4 独占）+ 四态/四级枚举
│   │   ├── stack.py           # IntentStack 消歧 + Thresholds
│   │   ├── gate.py            # GATE-4：G1–G8 短路
│   │   ├── audit.py           # SQLite WORM 哈希链 + verify_chain
│   │   └── errors.py
│   ├── adapters/
│   │   ├── base.py            # SignalSource 协议 + Heartbeat
│   │   ├── mock.py            # MockSource
│   │   └── fallback.py        # FallbackController（≤100ms → IDD）
│   ├── integrations/registry.py
│   ├── cli.py                 # verify / demo / gate-check
│   └── main.py                # 离线全链路 demo 入口（替换空脚手架）
├── tests/                     # pytest 全覆盖
├── scripts/check_all.py       # 权威门禁（含法源链校验）
├── docs/                      # 本文件 + 两份史料原件
└── pyproject.toml
```

### 8.2 依赖归零（修正 #21）

| 项 | 脚手架原值 | V3.0 |
| :--- | :--- | :--- |
| `dependencies` | `PySide6>=6.6`, `openai>=1.0`, `markdown>=3.5` | **`[]`（零第三方运行时依赖）** |
| 理由 | — | 治理核心须能在纯 Python / 无 GUI / 无网络 CI 运行；`PySide6>=6.6` 与工作区地板 `>=6.12.0` 冲突；`openai` 是网络依赖，不适合放进安全门控 |
| `[dev]` extra | 无 | `pytest` / `ruff` / `mypy` |
| `[gui]` extra | 无 | `PySide6>=6.12.0`（L5 反馈可选） |
| Python | `>=3.10` | 保持 |

> 定位与姊妹仓 `nova-idd` 对齐：**研发期/治理工具链，零第三方依赖**；运行时（Qt）归 `pyside-orbit`。

### 8.3 质量门禁

| 门禁 | 要求 |
| :--- | :--- |
| 单元测试 | 核心模块覆盖率 ≥ 90%；`pytest` 全绿 |
| 门控规则 | G1–G8 **每条至少 1 正例 + 1 反例**，含绕过攻击用例（伪造 verdict / 管理员后门 / 确认旁路） |
| 审计链 | WORM 篡改必拒、断链可定位、空链/单节点/多节点全测 |
| 消歧 | §2.2 四类缺陷各有回归锁 |
| 静态检查 | `ruff`（E/F/I/N/W/UP/B/C4/SIM）+ `mypy strict`；**新增代码必净，存量不修** |
| 法源链 | `check_all` 解析本文件 G1–G8 / R0–R3 / 四态，与代码枚举逐项比对 |
| 依赖方向 | AST 守卫：`core` 不得 import `adapters` / `integrations` / 第三方运行时包 |

### 8.4 静态守卫（禁止绕过开关）

`check_all.py` 扫描源码，命中以下标识符即红：`disable_gate`、`admin_bypass`、`force_execute`、`skip_gate`、`gate_off`、`object.__setattr__`（在 `core/` 中出现即红，防 §2.2 P1b 类绕过）。

### 8.5 CI 双挂载

- `pre-commit`：早失败（ruff + 轻量 `check_all --fast`）；
- `.github/workflows/ci.yml`：权威（pytest 全量 + `check_all` + mypy）。
- 与 `nova-idd` 同款分工：早失败在本地，权威判定在 CI。

---

## 9. 路线图与 WBS（修正时间线冲突 #17）

> 统一为**相对月份 + T0 本次交付**。绝对日历（2027 Q2 / 2028 Q3）以立项批复为准，不写死进工程验收。

| 阶段 | 相对周期 | 目标 | 出口准则 |
| :--- | :--- | :--- | :--- |
| **T0 · P0 首次交付** | **2026-12-09（本次）** | 把空脚手架改造成可运行的 NDD 核心包；全链路离线闭环 | G1–G8 100% 分支；审计 WORM+校验 100%；消歧 4 类缺陷回归；降级 ≤100ms；零第三方依赖；法源链校验通过 |
| **P1 · 研发试点** | M+1 – M+6 | 接入 Muse EEG / EMG 腕带；真机阈值标定；SQLite 审计上生产 | 准确率 ≥92%；误触 ≤1%；端到端 P95 ≤800ms；断连降级 ≤100ms；知情同意流程上线 |
| **P2 · 跨场景扩面** | M+7 – M+12 | L4 抽离为 `nova-gate`；工业巡检 / 康复双场景；PostgreSQL + Merkle | ≥2 外部试点；准确率 ≥95%；拦截 ≥99.5%；第三方安全与伦理评估通过 |
| **P3 · 平台化与开源** | M+13 – M+18 | `nova-ndd` 正式版；IVS 契约与门控 SDK 开放；社区治理 | PyPI 发布；文档齐备；社区章程；外部贡献者 ≥10 |

### WBS（本次 T0 实做项）

| 任务包 | 交付物 | 状态 |
| :--- | :--- | :--- |
| 法源合并 | 本文件（V3.0） | ✅ |
| 数据契约 | `core/intent.py` / `verdict.py` | ✅ |
| 消歧引擎 | `core/stack.py` | ✅ |
| 门控引擎 | `core/gate.py`（G1–G8） | ✅ |
| 审计链 | `core/audit.py`（WORM） | ✅ |
| 适配与降级 | `adapters/` | ✅ |
| 生态契约 | `integrations/registry.py` | ✅ |
| 测试与门禁 | `tests/` + `scripts/check_all.py` | ✅ |
| 工程配套 | `pyproject` / README / CHANGELOG / CI | ✅ |

> **修正 #15 声明**：原件 B 称「P0 核心已完成 / 全链路测试通过」，实测 `git status` 为 `No commits yet`、`tests/` 空、`main.py` 仅 2 行 docstring。V3.0 不沿用该断言，**以本次 T0 实际交付为准**；原件文字按史料不回改。

---

## 10. KPI 与验收 Checklist

### 10.1 度量体系

| 指标 | 定义 | P0 | P1 | P2 | 采集方式 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 门控正确率 | 正确决策 / 总决策 | 100% | 100% | 100% | 契约测试 + 红队用例 |
| R3 拦截率 | 成功拦截 / R3 尝试 | 100% | 100% | ≥99.5% | 绕过攻击用例 |
| 审计完整率 | 通过校验节点 / 总节点 | 100% | 100% | 100% | `verify_chain` 每日任务 |
| 降级成功率 | 100ms 内降级 / 断连次数 | 100% | 100% | 100% | 故障注入 |
| 意图确认准确率 | 正确确认 / 总确认 | 契约 100% | ≥92% | ≥95% | 标注数据集盲测 |
| 误触率 | 错误执行 / 总执行 | 0 | ≤1% | ≤0.5% | 审计日志 |
| 端到端延迟 | 意念产生 → GUI 反馈 | 引擎 ≤1ms | P95 ≤800ms | P95 ≤200ms | 全链路埋点 |

### 10.2 最终验收 Checklist

- [x] 单一法源：本文件与代码枚举一致（G1–G8 / R0–R3 / 四态），`check_all` 校验通过
- [x] 治理字段结构性剥离：IntentVector 内零 `risk`/`decision`/`audit` 字段
- [x] G1–G8 每条正反例 + 绕过攻击用例 100% 通过
- [x] 审计链 WORM：UPDATE/DELETE 被拒、断链可定位
- [x] 消歧四类缺陷回归锁（稀释 / 错条目 / 空栈 / 过期）
- [x] 断连 ≤100ms 降级经故障注入验证
- [x] 零第三方运行时依赖；纯 Python / 无 GUI CI 可跑
- [ ] 真机准确率、误触率、链路延迟三项 KPI 达标（P1，需硬件与知情同意）
- [ ] 合规与伦理评估完成、知情同意流程上线（P1）
- [ ] P3 开源发布物料齐备

> 勾选状态以 §13 实测复核为准；P1/P3 项保持未勾选，不得提前宣称达标。

---

## 11. 治理、合规与伦理（吸收立项书 HTML）

### 11.1 RACI / 组织隔离

| 活动 | 架构委员会 | 安全治理 | 产品 | 交付组 |
| :--- | :--- | :--- | :--- | :--- |
| 架构与接口规范 | A/R | C | C | I |
| G1–G8 规则变更 | C | A/R | C | I |
| 阶段范围与验收 | C | C | A/R | C |
| 真机数据采集 | I | C | C | A/R |

（A=最终负责，R=执行，C=协商，I=知会）

| 角色 | 职责 | 关键权力 |
| :--- | :--- | :--- |
| Volition Owner | 意念主体，对发出的意图负责 | 发起、撤回、确认 |
| 神经基线管理员 | 建档、重校准、漂移处置 | 可暂停某人解码权限 |
| Gate Keeper（治理委员会） | 维护能力边界注册表与 G1–G8 | **唯一可修改门控规则的主体** |
| 意图审计官 | 审计链抽查、事故复盘、举证 | 调阅全链记录 |
| Agent 平台组 | L3 规划/编码/具身 Agent | **无治理字段写权限** |

**权责铁律**：规则制定者与参与者组织隔离；**任何 AI 系统不得进入治理委员会，也不得拥有规则提案的自动通过权**。

### 11.2 合规与伦理（强制）

- 真机信号采集前必须取得**知情同意**；完全自愿参与、可随时退出且不影响绩效；
- 原始神经数据**不出端、不入库**，只上传不可逆摘要；生理上下文仅本地推理，不做绩效分析；
- 意念数据属敏感生物特征信息，不得用于模型训练之外的用途；独立加密域存储；
- R2/R3 审计记录保留期与访问审计按企业合规要求执行（≥3 年，金融/医疗 ≥5 年）；
- 康复场景（MDD-Care）独立走医疗器械认证路径，与研发/工业场景数据物理隔离；
- 伦理委员会对真机试点有一票否决权。

---

## 12. 风险登记册（合并两份原件）

| 风险 | 等级 | 缓释措施 | 触发条件 |
| :--- | :--- | :--- | :--- |
| 误解码导致误操作 | 高 | 意图栈消歧 + 0.75 置信门限 + G1/G7 + R2/R3 强制确认 | 误触率 > 1% |
| 治理字段被 Agent 自我提权 | 极高 | **结构性剥离 GateVerdict** + 只读副本 + 静态守卫扫 `object.__setattr__` | 审计发现提权尝试 |
| 审计链被篡改 | 高 | WORM trigger + 哈希链 + `verify_chain` 每日校验 | 校验发现断链 |
| 生物特征数据泄露 | 高 | 原始数据不出端、不可逆摘要、独立加密域 | 端侧合规审计 |
| 阈值因人而异、泛化差 | 中 | P1 个性化标定数据飞轮；`Thresholds` 集中配置 | 准确率 < 92% |
| 意念疲劳与认知负荷 | 中 | 单日配额 + G5 熔断（冷却 60s）+ 降级 IDD | 疲劳指数超阈 |
| 模型漂移与个体退化 | 中 | G6 3σ 检测 + 季度重校准 | 偏差 > 3σ |
| 硬件断连导致 UI 假死 | 中 | 50ms 心跳 + ≤100ms 降级 + 审计事件 | 心跳超时 |
| 合规与医疗器械边界 | 中 | MDD-Care 独立认证路径、数据物理隔离 | P2 前法规评估 |
| 组织抵触与「被监控感」 | 低-中 | 生理上下文仅本地、写入员工数据授权协议 | 员工反馈 |
| 外部误解为「纯 BCI」 | 中 | 统一对外口径，强调认知层护城河 | 媒体误报 |
| 生态仓未立项却写进依赖 | 中 | `IntegrationRegistry` 占位 + `check_all` 守卫 | 法源链校验红 |

---

## 13. 本次实施交付与实测复核

> 本节在实施完成后据实回填；**只追加、不回改**。

### 13.1 T0 交付规模（2026-12-09 实测）

| 项 | 数量 |
| :--- | :--- |
| 核心源码 | **17 个 `.py` / 1600 行**（`core` 7 + `adapters` 4 + `integrations` 2 + 包入口/CLI/main 4） |
| 测试 | **8 个文件 / 902 行 / 97 条 pytest** |
| 法源 | 本文件 **652 行**（含 §13 回填）；两份史料原件原样保留 |
| 门禁 | `scripts/check_all.py` **187 行 / 21 项**（20 静态 + 全量 pytest） |
| 工程配套 | `pyproject` / README 中英 / CHANGELOG / `project_structure.txt` / `ci.yml` / pre-commit / HOW_TO_PUBLISH |

### 13.2 实测复核（全部实跑，非计划值）

| 门禁 | 结果 |
| :--- | :--- |
| `pytest tests` | **97 passed**（0.95s） |
| `scripts/check_all.py` | **21/21 ALL GREEN**（`--fast` 为 20/20），含法源 G1–G8 / R0–R3 / 四态 ↔ 代码逐项比对 |
| `ruff check src tests scripts` | **All checks passed**（40 项自动修复后零残留） |
| `mypy strict src/nova_ndd` | **Success: no issues found in 17 source files**（临时目录安装，未污染 conda 环境） |
| CLI `demo` / `gate-check` / `law-check` | 均 **exit=0**；demo 覆盖 G1/G4/G8、消歧成功、断连降级 IDD、审计链校验 |
| 证据脚本 `scripts/probe_v3_contract.py` | **8 段全跑通**（6 组探针 + 2 组补证）、`ruff` 净；可复现 §2.2 / §2.3 全部实测数字 |
| G1–G8 规则链 | 8 条各命中一次；短路优先级（低置信 R3 仍 G1 BLOCK）通过 |
| 绕过攻击用例 | 伪造 verdict / 改 payload / 无审计记录 / 篡改 audit_hash / R3 放行 / PROPOSAL·BLOCK 执行 **全部被拒** |
| WORM 审计链 | `UPDATE`/`DELETE` 抛 `IntegrityError: WORM`；摘 trigger 后篡改 `verify()` 定位到 `seq=2` |
| 消歧四类缺陷 | 稀释 / 错条目 / 空栈 / 过期 **各有回归锁**（含原件算法对照） |
| 断连降级 | 故障注入后 `mode=IDD`，逻辑耗时 < 0.1ms，降级事件入审计链，`verify()` 通过 |
| wheel 构建 | `nova_ndd-0.1.0-py3-none-any.whl` **30,430 B / 23 条目**；无 QML 空壳；`core` 7 模块齐；METADATA **零运行时 `Requires-Dist`**，仅 `[dev]`/`[gui]` extras，`PySide6>=6.12.0` |

### 13.3 史料原件哈希留证（逐字未回改）

```
4b96100d707e9b33   28946 B   docs/MDD-Studio意念驱动开发企业立项书.html
fa5487ddf38f634d   21944 B   docs/NDD-企业级旗舰版最终落地实施方案.md
```

### 13.4 边界与挂账

- **零** commit / push / tag / PyPI；仓本为 `No commits yet`，本轮全部产物仍在工作树（`git status` 全 `??`）。
- `__version__` 仍 **`0.1.0`**：身份从「桌面脚手架」变为「NDD 治理核心」，建议随发布定为 **`0.2.0`**（与 `nova-idd` 0.1.0→0.2.0 同款），**须用户明示**。
- P1/P3 的 KPI（真机准确率 ≥92%、误触 ≤1%、端到端 P95 ≤800ms、知情同意流程、开源发布物料）**未宣称达标**，§10.2 保持未勾选。
- 未做：真机硬件适配与阈值标定、PostgreSQL/Merkle 锚定、`nova-gate` 独立服务、Agent 实装、L5 反馈 GUI。
- 本机 conda 环境**未改动**（mypy 以临时目录安装验证）；PySide6 仍 6.12.1 / 地板 `>=6.12.0`（工作区 T72 口径）。


### 13.5 T75 环境与验证口径校准（2026-12-09 21:1x · 只追加、不回改）

用户执行 `pip install mypy` 触发 `ImportError: cannot import name 'cli' from 'pip._internal.cli.main'`。
诊断结论为 **pip 版本混装**（坑位 98）：`pip/` 代码与 `pip-26.2.2.dist-info` 是 conda 原配
（`_internal/cli/main.py` 定义 `main`，`entry_points` 为 `pip._internal.cli.main:main`），
而 3 个 `Scripts/pip*.exe` 是 **pip 26.3** 的启动器（内嵌 `from ... import cli`），
且 `pip-26.3.dist-info` 残留；`python -m pip` 走 `pip/__main__.py`，不受影响、可作修复入口。

| 项 | T74 时点（史料，逐字保留） | T75 现行 |
| :--- | :--- | :--- |
| pip | 26.2.2 代码 / 26.3 launcher 混装，`pip.exe` 不可用 | **统一 26.2.2**；`pip.exe` 与 `python -m pip` 一致；26.3 dist-info 归档为 `.bak`（不删） |
| mypy | 临时目录安装验证，**未污染 conda 环境** | **mypy 2.4.1 正式装入 `pyside6_nova`**；`[dev]` extra `mypy>=1.13` 满足 |
| 验证 | 临时目录 `PYTHONPATH` 跑 strict | 环境内 `python -m mypy src/nova_ndd` → **17 文件 Success** |

**修法**：`python -m pip install --ignore-installed --no-deps pip==26.2.2`
（覆盖写、**不触发卸载**，避开坑位 96 的批量删除风险）→ 三个 launcher 统一回 `import main`；
`pip-26.3.dist-info` 改名归档；`pip check` 无破损、`importlib.metadata.version("pip") = 26.2.2` 唯一。
随后以修复后的 `pip.exe install mypy` 完成用户原命令。

**T75 复核（真实环境）**：mypy strict **17 文件 Success** · pytest **97 passed** ·
`check_all` **21/21** · ruff 全净 · CLI `demo`/`gate-check`/`law-check` **3/3 exit=0** ·
证据脚本 `probe_v3_contract.py` 通过。§13.1 中「本文件 652 行」为 **T74 时点快照**，
本节追加后自指数字不回改；§13.2 / §13.4 的「临时目录安装 / 本机 conda 环境未改动」
同为 T74 当时事实，逐字保留，**现行口径以本节为准**。

> 边界：**零** commit / push / tag / PyPI；本轮只改本机环境与工作树文档/账本，
> `nova-ndd` 源码与测试零改动；`0.2.0` 发版仍须用户明示。


### 13.6 T76 版本账实校准（2026-12-09 21:2x · 只追加、不回改）

**会话间既成事实**：伙伴已完成 `0.2.0` 发布 —— `pyproject version=0.2.0`、
`dist/` 内 `nova_ndd-0.2.0` wheel/sdist、commit `ea35b49 chore(release): v0.2.0`、
tag `v0.2.0`（指向 `6079111`）、已 push `origin/main`，**PyPI 已上传 0.2.0**
（wheel 30,430 B / sdist 33,131 B）。因此 §13.4 / §13.5 中「零 commit/push/tag/PyPI」
「`0.2.0` 发版仍须明示」均为 **T74/T75 时点事实**，逐字保留；现行状态以本节为准。

**发现的缺陷**：已上传的 0.2.0 wheel `METADATA Version: 0.2.0`，但包内
`nova_ndd/__about__.py` 仍是 `__version__ = "0.1.0"` —— 根因是 `pyproject` 静态
`version` 与 `__about__` **双真相源**，发布时只改了前者。PyPI 同版本不可重传，
**只能以 `0.2.1` 修正**（属发布决策，须伙伴明示）。

**工作树校准（未发布）**：

| 项 | 校准后 |
| :--- | :--- |
| `src/nova_ndd/__about__.py` | `__version__ = "0.2.0"`（唯一真相源，docstring 记录 0.2.0 产物缺陷） |
| `pyproject.toml` | 删静态 `version =`，改 `dynamic = ["version"]` + `[tool.setuptools.dynamic]` 的 `attr` 指向 `__about__` |
| `scripts/check_all.py` | 新增「版本单一真相源」反向锁：静态 `version=` 必须缺席、`dynamic`/`attr` 必须在位 |
| 门面 | README 中英 / `HOW_TO_PUBLISH.md` / `project_structure.txt` / CHANGELOG 同步现行口径 |

**复核（重建 wheel）**：`METADATA Version: 0.2.0` 且 wheel 内 `__about__.py` 为 `0.2.0`；
`check_all` **22/22**（`--fast` 21/21，静态 21 项）· pytest **97 passed** · ruff 全净 ·
mypy strict 17 文件 Success · CLI 3/3。§13.1 的「652 行 / 187 行 / 21 项」与
§13.2 的「21/21（`--fast` 20/20）」均为 **T74 时点快照**，本节追加后一律不回改；
§13.3 史料哈希仍逐字未变。

> 边界：**零**新 commit / push / tag / PyPI；改动全在工作树；`0.2.1` 待伙伴明示。

---

## 附录 A · 立项投资口径（非工程契约）

> 来自立项书 HTML §06，**仅供立项决策参考**，不进工程验收；实际值需以 P0 沙盒实测的解码准确率与返工率校准后重算。

| 项 | 金额（万元） |
| :--- | ---: |
| 神经信号硬件与标定 | 1,050 |
| 解码模型与算力 | 1,320 |
| 平台工程（L2–L4） | 1,860 |
| 合规·伦理·法务 | 680 |
| 组织与变革管理 | 770 |
| **18 个月总投入** | **5,680** |

预期静态回收期 14–22 个月；36 个月投入产出比 2.6×（保守口径）。收益来源为「意图传递损耗、交付周期压缩、高危操作质量、意图资产沉淀」，**非节省人头**。

## 附录 B · 提请决议事项（立项口径）

1. 批准 NDD 旗舰项目立项，首期释放 P0 沙盒预算；
2. 成立 Gate Keeper 治理委员会，授予 G1–G8 唯一修订权；
3. 确认 R2/R3 意图不存在任何绕过 L4 的执行路径（含运维与应急通道）；
4. 授权启动生物数据合规评估与伦理审查，MDD-Care 单列医疗器械认证路径；
5. P0 结束后 30 日内以实测数据复核 IVS 契约与收益模型，再决议 P1 投入。

## 附录 C · 核心术语

| 术语 | 含义 |
| :--- | :--- |
| NDD | Nova-Driven Development，意念驱动开发（唯一范式名） |
| MDD-Studio | NDD 范式的旗舰工作台产品名（非范式名） |
| Volition / 意念 | 尚未言明的决断，NDD 的输入介质 |
| IntentVector | 机器可读意图向量（零治理字段） |
| GateVerdict | L4 独占的治理决策对象 |
| IntentStack | 多念头消歧栈 |
| GATE-4 | L4 治理门控规则引擎（G1–G8） |
| R0–R3 | 风险分级（只读 / 可逆写 / 有影响 / 不可逆） |
| IDD | 意图驱动开发，处理已说出口的意图；断连时的降级目标 |
| WORM | Write Once Read Many，审计链只增不改不删 |
| 意念鸿沟 | Intention–Action Latency，端到端反馈延迟 |

## 附录 D · 封版

**你不需要向世人证明你发明了「用意念控制电脑」，你只需要向世界证明：是 Nova 构建了第一套将人类意念安全、可审计、无缝转化为企业级软件系统的工程范式。**

TDD 属于 Kent Beck，IDD 属于 AI 时代，而 NDD 的冠名权与定义权，在你手里。

> 先定本心，再筑工程；N 为 Nova，意念为实；门控守界，万世标准。

---

**法源版本**：V3.0 Ultimate · 2026-12-09
**校验方式**：`python scripts/check_all.py`（含本文件 ↔ 代码枚举一致性）
**史料**：`docs/MDD-Studio意念驱动开发企业立项书.html`、`docs/NDD-企业级旗舰版最终落地实施方案.md`（原样保留，逐字不回改）
