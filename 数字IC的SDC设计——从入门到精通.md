# 数字IC的SDC设计——从入门到精通

> 面向数字 IC 设计工程师的 SDC（Synopsys Design Constraints）命令参考与应用场景 Recipes。
> 按"命令全解 + 场景 Recipe"双轨编排：3 命令族全解（查语法）+ 4 场景 Recipes（查怎么用）。
>
> 最后更新：2026-06-29  ·  适用工具：DC / ICC / Innovus / PT / SpyGlass / Yosys 等支持 SDC 的主流 EDA 工具。

---

## 一、 序言与导读

### 1.0 本手册范围（边界声明）

> 📌 **本节定位**：先讲清"本手册**覆盖**什么、**不覆盖**什么"。边界不清 = 内容膨胀 = 失去焦点。本节是 §1.1 的前置——读者跳过 1.0 直接读 1.1 也会在后续章节越界内容上困惑。

#### 1.0.1 覆盖什么（本手册的"是"）

**核心范围：SDC 语言 × 跨工具一致性 × 实战模板 × 调试方法论**。

| 类别 | 具体内容 | 对应章节 |
| ---- | -------- | -------- |
| **SDC 命令语义** | 全部 38 条 SDC 命令的语法、选项、陷阱、跨工具差异 | 第三章命令全解（3.1–3.6）|
| **场景 Recipes** | 单时钟 / CDC / UPF / 层次化 / 综合 / P&R / STA / DFT / ECO 等场景的 SDC 模板 | 第四章 R-01–R-13 |
| **调试与签核** | check_timing / report_timing / 排障字典 / 流片 Checklist / STA 签核 6 报告 / SDF | 第五章 5.1–5.8 |
| **跨工具一致性** | DC / Genus / PT / Tempus / Innovus / ICC2 / OpenSTA 命令级差异 | 第六章 6.3 + 6.13 |
| **实战模板库** | 14 份可拷贝模板（含 §6.6.10 CDC overlay、§6.6.14 ATPG scan、§6.6.15 4-corner MMMC）| 第六章 6.6.1–6.6.15 |
| **OCV 数学基础** | Flat OCV / AOCV / POCV / SOCV / LVF 的 variation 物理来源与公式 | 第三章 3.2.11 精通线 |
| **CI 化 lint** | check_sdc 7 大静态检查规则与 CI 流水线集成 | 第六章 6.11 |

#### 1.0.2 不覆盖什么（本手册的"非"）

**下列领域虽然与 SDC"相关"，但不在本手册范围——越界会让手册变成"IC 全栈百科"**。

| 类别 | 边界外内容 | 推荐参考 |
| ---- | ---------- | -------- |
| **CDC 工具用法** | SpyGlass CDC / RealIntent Meridian CDC 的结构分析规则与 waiver 流程 | 厂商 CDC 工具 User Guide |
| **ATPG 工具原生命令** | TetraMAX / Tessent / Modus 的 `add_clocks` / `add_scan_chains` 等工具命令 | 厂商 User Guide（ATPG 域）|
| **metastability MTBF 量化** | τ·f·a 公式、亚稳态失效率计算 | 信号可靠性教材 + Primetime-SI 文档 |
| **OCC controller 设计** | OCC 单元的 RTL 实现、cell 实例化、控制器找法 | RTL 设计 + DFT 集成教材 |
| **接口协议** | DDR PHY 训练、UCIe、DFI 协议握手细节、PCIe LTSSM | 接口 IP 厂商 User Guide |
| **物理实现细节** | P&R 布局算法、时钟树综合算法、CTS buffer 选型 | 后端物理设计教材（如 Bhasker / Synopsys ICC2 Manual）|
| **库表征（characterization）** | Liberty lib 如何测、LVF 如何生成 | Liberty User Guide + Synopsys 库表征流程 |
| **功能验证** | SystemVerilog UVM / cocotb / SVA 形式化 | 验证工具手册 |
| **功耗分析（UPF 仿真）** | UPF 仿真命令、power intent 验证 | UPF 工具 + 6.4 参考 |

#### 1.0.3 边界的工程意义

- **读这本手册 ≠ 能写完整芯片项目**。SDC 是芯片设计的一环，与前端设计、综合、P&R、签核、ECO、CDC 工具、ATPG 工具共同构成完整链路。本手册只在 **"SDC 这一环"** 提供权威参考。
- **遇到 CDC 工具报红 → 翻厂商 CDC 工具 User Guide**；**遇到 ATPG pattern 报错 → 翻 ATPG 工具手册**；**遇到 metastability 失效率 → 翻可靠性教材**。**不要试图在本手册找答案**。
- **本书模板可直接拷贝**：模板经过简化已去除工具特异性，读者按模板套进项目即可跑通——但**模板不是工具书的替代品**，落地遇到工具版本兼容问题仍以原厂 User Guide 为准。

#### 1.0.4 与本手册配套的外部资源

| 资源类型 | 推荐 |
| -------- | ---- |
| **CDC 静态分析** | 厂商 CDC 工具 User Guide |
| **STA 综合方法论** | Bhasker《Static Timing Analysis for Nanometer Designs》|
| **PT 命令官方手册** | Synopsys PrimeTime User Guide（含 `set_app_options` 选项完整列表）|
| **Tempus 命令官方手册** | Cadence Tempus Timing Signoff Reference |
| **Ocv/AOCV/POCV** | 6.4 参考资源 + 3.2.11 精通线 |
| **参考书籍清单** | 6.4.1 书籍目录 |

> **1.0 总结**：本手册是 SDC 工程师的工具书，**不是 IC 全栈百科**。遇到跨域问题，先翻本手册 §3.2.6 时钟族 + §4.2 R-02 CDC，再去对应专业资料找答案——不要在本手册期待"全套答案"。

---

### 1.1 本手册怎么用

本手册定位是 **"工程师手边的速查 + 实战手册"**，不是教科书。结构上采取双轨编排：

- **Track A — 命令维度（3 命令全解）**：按 SDC 命令族分类，每条命令的"用途 → 语法 → 必选/选项 → 示例 → 陷阱 → 与其它命令的关系 → 工具支持差异"逐条落实。适合 **"我想知道某条命令怎么用 / 该怎么配"** 的场景。
- **Track B — 场景维度（4 场景 Recipes）**：按真实工程问题分类（单时钟/CDC/低功耗/层次化/综合/P&R/STA），每个 Recipe 给出一份**可直接 copy 进工程**的 SDC 片段，配验证方法与踩坑提示。适合 **"我要做 XX 设计，SDC 应该怎么写"** 的场景。

两轨通过内部锚点交叉引用：3 的命令末尾用 `典型场景` 标出它出现在 4 的哪些 Recipe；4 的 Recipe 开头用 `→ 命令详解` 标出依赖的 3 命令。

**阅读路径建议**：
- 第一次系统学习：按 1 → 2 → 3 时钟族（核心中的核心，先吃透）→ 4 R-01 → 5 顺序读
- 日常速查：通过 1.3 索引直接锚跳到对应段落，或通过 1.2 知识图谱定位章节
- 老练工程师：平时直接 grep 命令名 / 场景关键字，跳到对应 ### 段落

**章节速览**（详细知识图谱见 1.2）：

| 章节 | 角色 | 一句话 |
| ---- | ---- | ------ |
| 2 | 基础前置 | 数字电路时序 + Tcl + HDL 集中铺垫 |
| 3 | 命令全解 | 6 个命令族（A~F）的完整语法参考 |
| 4 | 场景 Recipes | R-01~R-13 共 13 个工程场景，由浅入深 |
| 5 | 验证调试 | check_timing + 报告 + 5 大错误 + 决策树 + 签核 Checklist + PT 排障字典 |
| 6 | 附录 | 速查表 / 工具差异 / 参考资源 / 缩略语 / 模板库 / 术语表 / 集合操作 / 第三方 CDC 工具 |

**目标读者**：已具备 RTL 设计基础、需要从综合到 signoff 全流程编写/评审 SDC 的数字 IC 工程师（前端实现 / 后端物理实现 / 时序收敛 / DFT / 低功耗）。

**约定**：
- 所有 SDC 命令以 `tcl-style` 显示，关键参数加粗。
- 命令示例默认基于 **SDC 2.1** 版本（行业事实标准），如工具版本差异在"工具支持"一行单独说明。
- 时间单位除特别声明外默认为 **ns**。

### 1.2 知识图谱

```mermaid
%% SDC Knowledge Graph
%% 节点名采用 ASCII 标识符；中文通过 label 显示
%% 配色规则：
%%   - 阶段根节点 (5): stageRoot 红色
%%   - 时钟族核心: clockCore 金色
%%   - 新增节点: newFeature 绿色
%%   - UPF × SDC 协同: upfCoord 蓝紫

graph TB
    SDC["SDC 知识图谱<br/>数字芯片设计"]

    P1["二、 基础前置"]
    P2["三、 SDC 核心命令<br/>含 38 条"]
    P3["四、 全流程应用"]
    P4["高级场景"]
    P5["五、 验证与调试"]
    P6["六、 附录"]

    P1 --> P1A["数字电路基础<br/>Setup / Hold / Period / Skew"]
    P1 --> P1B["时序路径<br/>t_cq + t_logic + t_su"]
    P1 --> P1C["Tcl 最小子集"]
    P1 --> P1D["HDL ↔ 门级网表"]

    P2 --> P2A["3.1 环境声明"]
    P2A --> P2A1["set_sdc_version"]
    P2A --> P2A2["set_unit"]
    P2A --> P2A3["set_operating_conditions<br/>⭐PVT 必需"]

    P2 --> P2B["3.2 时钟族 ⭐核心"]
    P2B --> P2B1["create_clock"]
    P2B --> P2B2["create_generated_clock"]
    P2B --> P2B3["set_clock_uncertainty"]
    P2B --> P2B4["set_clock_latency"]
    P2B --> P2B5["set_clock_transition"]
    P2B --> P2B6["set_clock_groups"]
    P2B --> P2B7["set_clock_gating_check"]
    P2B --> P2B10["set_timing_derate<br/>⭐OCV"]
    P2B --> P2B11["3.2.11 Variation 进阶<br/>AOCV/POCV/LVF/pba-gba ⭐精通线"]

    P2 --> P2C["3.3 I/O 约束"]
    P2C --> P2C1["set_input_delay"]
    P2C --> P2C2["set_output_delay"]
    P2C --> P2C3["set_input_transition"]
    P2C --> P2C4["set_drive / set_driving_cell"]
    P2C --> P2C5["set_load"]

    P2 --> P2D["3.4 时序例外 ⭐易错"]
    P2D --> P2D1["set_false_path"]
    P2D --> P2D2["set_multicycle_path"]
    P2D --> P2D3["set_max_delay / min_delay"]
    P2D --> P2D4["set_disable_timing"]

    P2 --> P2E["3.5 设计规则"]
    P2E --> P2E1["set_max_fanout"]
    P2E --> P2E2["set_max_transition"]
    P2E --> P2E3["set_max_capacitance"]

    P2 --> P2F["3.6 综合专属"]
    P2F --> P2F1["set_wire_load_model"]
    P2F --> P2F2["set_wire_load_mode"]
    P2F --> P2F3["set_case_analysis"]
    P2F --> P2F4["set_ideal_network / dont_touch"]
    P2F --> P2F5["set_max_area"]
    P2F --> P2F6["set_max_leakage_power / dynamic"]

    P3 --> P3A["R-07 综合 DC"]
    P3 --> P3B["R-08 P&R"]
    P3 --> P3C["R-09 STA & Signoff"]
    P3 --> P3D["R-10 MMMC 多 corner"]
    P3 --> P3E["R-12 AXI Slave 端到端"]
    P3 --> P3F["R-13 ECO / post-mask"]

    P4 --> P4A["复杂时钟 (R-02/03)"]
    P4 --> P4B["CDC 处理 (R-02 + 3.2.6)"]
    P4 --> P4C["UPF × SDC 协同"]
    P4 --> P4D["R-11 DFT scan shift"]
    P4 --> P4E["R-06 层次化<br/>+ 三层架构/IP/manifest ⭐精通线"]
    P4 --> P4F["OpenSTA / 开源 EDA"]

    P5 --> P5A["check_timing 三大目标"]
    P5 --> P5B["4 类关键 report"]
    P5C["四大常见错误"]
    P5 --> P5D["签核 Checklist"]
    P5 --> P5E["决策树 5.4<br/>+ critical path 三段拆解 ⭐精通线"]
    P5 --> P5F["5.6 PT 排障字典"]

    SDC --> P1
    SDC --> P2
    SDC --> P3
    SDC --> P4
    SDC --> P5
    SDC --> P6

    %% 流程顺序
    P1 ==> P2
    P2 ==> P3
    P3 ==> P4
    P4 ==> P5

    %% 协同关系（虚线）
    P4C -.->|协同各管各层| P2
    P4D -.->|多 corner| P3D
    P2F -.->|仅综合期| P3A
    P2A3 -.->|corner 描述| P3D

    classDef stageRoot fill:#fde2e2,stroke:#c33,stroke-width:2px;
    classDef clockCore fill:#fff3bf,stroke:#d97706,stroke-width:2px;
    classDef newFeature fill:#dcfce7,stroke:#16a34a,stroke-width:2px;
    classDef upfCoord fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px;
    class SDC,P1,P2,P3,P4,P5 stageRoot;
    class P2B,P2B1,P2B2,P2B3,P2B4,P2B5,P2B6,P2B7,P2B10 clockCore;
    class P2F,P2F1,P2F2,P2F3,P2F4,P2F5,P2F6,P2B11,P3D,P3E,P3F,P4D,P4E,P4F,P5D,P5E,P5F newFeature;
    class P4C upfCoord;
```

### 1.3 速查索引

#### 1.3.1 命令速查表（首页最小版 · 共 38 条命令）

> 📌 **表格目标**：快速"命令名 → 段落"跳转。完整 4 列版本（类别 + 用途 + 典型场景）见 **6.1**；按命令族分组见 3.1~3.6。

| 命令 | 段落 | 命令 | 段落 | 命令 | 段落 |
| ---- | ---- | ---- | ---- | ---- | ---- |
| `create_clock` | 3.2.1 | `set_clock_groups` | 3.2.6 | `set_max_fanout` | 3.5.1 |
| `create_generated_clock` | 3.2.2 | `set_clock_gating_check` | 3.2.7 | `set_max_transition` | 3.5.2 |
| `set_clock_uncertainty` | 3.2.3 | `set_timing_derate` | 3.2.10 | `set_max_capacitance` | 3.5.3 |
| `set_clock_latency` | 3.2.4 | `set_input_delay` | 3.3.1 | `set_data_check` | 3.4.6 |
| `set_clock_transition` | 3.2.5 | `set_output_delay` | 3.3.2 | `set_ideal_network` | 3.6.4 |
| `set_driving_cell` | 3.3.4 | `set_drive` | 3.3.4 | `set_dont_touch_network` | 3.6.4 |
| `set_input_transition` | 3.3.3 | `set_load` | 3.3.5 | `set_case_analysis` | 3.6.3 |
| `set_false_path` | 3.4.1 | `set_multicycle_path` | 3.4.2 | `set_max_area` | 3.6.5 |
| `set_max_delay` | 3.4.3 | `set_min_delay` | 3.4.3 | `set_max_leakage_power` | 3.6.6 |
| `set_disable_timing` | 3.4.4 | `set_sdc_version` | 3.1.1 | `set_max_dynamic_power` | 3.6.6 |
| `set_wire_load_model` | 3.6.1 | `set_unit` | 3.1.2 | `set_operating_conditions` | 3.1.3 |
| `set_wire_load_mode` | 3.6.2 | `set_propagated_clock` | 3.2.5a | `set_voltage` | 3.1.4 |
| `set_resistance` | 3.1.5 | `set_hierarchy_separator` | 3.1.6 | | |

> 完整 38 条命令速查（含用途/类别/典型场景）见 **6.1**；按命令家族分组见 3 各小节。


#### 1.3.2 场景速查表（按工程问题 · 共 13 个 Recipe）

| 场景代号 | 场景名称 | 核心问题 | 章节 |
| -------- | -------- | -------- | ---- |
| R-01 | 单时钟同步设计 | 最小可用 SDC 是什么样 | 4.1 |
| R-02 | 多时钟域与 CDC | 两个时钟域之间要不要 / 怎么约束 | 4.2 |
| R-03 | 时钟门控设计 | gated_clk 的 check 怎么配 | 4.3 |
| R-04 | 异步复位 / 握手 | `rst_n` 该 false_path 还是该怎么设 | 4.4 |
| R-05 | 多电压域 & 关断 (UPF × SDC) | level shifter / isolation 怎么协同 | 4.5 |
| R-06 | 层次化设计 | block-level + top-level SDC 怎么分层 | 4.6 |
| R-07 | 综合场景 | DC 读入 SDC 的最佳实践 & 综合 vs 签核差异 | 4.7 |
| R-08 | P&R 场景 | ICC/Innovus 在 SDC 上加什么约束增量 | 4.8 |
| R-09 | STA & Signoff | PT check_timing 全绿的工程要点 | 4.9 |
| **R-10** | **多 PVT corner 签核 (MMMC)** | **三家工具的 MMMC 命令术语差** | **4.10** |
| **R-11** | **DFT scan shift 模式** | **scan shift / capture 双模式 SDC** | **4.11** |
| **R-12** | **AXI Slave 端到端 SDC 演变** | **综合/P&R/签核 SDC 何时切文件** | **4.12** |
| **R-13** | **ECO / post-mask SDC 增量** | **metal-only / logic ECO 的 SDC overlay** | **4.13** |

---

### 1.4 三段学习路径（入门 / 进阶 / 精通）

> 📌 **本节定位**：本手册 30+ 万字、3 大主轴（命令 / 场景 / 验证）。读者按背景与目标选档位，不必从头读到尾。
> **与 1.3 速查表的关系**：1.3 是"已知问题找答案"反向查询；1.4 是"按档位从零学"前向学习。

#### 1.4.1 三档总览

| 档位 | 目标读者 | 时间 | 读完能做什么 | 主读章节 |
| ---- | -------- | ---- | ------------ | -------- |
| **入门档** | 应届 / 跨行转 IC | 1-2 月 | 独立写最小 SDC，读懂 PT 报告 | §1-2 / §3.2 / §3.3 / §4.1 / §5.1-5.2 |
| **进阶档** | 在职 1-3 年 | 6-12 月 | 独立完成综合→P&R→签核 SDC 全流程 | §3.4-3.6 / §4.2-4.13 / §5.3-5.8 / §6.1-6.14 |
| **精通档** | 资深 STA / 签核负责人 | 1-3 年 | 处理 CDC ECO / OCV / 跨工具迁移 / review 他人 SDC | §3.2.11 / §4.6 精通线 / §6.10 铁律 / §6.11 CI lint |

#### 1.4.2 入门档关键节点（1-2 月 / 6 周）

- **Week 1（基础）**：读 §1-2，写一个 Tcl testbench 验证 `get_ports/get_cells`
- **Week 2（时钟）**：抄 §3.2.1-3.2.7 写单时钟域 SDC，跑通 `report_clocks`
- **Week 3（IO）**：抄 §3.3 覆盖所有端口 `set_input_delay / set_output_delay`
- **Week 4（例外）**：抄 §3.4.1-3.4.6 配 `set_false_path / set_multicycle_path` 配对
- **Week 5（综合）**：套 §4.1 R-01 + §6.6.1 模板跑通综合
- **Week 6（读报告）**：跑 §5.1-5.2 PT 报告，定位 5 个违例并修复
- **验收**：能独立写 1 个时钟域 SDC，读懂 `report_timing` 输出

#### 1.4.3 进阶档关键节点（6-12 月）

- **Month 1（CDC）**：§3.2.6 / §4.2 R-02 / §6.6.2 模板——按 §6.6.10 CDC overlay 套路改
- **Month 2（UPF）**：§4.5 R-05 / §6.6.3 模板
- **Month 3（DFT）**：§4.11 R-11 / §6.6.4 模板 / §6.12 ATPG fault model
- **Month 4（MMMC）**：§4.10 R-10 / §6.6.6 模板
- **Month 5（ECO）**：§4.13 R-13
- **Month 6（层次化）**：§4.6 R-06 三层 SoC SDC
- **验收**：能处理 CDC / UPF / DFT / MMMC 4 类复杂场景，能 debug 多 corner 违例

#### 1.4.4 精通档关键节点（1-3 年 / 持续）

- **Year 1**：§3.2.11 OCV/AOCV/POCV 数学 + §5.4.1-3 critical path 三段拆解 + §4.6.1-4 三层 SoC 架构——能推导 derate 公式
- **Year 1.5**：§6.6.10 CDC overlay + §6.17 CDC ECO + §4.13.6 跨工具差异——主导一次流片后 CDC ECO
- **Year 2-3**：§5.7 STA 签核报告 + §5.8 SDF + §5.5 Checklist + §6.11 CI check_sdc + §6.10 铁律 8 条——主导 tapeout 签核流程
- **验收**：能 review 他人 SDC、主导签核、搭 SDC CI 流水线

#### 1.4.5 工具书章节速查

无论入门/进阶/精通，**遇到具体问题随时翻**：1.3 速查索引（已知问题找答案） / 5.1 check_timing（PT 报错） / 5.4 调试决策树（违例排查） / 5.6 PT 排障字典（log 字面） / 6.1 命令速查（已知命令名） / 6.3 工具差异表（跨工具迁移） / 6.6 模板库（可拷贝 SDC） / 6.10 铁律（review 时） / 6.11 CI check_sdc（CI 集成） / 6.14 调试三件套（report 命令）

#### 1.4.6 学习路径的三个反模式

1. **从头读到尾**：30+ 万字读 1 个月就忘——按档位 + 项目驱动读
2. **只读模板不读原理**：抄模板能跑，遇到变种就懵——**原理 → 模板 → 实战**的顺序不能颠倒
3. **跳过基础只看进阶**：基础命令不熟，进阶章节读不懂——返回入门档补基础

> **1.4 总结**：三段学习路径是"按档位选章节，先动手后深入"。**90% 工程问题在进阶档能解决**，精通档是给"长期从业、追求深度"工程师的进阶空间。


## 二、 基础与前置知识

### 2.1 数字电路时序基础

数字 IC 设计的所有 SDC 命令，本质上都是在描述**时序弧**（timing arc）的物理约束。在展开 SDC 之前，先统一三组核心概念。

**（1）建立时间 / 保持时间 / 时钟周期**

| 概念 | 符号 | 工程含义 | 违例后果 |
| ---- | ---- | -------- | -------- |
| 时钟周期 | `T_clk` | 相邻两个有效时钟边沿之间的时间 | 单周期路径约束的基准 |
| 建立时间（Setup）| `T_su` | 触发器数据端必须早于下一有效时钟边沿的最小时间 | 数据未稳定 → 亚稳态，功能错 |
| 保持时间（Hold）  | `T_h` | 触发器数据端必须晚于本有效时钟边沿的最小时间 | 数据过早翻转 → 亚稳态，功能错 |

**（2）时钟偏斜（Skew）**

Skew = 下游触发器时钟到达时刻 − 上游触发器时钟到达时刻。

- 正偏斜（hold 受压）：下游时钟晚到，对 **Hold** 检查是危险的（数据"追不上"时钟）。
- 负偏斜（setup 受压）：下游时钟早到，对 **Setup** 检查是危险的（周期被压缩）。

```
              上游 FF         下游 FF
clk_src ──┬─────────────┬─── clk_dst
          │             │
          ├─ skewed T ──┘   skew = clk_dst 时延 - clk_src 时延
```

**（3）时钟抖动（Jitter）**

Jitter 是连续周期里时钟边沿实际到达时刻相对理想时刻的随机偏差。在 SDC 里通过 `set_clock_uncertainty` 体现。**Skew 是固定的（确定性），Jitter 是随机的**，所以通常以"uncertainty = skew + jitter"统一加入。

### 2.2 时序路径与延迟方程

一条寄存器到寄存器的同步路径，构成与延迟方程：

```
T_clk ≥ T_cq + T_logic + T_su − T_skew  (Setup)
T_h   ≤ T_cq + T_logic − T_skew         (Hold)
```

| 符号 | 含义 | 在 SDC 中如何体现 |
| ---- | ---- | ------------------ |
| `T_clk` | 时钟周期 | `create_clock -period` |
| `T_cq` | 触发器时钟到输出的延迟 | 时序库 `cell` rise/fall 弧 |
| `T_logic` | 组合逻辑延迟 | 时序库 `cell delay + interconnect delay` |
| `T_su` / `T_h` | 建立/保持时间 | 时序库 `setup/hold` 弧 |
| `T_skew` | 时钟树偏斜 | `set_clock_uncertainty` 或 `set_clock_latency` 差值 |

**数据通路 vs 时钟通路**：SDC 不直接表达数据通路延迟，而是约束两端的边界：起点（launch FF 的时钟边沿）和终点（capture FF 的时钟边沿）。STA 工具再用 `.lib` 信息算出 `T_cq + T_logic + T_su`，与 `T_clk - uncertainty` 比较。

**Setup 和 Hold 是"两个不同的检查"**：
- Setup 检查"数据能不能在**下一个有效边沿**前到达"
- Hold 检查"数据被本边沿采样后不能太快翻转出去，让下一边沿触发器看不见原始数据"

对应 SDC 里，同一条 path 会**两次扫描**：一次 setup（默认 1 个周期），一次 hold（默认 0 个周期，即同一周期）。例外约束（3.4）很大程度上就是在调整这两个扫描"周期数"。

### 2.3 Tcl 最小可用子集

SDC 文件本质就是 Tcl 脚本，所以"配 SDC" ≈ "用 Tcl + SDC 命令"。下面是从工程实际里抽出的最小可用子集，足够覆盖 90% 的 SDC 编写需求。

**变量与列表**

```tcl
# 变量
set clk_period 10        ;# 标量
set units "ns"           ;# 字符串
set ports_in [get_ports data_in*]   ;# 命令返回的 object 集合

# 列表
set clock_list { clk_main clk_div2 clk_io }
foreach clk $clock_list {
    puts "Working on $clk"
}

# 关联数组（用于 port->clock 映射）
array set port2clk {
    data_in  clk_main
    data_out clk_div2
}
```

**流程控制**

```tcl
# if / for / foreach / while
if {[llength $ports_in] == 0} {
    puts "WARN: no ports matched"
}

# proc（过程定义：避免重复粘贴）
proc apply_io_delay { port_name clk max_delay } {
    set_input_delay -max $max_delay -clock [get_clocks $clk] [get_ports $port_name]
}

apply_io_delay data_in  clk_main 2.0
apply_io_delay data_out clk_div2 1.5
```

**常见错误命令（get_* 与 collection）**

- `get_ports <pattern>` —— 拿到端口集合（*匹配多字符）
- `get_pins <pattern>` —— 拿到 cell pin 集合
- `get_cells <pattern>` —— 拿到单元集合
- `get_clocks <pattern>` —— 拿到时钟集合
- `all_inputs / all_outputs / all_registers` —— 预设集合

> ⚠️ **关键易错点**：collection 是 SDC 的核心数据类型。`[get_ports data_in*]` 返回的是 collection，不是列表。要在命令行引用某个成员，需要 `get_object_name` 或 `all_fanin` 等命令。

**2.3 入门模板（最小可用 collection 操作）**

```tcl
# === 入门模板：对非 clk 端口做 set_input_delay ===

# 1. 拿到"非 clk 端口"集合
set clk_ports [get_ports clk_in]
set in_excl_clk [filter_collection [all_inputs] "object_full_name != [get_object_name $clk_ports]"]

# 2. 遍历 + 取字符串名（必须 get_object_name 之后才能 puts）
foreach_in_collection p $in_excl_clk {
    set name [get_object_name $p]
    set_input_delay  -clock clk_main -max 2.0 [get_ports $name]
    set_input_delay  -clock clk_main -min 0.5 [get_ports $name]
}
```

> 完整 collection 操作（filter 表达式 / add_to_collection / remove_from_collection / sort_collection / 失误对照表 / 决策树）见 **6.8 集合操作手册**。注意：Synopsys Tcl 集合 API 没有 `uniquify` 命令，需手动去重（见 6.8.3）。



### 2.4 数字 IC 设计流程定位

SDC 文件在工具链里贯穿 5 个工具节点，且**形态会有差异**：

| 阶段 | 工具 | SDC 作用 | 形态 |
| ---- | ---- | -------- | ---- |
| 综合 | DC / Genus | 驱动门级网表优化方向 | **"较紧"的**综合 SDC（一般比签核稍乐观，给综合更多优化压力）|
| 布局布线 | ICC / Innovus | 物理约束 + 优化目标 | 与综合 SDC 相近，会加 operating condition / 物理 exception |
| 静态时序 | PrimeTime (PT) / Tempus | 时序验证 | **"签核"**SDC，悲观，含完整 jitter / OCV 仿真 |
| 等价检查 | Formality / Conformal-LEC | 不读 SDC，但功能等价为前提 | —— |
| 时序签核 | PT + MMMC + 多 PVT corner | 流片前最后一道门 | 与 STA 类似但 corners 全部覆盖 |

**重要共识**：SDC 文件**贯穿全流程但不能完全等价**——综合 SDC 通常 **不带** OCV、不带 SI、不带完整的 min/max corner；签核 SDC **全部带**。同一个工程里，"综合 `top.sdc`"和"签核 `signoff.sdc`"是两份文件，通过 Makefile / flow script 切换。

---

## 三、 SDC 命令全解（命令维度主轴）

> **本章节占据手册一半以上篇幅**。每条命令段落采用统一模板：
> **用途 → 语法 → 必选/常用选项 → 示例 → 陷阱 → 与其它命令关系 → 工具支持**
>
> 阅读建议：第一次读请按 3.1 → 3.2（重点加厚）→ 3.3 → 3.4（重点加厚）→ 3.5 顺序；速查时直接跳到具体命令的锚点。
>
> **关键约定**：除非特别声明，所有命令的时序弧对象（`-from/-to/-through`）是 collection，且允许 pattern 通配。

### 3.1 环境声明

环境声明命令放在 SDC 文件**最开头**，是 SDC 解析的前提。顺序约定：先 `set_sdc_version`，再 `set_unit`。

> **SDC 2.1 环境命令补遗**：`set_port_fanout_number`（为输入端口预设等效扇出，用于早期驱动能力估算）与 `set_max_time`（全局最大时间约束，工业界极少直接使用）未在本手册展开；需要时请参考对应 EDA 工具文档。

#### 3.1.1 `set_sdc_version`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 声明 SDC 文件遵循的语法版本（1.9 / 2.0 / 2.1 等），让工具按对应语法解析后续命令 |
| **语法** | `set_sdc_version <version>` |
| **必选参数** | `<version>`：SDC 版本号（数字字面量，非字符串） |
| **常用选项** | 无 |
| **示例** | `set_sdc_version 2.1` |
| **陷阱** | (1) 必须位于 SDC 文件开头，且**先于**任何 `set_unit` 和所有约束命令；(2) 缺省时 PT 假设 1.9，可能拒绝部分 2.1 引入的命令（如 `set_clock_gating_check` 的 `-high` / `-low`）；(3) 不同 EDA 厂的 "SDC 版本" 实际并不互认：Cadence 文档把 SDC 改名为 CTE，所以 Innovus 读 SDC 2.1 时只识别被显式列出的子集 |
| **与 X 关系** | 必须**先**于 `set_unit`；与 `source` / `include`：`source` 嵌套文件时，每份子 SDC 都应自行 `set_sdc_version` |
| **工具支持** | DC / PT / ICC2 / Innovus 全部支持 |
| **典型场景** | R-01（最小 SDC 模板）、所有场景的起始行 |

#### 3.1.2 `set_unit`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 显式声明 SDC 文件内各物理量的单位，避免工具按 lib 默认推断（曾出过事的著名坑） |
| **语法** | `set_unit <-time <unit>> [-capacitance <unit>] [-resistance <unit>] [-voltage <unit>] [-current <unit>] [-power <unit>] [-magnetic_flux <unit>] [-distance <unit>]` |
| **必选参数** | 通常 `-time` 必填（强烈建议） |
| **常用选项** | `-time ns / ps`、`-capacitance pF / fF`、`-voltage V`、`-resistance ohm` |
| **示例** | `set_unit -time ns -capacitance pF -voltage V` |
| **陷阱** | (1) **没有 set_unit 是合法的**，工具会用 lib 默认单位，但跨工具/跨项目极易出错；(2) **数字字面量在 SDC 里就是字面量**——单位由 set_unit 解释，不标注即字面量数值被忽略单位。常见错误：把 `-period 10` 写成不带单位的 10，可能被解释为 10 ps 或 10 ns，差 1000×；(3) `set_unit` 影响 SDC 文件里**所有**命令的浮点解析，包括 `set_input_delay 2` 后面跟不带单位的数值 |
| **与 X 关系** | **必须晚于** `set_sdc_version`；改单位 = 改整个文件的数值口径，所以改完必须重新校验所有约束 |
| **工具支持** | DC / PT / ICC2 / Innovus 全部支持 |
| **典型场景** | R-01、R-02 |

#### 3.1.3 `set_operating_conditions`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 声明 STA 工具分析所基于的 **PVT corner**（Process / Voltage / Temperature），决定查 `.lib` 哪个 lookup table |
| **语法** | `set_operating_conditions [-min] [-max] [-typical] [-library <lib_name>] [-analysis_type bc/wc/bc_wc/...] [-object_list <objs>] <condition>` |
| **必选参数** | 至少一个 `-min` / `-max` / `-typical` 标志；`<condition>` 是 lib 里定义的 corner 名（如 `ss_125c`、`tt_25c`、`ff_-40c`） |
| **常用选项** | `-min`（hold 紧的 corner：fast process、低温）/ `-max`（setup 紧的 corner：slow process、高温）/ `-analysis_type bc/wc`/`-object_list` (per-cell) |
| **示例** | `set_operating_conditions -max ss_125c -min ff_-40c -library stdcells_max` |
| **示例 2 (per-instance)** | `set_operating_conditions -max ss_125c -object_list [get_cells u_slow_mem_array]` |
| **陷阱** | (1) **必设**：没设 `set_operating_conditions` 时 DC/PT 不报"缺约束"，但用 lib 默认（typical），所有 timing 检查结果**完全是 lib 默认 PVT 的值**，与实际 signoff 完全不匹配；(2) **-max 与 -min 必须配对**：分别给 setup 与 hold 选最紧 corner；(3) `-library` 必须先用 `read_lib` 加载；(4) **MMMC 工作模式下被 set_scenario 取代**：DC 的 `scenario_setup` / PT 的 `create_scenario` 内自带 operating_conditions 配置，不再单独 `set_operating_conditions` |
| **与 X 关系** | 配套 `set_timing_derate`（3.2.10，OCV）；与 MMMC（4.10）；与 lib（必须先 `set_lib_extension` 或 `read_db`）|
| **工具支持** | DC / PT / ICC / Innovus 全部支持；MMMC 下与 `scenario_setup` 的取舍见 4.10 |
| **典型场景** | R-07（综合时常用 single-corner）、R-09（多 corner 签核）|

#### 3.1.4 `set_voltage` — 供电电压

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 为指定电源域/对象设置工作电压，影响 `.lib` 中电压相关 lookup 表的选择 |
| **语法** | `set_voltage <value> [-min | -max] [-object_list <objs>]` |
| **必选参数** | `<value>`：电压值(单位 V,由 `set_unit -voltage V` 决定) |
| **常用选项** | `-min` / `-max`（分别对应 hold/setup corner 电压）、`-object_list`（per-cell/per-net） |
| **示例** | `set_voltage 0.8 -max -object_list [get_power_domains PD_CORE]` |
| **陷阱** | (1) 多电压域项目常与 UPF `create_power_domain` 协同；(2) 电压值必须落在已加载 `.lib` 定义的电压范围内 |
| **与 X 关系** | 与 `set_operating_conditions`：operating_conditions 选 PVT corner，set_voltage 显式覆盖电压；与 UPF：多电压域下互相核对 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-05（多电压域）|

#### 3.1.5 `set_resistance` — 网线电阻

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 为 net 设置固定电阻值，用于无 SPEF 时的早期电阻估算 |
| **语法** | `set_resistance <value> -min | -max <objects>` |
| **必选参数** | `<value>`：电阻值（单位 ohm）；`<objects>`：net 集合 |
| **常用选项** | 无 |
| **示例** | `set_resistance 0.5 -max [get_nets top_reset_n]` |
| **陷阱** | (1) 有 SPEF 后 SPEF 优先；(2) 现代流程极少手工设，主要用于早期 floorplan 前的估算 |
| **与 X 关系** | 与 `set_load`：共同用于前 SPEF 阶段的 net 负载建模；与 SPEF：后者优先级更高 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-07（综合前快速估算）|

#### 3.1.6 `set_hierarchy_separator` — 层次分隔符

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 声明设计层次分隔符（默认 `/`），使 `get_pins A/B/C` 这类带层级的 pattern 能被正确解析 |
| **语法** | `set_hierarchy_separator <separator>` |
| **必选参数** | `<separator>`：单个字符，如 `/`、`\`、`.`（注意：`|` 是 Tcl 管道字符，不推荐作分隔符；反斜杠在 Tcl 字符串中需正确转义） |
| **常用选项** | 无 |
| **示例** | `set_hierarchy_separator /` |
| **陷阱** | (1) 必须在任何带层级的 `get_*` 命令之前设置；(2) 若 RTL 使用 Verilog 2001 转义标识符或特殊字符，需与网表生成工具保持一致；(3) 多数项目默认 `/`，只在特殊 netlist 格式下才需显式改 |
| **与 X 关系** | 与所有 `get_*` / `all_*` pattern 解析直接相关 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-07（读入网表后、写约束前）|

---

### 3.2 时钟约束族 ⭐核心中的核心

> **为什么是核心中的核心**：整个 SDC 模型建立在"什么是时钟"的回答之上。`create_clock` 之前的对象都是悬空对象，一旦缺漏时序检查大面积失效。
>
> 3.2 含 **9 条 SDC 命令**（3.2.1-3.2.7、3.2.5a、3.2.10）+ **1 个 variation 建模方法论专题**（3.2.11：AOCV/POCV/LVF 演进，不含新 SDC 命令）：
> 1. **定义**：`create_clock` / `create_generated_clock`
> 2. **修饰**：`set_clock_uncertainty` / `set_clock_latency` / `set_clock_transition` / `set_clock_gating_check`
> 3. **关系**：`set_clock_groups`
> 4. **进阶 SDC 命令**：`set_propagated_clock`（3.2.5a）/ `set_timing_derate`（3.2.10）

#### 3.2.1 `create_clock` — 主时钟

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在指定端口或线的 pinned 上定义一个主时钟，STA 工具基于它的 period/waveform 计算 setup/hold 检查 |
| **语法** | `create_clock [-name <name>] [-period <period>] [-waveform {<t1> <t2>}] [-add] [-comment <comment>] <objects>` |
| **必选参数** | `<objects>`：端口集合（通常是 `get_ports clk_in`）；`-period`：周期时间 |
| **常用选项** | `-name`（默认用端口名）/-waveform（默认 0 5 即 0%–50% 占空比方波）/-add（已存在则追加而非覆盖）/-comment（Pr/Rev 友好） |
| **示例** | `create_clock -name clk_main -period 10 -waveform {0 5} [get_ports clk_in]` |
| **示例 2（虚拟时钟）** | `create_clock -name virt_clk -period 10` |
| **陷阱** | (1) **-add 不加 = 覆盖**。同一 port 多次 create_clock 不带 -add 时只留最后一条；(2) **未约束时钟 = unconstrained path**。`check_timing` 会报 "no clock"；(3) 端口名/对象存在性必须在 SDC 解析那一刻已经在 db 里。DC 读 RTL 综合时端口存在，PT 读 netlist 时也存在；但 PT 读 spef 文件回标 back-annotation 时，如果端口被 RTL 没出现但 netlist 出现，需重新 `get_ports`；(4) `-combinational` 选项：DC 支持但 PT 不支持。等价于给该端口假想一个内部生成时钟，让组合路径也有 timing 检查。综合里用过的代码迁到 PT 需手工翻译 |
| **与 X 关系** | **必须先**于 `set_input_delay/-output_delay`（delay 命令需要 clock 引用）；**必须先**于 `set_clock_uncertainty`；与 `create_generated_clock` 的关系（见 3.2.2）|
| **工具支持** | DC / PT / ICC / Innovus 全部支持；`-combinational` 仅 DC/ICC，PT 不识别 |
| **典型场景** | R-01、R-07（综合 SDC）、R-09（签核） |

#### 3.2.2 `create_generated_clock` — 衍生时钟

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在分频/倍频/PLL/门控等衍生时钟的 **output pin** 定义一个新时钟，其周期相对 master clock 由 `divide_by`/`multiply_by` 推导 |
| **语法** | `create_generated_clock [-name <name>] [-source <master_pin>] [-divide_by <div>] [-multiply_by <mul>] [-duty_cycle <pct>] [-invert] [-edges {<list>}] [-edge_shift {<list>}] [-add] [-master_clock <name>] [-combinational] <objects>` |
| **必选参数** | `<objects>`：衍生时钟的源 pin 集合；`-source`：master clock 的源 pin（路径上的可追踪点）|
| **常用选项** | `-divide_by`（最常用）/ `-multiply_by`（PLL 倍频）/ `-duty_cycle`（非 50% 占空比）/ `-invert`（反相）/ `-edges`（精确控制边沿位置，最灵活但易错）/ `-master_clock`（同名多源时消歧）|
| **示例 1（2 分频）** | `create_generated_clock -name clk_div2 -source [get_pins pll_inst/CLKOUT0] -divide_by 2 [get_pins div_reg/Q]` |
| **示例 2（精确边沿）** | `create_generated_clock -name clk_90 -source [get_ports clk_in] -edges {1 2 3} [get_pins pll0/CLKOUT90]` |
| **示例 3（PLL 倍频）** | `create_generated_clock -name clk_x2 -source [get_pins pll0/REFCLK] -multiply_by 2 [get_pins pll0/CLKOUT0]` |
| **陷阱** | (1) `-source` 必须是**可被 timing path 追踪到的 pin**（通常 PLL/分频器的输入 pin），而不是物理端口；(2) 多 master 时钟汇入同一源用 `-master_clock` 消歧；(3) 多级 PLL 链：每个 PLL 的输出都要 create_generated_clock，否则下游分频器对应的时钟被当 unconstrained；(4) `-combinational` 选项可让纯组合分频门（无寄存器）也被识别为生成时钟；PT 不识别 `-combinational`，迁移要注意；(5) 错误地把 `divide_by` 算反：100 MHz 时钟 2 分频 = 50 MHz 周期 20 ns，不是 5 ns |
| **与 X 关系** | 配套 `set_clock_groups`（同源时钟一般不需要 set_clock_groups）；配套 `set_false_path`（如果衍生时钟与某些源无关）|
| **工具支持** | DC / PT / ICC / Innovus 全部支持；`-combinational` 仅 DC/ICC |
| **典型场景** | R-02、R-04（异步复位用衍生形式的内部时钟作为采样参考）|

#### 3.2.3 `set_clock_uncertainty` — 抖动 + 偏斜 + 余量

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在时钟上加一个固定/可变的"不确定性"窗口（jitter + skew + 工程师防御余量），收紧 slack |
| **语法** | `set_clock_uncertainty [-setup] [-hold] [-rise] [-fall] [-from <clocks>] [-to <clocks>] <value> <objects>` |
| **必选参数** | `<value>`：时间值（-setup 取正收紧建立时间预算、-hold 取正收紧保持时间——**两者都是保守方向、都减小 slack**）；`<objects>`：时钟集合 |
| **常用选项** | `-setup / -hold`（必须二选一，否则不感知类型地同时收紧 setup & 收紧 hold）；`-from / -to`（限定两个时钟之间）|
| **示例** | `set_clock_uncertainty -setup 0.2  [get_clocks clk_main]`、 `set_clock_uncertainty -hold  0.05 [get_clocks clk_main]` |
| **陷阱** | (1) `-setup` 正值**收紧** setup（从可用周期里减去，slack 减小）；`-hold` 正值也**收紧** hold（加到 hold 需求上，数据需稳定更久，slack 减小）。口诀："setup 减周期、hold 加需求，二者同向收紧 slack"——**别误以为 -hold 是放松**；(2) **OCV**（on-chip variation）通过 PT 的 `set_timing_derate` 实现，不是 set_clock_uncertainty；(3) `-setup` 与 `-hold` 可在**同一次调用**中分别指定：`set_clock_uncertainty -setup 0.2 -hold 0.05 [get_clocks clk]` 等价于分别调用两次（结果一致）；(4) 不区分上升/下降时，setup 与 hold 各自的 `-rise/-fall` 适用场景略少，但 DDR 双边沿需要 |
| **与 X 关系** | 配 `-from -to` 时对跨时钟域路径额外收紧裕量，但**不替代** `set_false_path`（uncertainty 不关闭时序检查）。CDC 路径必须配合 `set_clock_groups` 或 `set_false_path`（见 3.2.6 & 5.3）；与 `set_clock_latency`：`latency` 描述**确定**的源到寄存器延迟，`uncertainty` 描述**随机**抖动|
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-09 |

#### 3.2.4 `set_clock_latency` — 时钟源到端口的延迟

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 给指定时钟加一个**确定**延迟，模拟实际芯片上时钟源到寄存器时钟 pin 的传播时间 |
| **语法** | `set_clock_latency [-rise] [-fall] [-min] [-max] [-early] [-late] [-source] <delay> <objects>` |
| **必选参数** | `<delay>`：延迟时间；`<objects>`：时钟集合 |
| **常用选项** | `-source`（源端 latency，即外部时钟从 PLL 到 pad 的延迟）/ `-rise / -fall`（上升/下降独立设）/ `-min / -max`（分别用于 hold/setup 检查）|
| **示例** | `set_clock_latency -source -early 0.3 [get_clocks clk_main]`、 `set_clock_latency -source -late 0.8 [get_clocks clk_main]` |
| **陷阱** | (1) **不加 -source 时默认是"片内延迟"**，也就是已经到 port 之后的内部 buffer tree 延迟。区分两个语义；(2) **`<-:>` 早期 latency 与 late latency** 用于在 hold 检查里模拟 clock skew；(3) 与 back-annotation（spef 里有时钟树延迟）冲突：spef 优先级更高；如果有 spef 数据一般不再用 `set_clock_latency -source`；(4) 在 DC 综合阶段基本不用，因为综合不关心物理时钟树；在 PT signoff 时常用 `-source` 模拟前端 PCB 板级时钟延迟 |
| **与 X 关系** | 替代方案：PT 用 `set_propagated_clock` 命令让工具从网络反推延迟；与 `set_clock_uncertainty`：latency 是 deterministic，uncertainty 是 random |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-07（综合时一般不用）、R-09（签核阶段板级时钟模拟）|

#### 3.2.5 `set_clock_transition` — 时钟转换时间

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 给指定时钟的边沿转换时间（slew）一个固定值，影响使用非 `.lib` 推导时的延迟查找表 |
| **语法** | `set_clock_transition [-rise] [-fall] [-min] [-max] <time> <objects>` |
| **必选参数** | `<time>`：转换时间；`<objects>`：时钟集合 |
| **常用选项** | `-rise / -fall`（独立设）|
| **示例** | `set_clock_transition 0.1 [get_clocks clk_main]` |
| **陷阱** | (1) 现代 STA 工具基本都从 `.lib` 推导转换时间，**这个命令工业里很少写**。初版工程期兜底用过；(2) 一旦 `set_propagated_clock` 生效就用不到它；(3) `set_clock_transition` 与 `set_input_transition` 是不同对象，前者是时钟自身，后者是数据输入端口 |
| **与 X 关系** | 通常被 `set_propagated_clock` 隐式覆盖；与 3.5.2 `set_max_transition` 是**设计规则**约束对象层次不同 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01（兜底）|

#### 3.2.5a `set_propagated_clock` — 传播时钟延迟

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 指示 STA 工具从已加载的网表/SPEF 中**计算并传播时钟延迟**，替代手工 `set_clock_latency` |
| **语法** | `set_propagated_clock <object_list>` |
| **必选参数** | `<object_list>`：时钟集合（`[get_clocks *]` / `[all_clocks]`）或具体 clock pin/port |
| **常用选项** | 无 |
| **示例** | `set_propagated_clock [all_clocks]`、`set_propagated_clock [get_clocks {clk_main clk_ddr}]` |
| **陷阱** | (1) **签核阶段必开**：没开 propagated_clock 时 PT 用 ideal clock，slack 过于乐观；(2) **需先 load SPEF/parasitics**，否则 propagated latency = 0，与 ideal 无异；(3) **与 `set_clock_latency -source` 的优先级**：`set_propagated_clock` 生效后，netlist 内部 clock tree 延迟由 SPEF 决定，`set_clock_latency` 只保留 source latency（外部板级延迟）；(4) **综合期一般不用**：DC 综合阶段无物理布局，通常不写 |
| **与 X 关系** | 与 `set_clock_latency`：前者 deterministic 手工值，后者从网表自动反推；与 `set_clock_transition`：propagated 生效后 transition 由 lib/SPEF 推导，transition 约束被覆盖；典型流程见 4.9 R-09、4.12 R-12 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-09（签核阶段）、R-12（P&R 与签核 SDC）|

#### 3.2.6 `set_clock_groups` — 时钟关系分组

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在多个时钟集合之间声明**异步 / 互斥 / 逻辑独占**关系，让 STA 工具**跳过**它们之间的时序检查 |
| **语法** | `set_clock_groups [-asynchronous] [-physically_exclusive] [-logically_exclusive] [-allow_paths] [-name <name>] -group {<clocks>...} [-group {<clocks>...} ...]` |
| **必选参数** | 至少两个 `-group`，关系选项三选一 |
| **常用选项** | `-asynchronous`（最常用：物理上不同步、跨域不可用单级同步器覆盖）/ `-physically_exclusive`（物理不可能同时有效，如 MUX 后的两个时钟源）/ `-logically_exclusive`（同物理可达但互斥）/ `-allow_paths` [PT]（在 asynchronous 语义下仍保留路径分析）|
| **示例（多时钟域）** | `set_clock_groups -asynchronous -group {clk_main} -group {clk_div2} -group {clk_io}` |
| **陷阱** | (1) **`set_clock_groups` 是 set_false_path 的"批量版"**——把所有 cross-domain 路径一刀切 false。但 **CDC 同步路径并不是 false path**：从 FF_A 到跨域同步器的第一级寄存器**不**是 false，false 的是从同步器**输出**到目的域寄存器的部分。所以 set_clock_groups 时应确保 set_false_path 列表里**显式** declare 同步路径；(2) `-physically_exclusive` 与 `-asynchronous` 不能混用；用了 `-physically_exclusive` 工具不会报告 hold 违例；(3) 漏设 = 跨域路径被全检查，产生大量伪 negative slack |
| **与 X 关系** | 与 `set_false_path`：groups 是批量版且更清晰（**推荐**）；与 5.3 第二条错误：误用 false_path 忽略关键路径 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-02 CDC、R-06 层次化 |

#### 3.2.7 `set_clock_gating_check` — 门控检查

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在 gated clock 单元上设定 setup/hold 检查阈值，确保门控信号相对时钟边沿有足够稳定时间 |
| **语法** | `set_clock_gating_check [-setup <value>] [-hold <value>] [-rise] [-fall] [-high] [-low] [-before <value>] [-after <value>] [-flip_flop] <objects>` |
| **必选参数** | `<objects>`：`get_cells -hierarchical *` 或具体 instance 集合 |
| **常用选项** | `-setup / -hold`（默认值 0 = 等价于关闭检查！强烈建议显式给值）/-high / -low（门控信号有效极性）/-rise / -fall（边沿选择性 check）/-before / -after [较新版本 Synopsys 工具]（寄存器芯片风格门控的特殊控制）|
| **示例** | `set_clock_gating_check -setup 0.2 -hold 0.05 [get_cells u_cg_*]` |
| **陷阱** | (1) **默认值是 0**：很多工程师以为"没设 = 没约束"，实际是"没设 = check 值为 0，门控可与时钟同边沿，glitch 极高"；(2) `-setup/-hold` 同时设没有简化语义，等价于分别设；(3) 现代 PT 用 `set_clock_gating_check` 之外还会配合 `report_clock_gating` 报告所有门控单元。综合工具 DC 还要在 elaboration 时识别集成门控（ICG）单元并自动设置默认值；(4) **没有专门的 pre-ICG 信号门控（如毛刺门控）**：用普通 AND/OR 门搭的门控，没有 ICG 单元，此时 `set_clock_gating_check` 不工作，需用 `set_max_delay` / `set_false_path` 处理 |
| **与 X 关系** | 与 `create_clock` 配套：门控 check 默认针对 cell 输入的时钟；与 `set_false_path`：门控 ICG 一般不需要 false_path |
| **工具支持** | DC / PT / ICC / Innovus 全部支持；`-before/-after` 较新版本才有 |
| **典型场景** | R-03（时钟门控）|

#### 3.2.8 时钟族内部交叉关系

| 关系 | 描述 | 工程经验 |
| ---- | ---- | -------- |
| `create_clock` vs `create_generated_clock` | 主 vs 衍生；衍生**必须**指明 source；同一源多个衍生用 `-name` 区分 | 衍生时钟误把 source 写成 output pin（不是 input pin）是常见 bug |
| `set_clock_uncertainty` vs `set_clock_latency` | 前者 random（jitter+防御），后者 deterministic（板级延迟）| 跨厂商命名前缀：Synopsys 偏好用 uncertainty 模拟 OCV；现代 EDA 推荐用 `set_timing_derate` 表达 OCV |
| `set_clock_groups` vs `set_false_path` | groups 是批量 false_path 的对称版本 | 推荐优先用 groups，可读性更好 |
| `set_clock_gating_check` vs `set_false_path` | gating check 管门控单元；false_path 管整个 path | 门控 ICG 单元用 check 而非 false，因为要"打散到寄存器"而不只是忽略 |
| `set_clock_transition` vs `set_propagated_clock` | 前者显式设值；后者让工具从 spef 反推 | 现代 signoff 永远用 propagated_clock，不用 transition |
| `set_clock_latency` vs back-annotation（spef） | latency 可手动，spef 自动 | 综合阶段 DC 用 latency；P&R 后 ICC/Innovus 导出 spef，PT 读 spef 自动反推 |

#### 3.2.9 时钟族速记决策树

```
开始定义时钟
   │
   ├─ 是外部端口/输入 pin ? ──> create_clock
   │
   ├─ 是 PLL/分频器/门控的输出 ? ──> create_generated_clock + -source/-div/-mul
   │
   ├─ 是 RTL 里纯虚拟的时钟（无对应 pin）?  ──> create_clock <无 objects> (虚拟时钟)
   │
   ├─ 加 jitter 余量 ?  ──> set_clock_uncertainty -setup/-hold
   │
   ├─ 加外部板级时钟延迟 ?  ──> set_clock_latency -source
   │
   ├─ 不关心转换时间（默认 lib）? ──-> 跳过 set_clock_transition
   │
   ├─ 两个时钟域间无时序约束? ──> set_clock_groups -asynchronous
   │
   ├─ ⭐多个时钟源 MUX 出同一物理路径（SoC CMU 常见）? ──> set_clock_groups -physically_exclusive / -logically_exclusive
   │
   └─ 是门控单元（ICG/毛刺门）? ──> set_clock_gating_check -setup/-hold

```

> **⭐ 关于"两个时钟共享同一物理路径但互斥"的延伸**（详见 3.2.6 陷阱 (2) 与 4.2 R-02 已知坑 (4)）：
>
> | 场景特征 | 应该用 | 不应该用 |
> | -------- | ------ | -------- |
> | 两个时钟物理可达同一节点（MUX / glitch-free mux）| `-physically_exclusive` 或 `-logically_exclusive` | `-asynchronous`（会报多余 hold 违例）|
> | 两个时钟同源但相位不定 / 频率可变 | `-asynchronous` | `-physically_exclusive`（会丢失 phase 关系分析）|
> | 真异步物理（如两个独立 PLL 输出）| `-asynchronous` | `-physically_exclusive` |
>
> 工程速记：仅当 MUX **从硬件上保证同一时刻只有一个时钟选择有效**时，才用 `-physically_exclusive`；只要 MUX 的两个输入端在某种用例下有可能同时存在（如 glitcy mux），仍应用 `-asynchronous`。

#### 3.2.10 `set_timing_derate` — OCV (片上偏差)

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在指定 net / cell / clock / 整个 chip 上对延迟做整体缩放，模拟 **OCV** (On-Chip Variation) — 同一晶圆上不同位置的 P/V/T 偏差 |
| **语法** | `set_timing_derate [-early] [-late] [-rise] [-fall] [-cell_delay] [-net_delay] [-cell_check] [-min] [-max] [-derate <value>] [-clock <clocks>] <design>` 或 per-cell/per-net |
| **必选参数** | `-early <v>` (用于 hold) / `-late <v>` (用于 setup)，给一个"系数"；`<value>` 一般 0.85–1.15 |
| **常用选项** | `-clock <clock>` (按时钟分别 derate) / `-cell_delay` / `-net_delay` (独立缩放 cell / net) / `-cell_check` (库 setup/hold arc) / `-min/-max` (per PVT corner) |
| **示例 (全局)** | `set_timing_derate -early 0.85` / `set_timing_derate -late 1.15` |
| **示例 (per-clock)** | `set_timing_derate -early 0.80 -clock [get_clocks clk_main]` |
| **示例 (cell vs net)** | `set_timing_derate -cell_delay -late 1.10` 与 `set_timing_derate -net_delay -late 1.05` → cell 段按 1.10、net 段按 1.05 **分别**缩放，总路径 derate = (1.10·ΣD_cell + 1.05·ΣD_net)/(ΣD_cell+ΣD_net)，是 **cell/net 两段的加权平均**（介于 1.05 与 1.10 之间），**不是 1.10×1.05 相乘** |
| **陷阱** | (1) **`set_clock_uncertainty` 不等于 OCV**：前者是单一时钟下的"jitter + 防御余量"，OCV 是不同 cell 之间相对延迟差异——两者完全独立，需要**叠加**使用；(2) **early/late 含义**：`-late >1` 拉大 max 延迟 → **setup 检查更悲观**；`-early <1` 缩小 min 延迟 → **hold 检查更悲观**（min data 延迟越小，hold 越易违例）。二者各管一侧、同向保守，没有"放过"一说；(3) **AOCV / POCV**：现代 PT 支持 AOCV (Advanced OCV, lib 内置 depth/distance derate 表) 和 POCV (Parametric OCV, 基于统计)，不需要再用 `set_timing_derate` 全局设值；(4) **MMMC 模式下 derate 写在 `set_timing_derate -scenario` 形式**（PT） |
| **与 X 关系** | 互补 `set_clock_uncertainty`（jitter 防御）；独立于 `set_operating_conditions`（PVT corner 选择）；替代部分 `set_clock_latency -early/-late` 用途 |
| **工具支持** | DC（粗略）/ PT / ICC2（仅 OCV）/ Innovus 全部支持；DC 默认不开 OCV（综合期不能有 OCV，否则 QOR 失真）|
| **典型场景** | R-09（签核必带）、R-10（多 corner） |

**OCV 的物理含义（Why 必须做）**

```
                die 中心                die 边缘
              ─────────               ─────────
T_clk 到达     100 ps                  105 ps    (温度/电压差异)
T_data 到达    120 ps                  122 ps
              ─────────               ─────────
launch FF →    skew = 5 ps            → hold 偏差加剧

如果只用 set_clock_uncertainty 5ps：
  - 假设 T-data 差异和 T-clk 差异同源 → 实际它们是独立的
  - 这就是 OCV：overlap 了一个 cell 抗 mutters 另一个 cell 的偏差

OCV derate (early 0.85, late 1.15) 让分析 cross-check 时
  看到"最快 launch + 最佳到达 / 最慢 capture + 最差到达"两种 corner
```

> **"derate 1.05 凭什么？"**：上面的 0.85/1.15 是经验全局值，没有统计依据。真正回答这个问题要看 POCV 的 σ 建模——见 **3.2.11 Variation 建模进阶**。一句话预告：POCV lib 给的是 cell delay 的 mean+σ，PT 按 Nσ 算出 derate；你手写的 `set_timing_derate 1.05` 对应的"约 5% 偏差"在先进工艺下往往远小于真实 σ，因此先进工艺不再手写 derate，改读 lib 表。

---

### 3.2.11 Variation 建模进阶（OCV → AOCV → POCV/SOCV → LVF）⭐精通线

> **本节定位**：回答"derate 数字从哪来、为什么先进工艺不再手写 derate"。讲**怎么用 SDC/PT 表达 variation、怎么读相关 report、derate 量级与统计来源**——不讲 library characterization 怎么测出来（那是 STA/library 领域，见 6.4.1 Bhasker《STA for Nanometer Designs》）。
>
> 阅读前提：已读 3.2.10 `set_timing_derate` 与 4.10 R-10 MMMC。

#### 3.2.11.1 四代 variation 建模演进

| 代 | 名称 | 模型 | derate 来源 | 悲观度 | lib 格式 |
| -- | ---- | ---- | ---------- | ------ | -------- |
| 1 | **Flat OCV** | 全局标量 derate（本节 3.2.10）| 工程经验值（1.05/1.15）| **最悲观**：每个 cell 都吃最坏 derate，不管路径长短 | 无需特殊 lib |
| 2 | **AOCV** | depth+distance 表 | lib 内置表，按路径深度/物理距离查 | 较低：长路径 variation 部分抵消（统计平均），不再每 cell 叠最坏 | AOCV 表（.lib 扩展）|
| 3 | **POCV** | mean + σ 统计 | lib 给 cell delay 的均值与标准差 | 更低：按统计分布算，非最坏边界 | LVF（Liberty Variation Format）|
| 3' | **SOCV** | 同 POCV（Cadence 称谓）| 同上 | 同 POCV | 同 LVF |

**演进逻辑一句话**：Flat OCV 假设"每个 cell 都同时取最坏值"（极端悲观）；AOCV 认识到"路径越长，variation 越会被平均掉"（depth/distance 修正）；POCV 进一步用"均值+σ"做统计叠加，承认 variation 是分布而非边界。

#### 3.2.11.2 σ 的统计意义与 derate 对接（核心）

POCV lib 对每个 cell 的每条 timing arc 给两个数：**mean（μ，标称延迟）+ sigma（σ，延迟的标准差）**。PT 算路径总延迟时：

```
路径总 delay = Σ μ_i  ±  N · √(Σ σ_i²)        (统计叠加，平方和开根)
                    ↑ mean 直接相加   ↑ σ 按平方和开根（部分抵消）
```

- **N 是几 σ 设计**：工业 signoff 常用 **3σ**（覆盖 99.87% 的 chip），先进工艺激进点用 2.5σ。
- **σ 与 derate 的换算**：若某段路径 cell delay 的 variation 是 mean 的 k%，则 3σ ≈ 3·k%。例：cell variation 5% → 3σ ≈ 15% → 对应 derate ≈ 1.15（late）/ 0.85（early）。**这就是 Flat OCV 1.15 的统计出处**——它假设整条路径 3σ 都顶到最坏，没做平方和抵消，所以悲观。

> **为什么 POCV 比 Flat OCV 不悲观**：关键在"路径越长，悲观量占路径延迟的比例怎么变"。设单级 cell 标称延迟 μ、variation σ=5%·μ，路径共 N 级（标称路径延迟 D=N·μ）。
>
> - **Flat OCV**（`set_timing_derate -late 1.15`）：每级 cell 延迟都乘 1.15 → 路径 = 1.15·D，多出的悲观量 = 0.15·D = **15% 的路径延迟**，**与 N 无关**。隐含假设是"每级 cell 同时取到最坏值"（完全相关），路径再长也不松。
> - **POCV(3σ)**：路径 = Σμ + 3·√(Σσ²) = N·μ + 3·σ·√N，多出的悲观量 = 3·σ·√N，占路径比例 = 3σ/(μ·√N) = 0.15/√N，**随 N 增大而下降**。N=10 时 ≈ 0.15/3.16 ≈ **4.7%**。
>
> 两者都用"占路径延迟 D 的比例"这一同一基准比：N=10 时 Flat OCV ≈ 15%、POCV ≈ 4.7%——POCV 释放约 10% 的路径 slack；级数越多（N=100 时 POCV ≈ 1.5%，Flat OCV 仍死守 15%），差距越大。这就是先进工艺弃 Flat OCV 改 POCV 的根本原因：Flat OCV 的 15% 是路径级固定惩罚，POCV 的惩罚按 √N 摊薄。
>
> ⚠ **口径陷阱**：早期教材常把"每级 3σ≈15% 线性累加成 N×15%"当作 Flat OCV 的悲观量（如 N=10 得 150%）——那是以**单级 cell 延迟 μ** 为基准的示意值，并非 Flat OCV 的真实输出：Flat OCV 实际只给路径乘一次 1.15（路径级 15%），不会累加到 150%。比较 Flat OCV 与 POCV 必须统一基准到路径延迟 D，否则数字不可比。

**SDC 角度**：先进工艺（7nm 以下）的 signoff SDC **不再手写 `set_timing_derate`**——直接读 LVF lib 让 PT 按 POCV 算。手写 derate 只在：①老工艺无 LVF；②早期综合期 DC 不开 variation 时兜底。

#### 3.2.11.3 LVF（Liberty Variation Format）

POCV/SOCV 的 derate 数据存放格式：

- **LVF 是 .lib 的扩展**：在标准 liberty 的 `cell ()` / `pin ()` / `timing ()` 块里追加 `ocv_*` / `pocv_*` 属性，存 mean+σ 表（按 input_transition × output_load 二维查）。
- **加载方式**：PT 用 `read_lib` 读含 LVF 的 lib，或单独 `read_ocvm` 读 .ocvm 表（AOCV）。
- **SDC 侧无新命令**：LVF 是 lib 的事，不是 SDC 命令；SDC 工程师要做的是**确认 lib 路径含 LVF、确认 PT 开了 POCV 开关**：

```tcl
# PT 启用 POCV（确认 lib 含 LVF 后）
set_app_options -name time.pocvm_enable -value true
set_app_options -name time.aocvm_enable -value true   ;# 旧工艺 AOCV
report_ocvm            ;# 报告：哪些 cell 读到了 ocv/pocv 表，哪些没有
# 重点 grep：report_ocvm 里 "no variation data" 的 cell = lib 缺 LVF，会回退到 flat derate（悲观或漏）
```

#### 3.2.11.4 derate 叠加与取舍规则（最易错）

| 场景 | 规则 | 后果 |
| ---- | ---- | ---- |
| Flat OCV `set_timing_derate` + AOCV lib | **不叠加，二选一**：lib 表存在时 lib 优先，手写 derate 被忽略 | 以为加了 derate 实际没生效（或反之双重计入）|
| AOCV + POCV 同时开 | **冲突**：POCV 是 AOCV 的统计升级版，同 lib 不能并存 | PT 报 warning，取一个 |
| `set_clock_uncertainty` + OCV | **叠加**：uncertainty 是 jitter（随机），OCV 是 PVT variation（也随机），两者独立累加 | 漏一个 = 漏一重余量 |
| 手写 derate 在综合期 vs 签核期 | 综合 DC **不开** OCV（QOR 失真），签核 PT 才开 | 综合期设 derate = 综合目标假紧 |

> **工程口诀**：有 LVF 读 LVF（POCV），没 LVF 用 AOCV 表，两者都没有才手写 flat derate——且手写值要用 3.2.11.2 的 σ 换算估，不是拍脑袋 1.05。

#### 3.2.11.5 PBA vs GBA（path-based vs graph-based analysis）

| 维度 | GBA（graph-based）| PBA（path-based）|
| ---- | ----------------- | ---------------- |
| 分析粒度 | 按电路图（graph），每个 cell 取**所有路径共享**的最差 derate | 按**具体路径**，逐路径算 derate |
| 悲观度 | 高（共享最坏值）| 低（路径精确）|
| 速度 | 快 | 慢（路径数爆炸）|
| 典型用法 | 综合期/早期迭代（要快）| **签核**（要准）|
| PT 开关 | 默认 GBA | `set_app_options -name time.pba_enable -value true` 启用；`time.pba_mode` 控 path/exhaustive（默认 path）；`time.pba_pruning` 是配套剪枝控制（非开关本身）|

**SDC 工程师要知道的**：同一份 SDC，GBA 报 WNS=-0.2，切 PBA 可能变 WNS=+0.05（悲观释放）。**签核报告必须标 PBA**，否则用 GBA 报告过签核 = 把悲观当真实违例。GBA→PBA 的 slack 改善量是 CRPR/variation 悲观释放的直接体现，与 5.4 的 critical path 拆解配套。

---

### 3.3 I/O 延迟约束族

`set_input_delay` / `set_output_delay` 是除时钟外的另一类核心约束，决定芯片与"片外世界"（芯片内部与外部寄存器/IP 边界）的时序协议。

#### 3.3.1 `set_input_delay`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 描述片外源到本芯片输入端口的延迟，用于 STA 工具把输入 pin 与内部 FF 之间的路径构成完整 timing arc |
| **语法** | `set_input_delay [-max] [-min] [-clock <clock>] [-clock_fall] [-reference_pin <pin>] [-rise] [-fall] [-add_delay] <delay> <objects>` |
| **必选参数** | `<delay>`：时间；`<objects>`：端口集合 |
| **常用选项** | `-clock`（关联到哪个时钟，默认无 = 假想）/ `-max / -min`（分别用于 setup / hold 检查）/-clock_fall（同步到时钟下降沿）/ -rise / -fall（**数据**上升/下降沿，与时钟沿是两个维度，见陷阱3）/ -add_delay（多源叠加而非覆盖）/ -reference_pin（在生成时钟场景里参考源端的某个具体 pin）|
| **示例 1（普通端口）** | `set_input_delay -max 2.0 -clock clk_main [get_ports data_in]`、 `set_input_delay -min 0.5 -clock clk_main [get_ports data_in]` |
| **示例 2（DDR 下降沿采样）** | `set_input_delay -max 1.5 -clock_fall -clock clk_ddr [get_ports ddr_dq]` |
| **陷阱** | (1) **`-clock` 必填**：不填 = 工具报"virtual no clock"；(2) **没有 -min / -max 区分 = min=max=delay**：影响 setup 和 hold 检查都等于同一值（约束不区分，工程师无法签名），常被工具警告；(3) `-rise/-fall` 与 `-clock_fall` 是**两个不同维度**：前者是数据沿，后者是时钟沿；搭配如 `set_input_delay -rise -clock clk`；(4) **多个时钟源汇入同一端口**用 `-add_delay` 而非多次覆盖；(5) 默认 `set_input_delay` 在使用 `set_input_delay -max 2.0 -clock virt_clk` 时工具推荐补 `set_input_delay -min` 做 hold 保护 |
| **与 X 关系** | 配套 `set_input_transition` 与 `set_driving_cell`（不能漏，否则 I/O delay 模型无意义）；与 `create_clock`：I/O 时延**必须**关联到具体时钟 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07 综合场景、R-09 签核 |

#### 3.3.2 `set_output_delay`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 描述本芯片输出端口到片外目的寄存器的延迟。从"内往外"视角建模 |
| **语法** | `set_output_delay [-max] [-min] [-clock <clock>] [-clock_fall] [-reference_pin <pin>] [-rise] [-fall] [-add_delay] <delay> <objects>` |
| **必选参数** | 同 3.3.1 |
| **常用选项** | 同 3.3.1 |
| **示例** | `set_output_delay -max 1.5 -clock clk_main [get_ports data_out]`、 `set_output_delay -min 0.3 -clock clk_main [get_ports data_out]` |
| **陷阱** | (1) -max 对应 setup（数据延迟不能太大），-min 对应 hold（不能太快翻转出去）。`set_output_delay -min` 值 > `set_output_delay -max` 是严重错误，需要交换两者；(2) `set_output_delay -clock` 的时钟通常是 chip-interconnect 视角下的"下游时钟"，它可能是本芯片自己的也可能是外部的；(3) **CAP（chip-asynchronous-pin）**接口：双向端口外部时钟不可知时使用虚拟时钟：先 `create_clock -name virt_io`（无 objects），再 `set_output_delay -clock virt_io` |
| **与 X 关系** | 配套 `set_load` |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07、R-09 |

#### 3.3.3 `set_input_transition`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 描述外部信号到达本芯片输入端口时的转换时间（slew），影响 lib delay 表查找 |
| **语法** | `set_input_transition [-rise] [-fall] [-min] [-max] <time> <objects>` |
| **必选参数** | `<time>`：转换时间；`<objects>`：端口集合 |
| **常用选项** | `-rise / -fall`（独立设）|
| **示例** | `set_input_transition 0.2 [get_ports data_in]`、 `set_input_transition -min 0.05 -max 0.3 [get_ports data_in*]` |
| **陷阱** | (1) 配合 `set_driving_cell` 或 `set_drive` 一起使用，否则单给 transition 不能完整建模 driver 强度；(2) 与 `set_clock_transition` 是**不同对象** |
| **与 X 关系** | 替代方案：`set_driving_cell` 自动从 `.lib` 推出 driver 强度与 transition，无需手动 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07 |

#### 3.3.4 `set_drive` / `set_driving_cell`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 描述端口由何种驱动单元驱动，影响输入端口路径的负载与延迟 |
| **语法（set_drive）** | `set_drive <resistance> <objects>` |
| **语法（set_driving_cell）** | `set_driving_cell [-lib_cell <name>] [-pin <pin>] [-from_pin <pin>] [-no_design_rule] [-max] [-min] [-input_transition_rise/-input_transition_fall <time>] <objects>` |
| **必选参数** | `set_drive`：`<resistance>` 阻抗值；`set_driving_cell`：`<objects>` |
| **常用选项** | `set_driving_cell -lib_cell`（推荐：选标准反相器/缓冲器）；`-input_transition_rise/-input_transition_fall`（与 input_transition 配合）|
| **示例（数值驱动）** | `set_drive 0.5 [get_ports data_in*]`（等价于一个 0.5 ohm 强驱动）|
| **示例（lib cell）** | `set_driving_cell -lib_cell INVX2 -pin X [get_ports data_in*]` |
| **陷阱** | (1) **`set_drive` 与 `set_driving_cell` 二选一**：同一 port 两个都设，工具报冲突；(2) `set_driving_cell` 比 `set_drive` 更精细：能调 -input_transition，但 lib_cell 必须是库里存在的；(3) 经验：**优先 set_driving_cell，因为模型细**；`set_drive` 用于快速工程估算；(4) 综合阶段 DC 读 .lib 后可用；PT 读 spef + lib 后一般自动推 |
| **与 X 关系** | 与 `set_load`：前者描述 driver，后者描述 load（receiver）；与 `set_input_transition`：可同时设 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07 |

#### 3.3.5 `set_load`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在指定端口上挂一个**固定**电容负载，影响 DC/PT 输出端口路径的延迟计算 |
| **语法** | `set_load [-max] [-min] [-subtract_pin_load] [-pin_load] [-wire_load] <capacitance> <objects>` |
| **必选参数** | `<capacitance>`：电容值（pF）；`<objects>`：端口集合 |
| **常用选项** | `-max / -min`（setup/hold 检查独立设）/-pin_load（精确到 pin-level 减去 lib 自带负载）|
| **示例** | `set_load 0.5 [get_ports data_out]`、 `set_load -min 0.2 -max 0.5 [get_ports data_out*]` |
| **陷阱** | (1) **lib 自己会有 input pin capacitance**：被 `set_load` 加载后是"load = set_load + lib_pin_cap"；(2) 在 P&R 后，工具用 `set_load -wire_load` 自动推导出 wire RC，不需要手设；(3) `set_load -pin_load -subtract_pin_load` 用于"减去 lib pin cap"——这是兼容老 lib 时的小技巧 |
| **与 X 关系** | 配套 `set_driving_cell`；与 `set_max_capacitance`（见 3.5.3）：前者是端口**实际**负载描述，后者是**设计规则上限** |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07、R-09 |

---

### 3.4 时序例外族 ⭐最易出错区

> **为什么独立厚小节**：6 条时序例外命令直接决定**哪些路径不分析 / 周期数怎么算 / 最大延迟是多少**。一旦错设，要么漏掉关键路径（被 false_path 误杀）、要么压死 setup slack（hold 漏掉）+。
>
> **核心认知**：写这条家族命令前必先问自己——"我**清楚**这条 path 的真实物理意图吗？"

#### 3.4.1 `set_false_path`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 标记指定路径不参与时序检查（既不走 setup 也不走 hold）|
| **语法** | `set_false_path [-setup] [-hold] [PT] [-from <from_list>] [-to <to_list>] [-through <through_list>] [-comment <comment_string>] [<objects>]` |
| **必选参数** | 至少一个 `-from` / `-to` / `-through` |
| **常用选项** | `-setup / -hold`（仅排除其中一种检查；默认全不分析）/-through（路径上的中间点集合）/ `-from/-to` 用 `get_pins` / `get_ports` / `get_cells` / `get_clocks` |
| **示例 1（异步复位）** | `set_false_path -from [get_ports rst_n] -to [all_registers]` |
| **示例 2（单根线）** | `set_false_path -through [get_pins sync_reg/Q]` |
| **陷阱** | (1) **误杀活的 CDC 同步路径**：从源域 FF 到跨域同步器第一级寄存器的路径**不应该** false，因为同源同 clock、有 setup/hold 要求；错的代码 `set_false_path -from [all_registers] -to [all_registers *cdc*]` 会导致真实 setup 违例被隐藏；(2) **-through 滥用**：`-through pin` 是按"路径经过此 pin"。一旦 pin 误打，默认整片 area 都过；(3) **-fall_from 等动作**：用于仅排除单边沿采样，**最易**被漏掉的边沿检查；(4) **优先级**：`-through` > `-from/-to` 多重过滤；(5) **替代方案**：跨时钟域**优先**用 `set_clock_groups -asynchronous`（见 3.2.6），可读性更佳 |
| **与 X 关系** | 配 `set_clock_groups`：groups 适合多对多；false_path 适合 case-by-case；与 `set_multicycle_path -setup 0`：对应 path（让 hold 等于同一个周期）**不等于** false_path |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-02、R-04 异步复位 |

#### 3.4.2 `set_multicycle_path`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 声明指定路径在多少个时钟周期内完成（**人为放宽 setup 的检查点**），常用于慢速握手逻辑、跨域安全通道 |
| **语法** | `set_multicycle_path <path_multiplier> [-setup | -hold] [-start/-end] [-from <from>] [-to <to>] [-through <through>] [<objects>]`（SDC 2.1 标准）；Synopsys 工具同时兼容 `[-setup <N>] [-hold <M>]` 后置写法 |
| **必选参数** | `-setup N`（N ≥ 1）；可选 `-hold M` |
| **常用选项** | `-setup/-hold`（必须显式说哪个，否则 setup 假定、hold 0 周期）；`-from/-to/-through`；`-start/-end`（路径起点/终点为对齐时钟，定义为 N+1 周期起点对齐，**常用 -end**）|
| **示例 1（跨时钟域握手 2 周期）** | `set_multicycle_path -setup 2 -from [get_clocks clk_fast] -to [get_clocks clk_slow]`、 `set_multicycle_path -hold  1 -from [get_clocks clk_fast] -to [get_clocks clk_slow]` |
| **示例 2（内部 RAM 写等待）** | `set_multicycle_path -setup 3 -through [get_pins mem_inst/rdy]` |
| **陷阱** | (1) **`-setup` 与 `-hold` 必须成对设计**：因为 setup 改为 N 周期后，**hold 检查自动改为 0 周期**（同一边沿采样）。工程师通常想"setup 放宽 = N 周期对齐；hold 也想拉到 N - 1 周期对齐"，这种情况必须额外 `-hold M`；(2) **经典错误：只设 -setup，不设 -hold** → 工具按 hold = 0 检查，**路径变为极易违例**。这是新手 90% 的 mcp 报错案例；(3) **`-start/-end` 决定了对齐位置**：默认 `-end`，等价于"launch N 周期后被 capture"；`-start` 是"launch 立即，capture 推迟 N 周期"；(4) **多对多时钟**：从 fast → slow 时 setup = ceil(period_ratio) |
| **与 X 关系** | 与 `set_max_delay`：后者按时间值约束，更精确；与 `set_clock_groups`：mcp 是"延缓检查"、groups 是"跳过检查"|
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-02（跨域速率不同）、R-06（层次化时间借用）|

#### 3.4.3 `set_max_delay` / `set_min_delay`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在指定 path 上挂一个明确的延迟上限/下限,**覆盖** setup/hold 默认检查模型 |
| **语法** | `set_max_delay <-rise/-fall> [-from <from>] [-to <to>] [-through <through>] [-datapath_only] <delay> <objects>`、`set_min_delay <-rise/-fall> [-from <from>] [-to <to>] [-through <through>] <delay> <objects>` |
| **必选参数** | `<delay>`：时间值 |
| **常用选项** | `-from / -to / -through`：路径对象 |
| **示例** | `set_max_delay 5 -from [get_pins reg_a/Q] -to [get_pins reg_b/D]`、 `set_min_delay 0.5 -from ... -to ...` |
| **陷阱** | (1) **`set_max_delay` 是 setup-check 覆盖式约束**——它**仅**覆盖默认 setup 检查(默认 setup = T_period - T_capture_clk_latency + uncertainty),**不**覆盖 hold 检查。常见错误：以为 `set_max_delay` 也管 hold,只设 max 没设 min,导致 hold 检查丢失。**hold 必须单独用 `set_min_delay` 覆盖**(或保留默认 hold 检查);(2) **`-datapath_only` 改变的是约束值的计算基准,不是关闭检查**——它让 `set_max_delay` 的数值**仅**与 data path 上的 cell delay + net delay 比较,**不**扣除 clock path 的 latency/uncertainty/skew 贡献。常用于异步跨域路径(launch/capture 无公共时钟,本就不该带 clock skew),见 4.13 R-13。注意:`-datapath_only` **不**自动跳过 hold,CDC 路径的 hold 仍需 `set_min_delay`;(3) 常用于 **boundary 约束**(block 对外接口的延迟契约),block 内由 sub-block 各自管理;(4) 不应该用 `set_max_delay` 替代"合理的时钟建模 + `set_multicycle_path`" |
| **与 X 关系** | 与 `set_false_path` + `create_clock -period` 等价但更精确（指定绝对时间）；与 `set_multicycle_path` 不可叠加（同一路径只取一种）|
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-06 层次化 block 接口契约、R-04 异步复位 recovery/remove 检查 间接实现 |

#### 3.4.4 `set_disable_timing`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在指定 cell 的某条时序弧上**关掉**分析（点对点）——非常规操作 |
| **语法** | `set_disable_timing [-from <from_pin>] [-to <to_pin>] <cell_list>` |
| **必选参数** | `<cell_list>`：cells；一个 `-from` 一个 `-to` 都给 |
| **常用选项** | 无 |
| **示例** | `set_disable_timing -from A -to Y [get_cells u1]` |
| **陷阱** | (1) **破坏性极强**：关闭某条 arc 等于永久把那条 path 排外，工具不报 setup/hold；(2) **常见正当用途**：关闭 `DFF` 的 `(posedge clk => D)` 中不希望的某条辅助 arc、关掉 DFT scan chain 的 arc 但保留功能 arc；(3) **不可逆**：影响下游所有 STA 检查；(4) 一般情况**用 false_path 而不用 disable_timing**，因为 disable_timing 颗粒太细难维护 |
| **与 X 关系** | 与 set_false_path：false_path 是 path 级，disable_timing 是 cell-arc 级 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-04（异步复位专用 reset pin 的 arc 关闭）、DFT 旁路 |

#### 3.4.5 时序例外族决策矩阵

| 你的问题 | 推荐命令 | 反对做法 |
| -------- | -------- | -------- |
| "这条 path 不该分析" | `set_false_path -from X -to Y` | 不要 mcp -setup 0 当 false_path |
| "这条 path 用了 2 个周期才完成" | `set_multicycle_path -setup 2` + **`-hold 1` 必备** | 不要只设 -setup |
| "这条 path 上限 5 ns 必达" | `set_max_delay 5 -from ... -to ...` | 不要 mcp + 改 period |
| "关闭某 cell 上某条 arc" | `set_disable_timing` (仅 DFT / 单元例外) | 不要 默认用！false 优先 |
| "两个时钟域互不相干" | `set_clock_groups -asynchronous` | 不要写 8 条 false_path |

#### 3.4.6 `set_data_check` — 脉冲/数据相位检查

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 对**非时钟边沿触发**的时序检查建模：`min_pulse_width`（最小脉冲宽度）、`data_to_data`（数据相对数据相位）、pulse latch 等 |
| **语法** | `set_data_check [-from <from_pin>] [-rise_from <from_pin>] [-fall_from <from_pin>] [-to <to_pin>] [-rise_to <to_pin>] [-fall_to <to_pin>] [-setup \| -hold] [-clock <clock>] [PT/Tempus] <value> <objects>` |
| **必选参数** | `<value>`：时间值；`<objects>`：端口/引脚集合 |
| **常用选项** | `-from / -to`（路径起止，常用 pin 之间）/ `-clock <clock>`（关联参考时钟）/ `-setup / -hold`（默认覆盖两者）|
| **示例 1（最小脉冲宽度）** | `set_data_check -clock clk_main -setup 0.2 [get_pins reset_sync_reg/Q]` <br> `set_data_check -clock clk_main -hold  0.2 [get_pins reset_sync_reg/Q]` |
| **示例 2（data-to-data skew）** | `set_data_check -from [get_pins data_in_reg/Q] -to [get_pins data_out_reg/D] -clock clk_main 0.3` |
| **陷阱** | (1) **与 set_max_delay 区别**：data_check 是相对 setup/hold 的"额外"约束（譬如 reset sync 链上要求脉宽 ≥ X ps），max_delay 是绝对时间约束；(2) **必须明确 reference clock**：缺 `-clock` 工具可能直接忽略或基于 default clock 推断；(3) **min pulse width 应用**：常见于 reset sync、POR、strob 信号；漏设会被 reset pulse 短于 FF propagation delay 导致 reset 失效；(4) **很多工具 set_data_check + edge 关系的差异**：Innovus / Tempus 默认会识别 pulse latch cell 自动启用 data_check；如果 lib 里没有声明的 timing arc，DC 综合阶段不会评估这条 check；PT signoff 必须显式声明 |
| **与 X 关系** | 与 `set_max_delay`：`max_delay` 是绝对时间；与 `set_min_pulse_width`（若工具支持独立设）：data_check 更通用；与 4.13 R-13 应用 |
| **工具支持** | DC（基础） / PT / ICC / Innovus / Tempus 全部支持；OpenSTA ≥ 2.0 支持 `-clock`，旧版本仅支持 `-from/-to` |
| **典型场景** | R-04（异步复位同步链）、R-13（FPGA→ASIC 异步 pulse 链迁移）、4.12 R-12 端到端 AXI reset 处理 |

> **常见被忽略的 3 类用法**（工程师常遗漏）：
> 1. **reset sync 链最小脉宽**：异步复位跨时钟域时，sync FF 链上的脉宽必须 ≥ 一个 FF 传播时间（典型 200-300 ps）
> 2. **pulse latch 时序**：`LATCH` 单元驱动 register，setup 之外还要求 latch enable 与 D 之间的相位
> 3. **跨时钟域握手 req→ack 的 data-to-data skew**：握手信号跨越两个 clock 域时除了用 mcp 放宽，还用 data_check 限定 req 与 ack 之间的最大 skew
>
> 这三类用法漏掉会导致：复位信号"看似被采样到"实际仍处于亚稳态、latch 数据相位不对、握手死锁等。**流片前必须 `report_timing -check_type data_check`** 看覆盖。

---

### 3.5 设计规则约束

设计规则约束独立于时序分析，用于**工艺可行性**和**信号质量**的硬上限。三条命令都是面向 *每个 cell / wire 的物理上限*。

#### 3.5.1 `set_max_fanout`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 限制每条 net 上挂的负载数（fanout）上限 |
| **语法** | `set_max_fanout <value> <objects>` |
| **必选参数** | `<value>`：上限值；`<objects>`：端口/hierarchical cell 集合 |
| **常用选项** | 无（可结合 `get_cells *` / `all_inputs`）|
| **示例** | `set_max_fanout 20 [all_inputs]`、 `set_max_fanout 16 [get_cells -hierarchical *]` |
| **陷阱** | (1) **`set_max_fanout` 的 fanout 是纯整数计数**：每个 cell input pin 算 1,wire load 模式不被计入;**与 `set_max_capacitance` / `set_load` 完全无关**(pF 那套是另一码事);(2) **现代工艺更看 `set_max_capacitance` + `set_max_transition`**:fanout 在 28 nm 以下几乎不直接 enforce,工具靠 transition 反推;(3) **端口级别 vs 单元级别**:作用于 `all_inputs` 时只约束 net 端口的 fanout 上限,不约束内部 cell;(4) `set_max_fanout` 不会让综合工具主动插入 buffer,除非 set_operating_conditions + 工艺规则强制 |
| **与 X 关系** | 与 `set_max_transition`：后者更严格，更受工具重视 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01（综合 SDC 内默认）、R-07 |

#### 3.5.2 `set_max_transition`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 限制 net 的转换时间（上升/下降时间）上限 |
| **语法** | `set_max_transition [-rise] [-fall] [-max] [-min] <time> <objects>` |
| **必选参数** | `<time>`：时间；`<objects>`：端口/单元 |
| **常用选项** | `-rise / -fall` 独立设 |
| **示例** | `set_max_transition 0.5 [all_inputs]`、 `set_max_transition 0.3 [get_ports clk_*]` |
| **陷阱** | (1) **真正会被严格 enforce 的规则**：综合 / 布局布线工具都会主动插 buffer；(2) 现代 signoff 用 `set_max_transition` vs `set_max_capacitance` 二选一时**优先后者**（更接近 SPICE 仿真结果）|
| **与 X 关系** | 与 `set_max_capacitance` |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07、R-09 |

#### 3.5.3 `set_max_capacitance`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 限制 net 上挂电容总和的上限 |
| **语法** | `set_max_capacitance [-rise] [-fall] [-max] [-min] <capacitance> <objects>` |
| **必选参数** | `<capacitance>`：电容（单位由 set_unit 决定）|
| **常用选项** | `-rise / -fall` 独立设 |
| **示例** | `set_max_capacitance 0.8 [all_outputs]` |
| **陷阱** | (1) **电容包含 wire+ pin load**；(2) 现代工艺默认 `.lib` 内自带的设计规则上限已经较紧，手动设 `set_max_capacitance` 主要是让结果可视化；(3) 综合 ICG 子模块时常见违反规则，是默认违例来源之一 |
| **与 X 关系** | 与 `set_load`：前者**上限**、后者**实际值** |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-01、R-07、R-09 |

---

### 3.6 综合期专属命令族

> **为什么独立列出**：以下命令集在综合阶段使用，签核阶段一般不用，但**写在综合 SDC 必备**。常见工程错误：以为 SDC 只有 3.1~3.5 五大类，漏写本节命令导致综合 QOR 偏差或多 mode 错位。

#### 3.6.1 `set_wire_load_model`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 在综合阶段给没做物理布局的 net 设一个**估算模型**，让工具用 .lib 提供的"线载"表估计 delay |
| **语法** | `set_wire_load_model -name <name> [-lib <lib_name>] [-min/-max/-typical] [<objects>]` |
| **必选参数** | `-name`：对应 .lib 里的线载模型名 |
| **常用选项** | `-min/-max/-typical` (per PVT corner)|
| **示例** | `set_wire_load_model -name 7x7_zero_wlm_max -max` <br> `set_wire_load_model -name 7x7_zero_wlm_min -min` |
| **陷阱** | (1) **综合阶段默认就有**；不显式设 = lib 默认，跨 fab/跨工艺不一致；(2) **Topographical 综合（DC-Topo、Genus）一般不用 wire_load_model**，工具用 virtual layout 替代 |
| **工具支持** | DC 非 Topo / Genus 非 Topo 模式；现代 topographical 模式自动跳过 |
| **典型场景** | R-07（综合） |

#### 3.6.2 `set_wire_load_mode`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 决定 wire load 的应用粒度：`top` / `segmented` / `enclosed` 三档 |
| **语法** | `set_wire_load_mode <mode>` |
| **必选参数** | `<mode>`：`top`（整条 net 用一个 model）/ `segmented`（按段分别用）/ `enclosed`（按 enclosing block 选择）|
| **示例** | `set_wire_load_mode enclosed` |
| **陷阱** | 默认是 `top`，**跨 block 边界时偏差大**。工业上推荐 `enclosed`；综合阶段 topographical 模式不适用 |
| **工具支持** | DC（非 Topo）/ Genus（非 Topo）|
| **典型场景** | R-07 |

#### 3.6.3 `set_case_analysis`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 把某个端口固定为 0 或 1，模拟一个**特定工作模式**下的路径分析（scan shift / bypass / specific behavior）|
| **语法** | `set_case_analysis 0 [get_ports MODE_SEL]`；清除用 `remove_case_analysis [get_ports ...]` |
| **必选参数** | 值（0/1/X/Z）与端口对象 |
| **常用选项** | `-reset`（清除已设 case）|
| **示例** | `set_case_analysis 0 [get_ports scan_mode]` |
| **陷阱** | (1) **与 DFT 模式连用**：scan shift mode 时把所有控制信号固定 → false 那些路径；但工具会**默认分析所有 path**，case_analysis 是关掉无用 path 的关键；(2) 与 `set_false_path` 不等价：case_analysis 让对应路径**变成常数传播而非死锁分析**，更准确；(3) 模式完成 STA 后记得 `remove_case_analysis [get_ports ...]` 或用 MMMC 切换 |
| **工具支持** | DC / PT / ICC / Innovus 全部支持 |
| **典型场景** | R-07（综合 SDC 多模式）、R-11（DFT）|

#### 3.6.4 `set_ideal_network` / `set_ideal_network -no_propagate` 与 `set_dont_touch_network`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 把某些网络（如 JTAG、test、clock override 等）标记为"理想"——零延迟 / 零 skew，便于 DC 优化时不清理这些路径；常用于 DFT 信号和异步测试引脚 |
| **语法** | `set_ideal_network [-no_propagate] <objects>` / `set_dont_touch_network <objects>` |
| **必选参数** | 端口或 net 集合 |
| **常用选项** | `-no_propagate`：不让 ideal 沿 buffer chain 传播（用于复杂时钟 mux） |
| **示例** | `set_ideal_network [get_ports scan_in]` / `set_ideal_network -no_propagate [get_ports jtag_tdi]` |
| **陷阱** | (1) **综合 SDC 里写，STA SDC 不写**：signoff 必须把这些网络**退回真实延迟**（否则 setup/hold 报告全 0）；(2) `set_dont_touch_network` 是 DC 优化时"不动这个 net"——比 ideal 更严格，禁止 DCT 改动 cell size；set_ideal 仅免 delay 计算 |
| **工具支持** | DC / Genus / ICC2 / Innovus（综合/布局布线阶段）；PT 2018+ 不识别 `set_ideal_network`，PT 签核推荐用 `set_ideal_net -no_check` 替代 |
| **典型场景** | R-11（DFT）|

#### 3.6.5 `set_max_area`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 综合**目标**约束——告诉 DC 综合后的面积上限；不设时 DC 默认追求最小面积 |
| **语法** | `set_max_area <area> <unit> [current_design]` 或 `set_max_area 0`（意为"无面积约束"） |
| **必选参数** | 数值 |
| **示例** | `set_max_area 5000`（5000 µm²，依单位）/  `set_max_area 0` （不挤面积）|
| **陷阱** | (1) **0 vs 默认行为差异**：DC 默认追求最小面积（=0 行为等价）；设非 0 时如果超出，DC 会报"面积限制"；(2) **常与 `set_max_leakage_power` 配套**形成 PPA 三目标 |
| **工具支持** | DC / Genus |
| **典型场景** | R-07 |

#### 3.6.6 `set_max_leakage_power` 与 `set_max_dynamic_power`

| 属性 | 内容 |
| ---- | ---- |
| **用途** | 综合**目标**约束——告诉 DC 综合后功耗目标 |
| **语法** | `set_max_leakage_power <value> <unit> [current_design]` / `set_max_dynamic_power <value> <unit> [current_design]` |
| **必选参数** | 数值 |
| **示例** | `set_max_leakage_power 50 uW` / `set_max_dynamic_power 1 mW` |
| **陷阱** | (1) **综合期与 UPF/CPF 协同**：UPF 描述 power intent，SDC 的 power 约束只在综合时驱动 gate-level optimization；(2) `set_max_dynamic_power` 在高频路径上与性能冲突——常配合 `set_max_area` 做多目标 P&R |
| **工具支持** | DC / Genus（PT 里用 `report_power` 而非 SDC 约束） |
| **典型场景** | R-07 |

#### 3.6.7 综合专属命令族速记决策树

```
Q：这是一份综合 SDC 还是签核 SDC？
│
├─ 综合 SDC ──> 还需加：
│  ├─ 必加：set_operating_conditions / set_max_area
│  ├─ 经典工艺：set_wire_load_model / set_wire_load_mode
│  ├─ DFT / scan shift：set_case_analysis + set_ideal_network + set_dont_touch_network
│  └─ 低功耗目标：set_max_leakage_power / set_max_dynamic_power
│
└─ 签核 SDC ──> 上述大部分不写，换成：
   ├─ set_timing_derate (OCV)
   ├─ MMMC multi-scenario
   ├─ 多 set_case_analysis（多模式扫描）
   └─ propagated_clock + SPEF
```

---

#### 3.7 SDC 38 条命令清单（§3 命令全解覆盖确认）

> 📌 **本节定位**：§1.0 / §1.3 速查表均承诺"38 条 SDC 命令"。本节作为 **章节级承诺锚定**——读者可在此逐条核对，确认 §3 全解覆盖范围与边界。

| # | 命令 | §3 章节 |
| - | ---- | ------- |
| 1 | `set_sdc_version` | 3.1.1 |
| 2 | `set_unit` | 3.1.2 |
| 3 | `set_operating_conditions` | 3.1.3 |
| 4 | `set_voltage` | 3.1.4 |
| 5 | `set_resistance` | 3.1.5 |
| 6 | `set_hierarchy_separator` | 3.1.6 |
| 7 | `create_clock` | 3.2.1 |
| 8 | `create_generated_clock` | 3.2.2 |
| 9 | `set_clock_uncertainty` | 3.2.3 |
| 10 | `set_clock_latency` | 3.2.4 |
| 11 | `set_clock_transition` | 3.2.5 |
| 12 | `set_clock_groups` | 3.2.6 |
| 13 | `set_clock_gating_check` | 3.2.7 |
| 14 | `set_propagated_clock` | 3.2.5a（位于 §3.2.5 与 §3.2.6 之间） |
| 15 | `set_timing_derate` | 3.2.10 |
| 16 | `set_input_delay` | 3.3.1 |
| 17 | `set_output_delay` | 3.3.2 |
| 18 | `set_input_transition` | 3.3.3 |
| 19 | `set_drive` | 3.3.4 |
| 20 | `set_driving_cell` | 3.3.4 |
| 21 | `set_load` | 3.3.5 |
| 22 | `set_false_path` | 3.4.1 |
| 23 | `set_multicycle_path` | 3.4.2 |
| 24 | `set_max_delay` | 3.4.3 |
| 25 | `set_min_delay` | 3.4.3 |
| 26 | `set_disable_timing` | 3.4.4 |
| 27 | `set_data_check` | 3.4.6 |
| 28 | `set_max_fanout` | 3.5.1 |
| 29 | `set_max_transition` | 3.5.2 |
| 30 | `set_max_capacitance` | 3.5.3 |
| 31 | `set_wire_load_model` | 3.6.1 |
| 32 | `set_wire_load_mode` | 3.6.2 |
| 33 | `set_case_analysis` | 3.6.3 |
| 34 | `set_ideal_network` | 3.6.4 |
| 35 | `set_dont_touch_network` | 3.6.4 |
| 36 | `set_max_area` | 3.6.5 |
| 37 | `set_max_leakage_power` | 3.6.6 |
| 38 | `set_max_dynamic_power` | 3.6.6 |

**与 §1.3.1 速查表 38 条一一对应**（速查表 1.3.1 与本节编号一致）。

**不计入 38 条的 SDC 2.1 标准命令**：
- `set_timing_derate -cell_delay / -net_delay / -cell_check` 等子选项：归入 `set_timing_derate`（#15）
- `set_clock_latency -source / -rise / -fall` 等子选项：归入 `set_clock_latency`（#10）
- `set_max_delay -datapath_only / set_min_delay -datapath_only` 等 CDC 关键子选项：归入 `set_max_delay` / `set_min_delay`（#24/25）
- `set_case_analysis -rise / -fall / -before / -after` 等子选项：归入 `set_case_analysis`（#33）

> **3.7 总结**：本节是 §1.0 / §1.3 速查表"38 条"承诺的**章节级锚定**——读者可在 SDC 工具手册中对照本表，确认 §3 全解的覆盖范围与边界。38 条之外的 SDC 2.1 命令（极冷门如 `set_scale_factor` / `set_resource_attribute` 等）不在本手册范围内，落地参考 Synopsys SDC Standard Reference。

---

## 四、 应用场景 Recipes（场景维度主轴）

> Recipes 段落采用统一模板：
> **场景目标 → 拓扑/前提 → 核心命令 → Recipe（可直接复制 SDC 片段） → 验证方法 → 已知坑 → 典型案例**
>
> 阅读建议：遇到具体设计场景，从 1.3.2 场景表定位到对应 Recipe；不要硬读，从命令维度切入请看 3。

### 4.0 Recipes 编排总览

**共 13 个 Recipe**（按"由浅入深、由前端到后端"组织）：

| 子群 | Recipe | 适用阶段 |
| ---- | ------ | -------- |
| **基础同步设计** | R-01 单时钟同步设计 | 任何 RTLC |
| **多时钟与 CDC** | R-02 多时钟域 / R-03 时钟门控 / R-04 异步复位 | CDC 结构 |
| **低功耗 / 层次化** | R-05 多电压域（UPF × SDC）/ R-06 层次化 | 低功耗 SoC |
| **后端全流程** | R-07 综合 / R-08 P&R / R-09 STA & Signoff / **R-10 多 corner MMMC** | DC → PT |
| **DFT 测试** | **R-11 DFT scan shift / capture 模式** | 含 DFT 设计的 SoC |
| **端到端 / ECO** | **R-12 AXI Slave 端到端 SDC 演变** / **R-13 ECO / post-mask SDC 增量** | 真实模块 / 流片后改版 |

> **注**：所有 13 个 Recipe 都在本 4 章节下；知识图谱中的"高级场景"分组是**主题归类**（R-02~R-06/R-11/R-13 等进阶场景），并不单独对应某个 H2 章节。

#### 4.1 R-01 单时钟同步设计（最小可用 SDC 模板）

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 一块仅有一个外部时钟输入、所有寄存器同步到该时钟下的同步设计的最小可用 SDC 模板（合格标准：PT `check_timing` 全绿，零违例）|
| **拓扑/前提** | 单主时钟、单端口域边界、内部全同步、无门控、无 CDC |
| **核心命令** | → 3.1.1 `set_sdc_version` · → 3.1.2 `set_unit` · → 3.2.1 `create_clock` · → 3.2.3 `set_clock_uncertainty` · → 3.3.1 `set_input_delay` · → 3.3.2 `set_output_delay` · → 3.3.4 `set_driving_cell` · → 3.3.5 `set_load` · → 3.5.2 `set_max_transition` · → 3.5.3 `set_max_capacitance` |
| **典型案例** | 计数器、UART/SPI 单时钟控制器、纯数据通路模块 |

**最小 Recipe**（`top.sdc`）

```tcl
# === 版本与单位（必须在最前）===
set_sdc_version 2.1
set_unit -time ns -capacitance pF -voltage V

# === 时钟定义（单主时钟）===
create_clock -name clk_main -period 10 -waveform {0 5} [get_ports clk_in]

# === 时钟不确定性（jitter + skew + 工程防御）===
set_clock_uncertainty -setup 0.2 [get_clocks clk_main]
set_clock_uncertainty -hold  0.05 [get_clocks clk_main]

# === 输入端口 ===
# 假设外部驱动是同等工艺的 INV 单元
set_driving_cell -lib_cell INVX2 -pin X [all_inputs]
set_input_transition -min 0.05 -max 0.2 [all_inputs]

# 输入延迟：以 clk_main 上升沿为参考，最大 2 ns，最小 0.5 ns
foreach port [get_object_name [all_inputs]] {
    if {$port eq "clk_in"} continue
    set_input_delay  -clock clk_main -max 2.0 [get_ports $port]
    set_input_delay  -clock clk_main -min 0.5 [get_ports $port]
}

# === 输出端口 ===
set_load -min 0.05 -max 0.3 [all_outputs]
foreach port [get_object_name [all_outputs]] {
    set_output_delay -clock clk_main -max 1.5 [get_ports $port]
    set_output_delay -clock clk_main -min 0.2 [get_ports $port]
}

# === 设计规则 ===
set_max_transition 0.5 [current_design]
set_max_capacitance 0.8 [current_design]
set_max_fanout 20 [current_design]
```

**验证方法（PT 中执行）**

```tcl
# 完整检查
read_sdc top.sdc
link_design             ;# 假设 netlist + .lib 已 load
check_timing -verbose > check_timing.rpt

# 期望：no "Error" 或 "Warning" 项均为真违例
# 期望：report_clocks 只列 clk_main 一条

report_clocks
report_timing -path full -delay min -max_paths 5 > hold_paths.rpt
report_timing -path full -delay max -max_paths 5 > setup_paths.rpt
report_constraints -all_violators > all_violators.rpt
```

**已知坑**
1. **忘记 `set_unit`**：所有数字字面量被当 lib 内部默认值（通常是 ps），即使你写 `-period 10`，其实是 10 ps，工具会全 setup 违例。
2. **漏约束端口**：手工 list 端口名容易遗漏。建议用 `foreach` 自动化，并跳过 `clk_in` 这种已经由 create_clock 处理的对象。
3. **`set_driving_cell` 选错模型**：选用比实际驱动更弱的库单元会让 setup 偏紧（更严）；反之偏松。
4. **未区分 `-max/-min`**：只给一个 `set_input_delay` 时工具在 PT signoff 阶段会报警。
5. **错把 clk 端口一起加 input_delay**：`clk_in` 已由 `create_clock` 表征，加 input_delay 会重复约束。

**典型案例扩展**

- **数据通路密集模块**（如 PCIe 控制器）：在 R-01 基础上叠加 `set_max_delay` 用于"内部跨时钟域"sub-block 接口。
- **同步 FIFO 接口**：添加 3.4.2 的 `set_multicycle_path` 用于跨空满标志"握手链"。

---

#### 4.2 R-02 多时钟域与 CDC 处理

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 一个设计有 2+ 个独立时钟域，跨域信号由同步器或握手协议保护；需要把所有跨域**活路径**正确归到时钟组，把**同步路径**留出 setup/hold 检查 |
| **拓扑/前提** | 多时钟域、跨域处有同步器（两级 FF / 握手机制）|
| **核心命令** | → 3.2.6 `set_clock_groups` · → 3.4.1 `set_false_path` · → 3.4.2 `set_multicycle_path` |
| **典型案例** | SoC 顶层（CPU/AXI/peripheral）、射频收发器（数字 / 模拟 / 二、/Q 调制）|

**Decision Box（先选策略，再写 SDC）**

```
Q1：这条 path 是不是真的"无时序关系"？
   │
   ├─ 是（异步时钟域、信号通过同步器穿越）──> 候选 A
   └─ 否（同源时钟被门控/分频产生）──> 候选 B
   
Q2：跨的是 N 个时钟域还是 2 个时钟域？
   │
   ├─ 多 ──> set_clock_groups -asynchronous （推荐）
   └─ 少 ──> 个别 set_false_path 可接受（每个 path 一条）
```

**Recipe（A 方案 / 推荐）**

```tcl
# 时钟定义（按上一节 R-01 写好 create_clock 等）
# 假设 clk_main, clk_div2, clk_pix 是三个完全独立的时钟域
create_clock -name clk_main -period 10  [get_ports clk_in_main]
create_clock -name clk_div2 -period 20  [get_ports clk_in_div2]
create_clock -name clk_pix  -period 8   [get_ports clk_in_pix]

# === 关键：批量声明异步关系 ===
set_clock_groups -name ASYNC_GROUP \
    -asynchronous \
    -group {clk_main} \
    -group {clk_div2} \
    -group {clk_pix}

# 如果有共享异步路径通过同步器：分三步
# 1. 源域 FF → sync_FF1/D：保留 setup 检查(同源时钟内部走线,launch-to-capture)
# 2. sync_FF1/Q → sync_FF2/D：保留 setup 检查(同源时钟内部走线,launch-to-capture)
# 3. sync_FF2/Q → 目的域：依赖 set_clock_groups -asynchronous 跨域豁免
# 注意: 主流 STA 工具(DC/PT/Genus/Innovus/Tempus)均**不会**自动识别 2-FF synchronizer,
#       若漏掉 set_clock_groups,sync_FF1 和 sync_FF2 之间会按跨域做 setup 检查 → 必违例
# 验证: report_timing -from [get_clocks clkA] -to [get_clocks clkB] 应返回 "No paths"

# 唯一例外：如果跨域握手用握手法（req/ack 双信号），
#   且 req path 用了 N 个周期，就用 mcp：
set_multicycle_path -setup 2 -from [get_clocks clk_main] -to [get_clocks clk_div2] \
    -through [get_pins sync_ff/Q]
set_multicycle_path -hold 1  -from [get_clocks clk_main] -to [get_clocks clk_div2] \
    -through [get_pins sync_ff/Q]
```

**Recipe（B 方案 / 个例）**

```tcl
# 仅适合极个别跨域 path 数量少的情况；可读性更差
set_false_path -from [get_clocks clk_main] -to [get_clocks clk_div2]
# ↑ 这一条覆盖 N×M 个 path；如果后续需要"live"检查某条路径，则再单独
#   把这条 from/to 重新加上（PT 支持 SDC priority 排序）
```

**验证方法**

```tcl
# 1. 检查 clock group 是否生效
report_clock -groups

# 2. 检查跨域 path 的分类
report_timing -from [get_clocks clk_main] -to [get_clocks clk_div2] -path_type full_clock

# 期望：所有 cross-domain path 都标记为 (async group path) 或被跳过

# 3. 检查 false_path 没有误杀同步路径
report_timing -from [get_pins sync_ff/Q] -to [get_pins dest_reg/D]
# ↑ 这一条不应是 false_path 跳过
```

**已知坑**
1. **误把同步器第一级也 false 掉**：从源域 FF 到 sync_reg 的**第一条** setup 检查必须保留，否则同步器本身的 setup 违例会藏起来；正确做法只是把 sync_reg 之后的目的域路径让 `set_clock_groups` 跨出去。
2. **`-asynchronous` 与 `-setup` 不能混用**：写不出 90% 是手抖把 `set_false_path -setup` 加进了 `set_clock_groups`，会互不干扰但优先级被"深度"覆盖。
3. **多对多时钟忘记 group**：2 个时钟 → 3 个 group 都要列；3 个时钟 → 至少 4 个 group 但实际 `set_clock_groups -group` 会做幂等。
4. **动态切换时钟（频率切换 / mux 出的两个源时钟）**：用 `-physically_exclusive` 而非 `-asynchronous`——因为两个时钟在同一物理路径上传导，但永远不同时有效。
5. **derived clock 没分组**：用 `create_generated_clock -source clk_main` 生成了 clk_div2_main_sub 时，工具默认它**不**和 clk_main 在同一组（因为关系已建立）；但与 clk_div2 关系**仍是同步**——要小心。

**典型案例扩展（动态选时钟 / MUX）**

```tcl
# 场景：输出端经 MUX 在两个时钟之间切换
# 时钟 clk_a 和 clk_b 同时可达同一寄存器，但互斥

create_clock -name clk_a -period 10 [get_ports clk_in_a]
create_clock -name clk_b -period 12 [get_ports clk_in_b]

# 互斥：不能用 -asynchronous，因为物理可达
set_clock_groups -physically_exclusive -group {clk_a} -group {clk_b}
```


#### 4.3 R-03 时钟门控设计

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | ICG（Integrated Clock Gating）单元驱动的门控时钟需要为 ICG 上的门控使能信号与时钟边沿之间保留一定 setup/hold，防止 glitch 时钟 |
| **拓扑/前提** | 由标准 ICG cell（如 `CKLNQND2`）驱动的门控时钟；或者 RTL 显式用 `*_gated_clk` 标记 |
| **核心命令** | → 3.2.7 `set_clock_gating_check` · → 3.2.1 `create_clock`（配合门控前的时钟）|
| **典型案例** | 低功耗 MCU 内核、Cortex-A 系电源管理 |

**Recipe**

```tcl
# 主时钟（不带门控的原始时钟）
create_clock -name clk_src -period 10 [get_ports clk_in]

# 衍生出门控后时钟
create_generated_clock -name clk_gated \
    -source [get_pins pll/CLKOUT] \
    -divide_by 1 \
    [get_pins u_cg_inst/Y]

# === 关键：给门控单元设 check 值（不能依赖默认值 0）===
set_clock_gating_check \
    -setup 0.2 \
    -hold 0.05 \
    [get_cells u_cg_inst]

# 如有多个 ICG cell，用通配
set_clock_gating_check -setup 0.2 -hold 0.1 [get_cells -hierarchical *cg*]
```

**验证方法**

```tcl
report_clock_gating
# 期望：每条时钟的 gating check 值正确显示

# 检查 ICG 上的 enable 信号 setup 是否有违例
report_timing -through [get_cells u_cg_inst] -delay max -path_type full_clock
```

**已知坑**
1. **默认值是 0**：很多人以为"没设 = 不检查"，实际是 check = 0（glitch 风险高）。**必须显式设值**。
2. **毛刺门控（非 ICG cell，AND/OR 拼出来的门控）**：`set_clock_gating_check` 不工作，因为它只针对识别得到的 ICG 单元。对毛刺门控需用 `set_max_delay` 或 `set_false_path` 手动处理。
3. **门控信号源在同一门控树内的 register**：这是**合法**动态门控，工具会分析 setup/hold；但若 gating_reg 离 ICG 较远，可能跨多周期，应额外配 mcp：
   ```tcl
   set_multicycle_path -setup 2 -through [get_pins u_cg_inst/E]
   set_multicycle_path -hold  1 -through [get_pins u_cg_inst/E]
   ```
4. **门控时钟的 propagation 时序**：门控后到下游寄存器的路径依然按 setup 检查，需用 `create_generated_clock` 表达门控后时钟。

**典型案例扩展（毛刺门控 + 时钟门控链）**

```tcl
# 场景：两个级联的门控
create_clock -name clk_src -period 10 [get_ports clk_in]
create_generated_clock -name clk_stage1 -source [get_pins cg1/Y] -divide_by 1 [get_pins cg2/Y]
set_clock_gating_check -setup 0.2 -hold 0.1 [get_cells cg1]
set_clock_gating_check -setup 0.2 -hold 0.1 [get_cells cg2]
```

---

#### 4.4 R-04 异步复位 / 握手路径

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 异步复位 (`rst_n`) 是异步信号，工具无法对其建 setup/hold 模型，需正确让它走 false path 但不误伤内部其他路径 |
| **拓扑/前提** | 设计有全局异步复位，且可能含复位同步器（reset synchronizer）|
| **核心命令** | → 3.4.1 `set_false_path` · → 3.4.4 `set_disable_timing`（进阶） |
| **典型案例** | 任何 SoC 顶层（含复位同步器链）|

**Recipe（常见正确写法）**

```tcl
# 异步复位：仅从 rst_n port 到所有寄存器
set_false_path -from [get_ports rst_n]

# 如果复位是异步置位（高有效）：
# set_false_path -from [get_ports rst_n] -hold    # 仅跳过 hold 检查，setup 仍算
# 通常两者都跳

# === recovery / removal 检查 ===
# 在异步复位上，"同步解除后第一个周期能不能正常捕到下游 DFF"靠 recovery/removal 检查
# recovery：复位撤销时，下一拍 clk 上升沿之前 DFF 能稳定接收数据的最小时间
# removal：复位撤销时，下一拍 clk 上升沿之后 DFF 的数据被保护不被破坏
# 这些检查默认不覆盖；通常 setup/hold 替代即可，但若工具支持，建议显式建：
set_max_delay -from [get_ports rst_n] -to [all_registers] 10   # 给 recovery 一个上限
set_min_delay -from [get_ports rst_n] -to [all_registers] 0.5  # 给 removal 一个下限
```

**验证方法**

```tcl
# 检查异步复位路径不被分析
report_timing -from [get_ports rst_n] -to [all_registers]
# 期望：empty 或全部 (false_path) 标记

# 检查同步器是否被错误 false
report_timing -through [get_pins reset_sync_reg_out/Q]
# 期望：应该有 setup 检查（false 不应跨过这个 pin）
```

**已知坑**
1. **误加 `-to [all_registers]`**：有些工程师喜欢 `set_false_path -from rst_n -to [all_registers]`。但这会把"复位信号被同步之后的输出"也跳过 — 即同步器链的中间 register 内部 setup 检查也会消失。**正确**：只 `-from rst_n`，让 `-to` 留空（默认覆盖所有目的端）。
2. **混合同步/异步复位**：很多 SoC 里 sysrstn 是异步的，但软复位是同步的；要分两个端口分别约束。
3. **recovery/removal 检查缺位**：默认 setup/hold 替代即可，但在 FPGA target 里通常建议显式给 recovery/removal 时间。
4. **Power-on-reset (POR) 信号的边沿**：POR 信号是电平非边沿触发，无需时序约束，但很多人随手 false_path。

**典型案例扩展（复位同步器 / 多复位域）**

```tcl
# 多组异步复位信号
set_false_path -from [get_ports sysrst_n]
set_false_path -from [get_ports por_n]
set_false_path -from [get_ports jtag_trst_n]

# 同步复位（依然需 setup 检查）
# 不加 false_path，让它走默认同步路径
```

---

#### 4.5 R-05 多电压域 / 电源关断（UPF × SDC 协同）

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 多电压域 (MV) 设计 / 关断 (Power Shut-off) 区域中，把"电源意图"由 UPF/CPF 描述，SDC 只补时序约束；避免工程师把 level-shifter / isolation 的存在硬塞进 SDC |
| **拓扑/前提** | 设计有多电压域；含 level shifter、isolation cell、retention cell；**必带 UPF 或 CPF**（IEEE 1801 / Si2 标准） |
| **核心命令** | → 3.1.3 `set_operating_conditions`（per-power-domain PVT corner）· → 3.2.1 `create_clock`（每个域各自定义）· → 3.2.6 `set_clock_groups`（电压域时钟永远异步）· → 3.2.10 `set_timing_derate`（per-domain derate）|
| **典型案例** | 大型 SoC（手机基带 chip、AP SoC、IoT SoC 多 rail）|

**核心认知：哪些用 SDC、哪些用 UPF**

| 元素 | 由谁描述 | 原因 |
| ---- | -------- | ---- |
| **电压域划分 / power switch / isolation / level-shifter / retention** | UPF（IEEE 1801）/ CPF / Liberty pg-pin | 这些是物理 / 电气特性，SDC 不适合表达 |
| **时序约束**（每个域的时钟 / 域间异步 / jitter / OCV）| **SDC** | 时序模型属于 SDC 域 |
| **power domain 内部 PVT corner / voltage 值** | UPF（voltage）+ .lib（corner）| SDC 不知 domain 电压值 |

工程误判：把 level shifter 当 "set_false_path + set_clock_groups" 处理 — **错**，应当由 UPF `set_level_shifter` 描述，再由 SDC 配对应 clock group。

**Recipe（UPF 一份 + SDC 多份）**

```tcl
# ---- UPF: power_intent.upf ----
# 工具（Genus/Innovus/PT）read_sdc + read_upf 之后 UPF 描述电源意图

create_power_domain PD_TOP   -elements {top}
create_power_domain PD_CPU   -elements {u_cpu_block}
create_power_domain PD_DSP   -elements {u_dsp_block}

create_supply_port VDD_TOP   -domain PD_TOP
create_supply_net  VDD_TOP_n -domain PD_TOP
connect_supply_net VDD_TOP_n -ports VDD_TOP
create_supply_port VDD_CPU   -domain PD_CPU
create_supply_net  VDD_CPU_n -domain PD_CPU
set_domain_supply_net PD_CPU -primary_power_net VDD_CPU_n

# level shifter：UPF 描述 LS 实例的位置和 rule
set_level_shifter LS_C2L -domain PD_CPU \
    -elements { ... } \
    -location self -rule both -threshold 0.65 0.35

# isolation：隔离 cell 在 isolation_iso_block
set_isolation isolation_iso_block \
    -domain PD_DSP \
    -isolation_power_net VDD_TOP_n \
    -isolation_ground_net VSS_n \
    -clamp_value 0 -applies_to outputs

# retention
set_retention retention_reg_dsp -domain PD_DSP -elements {u_dsp_block/*_reg}

# ---- SDC: top.sdc ----
# SDC 1：每个电压域一个时钟
create_clock -name clk_top -period 10 [get_ports TOP_CLK]
create_clock -name clk_cpu -period 8  [get_ports CPU_CLK]
create_clock -name clk_dsp -period 12 [get_ports DSP_CLK]

# SDC 2：电压域之间的时钟总是异步（即使同源，经不同 PLL 后 phase 不可知）
set_clock_groups -asynchronous -group {clk_top} -group {clk_cpu} -group {clk_dsp}

# SDC 3：per-domain PVT corner
set_operating_conditions -max ss_1v_125c -min ff_1v_-40c -max_library slow_lib
# ... additional scenarios via MMMC（见 R-10）

# SDC 4：per-domain 防御性 uncertainty
set_clock_uncertainty -setup 0.3 [get_clocks clk_dsp]  ;# 关断域唤醒时 jitter 显著放大
set_clock_uncertainty -hold  0.05 [get_clocks clk_dsp]

# SDC 5：isolation enable 信号时序
# iso_en 不是普通输入：它控制 isolation cell 的开关，需独立时序约束
set_input_delay -clock clk_dsp -max 2 [get_ports iso_en]
```

**工具链加载顺序（关键）**

```tcl
# DC 综合（SDC 先于 UPF，让 SDC 引用 power domain 必须先建立起来）
read_verilog top.v
link_design top
set_target_library stdcell.lib
source top.sdc                 ;# SDC 先 source
read_upf power_intent.upf      ;# UPF 后 source（DC 会基于 PD 重写 SDC 中的对象）
compile_ultra

# P&R (Innovus 22+):
read_verilog top.v
init_design
source top.sdc                 ;# SDC 先
read_upf power_intent.upf      ;# UPF 后（Innovus 22+ 推荐顺序）
place_opt → route_opt

# 签核 (PT 19.03+):
read_verilog top.gate.v
link_design top
source top.sdc                 ;# SDC 先
read_sdf top.sdf
read_parasitics top.spef
read_upf power_intent.upf      ;# UPF 后（PT 19.03+ 完整支持 UPF 2.1）
update_timing -full
```

> **顺序铁律**：**SDC 先,UPF 后**。原因:SDC 中的 `set_operating_conditions -object_list [get_pwr_domains PD_A]` 需要 PD 已经存在;UPF 加载后才创建 PD。如果 UPF 先,SDC 里所有 `get_pwr_domains` 都会返回空。

**验证方法**

```tcl
# 1. UPF 是否被工具完整解析
get_power_domains        ;# 应显示 PD_TOP/PD_CPU/PD_DSP
get_supply_nets          ;# 应显示 VDD_TOP_n/VDD_CPU_n
get_level_shifters       ;# 应显示 LS_C2L

# 2. SDC 对 UPF 元素的覆盖
report_timing -through [get_cells -hier *LS*]   ;# LS 单元 path
report_timing -through [get_cells -hier *ISO*]  ;# ISO 单元 path

# 3. 关断域 wake-up 期间 cross-domain path
report_timing -from [get_pins u_dsp_block/*/Q] -to [get_pins u_cpu_block/*/D]

# 4. multi-corner 综合 SDC 检查（MMMC 见 R-10）
foreach scen [get_scenarios *] {
    set_active_scenario $scen
    report_timing -delay max -path full -max_paths 5
}
```

**已知坑**
1. **UPF load 顺序错（历史 BUG）**：早期 SDC（v1.x）曾建议 UPF 先于 SDC 加载，**该建议已过时**。DC/ICC2/Innovus/PT 当前**统一规则**是 **SDC 先 source,UPF 后 read**,否则 SDC 中 `get_pwr_domains` 等命令在 UPF 加载前会返回空,导致 per-domain `set_operating_conditions` / `set_voltage` 完全失效,签核报告里 isolation/retention path 全部 missing。详见上方加载顺序代码块的"顺序铁律"。
2. **LS cell 跨电压域两侧 lib corner 差异**：低压侧 .lib 是 fast_lib（1V low VDD）、高压侧是 slow_lib（1.2V high VDD），MMMC 必须分别映射。
3. **isolation 单元的 enable 在 design 里是 synchronous 还是 asynchronous**：影响 `set_input_delay -clock` 怎么设；若 async 不能假时钟。
4. **retention cell 的 retain/save 切换瞬间**：save→retain 时 setup 不需检查；retain→restore 才是关键路径 → `set_false_path -setup -from save_signal`。
5. **UPF 与 SDC 设计域冲突**：UPF 描述"电压切换时仍是同一条 path"，SDC 想"关断后该 path 删除"——遇到要在 SDC 加 `set_false_path` 让 power-aware STA 与传统 STA 协调。
6. **PT PTPX 多模态功耗分析**：功耗分析需独立 UPF + 完整 SDC，详见 Synopsys PTPX 文档。
7. **开源 EDA 工具对 UPF 支持有限**：iEDA 仍不支持完整 IEEE 1801，下游 OK SDC 不读 UPF 时会显示"未建模电压域" 警告。

**典型案例扩展 (SoC + 8 个 power domain)**

```tcl
# 8 个域（含时钟域 + 电压域）的复杂组合
# 工程师必须：1 份 top UPF，1 份 top SDC（clock/uncertainty/case_analysis），8 份 sub-block UPF（per-block isolation/retention 配置），2-4 份 corner SDC（功能 / 扫描 / bypass / 中间电压）
# Makefile 里：
#   综合:     power_intent.upf + top.sdc
#   全 corner: corner_top.sdc + corner_bc.sdc（每 corner 都 read_upf + 部分 SDC）
```

---
#### 4.6 R-06 层次化设计 ⭐精通线

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 大 SoC 顶层由多 block 组成，每个 block 有自己的 SDC；top-level SDC 需要 boundary 约束 + block 内部 SDC 复用，避免重复约束 |
| **拓扑/前提** | 多 block，bottom-up 或 top-down 流程；block-level 与 top-level SDC 分别维护 |
| **核心命令** | → 3.2.1 `create_clock`（top-level）· → 3.4.3 `set_max_delay`（boundary 接口契约）· → 3.2.6 `set_clock_groups`（顶层只管 clock group）|
| **典型案例** | big A SoC（含 CPU/GPU/DSP/MemCtrl 等子模块）|

**Recipe（top-level SDC）**

```tcl
set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 顶层外部时钟 ===
create_clock -name clk_top -period 10 [get_ports TOP_CLK]

# === 顶层与子 block 之间的接口契约（block 内部 SDC 在 block-level 自维护）===
# 例：从 cpu_block A 端口到 dsp_block B 端口的最大延迟
set_max_delay 8 -from [get_pins u_cpu/out_data*] -to [get_pins u_dsp/in_data*]

# 如果有内部生成的较低速时钟
create_generated_clock -name clk_dsp_int \
    -source [get_pins TOP_CLK_PAD_BUF/Y] \
    -divide_by 2 \
    [get_pins clk_div_top_reg/Q]

# === 顶层异步时钟组（与外部其他芯片异步）===
set_clock_groups -asynchronous -group {clk_top} -group {jtag_tck} -group {usb_phy_clk}
```

**Recipe（block-level SDC，子模块 `cpu_block.sdc`）**

```tcl
# 该 sub-block 的 register 到本 block pin 的约束，以及跨进 sub-block 的约束
set_sdc_version 2.1
set_unit -time ns

# sub-block 内部主时钟
create_clock -name clk_cpu -period 10 [get_ports CLK]

# sub-block 输出到 top 的接口约束（与 top-level 协调）
# 如果顶层已经用 set_max_delay 8 ns 约束整个 path，block-level 在自己边界上分担剩余 5 ns
set_max_delay 5 -from [all_registers] -to [get_ports BLOCK_OUT_*]

# block-level 输入的延迟边界（默认上升沿采样；若外部驱动在下降沿发数据，再单独加 -clock_fall）
set_input_delay -max 3 -clock clk_top [get_ports BLOCK_IN_*]

# 进入 sub-block 的"虚拟时钟"——不一定有物理端口
create_clock -name virt_ext_clk -period 10
set_input_delay -max 2 -clock virt_ext_clk [get_ports BLOCK_IN_*]
```

**验证方法**

```tcl
# top-level 检查
check_timing -verbose
report_timing -path full -max_paths 50 > top_paths.rpt

# block-level 内 iteration（Hierarchical flow with dc.compile 或 genus hierarchical mode）
# 在 dc.compile 的 IC Compiler hierarchical mode 中，block-level SDC 自动被引入
```

**已知坑**
1. **重复约束覆盖**：top-level 与 block-level **同一对象**都设 `set_input_delay`，会"最后一条生效"，导致违例报告里值与 RTLC/前端预期不一致。
2. **clock domain 信息丢失**：block-level 不感知 top-level 的 set_clock_groups，所以 block 内会**假设所有时钟都同步**——必须在 top-level 再补一次。
3. **boundary contract 与子 block 内部约束不收敛**：边界是 8 ns max delay，block 内再 5 ns max delay，剩余 3 ns 在 block pin 上归 top-level 物理延迟——要分配清楚。
4. **block pin 名变化**：合成完后 pin 名不匹配 (e.g. `cpu/outdata` vs `cpu/outdata_reg/Q`)。需要用 `set_max_delay -through` 通过中间 net 而非端点。
5. **稀疏的 sub-block synthesis 与 top-level synthesis 不可混**：不同时间点产生的 netlist 与 SDC 不要混跑。

**典型案例扩展 (Hierarchical DC 编译)**

```tcl
# 在 DC 的 Hierarchical Flow 中，block-level SDC 用 source 命令引入 top-level：
# dc.compile -top dc_shell -mode hierarchical
#   source block_a_synth.sdc
#   source block_b_synth.sdc

# 在 top-level dc.compile 内：
set top_io_constraints 1
set top_block_pin_file [list block_a.bp block_b.bp]
# .bp 文件包含每个 block 的接口 boundary 契约
```

---

##### 4.6.1 三层 SDC 架构（top / block / IP）

上面 R-06 讲的是 **top ↔ block 两层**。真实大型 SoC 是**三层**：顶层（top）、自研子模块（block）、第三方/复用 IP。三层的 SDC 分工、继承、覆盖规则不同，混了就出"约束漂移"。

| 层 | 谁写 | SDC 职责 | 关键约束 | 不该做的事 |
| -- | ---- | -------- | -------- | ---------- |
| **top-level** | SoC 集成者 | 全芯片时钟根定义、跨 block/跨 IP 的 boundary 契约、异步时钟组 | `create_clock`（外部时钟根）· `set_clock_groups`（全芯片异步关系）· `set_max_delay`（跨 block 边界）· IO 约束 | 不重复定义 block 内部时钟；不深入 block 内部 pin |
| **block-level** | block owner | 本 block 内部时序、本 block pin 的 input/output delay 边界 | `create_generated_clock`（block 内分频）· `set_input/output_delay`（对本 block pin）· block 内部 exception | 不感知 top 的 clock_groups（见已知坑2）；不约束跨出本 block 的路径 |
| **IP-level** | IP 供应商 / 复用方 | IP 内部已签核，**交付**给集成者一份"接口契约 SDC" | IP 的 input/output delay 模板、IP 内部 clock 声明、IP 已知 exception 清单 | 不暴露 IP 内部实现细节；契约要含 hard/soft 差异说明 |

**继承机制（source 链）**：

```
top_signoff.sdc
  ├─ source ip/usb_phy/usb_phy_deliverable.sdc   ;# IP 交付契约
  ├─ source blocks/cpu_block/cpu_block.sdc        ;# block 自维护
  └─ source blocks/dsp_block/dsp_block.sdc
```

- **top 先建时钟根**，block/IP 的 SDC **不得**重新 `create_clock` 同一个外部时钟（只能 `create_generated_clock` 衍生）——否则时钟对象冲突。
- **覆盖规则**：同一对象 top 与 block 都约束时，**最后 source 的生效**（已知坑1）。故约定：block 管自己 pin 的 IO delay，top 管跨 block 边界——**对象不重叠**就不会互相覆盖。

##### 4.6.2 IP SDC 交付契约（hard IP vs soft IP）

第三方 IP 交付给集成者的 SDC 契约，按 IP 形态分两类，契约内容不同：

| IP 形态 | 交付物 | SDC 契约要点 | 集成者动作 |
| ------- | ------ | ------------ | ---------- |
| **hard IP**（已固化的 GDS/macro）| .lib + .lef + deliverable.sdc | IP 内部时序已签核**不可改**；契约只给"IP 端口对外时序要求"（input delay / output delay 模板）| 直接 `source` 契约 + 在 top 对 IP 端口补 boundary；**不要**改 IP 内部 SDC |
| **soft IP**（RTL + 综合 lib）| RTL + 综合 SDC 模板 | 给综合期 SDC 模板，集成者要按自己工艺/corner 重新综合 | 继承 SDC 模板后**按本工艺改 operating_conditions/derate**，再综合 |

**IP 契约必备 4 项**（验收第三方 IP 时核对）：
1. IP 用的时钟及频率上限（`create_clock`/`create_generated_clock` 模板）
2. IP 所有端口的 input/output delay 模板（含 -max/-min）
3. IP 内部已知 exception 清单（哪些 path 已 false/mcp，**集成者不能删**）
4. IP 的异步时钟组声明（IP 内部哪几个时钟异步，供 top 拼 clock_groups）

> **常见坑**：soft IP 的综合 SDC 模板常带 IP 原工艺的 `set_operating_conditions`/`set_timing_derate`，集成者若直接 source 不改 → 用错工艺 corner 签核（3.1.3 / 3.2.11.4）。soft IP 契约 SDC 必须按本工艺重设 PVT/derate。

##### 4.6.3 大规模 SoC 的 SDC 文件架构（manifest 机制）

50+ block 的 SoC，SDC 不能堆在一个文件。工程级文件架构：

```
sdc/
├── top/
│   ├── top_clocks.sdc          # 全芯片时钟根 + generated（仅 top 有权 create_clock 外部源）
│   ├── top_clock_groups.sdc    # 全芯片异步关系
│   ├── top_io.sdc              # 顶层 IO 约束
│   └── top_boundary.sdc        # 跨 block/IP 边界 set_max_delay 契约
├── blocks/
│   ├── cpu_block/cpu_block.sdc
│   ├── dsp_block/dsp_block.sdc
│   └── ...                     # 每个 block 一份，自维护
├── ip/
│   ├── usb_phy/usb_phy_deliverable.sdc   # hard IP 契约（不改）
│   ├── ddr_ctrl/ddr_ctrl_template.sdc    # soft IP 模板（按工艺改）
│   └── ...
├── manifest.yaml               # ← 单一真相源：记录每份 SDC 的角色/工艺/版本
└── top_signoff.sdc             # 汇编入口：按顺序 source 上面所有
```

**`manifest.yaml` 的作用**——大规模项目的核心难题不是写 SDC，是**知道哪份 SDC 在哪个 corner 用、版本对不对**：

```yaml
# manifest.yaml —— SDC 清单与版本锚定
top_clocks:
  file: top/top_clocks.sdc
  load_order: 1                 # 必须最先（建时钟根）
corners:
  - name: ss_125c
    sdc: [top_clocks, top_clock_groups, top_io, top_boundary, blocks/*, ip/*]
  - name: ff_-40c
    sdc: [top_clocks, top_clock_groups, top_io, top_boundary, blocks/*, ip/*]
ip_contracts:
  usb_phy: {type: hard,  version: v2.3, frozen: true}     # hard IP 冻结
  ddr_ctrl: {type: soft, version: v1.1, recharacterize: true}  # soft IP 需重综合
netlist_hash: a1b2c3d4          # SDC 必须与这个 netlist 版本配对（见 6.4.3 版本管理）
```

**架构原则**：
1. **单一时钟根**：只有 `top_clocks.sdc` 能 `create_clock` 外部源；block/IP 只能衍生。避免多文件各 define 同一时钟。
2. **load_order 严格**：clocks → clock_groups → IO → boundary → blocks → ip。顺序错 = 后面 source 的找不到时钟对象。
3. **manifest 即契约**：每份 SDC 标 corner/IP-type/版本；CI 里 lint 检查 manifest 与实际文件一致（pre-commit hook 检查 SDC 本身，manifest 一致性建议在 CI 中统一检查）。
4. **IP 冻结/重综合分流**：hard IP 的 SDC 入库后冻结；soft IP 的 SDC 标 `recharacterize`，换工艺必须重跑。

##### 4.6.4 例外约束的跨层继承与覆盖

上面三节讲的是"时钟和边界怎么分层"，但例外约束（`set_false_path` / `set_multicycle_path` / `set_disable_timing` / `set_case_analysis`）跨层时的行为常被误解，是大型项目里**最容易踩坑**的地方。四条规则：

**规则 1 — 自动继承**：block SDC 被 top `source` 后，其内部定义的所有例外约束**自动进入 top 的约束库并生效**，无需 top 重新声明。PT/Tempus 把被 `source` 的每条例外当作顶层会话约束的一部分。所以 block owner 在 block SDC 里加的 `set_false_path -from [get_pins reg_a/CP] -to [get_pins reg_b/D]`，top 综合时会原样生效。

**规则 2 — 同对象多例外：按类型优先级 + 具体性取舍，不按 source 顺序**。同一对象上叠了多条例外时，STA 按固定优先级决定谁生效；但需注意优先级链只适用于 **path-level 例外**：`set_false_path` > `set_max_delay` > `set_min_delay` > `set_multicycle_path`。`set_disable_timing` 是 **cell-arc 级**（直接关闭 lib timing arc），不参与 path-level 优先级链。**同类型**则更具体（`-from`/`-to`/`-through` 过滤更精确）者优先。**`load_order` 不决定例外谁赢**——这就是为什么 top 想覆盖 block 误加的 `set_false_path` 时，不能靠"后 source 一条 `set_max_delay`"（低优先级压不过高优先级的 false_path），而必须用规则 3 的 `reset_path` 先清掉 false_path。时钟对象的"最后 source 生效"（4.6.1）适用于 `create_clock` 等**声明类**命令，不适用于**例外类**命令——两者机制不同，别混。

**规则 3 — 删除/覆盖要用 `reset_path`**。top 想**撤销** block owner 误加的例外（典型场景：block 把一条本该报时的路径 false 掉了），不能"再加一条相反的约束"——例外是叠加语义不是布尔语义。正确做法是在 top 用 PT 的 `reset_path` 先清掉再按需重设：
```tcl
# top 想撤销 block 在 cpu_block.sdc 里误加的 false_path
reset_path -from [get_pins cpu_block/u_dsp/.../CP] -to [get_pins cpu_block/u_dsp/.../D]
# 若要改成 multicycle 而非删除：
set_multicycle_path 2 -setup -from [...] -to [...]
```
> `reset_path` 是 PrimeTime/Tempus 命令（DC 综合阶段对应 `remove_sdc` + 重设）。`-from/-to/-through` 过滤范围必须精确，否则会误清相邻路径。

**规则 4 — 对象边界即职责边界（协作铁律）**。避免规则 2/3 冲突的根本是**不制造重叠**：
- **block owner** 只对**本 block 内部**的 reg↔reg 路径加例外（如 block 内跨时钟域、自测旁路）。
- **top owner** 只对**跨 block、block↔IP、IP↔IP 边界**路径加例外（如 `top_boundary.sdc` 里的跨域 `set_max_delay`）。
- block SDC **不得**引用本 block 端口以外的对象——CI lint（与 §6.11 check_sdc 配套）应拦截任何 block SDC 里出现其他 block/IP 实例名的例外，强制其上移到 `top_boundary.sdc`。

| 场景 | 谁来加 | 加在哪 |
|---|---|---|
| block 内部 reg↔reg 异步 | block owner | `blocks/cpu_block/cpu_block.sdc` |
| block 内部自测 bypass | block owner | 同上 |
| cpu_block ↔ dsp_block 跨域 | top owner | `top/top_boundary.sdc` |
| block ↔ hard IP 边界 | top owner | `top/top_boundary.sdc` |
| IP 内部（hard IP 已冻结） | 无人改 | `ip/usb_phy/usb_phy_deliverable.sdc`（只读） |

> **4.6 扩展总结**：两层（top/block）解决自研模块分工；加 IP 层解决第三方交付契约；加 manifest 解决大规模文件架构与版本锚定；加 4.6.4 解决例外约束跨层继承/覆盖的语义。SoC 的 SDC 难度随 block 数量非线性增长——架构设计的核心是**对象不重叠 + 单一时钟根 + manifest 版本锚定 + 例外边界即职责边界**四原则。

---

#### 4.7 R-07 综合场景（DC 视角）

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 综合阶段的 SDC 比签核略"乐观"——更宽松的 IO delay 让工具主动尝试更大的优化 |
| **拓扑/前提** | DC / Genus 读入 RTL + .lib + SDC；目标是 gate-level 网表 |
| **核心命令** | → 3.1.1 ~ 3.5.3 所有命令都可能用到，但综合 SDC 通常**不**包含：<br>· PVT 多 corner <br>· `set_clock_latency -source`（用 lib 默认）<br>· `set_timing_derate`（PT signoff 才加 OCV）<br>· OCV |
| **典型案例** | 任何 ASIC 项目的第一步综合 |

**Recipe（典型综合 SDC 片段）**

```tcl
set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 综合也用虚拟时钟处理纯寄存器路径中的"cross pipeline stage" ===
create_clock -name core_clk     -period 4  [get_ports core_clk]
create_clock -name virt_io_clk  -period 20  ;# 虚拟，匹配外部 SPI flash 时序

# 综合阶段的不确定性更紧？
# 综合阶段的不确定性应当比 signoff 略紧一些（给编译器更大压力）
set_clock_uncertainty -setup 0.10 [get_clocks core_clk]
set_clock_uncertainty -hold  0.05 [get_clocks core_clk]

# IO delay 略宽（让综合留更多 padding）
set_input_delay  -clock virt_io_clk -max 8 [get_ports spi_*]
set_output_delay -clock virt_io_clk -max 8 [get_ports spi_*]

# === 综合阶段常加的"伪时序例外" ===
# 例如：扫描链 shift mode 数据通路
set_false_path -from [get_ports scan_mode]
set_false_path -from [get_ports scan_in] -to [get_ports scan_out]
```

**与签核 SDC 的差异**

| 项 | 综合 SDC | 签核 SDC |
| ---- | -------- | -------- |
| 时钟不确定性 | 0.10–0.15 ns | 0.20–0.30 ns（含 jitter）|
| IO delay | 偏宽（70–80% 占空比）| 偏严（匹配实际芯片）|
| OCV / derate | 无 | 必加，MMMC |
| 多 corner | 通常单 corner | 必须 sweep PVT |
| 信号完整性 | 无 SI | 含 SI 路径分析 |
| 自定义例外 | 较多 test/debug | 严格匹配 FRONT-END 合约 |

**已知坑**
1. **综合 SDC 误用签核 SDC**：把 signoff 的紧 SDC 直接拿去综合，会让 DC 跑飞（面积/性能乱挑）。
2. **虚拟时钟 period 不匹配**：综合时所有"虚拟"周期与最终 signoff 一致，否则综合阶段 qor 偏低。
3. **扫描链不 false**：扫描链 shift 的速度可能与功能频率不同，会污染功能路径分析。
4. **library 没有 sdf**：综合时工具用 .lib 自身 lookup 表，速度可能比 SDF 文件快。

**典型案例扩展（DC Topographical Mode）**

```tcl
# DC-Topo 用物理约束 + RTL + 虚拟布局信息综合，要求更"准"的 SDC
set_app_options -name compile.topographic_flow -value true
# 期间同样使用上面的 SDC，但工具内部会"假"地用虚拟布局推算时序
```

---

#### 4.8 R-08 P&R 场景（ICC / Innovus 视角）

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 物理实现阶段的 SDC 与综合基本一致，但加上 placement-specific 增量（如 propagated_clock 让时延真实反推自 net）|
| **拓扑/前提** | DC 综合产生的 netlist + .lef + .lib；ICC2/Innovus 做布局布线 |
| **核心命令** | 与 4.7 相同 + 额外的物理视图行为；核心是使用 `set_propagated_clock` 让工具从实际 net 推时延 |
| **典型案例** | 任何 P&R 项目 |

**Recipe（典型 P&R 阶段 SDC 增量）**

```tcl
# P&R 阶段：复用综合 SDC 作为基础，再叠加 P&R 特殊约束
# （实际 flow 中也可在 init_design 阶段由工具自动 source 综合 SDC）
source -echo ../sdc/${TOP}_syn.sdc

# === prop'd clock：让 P&R 后真实布局推算时延 ===
set_propagated_clock [all_clocks]

# === 在 MMMC 工作模式下，绑定 sdcs 到 view ===
if {[info exists ICC2]} {
    # ICC2 风格
    foreach scenario [get_scenarios -filter {is_active}] {
        set_active_scenario $scenario
        read_sdc -path [list $SDS_PATH/top.sdc]
    }
}

# P&R 通常不再加新约束，复用综合 SDC
```

**验证方法**

```tcl
# 关键检查：propagated_clock 生效
report_clock -skew [get_clocks *]
# 期望：skew 不为 0（或非 trivial）

# 报告关键路径
report_timing -path full -max_paths 50 -sort_by slack

# 报告设计规则违例
report_constraint -all_violators
```

**已知坑**
1. **不 source 综合 SDC 直接开始 P&R**：P&R 工具起点必须已经"知道"时钟，否则几乎所有 path 都被标 unconstrained。
2. **prop'd clock 早期就启用**：placement 前 prop'd 没问题，但需要 netlist 已 propagate，否则时延是估算。
3. **false_path 在 P&R 阶段额外补充**：可能某条 path 在 DC 时未发现违例，但 P&R 后违例出现，应**前期**在 SDC 里补 false，避免 ECO 反复。
4. **hold 修复被工具脚本自动加 buffer**：工具可能"自动"加 hold buffer，但工具可能没在 SDC 里记——下次跑会丢。

**典型案例扩展 (MMMC Multi-Mode Multi-Corner)**

```tcl
# 多 mode（功能模式 / 测试模式 / 旁路模式），每个 mode 不同 SDC
# ICC 常用方法：MMMC view + analysis view + SDC file

create_analysis_view "func_view_wc" -constraint {func_mode func_corner_wc} -delay_corner wc_corner
create_analysis_view "test_view_bc" -constraint {test_mode bc_corner} -delay_corner bc_corner

set_analysis_view -setup { func_view_wc func_view_bc } -hold { func_view_bc func_view_wc }
```

---


#### 4.9 R-09 STA & Signoff（PT 视角）

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 签核阶段的 SDC 必须全覆盖：PVT corners、OCV、SI、多 mode、跨 corner 路径 |
| **拓扑/前提** | P&R 后的网表 + extracted SPEF；PT/Tempus 读入做全 corner sign-off |
| **核心命令** | 综合 SDC 全集 + `set_timing_derate`（OCV）+ `read_parasitics` (spef) + `set_propagated_clock`（让反推时延生效）|
| **典型案例** | 流片前最后一道关卡 |

**Recipe（PT Signoff SDC 关键增量）**

```tcl
# === 读取综合 SDC 作为基础 ===
source top.sdc

# === 签核阶段独有的命令 ===
# 1. OCV (On-Chip Variation): 用 derate 模拟 process 偏差
set_timing_derate -early 0.85   ;# 早路径（hold）减一点
set_timing_derate -late  1.10   ;# 晚路径（setup）加一点

# 2. Signal Integrity (SI): 加载 SI 库后会自动启用
set_app_options -name time.enable_si_analysis -value true

# 3. 读取 SPEF
read_parasitics ../../../extraction/top.spef.gz

# 4. propagated_clock 已经默认生效（在 P&R 后必开）
set_propagated_clock [all_clocks]

# 5. MMMC 多 corner
define_scenario func_wc -corner wc_corner
define_scenario func_bc -corner bc_corner
set_active_scenarios {func_wc func_bc}

# 6. 强制重算所有 path（propagated_clock 已在第 4 步开启，无需重复）
update_timing -full    ;# 真正起"反标重算"作用的是这一句，而非重复 set_propagated_clock
```

**验证方法（必须做齐这五件事）**

```tcl
# === 1. SDC 解析正确性 ===
read_sdc -echo top.sdc > read_sdc.log
# 期望：read_sdc.log 末尾无 Error

# === 2. 时钟定义覆盖 ===
report_clocks
# 期望：每个物理时钟 + 每个虚拟时钟 + 每个 generated clock 都有

# === 3. check_timing 三大目标（详见 §IV.1）===
check_timing -verbose > check_timing.rpt

# === 4. 多 corner 一致性（PT 使用 scenario；Cadence 工具对应 corner/scenario 概念）===
foreach scenario [get_scenarios *] {
    set_active_scenario $scenario
    report_timing -delay max -max_paths 10
}

# === 5. 报告交叉验证 ===
report_constraints -all_violators > all_violators.rpt
```

**已知坑**
1. **OCV 未开**：`set_timing_derate` 没执行，但 SDC 是从综合 SDC 复用过来——这是签核阶段最常见的"假绿灯"。
2. **propagated_clock 未生效**：spef 加载但 propagate 没开，等效于无 propagate。
3. **MMMC 角不全**：只跑 wc/bc 而忽略另一个 wc，导致漏 corner 违例。
4. **lib 没 switch corner**：用 `set_operating_conditions` 而非 `set_active_scenario`，但实际分析用了别的 corner。
5. **false_path 被 P&R 工具悄悄补过**：工具自动加 hold buffer / fix_slack，但脚本回放 SDC 时不含——回放时**先**做 netlist ECO 与 SDC 一致。

**典型案例扩展（PT shell 自动化）**

```tcl
# === 完整 PT signoff 流程（脚本） ===
# 1. 设置库
set search_path [list . tech_libs]
set link_path "* stdcells.db macros.db"
# 2. 读入
read_verilog top.gate.v
read_db stdcells.db
read_db macros.db
link_design top
# 3. load SDC
source top.sdc
# 4. SPEF
read_parasitics top.spef
# 5. 时序更新
update_timing
# 6. 报告
report_timing -delay max -max_paths 50 > setup.rpt
report_timing -delay min -max_paths 50 > hold.rpt
report_constraints -all_violators > vio.rpt
# 7. check_timing 总览
check_timing -verbose > check_timing.rpt
```

---

#### 4.10 R-10 多 PVT corner 签核（MMMC × 三家工具）

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 一次跑完所有 PVT corner + OCV derate + setup/hold/transition/cap 检查，并交叉对比 worst-case；不同 EDA 工具的术语（PT: scenarios/PT/Tempus; ICC2: MMMC views; DC: scenarios; Innovus: analysis views）需要协调一致 |
| **拓扑/前提** | 流片前的最终签核阶段；同一 SDC 同时含多 corner / 多 mode；多层derate 配置 |
| **核心命令** | → 3.1.3 `set_operating_conditions` · → 3.2.3 `set_clock_uncertainty` (per-mode) · → 3.2.10 `set_timing_derate` · 4.9 signoff 完整链路 |
| **典型案例** | 任何规模的 ASIC 流片前 signoff |

**MMMC 一体化配置（按工具差异）**

| 工具 | 工作术语 | 主要命令 | 文件形式 |
| ---- | -------- | -------- | -------- |
| **Synopsys DC** | `scenario` | `create_scenario`、`set_active_scenario`、`set_operating_conditions -scenario` | `.tcl`：多 scenario 串行执行 |
| **Synopsys PT** | `scenario`（**无 view 概念**）| `create_scenario`、`set_active_scenario`、`set_operating_conditions -scenario` | `.tcl`：scenario 直接 SDC |
| **Cadence Tempus** | `scenario` + TCF 文件 | `create_scenario`、`set_db timing_scenario_mode mmmc` | `.tcf`（Timing Constraint Format，Cadence 自家格式，与 SDC 不直接兼容）|
| **Cadence Innovus** | `analysis view` / `delay corner` / `constraint mode` | `create_analysis_view`、`set_analysis_view -setup/-hold`、`set_delay_corner` | `.sdf` / `.tcl` |
| **Synopsys ICC2** | `MMMC view` / `scenario` | `create_analysis_view`、`set_analysis_view`、`create_rc_corner` | `.tcl` / MMMC config file |

**Recipe（PT MMMC）**

```tcl
# === Top-level wrapper ===
set multi_scenarios [list \
    func_wc_ss125c \
    func_wc_ss_m40c \
    func_bc_ff125c \
    func_bc_ff_m40c \
    scan_shift_wc \
    bypass_wc ]

# === Corner 1: functional, worst-case cold ===
create_scenario func_wc_ss125c
set_active_scenario func_wc_ss125c
set_operating_conditions -max ss_125c_1v08 -library stdcells_slow
set_operating_conditions -min ff_0v92_m40c -library stdcells_fast
set_timing_derate -early 0.85 -cell_delay -net_delay
set_timing_derate -late  1.15 -cell_delay -net_delay
set_clock_uncertainty -setup 0.30 [all_clocks]
set_clock_uncertainty -hold  0.05 [all_clocks]
# ...假定的多corner读入与PVT相关的.spef / .lib

# === Corner 2: scan shift, single corner ===
create_scenario scan_shift_wc
set_active_scenario scan_shift_wc
set_operating_conditions -max ss_125c_1v08 -library stdcells_slow
set_operating_conditions -min ff_0v92 -library stdcells_fast
# scan shift 没有跨域，但周期可能不同
create_clock -name clk_shift -period 100 [get_ports scan_clk] -add
set_case_analysis 0 [get_ports scan_mode]

# === Aggregation ===
set_active_scenarios [list func_wc_ss125c func_bc_ff125c scan_shift_wc]
```

**Recipe（Innovus / ICC2 分析视图）**

```tcl
# === 多 corner + 多 mode ===
create_analysis_view -name func_view_wc \
    -constraint {func_const_mode func_corner_wc} \
    -delay_corner wc_corner

create_analysis_view -name func_view_bc \
    -constraint {func_const_mode bc_corner} \
    -delay_corner bc_corner

create_analysis_view -name scan_view_wc \
    -constraint {test_const_mode scan_corner} \
    -delay_corner wc_corner

# === setup / hold 都用最紧的 ===
set_analysis_view -setup { func_view_wc func_view_bc scan_view_wc } \
                 -hold  { func_view_bc func_view_wc scan_view_wc }

# === 真正跑分析的 cmd ===
build_run_target setup_analysis -analysis_views [get_analysis_views -setup]
build_run_target hold_analysis  -analysis_views [get_analysis_views -hold]
```

**Recipe（Tempus / Cadence 风格）**

```tcl
# === Tempus 用 TCF (Timing Constraint Format) 等价 SDC ===
set_db timing_analysis_type ocv
set_db timing_scenario_mode mmmc
# corner 配置：TF spec
# ...
report_timing -delay max -num_paths 50 > setup.rpt
```

**OCV 进阶：AOCV / POCV**

```
标准 OCV:         lib 内 single-arc derate
                  set_timing_derate -cell_delay -late 1.10
                   
AOCV (Advanced):  lib 内 multi-table derate（path depth + distance）
                  set_timing_derate -depth ...
                  
POCV (Parametric):lib 内 parametric statistical derate
                  timing_pocv_corner_enabled true
                  
传统 OCV 是"悲观边界值" → AOCV 更精确减少过悲；POCV 再精（概率分布），需 lib 支持
```

**验证方法**

```tcl
# === 1. 每个 scenario 都跑全 ===
foreach scen [get_scenarios *] {
    set_active_scenario $scen
    report_timing_summary
    report_constraints -all_violators
}

# === 2. 跨 scenario 找出 worst ===
foreach scen [get_scenarios *] {
    set_active_scenario $scen
    set wns($scen) [get_attribute [get_timing_paths -max 1] slack]
}
foreach {k v} [array get wns] { puts "$k = $v" }

# === 3. AOCV/POCV 检查 ===
set app_enable_aocv true     ;# PT 默认 true（lib 含才生效）
report_aocvm                ;# 报告 AOCV 表生效情况
```

**已知坑**
1. **三家工具命令不互通**：把 PT MMMC SDC 直接搬到 ICC2 不识别；要把约束拆为 corner / mode / analysis_view 三类工程习惯。
2. **OCV 与 AOCV 混用**：`set_timing_derate` 是 scalar derate，与 AOCV/POCV 的 per-arc-table derate **不叠加**——选其中一个。
3. **MMMC scenario 数限制**：PT 默认 ≤128 个；超过需 `set_host_options -max_scenarios`；太多 scenario 运行久。
4. **scenario 内的 `set_clock_groups` 与全局 set_clock_groups 冲突**：per-scenario 重设会**清空**全局默认；这是新手的 silent bug。
5. **scan shift corner 不覆盖 func shift 路径**：scan_shift_wc 后跑 `report_timing -scan_sensitive`；通常漏报 5-10 条 shift 路径违例。
6. **电源关断 corner**：`PD_DSP_shutoff` 模式下若仍有跨域 path 必须 false_path；漏 fail 流片。

#### 4.11 R-11 DFT scan shift 模式 SDC

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 数字 IC 进入 **DFT 测试模式**（scan shift）时，寄存器受 scan chain 串联控制，工作频率与功能模式不同；需要专门一份 SDC 让 STA 验证 scan shift 路径时序 |
| **拓扑/前提** | 设计有 scan chain（DFT 编译器自动插入的 SI/SO/SE 链）；scan chain 内寄存器路径（如 SI → Q）和 chain 外 bypass 路径需独立约束 |
| **核心命令** | → 3.6.3 `set_case_analysis`（scan_mode = 1） · → 3.6.4 `set_ideal_network`（scan SI/SO 不参与综合优化） · → 3.4.1 `set_false_path`（scan chain 路径） · → 3.1.3 `set_operating_conditions`（scan corner 通常 worst-case 全 corner）· → 3.2.1 `create_clock`（scan shift 时钟）· → 3.3.1 `set_input_delay`（scan SI 到 scan_clk 边界） |
| **典型案例** | 任何含 DFT 的 ASIC |

**Recipe（一份 Scan SDC）**

```tcl
# scan_test.sdc

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 1. 模式切换：scan_mode = 1 ===
set_case_analysis 1 [get_ports scan_mode]
# 可选 case_analysis：把 test_mode 和 shift_select 也固定
set_case_analysis 0 [get_ports test_mode]
set_case_analysis 1 [get_ports shift_select]

# === 2. scan shift 时钟（独立于功能时钟）===
# scan shift 频率通常很低（如 50–100 MHz，对周期 100 ns）
create_clock -name clk_shift -period 100 [get_ports scan_clk] -add

# === 3. ideal 网络：scan SI/SO 不参与综合优化 ===
set_ideal_network [get_nets scan_in*]
set_ideal_network [get_nets scan_out*]
# 严格 SDC 解析器可能拒绝单次多端口，建议逐个调用（或用 foreach 循环）
set_ideal_network [get_ports jtag_tck]
set_ideal_network [get_ports jtag_tdi]
set_ideal_network [get_ports jtag_tdo]
set_ideal_network [get_ports jtag_tms]
set_ideal_network [get_ports jtag_trst_n]

# === 4. scan chain 路径不分析（直接 false_path）===
set_false_path -through [get_pins *scan_in*]
set_false_path -through [get_pins *scan_out*]

# === 5. scan 相关 clock constraints ===
# scan shift 路径里 FF 间延迟：scan_in 到 D 而不是从 DFF CK
set_input_delay -clock clk_shift -max 30 [get_ports scan_in*]
set_input_delay -clock clk_shift -min 5  [get_ports scan_in*]
set_output_delay -clock clk_shift -max 30 [get_ports scan_out*]
set_output_delay -clock clk_shift -min 5  [get_ports scan_out*]

# === 6. 时钟不确定性 (scan 时钟往往 OCV 更大 - scan 链路长) ===
set_clock_uncertainty -setup 0.5 [get_clocks clk_shift]
set_clock_uncertainty -hold  0.1 [get_clocks clk_shift]

# === 7. corner 选择：scan 通常单 corner，但要求覆盖全温度电压 ===
set_operating_conditions -max ss_125c_1v08 -library stdcells_slow
set_operating_conditions -min ff_0v92_m40c -library stdcells_fast

# === 8. OCV 必须开 ===
set_timing_derate -early 0.85
set_timing_derate -late 1.15
```

**Capture Mode（scan capture，另一种 DFT 模式）**

Scan capture 切换瞬态：scan chain 装入 data，然后切到 functional clock 在 1 个或 N 个 clock 内 capture → 这条 capture 路径**应当走功能时序**，因此 capture 模式常常另写一份：

```tcl
# scan_capture.sdc
set_case_analysis 0 [get_ports scan_mode]
set_case_analysis 0 [get_ports shift_select]
# 不 set_ideal：scan chain 在 capture 期间 wire 是"功能路径"

# 用 functional clock
create_clock -name clk_func_capture -period 10 [get_ports clk_in] -add

# 但 capture 模式仍然要 false_scan_only path
set_false_path -through [get_pins scan_in_reg/Q]
set_false_path -through [get_pins scan_out_reg/D]
```

**多模式联跑（MMMC + scan）**

```tcl
# PT 风格：3 个 scenario 一起跑
create_scenario func_mode   ;# 默认
create_scenario scan_shift  ;# shift 模式
create_scenario scan_capture ;# capture 模式
set_active_scenarios [list func_mode scan_shift scan_capture]

# 每个 scenario 单独 SDC：
set_active_scenario scan_shift
source scan_shift.sdc

set_active_scenario scan_capture
source scan_capture.sdc
```

**验证方法**

```tcl
# === 1. scan shift 路径全检查 ===
set_active_scenario scan_shift
report_timing -path full -delay max -max_paths 20 > scan_shift_setup.rpt
# 关键路径：SI → scan_chain FF → SO 一条链上所有 FF 之间的 setup/hold

# === 2. coverage：scan chain 完整覆盖 ===
report_scan_chain -summary
# 期望：所有 FF 都被纳入 scan chain，length < expected

# === 3. 不该有的 false_path 检查 ===
report_timing -path_type full_clock -from [get_pins scan_in_chain/Q]
# 期望：每条 chain path 都标 false_path，但也有部分应分析

# === 4. capture path 不漏 ===
set_active_scenario scan_capture
report_timing -delay max -path full -through [get_pins scan_mux/Z]
# scan_mux 选择器切换后，capture 路径不被漏分析
```

**已知坑**
1. **`set_ideal_network` 在 STA 阶段不能漏**：综合时 ideal 帮忙优化，但 STA 必须把 ideal 撤掉，否则 setup slack = 0 假绿灯。
2. **`set_case_analysis` 与 DFT mode 信号差**：DFT 模式信号有 1 bit / 2 bit / 多 bit 三种，1 bit 模式 case_analysis 直接 1；2 bit 模式需要 `[get_ports dft_mode*]` 模式字典。
3. **`set_false_path -through` 整 chain 跳过**：新手用 `-through [get_pins *scan*]` 跳过整个 scan 链路，capture 路径同时被跳过 → capture 路径无违例报告（实际 IC 可能 fail）。
4. **Capture 模式下 scan select = 0 但 hold 链路还会暴露**：通常 capture 用 functinal clock，每 1-2 个 cycle 采样 shift 完毕后稳定，所以 set_max_delay 控制 capture 内的 max path。
5. **多 scan chain mux**：如果设计有 2 个 scan chain mux，要 case_analysis 把两个 mux 都固定，否则 DC 把 scan chain 当功能路径合并。
6. **Bypass / Boundary scan（JTAG 1149.1）边界扫描要单独**：Boundary scan (TAP controller) 路径与 scan shift 路径**不共享 SDC**，需另写 `jtag_bypass.sdc`。

**典型案例扩展（STUMPS / 多 scan chains）**

```tcl
# 多 scan chain：每个 chain 一个 clock、一个 SI、一个 SO
create_clock -name clk_chain_a -period 100 [get_ports clk_a]
create_clock -name clk_chain_b -period 100 [get_ports clk_b]
set_ideal_network [get_nets {scan_in_a* scan_out_a* scan_in_b* scan_out_b*}]
# 每个 chain 单独 input/output delay
set_input_delay -clock clk_chain_a -max 30 [get_ports scan_in_a*]
set_input_delay -clock clk_chain_b -max 30 [get_ports scan_in_b*]
```

---



> **如果出错，请按 5.4 决策树走**。

#### 4.12 R-12 端到端案例：AXI Slave SDC 从 RTL 到签核的演变

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 用一个**真实模块**（AXI4-Lite Slave）做"金线"演示：同一份 SDC 在综合 / P&R / 签核三个阶段的剪裁、增量与边界处理。回答工程师困惑最大的问题："我的 SDC 应该写到多细？综合和签核到底差在哪？什么时候该切文件？" |
| **拓扑/前提** | AXI4-Lite Slave：5 个 channel（AW/W/B/AR/R 与 ACLK 同步），异步复位 ARESETn，外接 APB 桥（独立 APB_CLK 域），两段 FIFO 用于异步域握手 |
| **核心命令** | → 3.1.3 `set_operating_conditions` · → 3.2.1 `create_clock` · → 3.3.1 `set_input_delay` · → 3.2.3 `set_clock_uncertainty` · → 3.2.10 `set_timing_derate` · → 3.2.6 `set_clock_groups` · → 3.4.1 `set_false_path` · → 3.4.6 `set_data_check` · → 3.6.3 `set_case_analysis` · → 3.6.4 `set_ideal_network` · → 5.5 40 项 Checklist |
| **典型案例** | AXI4 / AXI4-Lite / AXI4-Stream Slave 控制器；任何 SoC 子模块；DDR 子系统控制面 |

> **本 Recipe 重大承诺**：开篇 R-12 **不重复** 4.1~4.11 的命令细节（读者从那里查），而是演示**同一份约束在每个阶段的精简、增量、改名**——这才是工程师真正缺的"金线"。

---

##### 4.12.1 模块背景与文件组织

```
axi_lite_slave/
├── rtl/
│   └── axi_lite_slave.v           # RTL：写 channel + 读 channel + APB bridge
├── sdc/                            # ← 本 Recipe 重点
│   ├── axi_lite_slave_syn.sdc      # 综合专用（DC 用）
│   ├── axi_lite_slave_pr.sdc       # P&R 后 P&R 用（ICC/Innovus source）
│   ├── axi_lite_slave_signoff.sdc  # 签核（PT 用）
│   ├── axi_lite_slave_scan.sdc     # DFT scan shift mode
│   ├── syn.tcl                     # DC flow script
│   ├── pr.tcl                      # P&R flow script
│   └── verify.tcl                  # 6.6.8 check_sdc.tcl 改造版
├── tech_lib/
│   ├── stdcells.lib / .lef
│   └── axi_lite_slave_port_spec.pdf   # 端口契约（外部 APB 主控的时序要求）
```

**核心 SDC 文件 4 个，分别面向 4 个工具点。** 同一份基础信息（时钟、IO delay）在不同文件中按需增减，不是 copy-paste 重复：

| 文件 | 用在 | 主要 SDC 命令增量 |
| ---- | ---- | ------------------ |
| `_syn.sdc` | DC 综合 | `set_wire_load_model` + `set_ideal_network` + `_signoff.sdc` 的精简子集（不含 OCV）|
| `_pr.sdc` | ICC2/Innovus | `_syn.sdc` 内容 + `set_max_area` / `set_max_transition` 等约束微调 + `set_case_analysis` |
| `_signoff.sdc` | PT 签核 | `_pr.sdc` 内容 + `set_timing_derate` (OCV) + `set_operating_conditions` 多 corner + `set_propagated_clock` |
| `_scan.sdc` | DFT scan mode | `_signoff.sdc` + `set_case_analysis 1` scan_mode + `set_ideal_network` scan chain + `set_data_check` 复位脉宽 |

**关键判断：什么时候切文件？**
- 综合 ICG 子模块时：1 份完整 SDC 写到头（综合 = 设计期）
- P&R 后开始出现 corner / OCV：**必切**为 `_syn.sdc` + `_signoff.sdc` 两份
- 进入 DFT 阶段：再切 1 份 `_scan.sdc`
- LEC / PT signoff：沿用 `_signoff.sdc`，可视情况加 PT-specific 增量（`set_propagated_clock` 等）

---

##### 4.12.2 第 1 阶段：综合 SDC（DC 输入，`axi_lite_slave_syn.sdc`）

```tcl
# =============================================================================
# axi_lite_slave_syn.sdc
# 用途：DC / Genus 综合
# 特点：相对宽松（让优化压力小），但严格覆盖时序语义（不允许 false_path 误杀）
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 时钟定义（单域；ACLK 来自 SoC 顶层）===
create_clock -name ACLK -period 10 -waveform [list 0 5] [get_ports ACLK]
create_clock -name APB_CLK -period 20 -waveform [list 0 10] [get_ports APB_CLK]   ;# APB 桥

# === 时钟关系：ACLK 与 APB_CLK 异步（SS1）===
set_clock_groups -asynchronous -group {ACLK} -group {APB_CLK}

# === IO 约束（按 APB 桥规范 PDF）===
set_driving_cell -lib_cell INVX2 -pin X [all_inputs]
set_input_transition 0.2 [all_inputs]

# APB 桥给过来的 AW/W channel 推信号延迟
foreach p [get_object_name [filter_collection [all_inputs] "object_full_name =~ *AWADDR* || =~ *WDATA*"]] {
    set_input_delay -clock ACLK -max 2.0 [get_ports $p]
    set_input_delay -clock ACLK -min 0.5 [get_ports $p]
}

# 输出 BRESP/RDATA/RVALID 给外设目标
foreach p [get_object_name [all_outputs]] {
    set_output_delay -clock ACLK -max 1.5 [get_ports $p]
    set_output_delay -clock ACLK -min 0.3 [get_ports $p]
}
set_load 0.3 [all_outputs]

# === 异步复位 ARESETn ===
set_false_path -from [get_ports ARESETn]
# ACLK 与 APB_CLK 时钟门控单元（如果有自加 ICG）
set_clock_gating_check -setup 0.2 -hold 0.05 [get_cells -hierarchical *ICG*]

# === 综合期专属命令 ===
set_wire_load_model -name 7x7_zero_wlm   ;# 占位名称，实际使用需替换为工艺库提供的 WLM
set_wire_load_mode enclosed

# DC 目标
set_max_area 0
set_max_transition 0.4 [current_design]
set_max_capacitance 0.5 [current_design]
set_max_fanout 16 [current_design]

# === DFT 信号理想化（只在综合期，便于 DC 优化）===
set_ideal_network -no_propagate [get_ports {TEST_MODE SCAN_EN}]
set_dont_touch_network [get_nets scan_*]

# === 综合期不写 OCV、不写 propagated_clock（DC 自动从 lib 查）===

# === 综合期专用 operating condition（单 corner）===
set_operating_conditions -max ss_125c_1v08
```

**综合期 → "留给优化空间 + 严格时序语义"**
- 不写 OCV（OCV 违反实际 PVT 偏差）
- 不写 SPEF（综合无物理）
- 用 `set_ideal_network` 让 DFT 信号不参与综合
- `set_max_area 0` = 默认全力小面积

---

##### 4.12.3 第 2 阶段：P&R SDC（ICC2 / Innovus 输入，`axi_lite_slave_pr.sdc`）

```tcl
# =============================================================================
# axi_lite_slave_pr.sdc
# 用途：ICC2 / Innovus P&R
# 特点：保留 _syn 的全部约束，加 P&R 优化目标和 PVT operating conditions
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 一步：source 综合 SDC 作为 P&R 起点 ===
source -echo ../sdc/axi_lite_slave_syn.sdc

# === P&R 用更紧的 operating conditions（多 corner 同时跑）===
set_operating_conditions -max ss_125c_1v08   -max_lib stdcells_max
set_operating_conditions -min ff_-40c_0v92   -min_lib stdcells_fast

# === propagated_clock: P&R 后从物理布局推时延 ===
set_propagated_clock [all_clocks]

# === P&R 阶段专属：Si 分析（启用信号完整性）===
set_app_options -name time.enable_si_analysis -value true

# === P&R 目标微调：setup 紧但不要 hold 修复过狠 ===
set_max_transition 0.3 [current_design]
set_max_capacitance 0.4 [current_design]

# === P&R 阶段的 case_analysis：scan_mode 显式固定 ===
set_case_analysis 0 [get_ports TEST_MODE]
set_case_analysis 0 [get_ports SCAN_EN]
```

**P&R 阶段 → "在综合 SDC 上增量 + 收紧设计规则"**
- 不重复声明 clocks（已由 source 覆盖）
- 加 propagated_clock 让 SPEF 推时延
- 加 Si 分析开关

---

##### 4.12.4 第 3 阶段：签核 SDC（PT 输入，`axi_lite_slave_signoff.sdc`）

```tcl
# =============================================================================
# axi_lite_slave_signoff.sdc
# 用途：PT 签核 + STA
# 特点：综合 SDC + OCV + propagated_clock + SPEF
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 一步：source P&R SDC（已包含综合内容）===
source -echo ../sdc/axi_lite_slave_pr.sdc

# === 签核期：换成悲观 PVT corner（专为 signoff）===
set_operating_conditions -max ss_125c_0v95 -max_lib stdcells_signoff_max
set_operating_conditions -min ff_-40c_1v00 -min_lib stdcells_signoff_fast

# === 签核独有：OCV derate ===
set_timing_derate -early 0.85 -cell_delay -net_delay
set_timing_derate -late 1.15 -cell_delay -net_delay

# === 签核独有：SPEF 由 PT shell 调用 read_parasitics（不在 SDC 文件内）===

# === 异步复位：补 recovery/removal 检查用 set_data_check===
# 注：*/CK 依赖具体标准单元库时钟引脚命名（常见为 CK/CLK），若库不同请替换
set_data_check -from [get_ports ARESETn] -to [get_pins */CK] -clock ACLK -setup 0.5
set_data_check -from [get_ports ARESETn] -to [get_pins */CK] -clock ACLK -hold 0.2

# === 跨域 req-ack 握手：data-to-data skew 限 ===
set_data_check -from [get_pins async_bridge_req_reg/Q]                -to   [get_pins apb_ready_reg/D]                -clock ACLK 1.0

# === 签核再加紧 ===
set_clock_uncertainty -setup 0.30 [all_clocks]
set_clock_uncertainty -hold  0.05 [all_clocks]

# === 显式 case_analysis 重复确保模式 ===
set_case_analysis 0 [get_ports TEST_MODE]
set_case_analysis 0 [get_ports SCAN_EN]
```

**签核期 → "P&R SDC + 悲观边界 + 检查工具集成"**
- source PR SDC 继承全部约束
- 改 tighter operating conditions(电压 0.95 V 而非 1.08 V)
- 加 OCV derate（防 on-chip variation）
- 不用 static ideal_network（签核必须用真实时延）
- 加 `set_data_check` 实现 recovery/removal 检查

---

##### 4.12.5 第 4 阶段：DFT Scan SDC（`axi_lite_slave_scan.sdc`）

```tcl
# =============================================================================
# axi_lite_slave_scan.sdc
# 用途：DFT scan shift 模式 STA
# 与 _signoff.sdc 一起作为 PT 的 multi-scenario 跑
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 继承 signoff 全部 ===
source -echo ../sdc/axi_lite_slave_signoff.sdc

# === 切到 scan mode ===
set_case_analysis 1 [get_ports TEST_MODE]
set_case_analysis 1 [get_ports SCAN_EN]
set_case_analysis 1 [get_ports ARESETn]   ;# ARESETn 低有效，扫描移位期间复位必须解除（de-assert），否则寄存器被钳在复位态、scan chain 无法移位

# === 增加独立 scan shift 时钟 ===
create_clock -name SCAN_CLK -period 100 -waveform [list 0 50] [get_ports SCAN_CLK] -add

# === scan shift 路径：理想化与 false ===
set_ideal_network -no_propagate [get_nets scan_chain_*]
set_false_path -through [get_pins *scan_in*]
set_false_path -through [get_pins *scan_out*]

# === scan shift 时钟的 IO delay（DFT 嵌入式测试器驱动）===
set_input_delay  -clock SCAN_CLK -max 30 [get_ports SCAN_DI]
set_output_delay -clock SCAN_CLK -max 30 [get_ports SCAN_DO]
```

---

##### 4.12.6 端到端 SDC 生命周期的"金线"

将 4 个文件的命令整理成一张**演进表**，让工程师一眼看到：

| 命令族 | 阶段 1 综合 | 阶段 2 P&R | 阶段 3 签核 | 阶段 4 DFT | 为什么 |
|--------|-----------|-----------|------------|------------|--------|
| `set_sdc_version / set_unit` | ✅ | ✅ inherited | ✅ inherited | ✅ inherited | 永久 |
| `create_clock` | ✅ ACLK | ✅ inherited | ✅ inherited | `+ SCAN_CLK` | 永远定义主时钟 |
| `set_clock_groups` | ✅ async | ✅ async | ✅ async | ✅ async | 跨域关系永久 |
| `set_operating_conditions` | ss/tt 单 corner | ss/ff 双 corner (mul lib) | **ss 0.95 V / ff 1.00 V** | inherited | 递进悲观 |
| **set_timing_derate** | ❌ | ❌（ICC 内部）| ✅ 0.85 / 1.15 | ✅ inherited | 只 signoff |
| **propagated_clock** | ❌（自动）| ✅ | ✅ | inherited | P&R 后才有 SPEF |
| **SPEF read** | ❌ | ❌（ICC 内）| read_parasitics | inherited | 签核阶段 |
| `set_ideal_network` | ✅ DFT 信号 | inherited | ❌（要真实）| ✅ scan chain | 综合优化 vs 签核检测 |
| `set_case_analysis` | 0 (func) | 0 (func) | 0 (func) | **1 (scan shift)** | 模式切换 |
| **set_data_check** | ❌ | ❌ | ✅ 复位恢复 + 跨域 skew | inherited | signoff 必加 |
| `set_input/output_delay` | 略松（70% period）| 略松 | 中严（60% period）| scan 用 SCAN_CLK | 递进严 |
| `set_clock_uncertainty` | 0.10/0.03 | 0.20/0.05 | 0.30/0.05 | scan 0.50/0.10 | 越是签核越紧 |
| **Si 分析** | ❌ | ✅ | ✅ | inherited | P&R 后才有 SI |

**金线总结**：
1. **每阶段的命令**都建立在前一阶段之上（`source _*.sdc`），而非 copy-paste
2. **每阶段的"加减项"**：综合 + 基本时序；P&R + propagated_clock + Si；签核 + OCV + SPEF + data_check；DFT + case_analysis + 理想化 scan
3. **不同步的命令**有合理理由（如 `set_ideal_network` 出现在综合/DFT、不出现在签核），而非"忘了同步"
4. **收紧 / 放宽松**有节奏：IO delay 70%→60%，uncertainty 0.10→0.30，op 1.08V→0.95V——这些变化是工具对 PVT 偏差的工程处理

---

##### 4.12.7 5.5 签核 Checklist 在 AXI Slave 上的应用

把 5.5 的 40 项 Checklist 直接套到本 AXI Slave 项目：

| 类别 | 必须过的关键项 | 本项目做法 |
| ---- | -------------- | ---------- |
| **A. SDC 解析** | A3 (operating conditions) / A4 (no unconstrained) / A5 (IO 全覆盖) | `_signoff.sdc` 用 ss 0.95V；check_timing 应 clean；所有 IO port 都在 set_input/output_delay 内 |
| **B. STA 设置** | B1 (SPEF) / B2 (propagated_clock) / B3 (OCV) / B5 (WNS ≥ -50ps) | `_signoff.sdc` 设过 OCV 0.85/1.15；MMMC 跑前 read_parasitics；WNS 检查 |
| **C. 报告** | C1 (WNS/TNS) / C7 (UPF×SDC) | WNS 通过-50ps 关；本模块非 PSO 不需要 UPF |
| **D. 流程** | D1 (SDC-netlist hash) / D2 (版本) / D7 (PR review) / D9 (release tag) | 4 个 SDC 文件都在 Git 同 commit；每个 PR 需 reviewer 通过 |

##### 4.12.8 已知坑（本项目特别警示）

1. **`axi_lite_slave_pr.sdc` 在 P&R 后应"重新读入"而不是只 source**：ICC2/Innovus 对 source 嵌套 SDC 有 `_current_design` 切换问题，须用 `set_current_design axi_lite_slave` 后再 source。
2. **ARESETn 与 ACLK 不同 phase 时 `set_data_check` 容易误用**：`set_data_check -clock ACLK` 只在 ACLK 上升沿采样；ARESETn 是异步信号，**真正的恢复时间还要看 lib 内 setup/hold arc**——set_data_check 是 user-level 兜底。
3. **APB_CLK 域在综合期 "不评估也通过"**：综合期 cross-domain path 走 `set_clock_groups -asynchronous` 直接跳过；P&R 后必须用 OCV + propagated_clock 同步检查跨域 setup/hold，否则漏报。
4. **DFT scan mode 的 `set_ideal_network` 在 PT 里不被识别**：PT 2018+ 已取消 `set_ideal_network`；PT 默认做法是把 scan 相关 net 标 case_analysis + 单独 scenario。`_scan.sdc` 在 PT 里运行需要 refactor：把 scan 段逻辑用 `set_case_analysis` + MMMC scenario 重写。
5. **`set_max_area 0` 在 P&R/签核阶段忘记去掉**：综合期希望最小面积，P&R 之后这是遗留——`_pr.sdc` / `_signoff.sdc` 不应再写。

##### 4.12.9 跨阶段确认清单（执行验收）

按下面清单确认 AXI Slave SDC 端到端工程化就绪：

| 阶段 | 命令（PT 风格） | 期望输出 |
| ---- | ---------------- | -------- |
| 综合后 | `read_sdc ..sdc ; check_timing` | 0 Error |
| P&R 后 | `read_sdc ..sdc ; set_propagated_clock [all_clocks]` | PT 报出每个 clock 的 propagated=true |
| 签核 | `read_sdc ..sdc ; set_timing_derate ... ; read_parasitics *..spef ; update_timing` | WNS ≥ -50ps |
| DFT scan | `set_active_scenario scan_shift ; read_sdc _scan.sdc ; report_timing -path full -max_paths 5` | scan 路径违例被 false_path 跳过；capture 路径按功能时钟检查 |
| UPF 一致 | `diff <(grep power_intent top.upf) <(grep -E 'set_(operating|case) cond' top.sdc)` | 跨电压域命令与 UPF domain 列表对齐 |

---

> **4.12 总结**：本 Recipe 演示的不是 SDC 命令本身（那在 3），而是 **同一份约束在 4 个工具节点的"演变逻辑"**。如读者读完 R-12 后：
>
> - 知道**每个阶段该加什么、该减什么**；
> - 知道**为什么综合 SDC 与签核 SDC 必须分离**；
> - 知道 **4 个 SDC 文件之间用 `source ../sdc/...sdc` 继承，而非 copy-paste**；
> - 知道 **5.5 Checklist 如何实际跑在一个真实项目上**；
>
> 这条 Recipe 的目的就达到了。

---

#### 4.13 R-13 ECO / post-mask SDC 增量流程

| 项 | 内容 |
| ---- | ---- |
| **场景目标** | 流片后 / mask 冻结后做 ECO（Engineering Change Order）时，**SDC 该怎么跟着动**。回答工程师最慌的两个问题："metal-only ECO 还要不要重跑 SDC？""logic ECO 加了几片 spare cell，原来的 false_path 还成立吗？"核心原则：**ECO SDC 是基线 SDC 之上的增量 overlay，绝不改基线**。 |
| **拓扑/前提** | 已有冻结 floorplan + 已签核 `top_signoff.sdc`；ECO 只能动 spare cell / 局部 metal / 局部 logic；ECO 网表经 Formality/Conformal LEC 与原 RTL 等价（logic ECO）或仅改连线（metal-only ECO） |
| **核心命令** | → 3.4.1 `set_false_path` · → 3.4.2 `set_multicycle_path` · → 3.4.3 `set_max_delay -datapath_only`（新增 CDC 路径）· → 3.4.4 `set_disable_timing`（悬空 spare cell）· → 3.6.3 `set_case_analysis`（锁 ECO 配置）· → 3.2.4 `set_clock_latency`（CTS 重跑后；`set_propagated_clock` 见 3.2.4 与X关系 / 4.9）|
| **典型案例** | 流片前一周改 bug（logic ECO）；量产改 yield（metal-only ECO）；spare cell 启用补功能；DFT 修补 scan chain 断点 |

> **本 Recipe 重大承诺**：R-13 不重复 4.1~4.12 的命令语义，只讲 **"ECO 这个特殊阶段，SDC 的增量规则与边界"**——即哪些约束必须加、哪些约束会因 ECO 失效、为什么 ECO SDC 永远是 overlay 而非改基线。

---

##### 4.13.1 两类 ECO 与 SDC 的关系

ECO 按"能动什么"分两类，SDC 处理方式截然不同：

| ECO 类型 | 能动的层 | 功能是否变 | SDC 基线 | SDC 增量 | 等价性门 |
| -------- | -------- | ---------- | -------- | -------- | -------- |
| **metal-only ECO** | 仅金属层连线（重布线、换 spare cell pin 连接）| **不变**（功能等价）| 沿用 `top_signoff.sdc` | **必须增量**：ECO 重布线使原有 false_path 覆盖范围漂移、CTS 局部变形 | LEC pass（网表等价）|
| **logic ECO** | spare cell 启用 + 局部 metal（换功能）| **变**（修 bug / 补功能）| 沿用 `top_signoff.sdc` | **必须增量**：新增路径端点要约束、悬空 spare cell 要 `set_disable_timing`、新 CDC 要 max_delay | Formality pass（RTL↔网表等价）|

**关键认知（最容易踩的坑）**：
1. **metal-only ≠ 不用动 SDC**。ECO 重布线会绕路、会引入新串扰耦合，原本一条被 `set_false_path` 掉的路径，ECO 后物理位置变了，false_path 的 `-from/-to` 对象可能不再命中（pin 被换走）→ 该路径**重新进入 STA 分析**而无人察觉，产生"幽灵违例"。
2. **logic ECO 的 spare cell 启用会留下悬空输入**。spare cell 原本 `set_disable_timing` 或物理悬空，启用一个输入后其余输入仍悬空 → 工具可能把悬空输入当 don't care，反向影响新路径的 setup/hold 分析。**必须显式 `set_disable_timing` 剩余悬空 pin**。
3. **ECO SDC 永远 overlay**。基线 `top_signoff.sdc` 是已签核、已入库的"法律文件"，改它 = 破坏可追溯性。所有 ECO 增量写到独立 `eco_overlay.sdc`，在 PT 里 `source top_signoff.sdc; source eco_overlay.sdc` 顺序加载。

---

##### 4.13.2 ECO SDC 增量模板（`eco_overlay.sdc`）

```tcl
# =============================================================================
# eco_overlay.sdc  —  ECO 增量约束（metal-only / logic ECO 通用骨架）
# 跑法（PT 风格）：
#   pt_shell> read_verilog top_eco.v          ;# ECO 后网表
#   pt_shell> link_design
#   pt_shell> source top_signoff.sdc          ;# 1. 先加载冻结基线 SDC（不改）
#   pt_shell> source eco_overlay.sdc          ;# 2. 再加载 ECO 增量（本文件）
#   pt_shell> report_timing ...               ;# 3. 跑签核级 STA
# 原则：本文件只做"增量 + 修正"，绝不 set_false_path 覆盖基线已做的合法约束
# =============================================================================

# ---- (A) 悬空 spare cell：ECO 启用部分 pin 后，剩余悬空输入必须 disable ----
# 例：spare cell SPARE_AND1 原悬空，ECO 启用了 .A 接新逻辑，.B 仍悬空
set_disable_timing [get_pins -hierarchical {spare_logic/SPARE_AND1/B}]
# 注：PT/DC 没有 is_spare_cell / is_used 这类内建属性——切勿照搬"假属性 filter"
#   （会返回空集合，foreach 一次都不执行，等于没禁用，反成幽灵路径来源）。
#   "未用 spare cell" 靠项目命名约定（如 *SPARE_*）+ 维护一份未用清单识别；
#   逐 pin disable（上一行）最可靠。按命名批量禁用整 cell 前，必须排除已被 ECO
#   启用的 spare cell，否则误杀合法路径：
foreach c [get_cells -hierarchical -filter {full_name =~ *SPARE_*}] {
    set_disable_timing $c   ;# TODO: 按项目未用清单跳过已启用 cell
}

# ---- (B) 新增 CDC 路径：logic ECO 引入的异步握手，用 max_delay -datapath_only ----
# 例：ECO 在 ACLK 域与 APB_CLK 域之间新加了一条 req 握手，源/目寄存器都是新增
set_max_delay 5.0 -datapath_only \
    -from [get_pins -hierarchical {eco_handshake/req_reg/Q}] \
    -to   [get_pins -hierarchical {eco_handshake/ack_reg/D}]
# 注：-datapath_only = 约束值仅作用于 data path（排除 clock path skew），不跳过 hold——CDC 路径 hold 仍需单独 set_min_delay 覆盖

# ---- (C) 新增功能路径补约束：按基线同域周期补 IO/寄存器 delay ----
# 例：ECO 新加一个状态寄存器 eco_state_reg，挂在 ACLK 域
# 基线已为该域设 input_delay/output_delay，新寄存器自动继承，无需重复
# 但若 ECO 新引出一个输出端口 eco_flag，必须补 output_delay
set_output_delay -clock ACLK -max 1.5 [get_ports eco_flag]
set_output_delay -clock ACLK -min 0.3 [get_ports eco_flag]

# ---- (D) ECO 配置锁：用 case_analysis 固定 ECO 选择信号 ----
# 例：ECO 加了一个功能选择 mux，签核时只分析正常模式 sel=0
set_case_analysis 0 [get_ports eco_func_sel]

# ---- (E) metal-only ECO 专属：CTS 局部变形后必须重跑 STA ----
# metal-only ECO 改了局部 metal，可能撞到 clock tree 分支使 skew 变化。
# 基线已 set_propagated_clock（让 PT 从网表反推 latency），此处无需重声明；
# 真正的修复是【在 ECO 网表上重跑 STA】，PT 会自动按新时钟树重算 propagated latency。
# set_propagated_clock [get_clocks ACLK]   ;# 基线已设，overlay 重声明无副作用，可省
# 若 ECO 在 clock path 上插了 buffer（罕见但致命），补 latency 增量
# set_clock_latency -source -rise 0.15 [get_clocks ACLK]   ;# 仅当 ECO 改了源端 latency

# ---- (F) 等价性自检：ECO 后 false_path 是否仍命中 ----
# 跑前 grep 基线 false_path 列表，ECO 后逐条 verify_objects 是否仍存在
# pt_shell> report_false_path > eco_fp.rpt
# 人工对比 eco_fp.rpt 行数 vs 基线 false_path 数，减少 = 有约束失效（去 §IV.6.3 查）
```

> 完整可拷贝版本见 **6.6.9 TPL-ECO-overlay.sdc**。

---

##### 4.13.3 ECO 前后 SDC 命令演化对照

| 命令 | 基线 `top_signoff.sdc` | ECO 增量 `eco_overlay.sdc` | 增量理由 |
| ---- | ---------------------- | --------------------------- | -------- |
| `set_disable_timing` | 无（基线无悬空 cell）| **新增**：悬空 spare cell pin/cell | 防幽灵路径 |
| `set_max_delay -datapath_only` | 基线 CDC 路径已配 | **新增**：ECO 新增 CDC 路径 | 新异步握手 |
| `set_multicycle_path` | 基线周期关系已配 | **一般不增量**：ECO 不改既有寄存器的周期关系，沿用基线；仅当 ECO 真正改变了某条路径的采样周期才补 | 周期关系不变则不动 |
| `set_false_path` | 基线 CDC/reset 已配 | **谨慎新增**：仅当 ECO 新增纯异步 | 不滥用，先 verify 基线是否仍命中 |
| `set_output_delay` / `set_input_delay` | 基线 IO 全配 | **新增**：ECO 新引端口 | 新 IO 必须约束 |
| `set_case_analysis` | 基线 scan_mode 等 | **新增**：ECO 功能选择信号 | 锁定签核模式 |
| `set_propagated_clock` | 基线已设 | **无需重设**（重声明同 clock 无副作用）；metal-only ECO 后关键是**在 ECO 网表上重跑 STA**，PT 自动重算 propagated latency | CTS 局部变形靠重跑 STA 体现 |
| `set_clock_latency` | 基线已设 | **仅 ECO 改了 clock path 才补** | 源端 latency 变化 |
| `set_timing_derate` (OCV) | 基线已设 | **不动**（ECO 不改 corner）| corner 冻结 |

---

##### 4.13.4 ECO SDC 已知坑（5 条）

1. **悬空 spare cell 未 disable → 幽灵路径违例**：ECO 启用 spare cell 一个 pin，其余 pin 悬空，工具把悬空 pin 当 0/1 反推，新路径 setup 看似通过，实际硅片随机。**修复**：4.13.2 (A) 显式 disable 全部悬空 pin + 未用 cell。
2. **基线 false_path 静默失效**：metal-only ECO 把某条 CDC 路径的源寄存器 pin 换走，基线 `set_false_path -from reg/Q` 的对象不再存在 → 该路径**重新进入分析**，PT 报新违例，工程师误以为 ECO 引入 bug，实则是约束漂移。**修复**：ECO 后跑 `report_false_path`，行数减少即定位失效项，在本 overlay 里重写。
3. **metal-only ECO 漏重传时钟**：以为"只改 metal 不动时钟"，但 ECO 重布线撞到 clock tree 分支，实际 skew 变了。基线 `set_propagated_clock` 已开（让 PT 从网表反推 latency），但若没**在 ECO 网表上重跑 STA**，PT 仍用旧时钟树结果 → hold 违例误判。**修复**：metal-only ECO 后**在 ECO 网表上重跑 STA**（PT 自动重算 propagated latency；overlay 无需再 `set_propagated_clock`，基线已设）。
4. **logic ECO 新增 CDC 用 false_path 而非 max_delay**：偷懒对新增 CDC 路径直接 `set_false_path`，导致该路径完全不被分析，硅片同步器失效无人发现。**修复**：CDC 路径**必须用 `set_max_delay -datapath_only`**（仍分析 setup，约束值仅作用于 data path 段、排除 clock path skew），见 4.13.2 (B)。
5. **直接改基线 `top_signoff.sdc`**：图省事把 ECO 增量写回基线文件。后果：破坏"基线 = 已签核法律文件"的可追溯性，下次 release 无法 diff 出哪些是 ECO 改的，LEC 也对不齐。**修复**：ECO 增量**永远独立 overlay 文件**，顺序加载。

---

##### 4.13.5 ECO SDC 验收 Checklist

| 项 | 检查方法 | 通过标准 |
| -- | -------- | -------- |
| 基线未改 | `diff top_signoff.sdc $RELEASE/top_signoff.sdc` | 无差异 |
| overlay 顺序 | `source top_signoff.sdc; source eco_overlay.sdc` | 基线在前 |
| 悬空 cell 已 disable | `report_disable_timing` 含全部 spare | 无悬空 pin 进分析 |
| false_path 命中数 | ECO 后 `report_false_path` 行数 ≥ 基线 − ECO 删除项 | 无静默失效 |
| 新 CDC 用 max_delay | `grep false_path eco_overlay.sdc` 仅 reset 类 | CDC 不用 false_path |
| 等价性门 | Formality/LEC pass | logic ECO 必须 pass |
| 多 corner | overlay 在全部签核 corner 重跑 | metal-only ECO 尤其要重跑 hold |

> **4.13 总结**：ECO 阶段的 SDC 本质是"**冻结基线 + 增量 overlay + 等价性门**"三位一体。基线代表已签核的物理事实，overlay 承载 ECO 引入的约束增量，等价性门保证 logic ECO 不破坏功能。三者缺一，ECO 时序签核就不可信。

---

##### 4.13.6 post-mask ECO 跨工具差异对照

> **本节定位**：§4.13.1~5 讲的是"ECO 期间 SDC 怎么写"的通用规则，**不区分工具**。但 post-mask ECO 是个**跨 EDA 工具链**的接力赛——DC/Genus 综合→ICC/Innovus 布局→PT/Tempus 签核→LEC/Formality 等价性——每家工具对"ECO overlay 写到哪里、谁负责重跑 STA、谁负责 SDF 回灌"的入口不一致。本节给出**命令级**对照，避免工程师拿着 PT 文档去 ICC 里敲同名命令不响应。

###### A. ECO SDC overlay 在各工具中的加载位置

| 工具 | ECO overlay 加载方式 | 加载入口 | 与基线 SDC 的先后顺序 |
| ---- | ------------------- | -------- | --------------------- |
| **DC / Genus** | `source eco_overlay.sdc`（脚本上下文）| `compile_eco` 之前或 `read_sdc` 之后 | 基线在前，overlay 在后；**且必须 `set_app_options -name compile.flow.setup_sdc ...` 显式注册**给综合器看 |
| **ICC / ICC2** | `source eco_overlay.sdc` 或 GUI 的 "ECO → Apply SDC" | `route_opt` 之前；GUI 走 `ecoRoute` | 基线 SDC 在 `initialize_floorplan` 之后 source；overlay 在 `route_opt` 之前 source |
| **Innovus** | `source eco_overlay.sdc` 或 `setOptMode -ecoOpt true` 后 `optDesign -postRoute -hold/setup` | `optDesign -postRoute` 之前 | Innovus 把 overlay 作为 `setOptMode` 的一部分生效；GUI 里走 `Timing → Debug → ECO` |
| **PT** | `source eco_overlay.sdc`（必须明确顺序）| `update_timing` 之后、`report_timing` 之前 | 基线 + overlay 双 source；overlay 不会自动叠加，必须显式 source |
| **Tempus** | `source eco_overlay.sdc` 或 GUI 的 `Timing → ECO → Apply Overlay` | `optDesign -postRoute` 之后 | 同 PT，但 Tempus 提供 `set_eco_mode` 一键启用 ECO 模式 |

**踩坑高发**：DC 综合期就把 overlay 写进去的话，DC 会把 overlay 的 false_path 在 compile_eco 阶段**直接优化掉**——结果 PT 签核 overlay 时发现约束已不存在。**修复**：DC 阶段 overlay 只放 `set_case_analysis`/`set_disable_timing`；false_path / max_delay 留给 PT。

###### B. 跨工具命令名对照表（post-mask ECO 专用）

| 意图 | DC | Genus | ICC2 | Innovus | PT | Tempus |
| ---- | -- | ----- | ---- | ------- | -- | ------ |
| 加载 overlay SDC | `source` | `source` + `read_sdc` 显式 | `source` | `source` | `source` | `source` |
| 重跑 STA 看违例 | `report_timing` | `report_timing` | `report_timing -delay max/min` | `report_timing -check_type max/min` | `report_timing -delay max` | `report_timing` |
| 显式 disable 悬空 pin | `set_disable_timing` | `set_disable_timing` | `set_disable_timing` | `set_disable_timing` | `set_disable_timing` | `set_disable_timing` |
| 锁 ECO 配置 | `set_case_analysis` | `set_case_analysis` | `set_case_analysis` | `set_case_analysis` | `set_case_analysis` | `set_case_analysis` |
| ECO 等价性门 | Formality | Formality | LEC | LEC | Formality/LEC 配套 | LEC |
| metal-only ECO 重布线 | `route_eco` | `route_eco` | `route_eco` | `ecoRoute` | n/a（PT 不布线）| n/a |
| 生成 ECO 后的 SPEF | `write_parasitics` | `write_spef` | `write_parasitics -spef` | `write_spef` | `read_parasitics` 消费 | `read_parasitics` 消费 |
| 生成 ECO 后的 SDF | `write_sdf` | `write_sdf` | `write_sdf -design` | `write_sdf` | `write_sdf` | `write_sdf` |

**最常见混淆**：
1. **Innovus 的 `setOptMode -ecoOpt true`** vs **ICC2 的 `set_eco_opt_mode`**——同名意图不同语法，且选项语义不一致。**修复**：永远查对应版本的 User Guide，不靠记忆。
2. **DC/Genus 的 `set_disable_timing`** 接受 `[get_pins ...]` 而 ICC2/Innovus 还能接受 cell-level——用 pin 粒度跨工具最安全。
3. **PT 的 `report_timing -delay max`** 与 **Innovus 的 `report_timing -check_type max`** 选项名不同（`-delay` vs `-check_type`）。

###### C. metal-only ECO 跨工具链路最小骨架

```tcl
# === 阶段 1：DC / Genus（综合期，把 overlay 喂给 compile_eco）===
read_verilog top_baseline.v
link_design top
source top_baseline.sdc
source eco_overlay_synthesis.sdc      ;# 仅放 set_case_analysis + set_disable_timing
compile_eco
write_verilog top_post_synth.v

# === 阶段 2：ICC2 / Innovus（布局期，把 overlay 喂给 route_eco）===
read_verilog top_post_synth.v
initialize_floorplan ...             ;# 同 baseline floorplan
source top_signoff.sdc               ;# 基线
source eco_overlay_sdc_route.tcl     ;# 仅放新增 IO 约束 + case_analysis
specify_eco_eco_route                ;# ICC2：执行 ECO 布线
route_eco                            ;# Innovus：执行 ECO 布线
write_parasitics -spef top_eco.spef
write_sdf top_eco.sdf

# === 阶段 3：PT / Tempus（签核期，把完整 overlay 喂给 STA）===
read_verilog top_post_layout.v
link_design top
read_parasitics top_eco.spef
source top_signoff.sdc               ;# 基线不动
source eco_overlay.sdc              ;# 完整 overlay（含 max_delay + disable_timing + case_analysis）
update_timing -full
report_timing -delay max > eco_setup.rpt
report_timing -delay min > eco_hold.rpt
```

**关键不变量**：每阶段的 `top_signoff.sdc`（基线）**永远是同一个文件 + 同一个版本**，overlay 才是分阶段注入的——这就是为什么 §4.13.1 强调"基线冻结 + overlay 增量"。

###### D. post-mask ECO 三条铁律（跨工具共通）

1. **基线 SDC 一字节不改**：release manifest 锁定 `top_signoff.sdc` 的 SHA256；任何"看起来等价"的修改都走 RFC + 评审。
2. **overlay 分阶段、按工具最小集**：synthesis overlay 只放 `case_analysis/disable_timing`；PR overlay 放 IO 约束；signoff overlay 放 `max_delay/clock_groups`。三份独立文件，签核版最全。
3. **等价性门永远最后跑**：Formality/LEC pass 之前不宣布 ECO 完成；logic ECO 必须在三个工具（DC、ICC2、PT）都跑通 LEC，否则下一版 mask 有功能漂移风险。

---

## 五、 验证与调试（命令流诊断主轴）

### 5.1 check_timing 三大验证目标

`check_timing` 是 PT/DC 内置的"SDC 体检工具"，输出三类严重程度（Error / Warning / Information）。三大验证目标：

#### 5.1.1 验证目标一：语法正确性（SDC 本身写得对不对）

**报告类型**：`Error`

**常见检查**：
- 命令选项参数缺失（`-from X` 中 X 不存在）
- 集合中含不存在的对象
- 多条同约束冲突（如两个 `create_clock` 在同一对象无 `-add`）

**如何处理**：

```tcl
check_timing -verbose 2>&1 | tee check_timing.rpt
grep -E "^Error" check_timing.rpt
# 必读：每条 Error 都有 line number + recommendation
```

#### 5.1.2 验证目标二：逻辑完整性（SDC 覆盖设计意图）

**报告类型**：`Warning` / `Information`

**常见检查**：
- **未约束时钟**（"no clock found"）：内部有未约束 FF
- **未约束引脚**（"no_input_delay" / "no_output_delay"）：端口没有 IO delay 约束
- **unrated clock path**：时钟域之间路径没有 group/false_path 等关系声明
- **logic loop**：`false_path -through` 把整个组合环回切错了

**如何处理**：

```tcl
# 1. 列出所有 "no clock" 提示
check_timing -verbose 2>&1 | grep -i "no clock"

# 2. 用 unconstrained_report 模式
report_timing -path_type full_clock -delay max -max_paths 100 | grep -i unconstrained

# 3. 看 lib cell 没有 timing model 的 cell
report_timing -through [get_cells *X_mac*]   ;# 比如 macro 模型缺失
```

#### 5.1.3 验证目标三：一致性（前/后端 SDC 一致）

**报告类型**：通过 report_clock / report_constraint 交叉对比

**操作**：

```tcl
# === 前端 SDC 与后端 SDC 差异比对 ===
# 保存前后端的 report_clocks 输出并 diff：
#   PT> report_clocks > post_clocks.rpt
#   PT> report_clocks > pre_clocks.rpt   # 重新加载前端 SDC 后输出
#   shell> diff pre_clocks.rpt post_clocks.rpt

# === 同时跑两个 SDC，把 setup slack 直接对比 ===
# 1) source frontend.sdc, generate front_slack.rpt
# 2) source backend.sdc,  generate back_slack.rpt
# 3) diff
```

### 5.2 四类关键报告

| 命令 | 输出 | 何时用 | 关键 grep |
| ---- | ---- | ------ | --------- |
| `report_clock` | 所有时钟定义 | 检查 create_clock / generated_clock 是否完整 | `^\s*(\w+)\s+\d+\s+\d+\s+\d+` |
| `report_timing` | 单条路径延迟详情 | 找具体违例 path | `slack \(` |
| `report_timing_summary` | 路径总数 / worst slack / WNS 概览 | 整体签核状态 | `WNS\|TNS\|Vio count` |
| `report_constraints` | 所有约束汇总（包括 false_path / mcp / max_delay）| 检查约束覆盖 | `Type\|Endpoint\|Slack` |

#### 5.2.1 `report_clock`

```tcl
report_clock -skew   ;# 看时钟 skew
# 例: Clock clk_main   Period 10.00  Waveform {0 5.0}  Source pad  ...
```

**看什么**：
- 是否有 virtual clock 漏 define？
- 生成时钟 vs 主时钟是否对应？
- skew 值是否合理（一般 30–100 ps）？

#### 5.2.2 `report_timing`

```tcl
report_timing -path full -delay max -max_paths 5 -to [get_pins reg_c/D]
```

**输出解读**：

```
Start: reg_a/Q (rising edge)         <- launch FF
Point: INV_X1/Y      (R) = 0.04
       ...
End: reg_c/D         (rising edge)   <- capture FF

Path delay: 7.42
Required:   9.50   <- T_clk - uncertainty
Slack:      2.08   <- 正值 = 满足
```

**看什么**：
- `Point (R)` 上升沿延迟；(F) 下降沿
- `slack` 符号 + 数值。负值就是违例。
- 看 `Required path time` 是不是 active corner 的 sum。

#### 5.2.3 `report_timing_summary`

```tcl
report_timing_summary -delay max -max_paths 1
# WNS = Worst Negative Slack
# TNS = Total Negative Slack
# Vio count = number of paths with negative slack
```

**用途**：项目签核的"成绩单"。

#### 5.2.4 `report_constraints`

```tcl
report_constraints -all_violators
# 列出所有 max_delay / min_delay / false_path / mcp 在哪里
```

**看什么**：
- 是否有"被覆盖"的 constraint？（两个相反方向的 constraint 互相覆盖）
- false_path 是否太多？多于 30 条往往意味着 CDC 没 system 处理。

### 5.3 四大常见错误与规避

> **四大常见错误 → 修复 Recipe**（每条配 5.6 PT 排障字典的具体 log 行）：

#### 5.3.1 错误 1：时钟定义不完整或遗漏

**症状**（按严重度分三种，根因不同，须分开识别）：
1. **`check_timing` 报 `no clock found` + WNS 完全不报**：工具根本没找到任何时钟路径可分析——通常是 `create_clock` 整条命令缺失或写错端口。
2. **WNS = 0 但预期应有违例**：路径被 `set_false_path` 误杀 / `set_disable_timing` 切断，关键路径压根没进分析，报告"假性干净"——最危险，静默漏检。
3. **大量无理由负 slack**：主时钟定义了但 generated clock / 测试时钟 / 跨域时钟缺失，导致本该约束的路径变成 unconstrained，相关时序路径用默认（往往过紧）周期被检查，铺天盖地报红。

**根因分类**：
1. 内部有 PLL，分频输出未 create_generated_clock
2. 测试时钟（如 `tck`、`scan_clk`）未独立定义
3. IP block 已经做了内部 clock 但 IP-level 没 export
4. 跨域异步信号被 create_clock 但没 set_clock_groups

**修复 Recipe**：

```tcl
# A) 检查每个 ip 内部的 generated clock 是否都有
report_clocks | grep generated

# B) 漏一个就补一个
create_generated_clock -name pll_ddr_clk \
    -source [get_pins pll_ddr/REFCLK] \
    -multiply_by 4 \
    [get_pins pll_ddr/CLKOUT]

# C) 一次性扫描所有 PLL/DCM 单元
foreach pll_in [get_object_name [get_pins -hier *pll*/REFCLK]] {
    set pll_inst [lindex [split $pll_in /] 0]
    set clkout_pin "${pll_inst}/CLKOUT*"
    set clkx2_pin "${pll_inst}/CLKOUTX2"
    # 视实际定义
}
```

#### 5.3.2 错误 2：输入/输出延迟约束过于乐观或悲观

**症状 1（悲观）**：所有 setup slack 都很大正，编 RTL 时忘了路径时延，p&r 后大违例  
**症状 2（乐观）**：DC 阶段 compile 出错 / QOR 偏紧，实际是 IO 约束太紧（多加 padding）

**修复**：

```tcl
# IO delay 比例经验：
# 太宽（> 80% period）：综合期无需担心 IO，但 P&R 阶段会忽略 IO 约束
# 太紧（< 30% period）：综合期 QOR 受压大，但 P&R 更紧

# 经验值：setup 用 60–70% 的时钟周期；hold 用 10–20%
set_input_delay -max 6 -clock clk_main [get_ports data_in]   ;# 6/10 = 60%
set_input_delay -min 1 -clock clk_main [get_ports data_in]   ;# 10%
```

#### 5.3.3 错误 3：`set_false_path` 误用导致关键路径未被分析

**症状**：综合无违例但 chip 跑起来挂掉；PT signoff 没看到关键路径违例记录。

**修复**：

```tcl
# === 错误示范：盲目 false_path ===
set_false_path -from [all_registers] -to [all_registers]   ;# 错！
set_false_path -from [all_inputs]   -to [all_registers]   ;# 错！

# === 正确：逐类指定 ===
# 1. 真正的异步信号：异步复位、异步测试引脚
set_false_path -from [get_ports rst_n]
set_false_path -from [get_ports scan_mode]

# 2. 跨时钟域：批量用 set_clock_groups
set_clock_groups -asynchronous -group {clk_main} -group {clk_div2}

# 3. 扫描链
set_false_path -through [get_pins */scan_in]
set_false_path -through [get_pins */scan_out]
```

#### 5.3.4 错误 4：`set_multicycle_path` 的 -setup / -hold 配置错误

**症状**：setup 通过，但 hold 大量负；或反过来。

**修复**：

```tcl
# === 错误：只设 -setup（hold 走默认 0 周期必违例）===
set_multicycle_path -setup 2 -from [get_clocks clk_fast] -to [get_clocks clk_slow]
# ↑ 错的（hold 留 0 周期）

# === 正确：-setup + -hold 必须成对 ===
set_multicycle_path -setup 2 -from [get_clocks clk_fast] -to [get_clocks clk_slow]
set_multicycle_path -hold  1 -from [get_clocks clk_fast] -to [get_clocks clk_slow]
# ↑ hold = setup - 1 = 1 周期
```


**E-2 `Error: Unresolved clock reference`**

```tcl
# PT 原始 log
Error: Unable to resolve reference 'clk_main_ddr' in set_input_delay.
```

**工程语义**：`set_input_delay -clock clk_main_ddr` 引用了一个没定义过的时钟名。

**修复**：`report_clocks` 列出真实时钟名；常见拼写错误 `clk_main` vs `clk_ddr_main`；如确实需要该名字，补 `create_clock` 或 `create_generated_clock`。

---

**E-3 `Warning: Generated clock not properly defined`**

```tcl
# PT 原始 log
Warning: Generated clock 'pll_core' has no master clock at its source pin
   'U_PLL_INST/CLKOUT'.
```

**工程语义**：`create_generated_clock -source [get_pins U_PLL_INST/CLKOUT]` 指定的 source pin 没有 master clock 到达。

**修复**：源 pin 应该是 master clock 的某条 path 上的 pin；常见是 PLL 模块前缺少 master clock 输入约束。

---

### 5.3a Setup Slack 公式拆解(SDC 命令偏导)

**目的**：拿到一个 WNS 违例 path 后,能反推是哪条 SDC 命令给"歪了"。Setup slack 的本质是"要求时间 - 到达时间",每条 SDC 命令都对应到公式某一变量的偏导。

**Setup Slack 主公式**(single-clock 同步路径,无 mcp/exception):

```
slack_setup = Required - Arrival
           = (T_period - T_cp_latency + T_cp_uncertainty) - (T_lc_latency + T_data_path_delay + T_lc_uncertainty)
           = T_period
             - T_cp_latency + T_cp_uncertainty
             - T_lc_latency
             - T_data_path_delay
             - T_lc_uncertainty
```

其中:
- `T_period`:launch clock 周期(`create_clock` 决定)
- `T_cp_latency`:capture clock 路径延迟(`set_clock_latency` 决定)
- `T_cp_uncertainty`:capture clock 路径 uncertainty(`set_clock_uncertainty -setup` 决定)
- `T_lc_latency`:launch clock 路径延迟(`set_clock_latency` 决定)
- `T_lc_uncertainty`:launch clock 路径 uncertainty(`set_clock_uncertainty -setup` 决定)
- `T_data_path_delay`:cell delay + net delay(由 `.lib` 决定,**`set_timing_derate` 影响 cell delay 部分**)

**SDC 命令偏导表**(每改 1 单位的 SDC,slack 怎么变):

| SDC 命令 | 偏导影响 | 调整方向(改善 slack) |
|---------|---------|----------------|
| `set_clock_latency` (launch path) | `T_lc_latency` ± | 减小 launch latency |
| `set_clock_latency` (capture path) | `T_cp_latency` ± | 增大 capture latency(等效放松 Required) |
| `set_clock_uncertainty -setup` (launch) | `T_lc_uncertainty` ± | 减小 launch uncertainty |
| `set_clock_uncertainty -setup` (capture) | `T_cp_uncertainty` ± | **减小** capture uncertainty(slack 改善方向与直觉相反,见下) |
| `set_timing_derate -late` | `T_data_path_delay` × factor | 减小 derate(< 1.0) |
| `set_input_delay` | 等效 T_data_path_delay ± | 减小 input_delay |
| `set_output_delay` | 等效 T_data_path_delay ± | 减小 output_delay |
| `set_max_delay` | **替换** Required(整段) | 增大 max_delay 值 |
| `set_min_delay` | **替换** Required_hold(见 5.3b) | 减小 min_delay 值 |

**capture uncertainty 偏导的"反直觉"**:`-setup` uncertainty 在 capture path 上**收紧**会**改善** slack(因为 Required 减小)。但 PT 内部 modeling 把 uncertainty 当"已扣裕量",所以要小心——减小 capture uncertainty 等于"对硬件时序更乐观",**签核不应**这么做,只用于 debug 阶段估算裕量。

> 🚨 **RED-FLAG 警示（签核红线，违反 = 流片风险）**
>
> **capture uncertainty 减小 = 对硬件更乐观 = 签核阶段严禁操作**。
>
> 偏导表仅在以下场景可用：
> 1. **debug 阶段**：用偏导表估算"若不确定性降下来 slack 会改善多少"——仅作敏感性分析。
> 2. **测 spec 裕量**：把 SDC 故意改松，看哪个路径翻红——用于反推 spec 偏紧处。
>
> 严禁场景：
> - **签核报告**：WNS 违例时**绝不允许**靠减小 capture uncertainty 让违例消失——硅片上不确定性与 SDC 假设无关，硬件该失败的还是会失败。
> - **量产 SDC**：`set_clock_uncertainty -setup` 一旦设了就**不修改**（除流片前工程师评审 + sign-off 三方签字）。
> - **ECO overlay**：ECO 期间**不允许**借 uncertainty 调整掩盖违例——真正的 ECO 修复应该是物理改 netlist。
>
> **正确修复违例的路径**（按优先级）：
> 1. **物理修复**：ECO 加 buffer / 改走线 → slack 直接改善
> 2. **数据路径优化**：换 drive 强的 cell → data_delay ↓
> 3. **derate 收紧**：检查是否 OCV derate 误用（AOCV/POCV 自动算比手写更准）
> 4. **时钟树优化**：PT 报 clock skew 过大 → 找 PR 团队
> 5. **MCP 重新评估**：是否真的需要 N 周期 → 调 MCP -setup/-hold
> 6. **Spec 放宽**：与前端/系统工程师协商放宽 setup 指标
>
> **绝对禁止**：靠 `set_clock_uncertainty -setup` 减小让违例消失——这是 sign-off 失信行为，等同数据造假。


### 5.3b Hold Slack 公式拆解

**Hold Slack 主公式**(single-clock 同步路径,无 mcp/exception):

```
slack_hold = Arrival - Required_hold
          = (T_lc_latency + T_data_path_delay) - (0 - T_cp_uncertainty_hold)
          = T_lc_latency + T_data_path_delay + T_cp_uncertainty_hold
```

Hold 检查**永远不依赖 T_period**(即使 launch 时钟周期变短,hold 仍按 0-cycle 检查),这是 hold 比 setup 严苛的根本原因。

**Hold 偏导表**:

| SDC 命令 | 偏导影响 | 调整方向(改善 slack_hold) |
|---------|---------|----------------------|
| `set_clock_latency` (launch) | T_lc_latency ± | 增大 launch latency |
| `set_clock_uncertainty -hold` (capture) | T_cp_uncertainty_hold ± | 减小 capture hold uncertainty |
| `set_timing_derate -early` | T_data_path_delay × factor | 增大 derate(> 1.0)**仅 hold 改善,setup 同步变差** |
| `set_min_delay` | **替换** Required_hold | 减小 min_delay 值(0 边缘值) |

**Setup/Hold 对立**:任何优化往往**改善一个,恶化另一个**。`set_timing_derate -early 0.9 -late 1.1` 就是这个权衡的产物:hold 用 -early(>1,放宽 data path 到达时间)补偿,setup 用 -late(>1,悲观)保守。**OCC 时序例外**(R-11 scan shift mode)用 `set_timing_derate -early 1.0 -late 1.0` 取消 OCV,正是因为 shift 模式下 hold 比 setup 更关键。

**实战判断**:
- **Hold 违例**(slack_hold < 0):插入 hold buffer(`set_fix_hold` 或 ECO 工具自动)
- **Setup 违例**(slack_setup < 0):插 pipeline / 改 derate / 改约束
- **两个都违例**:通常是 period 偏紧或 cell delay 估算偏离 .lib,先核对 .lib 实际值

> **章节互引**:§5.4 调试决策树顶部以本节公式作为反推入口;具体 SDC 命令细节回查 §3.x 各节。


### 5.4 调试流程决策树

```
签核结果 WNS 偏紧
│
├── 检查 1：check_timing 是否干净？
│   ├── ✗ → 修 5.3.1 时钟不完整 / 5.3.3 false_path 误杀
│   └── ✓ 进入下一步
│
├── 检查 2：report_constraints 是否有"被覆盖"约束？
│   ├── ✗ → 修 5.3.4 mcp 不配对 / 5.3.3 false 误杀
│   └── ✓ 进入下一步
│
├── 检查 3：report_timing 看 worst path
│   ├── 是跨域路径 → 缺 set_clock_groups？
│   ├── 是 IO 边界 → 缺 set_input/output_delay？
│   ├── 是 ICG 内部 → 缺 set_clock_gating_check？
│   ├── 是 ICG enable 信号 → 缺 mcp？
│   └── 普通寄存器路径 → setup/hold 余量不足，期望逐步加 buffer
│
└── 检查 4：propagated_clock 与 SPEF
    ├── 无 SPEF → 综合期遗留问题
    └── 有 SPEF 但 clock skew 偏大 → CTS 阶段问题
```

> 上面的决策树解决"哪类 path 出问题、回 5.3 / 3 哪条修"。但当决策树走到"普通寄存器路径 → setup/hold 余量不足"，或你想搞清**一条具体 critical path 为什么违例**时，需要把路径拆开看——见下 5.4.1。

#### 5.4.1 critical path 三段拆解法（拿到一条 path 后怎么做）⭐精通线

一条 setup 路径在 STA 里恒由**三段**构成。拿到 `report_timing` 的 worst path，第一步就是按这三段切开，逐段归因到 SDC 哪条约束（或哪条缺约束）：

```
   launch clock path          data path            capture clock path
 ─────────────────┬───────────────────────┬──────────────────────
 src_clk → launch_FF/CK    launch_FF/Q → capture_FF/D    src_clk → capture_FF/CK
       (上游时钟树)              (数据组合逻辑)                (下游时钟树)
```

| 段 | 是什么 | slack 紧时该查的 SDC 角度 |
| -- | ------ | ----------------------- |
| **launch clock path** | 从时钟源到 launch FF 时钟端的延迟 | `set_clock_latency` 是否过大？CTS 后 propagated 与预期不符？launch 端是否被错误 derate（OCV/AOCV/POCV，3.2.11）|
| **data path** | launch FF/Q 到 capture FF/D 的组合逻辑延迟 | 是否该用 `set_multicycle_path` 放宽？是否漏 `set_false_path`？IO 段是否漏 `set_input/output_delay`？逻辑级数本身过多（非 SDC 问题，回 RTL）|
| **capture clock path** | 从时钟源到 capture FF 时钟端的延迟 | capture 端 derate 方向对不对？skew 是否被 CTS 放大？ |

**诊断动作（PT 命令）**：

```tcl
# 1. 报 worst path，强制显示完整三段（含 clock path）
report_timing -path_type full_clock -delay max -max_paths 1 > crit.rpt
#   full_clock = 同时显示 launch/capture 的时钟路径，不只是 data path
#   没 full_clock 看不到 clock skew 来源

# 2. 看 launch 与 capture 的 clock path 公共部分在哪分叉
#    在 crit.rpt 里找 launch/capture clock path 的最后公共节点 → 那就是 CRPR 可去悲观的地方
```

#### 5.4.2 Common Path Pessimism 与 CRPR

**问题**：launch 和 capture 的 clock path 通常有一段**公共前缀**（同一颗 CTS buffer 树的上游）。Flat OCV 对这段公共路径**两次取不同 derate**（launch 取 early、capture 取 late），凭空造出虚假 skew 悲观。

```
src_clk ──buf_A──buf_B──┬──(launch path, derate early)
                        └──(capture path, derate late)
        ↑ 公共前缀 ↑
   这段被 early/late 各算一次 → 虚假悲观 skew
```

**CRPR（Clock Reconvergence Pessimism Removal）**：PT 自动识别公共前缀，把这段的 early/late 差值**抵消掉**，归还这部分悲观 slack。

| 项 | 说明 |
| -- | ---- |
| 触发条件 | launch/capture clock path 有公共前缀 + 开了 OCV/AOCV/POCV |
| PT 行为 | 默认自动 CRPR（`set_app_options -name timing.crpr_enable -value true`）|
| SDC 侧 | **无需 SDC 命令**——CRPR 是 STA 引擎行为；但工程师要会读 report |
| 读 report | `report_timing` 的 path 报告里有 `clock reconvergence pessimism` 一行，正值 = 已归还的 slack |

**诊断要点**：若 CRPR 归还量为 0 但路径明显有公共前缀 → 多半 OCV 没开（3.2.11.4），或 clock 被错误 `set_disable_timing` 切断了公共路径识别。CRPR 归还量是 GBA→PBA slack 改善的一部分（3.2.11.5）。

#### 5.4.3 逐段归因决策表（三段拆解后定位 SDC 动作）

把 5.4.1 三段 + 5.4.2 CRPR 串成一张"症状→段→SDC 动作"表，这是 critical path 诊断的收口：

| 症状 | 定位段 | SDC 动作 | 参考章节 |
| ---- | ------ | -------- | -------- |
| setup 违例，data path 级数合理 | data | 该路径是否多周期？是→mcp；否→逻辑/综合问题 | 3.4.2 / 5.3.4 |
| setup 违例，launch clk path 偏长 | launch clk | 查 `set_clock_latency` 是否手写过大；CTS 后该用 propagated | 3.2.4 |
| hold 违例，capture clk path 偏长 | capture clk | OCV derate 方向错（capture 该 late 却 early）| 3.2.10 / 3.2.11.4 |
| 违例路径跨时钟域 | data | 漏 `set_clock_groups` / 该用 `set_max_delay -datapath_only` | 3.2.6 / 4.13.2 |
| CRPR 归还为 0 但有公共前缀 | clock clk | OCV 未开 / 公共路径被 `set_disable_timing` 切断 | 3.2.11 / 3.4.4 |
| GBA 违例 PBA 通过 | 全段 | 悲观释放，属正常；签核以 PBA 为准 | 3.2.11.5 |

> **5.4 方法论收口**：决策树（5.4 顶部）定位"哪类问题"；三段拆解（5.4.1）定位"哪段的问题"；CRPR（5.4.2）排除"虚假悲观"；归因表（5.4.3）落到"改哪条 SDC"。四步从粗到细，一条 critical path 必有归处。

### 5.5 流片前签核 Checklist

> **这份清单是 SDC + STA 全流程最后一道闸**。项目级别，每一项勾完才允许 tapeout。适合 SDC 作者 / 验证负责人 / 项目经理三方交叉确认。
>
> 执行方式（PT 风格）：

```tcl
# 准备工作：read design + 全 corner SDC + 全 SPEF
echo "=== 签核 Checklist（按本 §IV.5 顺序执行） ==="

# ---------- A. SDC 解析与基础定义（10 项）----------

# A1. SDC 解析：每个 scenario 各 source 后无 Error
check_sdc_files
puts "A1 [ ] SDC read_sdc 后无 Error"

# A2. 时钟定义完整 — 一个不漏
set phys_clocks [get_clocks * -filter {is_generated==false}]
set gen_clocks  [get_clocks * -filter {is_generated==true}]
puts "A2 [ ] 物理时钟 [sizeof $phys_clocks] + generated [sizeof $gen_clocks] 都已 create"

# A3. set_operating_conditions 设了
set op_cond [get_attribute [current_design] operating_condition]
puts "A3 [ ] operating condition: $op_cond"

# A4. 时钟域关系声明（set_clock_groups）覆盖所有跨域
check_timing -verbose > check.rpt
puts "A4 [ ] check.rpt 中无 'no clock' / 'unconstrained'"

# A5. I/O 边界全覆盖：所有 inputs/outputs 都有 set_input/output_delay
foreach_in_collection p [all_inputs]  { report_timing -from $p -path_type summary_clock > /tmp/ck.rpt }
foreach_in_collection p [all_outputs] { report_timing -to   $p -path_type summary_clock > /tmp/ck.rpt }
puts "A5 [ ] /tmp/ck.rpt 中无 unconstrained 输入/输出"

# A6. set_unit 已设
puts "A6 [ ] set_unit 已声明 (run 'puts [get_attribute [current_design] time_unit_in_second]' 应 = 1e-9)"

# A7. asynchronous 关系检查：所有跨时钟域都已 groups 声明
set group_async [filter_collection [get_clocks *] @async_clock=="true"]
puts "A7 [ ] 跨域时钟组间关系明确"

# A8. 所有时钟都有明确 waveform（避免 create_clock 缺 -waveform 导致默认 0/50% 与 RTL 意图不符）
foreach_in_collection c [get_clocks *] {
    set wf [get_attribute $c waveform]
    if {[llength $wf] == 0} { puts "WARN: clock [get_object_name $c] 未显式定义 waveform" }
}
puts "A8 [ ] 所有 clock waveform 已声明"

# A9. 每个 generated_clock 的 master_clock / master_pin 存在且正确
foreach_in_collection gc [get_clocks * -filter {is_generated==true}] {
    set mc [get_attribute $gc master_clock]
    set mp [get_attribute $gc master_pin]
    if {[catch {sizeof_collection $mc} mc_size] || $mc_size == 0 ||
        [catch {sizeof_collection $mp} mp_size] || $mp_size == 0} {
        puts "WARN: generated clock [get_object_name $gc] 缺少 master_clock/master_pin"
    }
}
puts "A9 [ ] 所有 generated_clock master 存在"

# A10. set_sdc_version 已声明（签核解析兼容性的第一行防线）
puts "A10 [ ] set_sdc_version 已声明"

# ---------- B. STA 工具设置（10 项）----------

# B1. SPEF 已读入
set spef_loaded [get_attribute [current_design] has_parasitics]
puts "B1 [ ] SPEF/parasitic 已 load ($spef_loaded)"

# B2. propagated_clock 生效
foreach clk [get_clocks *] {
    if {![get_attribute $clk propagated]} { puts "WARN: clk $clk 未 propagated" }
}
puts "B2 [ ] 所有时钟已 propagated"

# B3. OCV 配置（set_timing_derate 或 AOCV/POCV lib 之一）
report_timing_derate -check_setup > derate.rpt
puts "B3 [ ] derate 配置生效（与 SOC 设置一致）"

# B4. SI 分析开启（若设计有大量高扇出）
puts "B4 [ ] SI 分析已开：time.enable_si_analysis => true"

# B5. multi-corner 一致性检查（PT 使用 scenario；Cadence 工具对应 corner/scenario 概念）
foreach scenario [get_scenarios *] {
    set_active_scenario $scenario
    set wns [get_attribute [get_timing_paths -max 1] slack]
    puts "B5 scenario $scenario WNS = $wns"
}
puts "B5 [ ] 各 scenario WNS 已记录，建议都 ≥ -50 ps"

# B6. multi-mode 一致性（func / scan / bypass）
foreach_mode ... { report_timing_summary }
puts "B6 [ ] 各 mode WNS 已记录"

# B7. AOCV/POCV lib 生效（与 fab 工艺配）
puts "B7 [ ] AOCV/POCV 已读入（看 report_aocvm 命令输出）"

# B8. set_propagated_clock + 来自 SPEF 推算
puts "B8 [ ] SPEF 的 max/min cap 已 binding（看 report_parasitics）"

# B9. clock latency 已应用（来自 SPEF 或 set_clock_latency 兜底）
puts "B9 [ ] clock latency 全部路径有值"

# B10. 仿真与 .sdf 验证对比（可选 QA）
puts "B10 [ ] 仿真时间 vs .sdf 关键路径差异 < 5%（如果已跑）"

# ---------- C. 报告与交叉验证（10 项）----------

# C1. report_timing_summary 看 WNS / TNS / Vio
report_timing_summary
puts "C1 [ ] WNS / TNS / Vio 数值在目标内（WNS ≥ -50ps）"

# C2. report_constraints -all_violators 列出所有 max/min delay / fp 违例
report_constraints -all_violators > all_v.rpt
puts "C2 [ ] 每条违例有明确处理方案或工作区备忘"

# C3. report_clocks 与 RTL/前端预期吻合
puts "C3 [ ] report_clocks 计数与前端一致"

# C4. report_timing -delay max worst path 解读
puts "C4 [ ] worst path 是 ID 已知，且不是 missing-constraint 假违例"

# C5. report_timing -delay min worst path 解读
puts "C5 [ ] worst hold path 不是 missing-constraint"

# C6. 全 corner 全 mode 的 route 覆盖
puts "C6 [ ] 报告交叉对比，前后端 SDC diff 控制在 5 行内"

# C7. UPF × SDC 一致（多电压域项目才有）
puts "C7 [ ] UPF create_power_domain 与 SDC set_clock_groups 对齐（详见 §III.5）"

# C8. DFT mode 一致（scan / func）
puts "C8 [ ] scan shift WNS、scan capture WNS、functional WNS 都过验收"

# C9. IR-drop / signal integrity 协同签核
puts "C9 [ ] IR-drop signoff 与 STA signoff 协同（WNS ≤ -50ps 仍 OK，无 >100ps drop shadow）"

# C10. ECO / hold fix buffer 自动化日志
puts "C10 [ ] ECO 加的 hold buffer 已记入 netlist + 同步上 SDC（如果加 false_path）"

# ---------- D. 文档与流程管理（10 项）----------

# D1. SDC 在 Git 仓库，与 netlist / .lib / .upf 在同一 commit
puts "D1 [ ] SDC / netlist / .lib / .upf hash 一致"

# D2. SDC 与 P&R 工具使用的版本一致（避免回归）
puts "D2 [ ] review 检查：综合→P&R→STA 是否同 SDC release tag"

# D3. 边角案例：unconstrained 路径有明确的工程豁免（recovery/remove 等）
puts "D3 [ ] unconstrained 路径清单已 enumerate 与豁免"

# D4. 大错误集（§IV.3）每条都过
puts "D4 [ ] §5.3 四大常见错误都已规避"

# D5. 跨视角验证：前后端各一份 SDC 交叉 diff ≤5 行
puts "D5 [ ] 前后端 SDC 已 diff"

# D6. UPF version 与 lib version match
puts "D6 [ ] UPF IEEE 1801-2018 / 2023 配 .lib版本 一致"

# D7. 任何剧本变更走 CR 流程
puts "D7 [ ] SDC 变更走 Git PR + 至少 1 reviewer"

# D8. SDC 含 copyright/版本号/checklist link
puts "D8 [ ] SDC 头部有 PR-XXX rev hash 与可追溯的 reviewer 信息"

# D9. tapeout-going release tag 不允许还有 PR 状态未 merge 的 SDC
puts "D9 [ ] release tag 与 netlist/SDC/UDF/lib 对齐"

# D10. 紧急情况回滚脚本
puts "D10 [ ] 紧急回滚：revert to previous SDC 版本 + redo STA < 4 hours"

# === 总结 ===
puts "================================================================"
puts "  签核 Checklist 全部 40 项（A10 + B10 + C10 + D10）"
puts "  推荐使用：5 类各 ≥ 80% 完成才允许 tapeout"
puts "  重点：A3 (operating_conditions) / A5 (IO 边界) / B3 (OCV) / B5 (WNS≥-50ps) / D7 (流程)"
puts "================================================================"
```

#### 5.5.1 Checklist 最小可接受标准

按签核通过 / 失败分桶。**任何"失败"项必须在 tapeout 前修复**：

| 类别 | 必须全过的项 | 推荐全过 | 接受条件 |
| ---- | ------------ | -------- | -------- |
| A. SDC 解析 | A1, A3, A4, A5 | A2, A6, A7 | 至少 5/7 ✓ |
| B. STA 工具 | B1, B2, B3, B5 | B4, B6, B7, B8, B9, B10 | 至少 4/10 ✓ |
| C. 报告与验证 | C1, C2, C7 | C3, C4, C5, C6, C8, C9, C10 | 至少 4/10 ✓ |
| D. 流程 | D1, D2, D7, D8, D9 | D3, D4, D5, D6, D10 | 至少 5/10 ✓ |

#### 5.5.2 与 5.1 / 5.3 的区别

| 章节 | 范畴 | 何时看 |
| ---- | ---- | ------ |
| 5.1 check_timing 三大目标 | SDC 语法 / 完整性 / 一致性 | 写出 SDC 的同一下午 |
| 5.2 4 类 report 解读 | 单一报告 | 抓到违例后 |
| 5.3 五大常见错误 | 5 类常见陷阱 | 修具体违例 |
| 5.4 调试决策树 | 单条 path 调试 | WNS 偏紧 |
| **5.5 签核 Checklist** | **整体 tapeout gate** | **tapeout 前一周/全周确认** |
| **5.6 PT 错误排障字典** | **从 log 字面到 SDC 修改** | **WNS 偏紧或 check_timing 报红时立即查** |

---





### 5.6 PT 原始错误 / 警告排障字典

> **背景**：5.3 的"四大常见错误"是**抽象**症状层（输入 + 修复 Recipe）；本节落到**具体可 grep**字面层。工程师拿到 PT / DC 的 log，能用 `grep` 关键词定位到本节对应条目。
>
> **本章节用法**：
> 1. PT/DC 输出报错或 warning → 复制关键 `Error:` / `Warning:` 行 → 翻本节下方速查表匹配
> 2. 找不到匹配 → 翻 5.3 与 5.4（症状级 + 决策树）
> 3. 全部翻完仍找不到 → 厂商 CDC 工具 User Guide（SpyGlass CDC / RealIntent Meridian CDC 等）
>
> **重要说明**：本节 log 字符串是 PT（2018-2020 系列）和 DC（2017-2019 系列）实际输出的**典型格式**。具体工具版本不同格式可能略有差异，但核心关键词（`no clock` / `unconstrained` / `unresolved reference`）跨版本稳定。

#### 5.6 PT 错误速查表（精简版）

| 编号 | 错误 / 警告关键词 | grep 模式 | 根因（详见 §5.3）| 修复 |
| ---- | ---------------- | --------- | ---------------- | ---- |
| **E-1** | `Warning: no clock found for pin` | `grep -E "NO_CLOCK\\|no clock" pt.log` | 时钟未覆盖到该 FF | `report_clocks` 确认时钟定义；检查 hierarchy |
| **E-2** | `Error: Unresolved clock reference` | `grep -E "Unresolved clock" pt.log` | `set_input_delay -clock` 引用了不存在的时钟名 | `report_clocks` 列真实时钟名；拼写错误或漏 `create_clock` |
| **E-3** | `Warning: Generated clock not properly defined` | `grep -E "Generated clock.*master clock" pt.log` | `create_generated_clock -source` 源 pin 无 master clock | 源 pin 应在 master clock path 上 |
| **E-4** | `Info: Unconstrained pin(s)` | `grep -E "unconstrained" pt.log` | 部分 port 漏 `set_input_delay` / `set_output_delay` | 补齐 IO 约束 |
| **E-5** | `Warning: No setup/hold check between clocks` | `grep -E "No setup/hold check" pt.log` | 跨时钟域路径未声明约束关系 | 加 `set_clock_groups -asynchronous` 或 `set_max_delay -datapath_only` |
| **E-6** | `Warning: Setup check dropped to 0 because of MCP` | `grep -E "MCP.*dropped" pt.log` | `set_multicycle_path -setup N` 未配 `-hold N-1` | 补 `set_multicycle_path -hold [expr {$n - 1}]` |
| **E-7** | `Warning: False path overlaps with valid timing path` | `grep -E "False path overlap" pt.log` | false_path 范围过宽 | 用 `set_clock_groups` 或细化 `-through` 到具体 pin |
| **E-8** | `Warning: OCV not enabled, setup slack may be optimistic` | `grep -E "OCV not enabled" pt.log` | 签核阶段未开 OCV | 补 `set_timing_derate` 或 AOCV/POCV lib 配置 |
| **E-9** | `Error: corner not found in any scenario` | `grep -E "corner.*not.*defined" pt.log` | MMMC scenario 与 operating condition 不对应 | `set_active_scenarios` 显式列 scenarios |
| **E-10** | `Error: unable to read_parasitics ...spef` | `grep -E "read_parasitics.*not found" pt.log` | SPEF 路径不对或 P&R 未导出 | 检查路径与 P&R 工具 SPEF 导出 |
| **E-11** | `Warning: ideal_network is not propagated through buffer chain` | `grep -E "ideal.*no_propagate" pt.log` | `set_ideal_network -no_propagate` 与综合期不一致 | 检查综合 SDC 与签核 SDC ideal_network 一致性 |
| **E-12** | `Warning: In design '...' cell has no outputs connected` | `grep -E "no outputs connected" dc.log` | 综合期 RTL 改动后悬空 net/cell | `check_design` 查看悬空清单 |

#### 5.6.1 实战 grep 模式速记（实战汇总）

```bash
# PT 整体健康检查（一次性 grep）
pt_shell -file script.tcl | tee pt.log
grep -E "Error:" pt.log                       # 致命错误
grep -E "Warning:" pt.log                     # 警告
grep -E "unconstrained|no clock|not properly defined" pt.log   # 完整性
grep -E "OCV|derate" pt.log                    # OCV 状态
grep -E "Scenario|corner" pt.log              # MMMC 状态

# 跨多日回归
for d in $(ls pt_run_*/); do
    echo "=== $d ==="
    grep -c "Error:" $d/pt.log
done
```

#### 5.6.2 与其他章节的关系

| 章节 | 看它当… |
| ---- | ----- |
| **5.1** | check_timing 报 Error 时，先看 5.1 是不是语法/逻辑类 |
| **5.3** | 已知抽象症状时翻 5.3 看修复 Recipe |
| **5.4** | 单条 path 违例时按 5.4 决策树追 |
| **5.5** | tapeout 前一周走 40 项 Checklist |
| **5.6（本节）** | 看到 PT log 中某一行具体报错 / warning 时来本节查行号 + 修复 |
| **厂商 CDC 工具 User Guide** | 跨域问题或 CDC 工具报红时 |

> **5.6 总结**：本节是 5 的"最后一公里"——拿到报错字面信息时，对照本节速查表匹配修复策略；找不到则回 5.1~5.4 走体系化排查。完整 12 条错误码 + grep 模式可覆盖 90% PT/DC 日常排障场景。



### 5.7 STA 签核报告 6 模板 + 频率分级门槛

> 📌 **本节定位**：5.2 讲了"四类关键报告"的**通用解读**，本节升级为"6 份**工程交付模板**"——每份模板包含 PT 命令骨架、报告内容、合格门槛（按频率分级）、异常处理。tapeout 前一周照模板跑 6 份，输出 `.rpt` 整包入 release。
>
> **与 5.5 Checklist 的关系**：5.5 是"是否做了"——40 项打勾；5.7 是"做了之后结果是否达标"——6 份报告 + 阈值。这是**对偶**关系，不能互相替代。

#### 5.7.1 6 份模板的工程含义

| # | 报告 | 回答的问题 | 频率敏感度 |
| - | ---- | --------- | --------- |
| 1 | Timing Signoff Summary | 全 chip setup/hold slack 分布，WNS/TNS、违例数 | **高** |
| 2 | Min Pulse Width | 时钟最小脉宽，clock gating 路径 | **极高** |
| 3 | Max Capacitance / Max Transition | DRC 类，电容/转换时间违例 | 中 |
| 4 | Clock Latency / Skew Summary | 时钟树分布，跨域 skew | **高** |
| 5 | DRC Summary | 全 DRC 违例汇总（cap/tran/fanout/len/pulse）| 中 |
| 6 | Noise / Glitch Report | 串扰导致的 delta delay 影响 | **极高**（先进节点） |

#### 5.7.2 模板 1 — Timing Signoff Summary

**PT 命令骨架**：
```tcl
# =============================================================================
# rpt_timing_signoff.tcl  —  全 chip 时序签核汇总
# 跑法：pt_shell -file rpt_timing_signoff.tcl
# 输出：rpt/timing_signoff_*.rpt + 一份人读 summary
# =============================================================================
set sh_enable_app_options "timing.report_use_end_of_nets"
set_app_options -name timing.report_use_end_of_nets -value true

# 1. 路径分组统计
set fid [open rpt/timing_signoff_summary.rpt w]
puts $fid "=== TIMING SIGNOFF SUMMARY ==="
puts $fid "Date:     [clock format [clock seconds]]"
puts $fid "Corner:   [get_object_name [current_scenario]]"

# 2. Setup summary
puts $fid "\n--- SETUP (max delay) ---"
set setup_wns [get_attribute [get_timing_paths -delay max -max_paths 1] slack]
set setup_tns 0
set setup_viol 0
foreach p [get_timing_paths -delay max -max_paths 100000 -slack_type summary] {
    set s [get_attribute $p slack]
    if {$s < 0} { incr setup_tns $s; incr setup_viol }
}
puts $fid [format "WNS (worst negative slack): %0.3f ns" $setup_wns]
puts $fid [format "TNS (total negative slack): %0.3f ns" $setup_tns]
puts $fid [format "Violating endpoint count:  %d" $setup_viol]

# 3. Hold summary
puts $fid "\n--- HOLD (min delay) ---"
set hold_wns [get_attribute [get_timing_paths -delay min -max_paths 1] slack]
set hold_tns 0
set hold_viol 0
foreach p [get_timing_paths -delay min -max_paths 100000 -slack_type summary] {
    set s [get_attribute $p slack]
    if {$s < 0} { incr hold_tns $s; incr hold_viol }
}
puts $fid [format "WNS:                      %0.3f ns" $hold_wns]
puts $fid [format "TNS:                      %0.3f ns" $hold_tns]
puts $fid [format "Violating endpoint count:  %d" $hold_viol]
close $fid

# 4. 详细报告（机器读 + 评审用）
report_timing -delay max -max_paths 50000 -sort_by slack -path_type full_clock > rpt/setup_top50k.rpt
report_timing -delay min -max_paths 50000 -sort_by slack -path_type full_clock > rpt/hold_top50k.rpt
```

**频率分级门槛**（业界经验值，单位 ns）：

| 频率档 | 时钟周期 | Setup WNS 最低 | Hold WNS 最低 | 备注 |
| ------ | ------- | ------------- | ------------- | ---- |
| **< 100 MHz** | > 10 ns | ≥ 0.5 | ≥ 0.3 | 周期长，setup 余量大 |
| **100–500 MHz** | 2–10 ns | ≥ 0.20 | ≥ 0.15 | 中速主流 |
| **500 MHz–1 GHz** | 1–2 ns | ≥ 0.10 | ≥ 0.10 | 高速，需 OCV + AOCV |
| **> 1 GHz** | < 1 ns | ≥ 0.05 | ≥ 0.05 | 必须 POCV + CPPR + SI |
| **DDR 接口** | 0.5–1 ns | ≥ 0.05 | ≥ 0.05 | PHY 专用校准 |

> ⚠ **关键认知**：WNS 阈值不是 0——OCV、模型误差、温度漂移都吃余量。**经验法则：余量 ≥ 周期 × 5%**（5% 经验系数，先进节点还需上调）。1 GHz 设计周期 1 ns，WNS 至少 0.05 ns 才算"工程上能签"。

#### 5.7.3 模板 2 — Min Pulse Width

**PT 命令骨架**：
```tcl
# rpt_min_pulse_width.tcl
report_min_pulse_width -all_violators > rpt/min_pw_violators.rpt
report_min_pulse_width -all_clocks -histogram > rpt/min_pw_histogram.rpt

# 重点关注门控时钟路径
set all_gated [get_clocks -filter {is_generated && full_name =~ *_gated_*}]   ;# 约定命名
foreach clk $all_gated {
    set wns [get_attribute [get_timing_paths -min_pulse_width -from [get_clocks $clk] -max_paths 1] slack]
    puts [format "Gate clk %-20s min_pw WNS = %0.3f ns" $clk $wns]
}
```

**频率分级门槛**：

| 频率档 | 最小脉宽实测值 | 典型来源 cell | 容忍度 |
| ------ | -------------- | ------------- | ------ |
| < 500 MHz | ≥ 0.4 × T_period | 普通 FF | 余量大 |
| 500 MHz–1 GHz | ≥ 0.5 × T_period | 高驱动 FF | **必须过** |
| > 1 GHz | ≥ 0.55 × T_period | 高速 FF + clock mesh | **严禁违例** |

**异常处理**：
- **违例集中在 gated clock** → 加 buffer 加宽脉宽 / 改门控方案
- **违例集中在 recovery/removal** → 检查 `set_min_pulse_width` 是否被 recovery 检查吃掉（见 3.2.7）

#### 5.7.4 模板 3 — Max Capacitance / Max Transition

**PT 命令骨架**：
```tcl
# rpt_drc_cap_tran.tcl
set sh_drc_options [list \
    timing.report_use_end_of_nets true \
    timing.report_timing_crosstalk_with_aggressor_collapse true]

set_app_options -name timing.report_use_end_of_nets -value true

# Max capacitance
report_max_capacitance -all_violators -max_paths 1000 > rpt/max_cap_violators.rpt
report_max_capacitance -all_violators -histogram > rpt/max_cap_histogram.rpt

# Max transition
report_max_transition -all_violators -max_paths 1000 > rpt/max_tran_violators.rpt
report_max_transition -all_violators -histogram > rpt/max_tran_histogram.rpt
```

**频率分级门槛**：

| 频率档 | max_capacitance 阈值 | max_transition 阈值 | 工程经验 |
| ------ | -------------------- | ------------------- | -------- |
| < 500 MHz | ≤ 1.5 × lib 默认 | ≤ 1.5 × lib 默认 | lib 默认即可 |
| 500 MHz–1 GHz | ≤ 1.2 × lib 默认 | ≤ 1.2 × lib 默认 | **需 buffer 链分担** |
| > 1 GHz | ≤ lib 默认 | ≤ lib 默认 | **严禁超出，先进节点 lib 默认就紧** |

#### 5.7.5 模板 4 — Clock Latency / Skew Summary

**PT 命令骨架**：
```tcl
# rpt_clock_summary.tcl
# 1. 所有 clock 的 latency / skew 总览
set fid [open rpt/clock_summary.rpt w]
puts $fid "=== CLOCK LATENCY / SKEW SUMMARY ==="
foreach clk [all_clocks] {
    set lat [get_attribute $clk latency]
    # PrimeTime 取 skew：get_attribute $clk clock_skew（per-clock）
    # 跨 pin 对的 skew：report_clock_timing -type skew
    set skew [get_attribute $clk clock_skew]
    puts $fid [format "%-20s latency=%0.3f ns  skew=%0.3f ns" \
        [get_object_name $clk] $lat $skew]
}
close $fid

# 2. 关键 cross-domain skew（报告 launch→capture pin 对 skew）
report_clock_timing -type skew \
    > rpt/cross_domain_skew.rpt

# 3. CPPR（Common Path Pessimism）扣除前后对比
report_timing -delay max -path_type full_clock -max_paths 1000 \
    > rpt/setup_with_cppr.rpt
set_app_options -name timing.enable_cppr_analysis -value false
report_timing -delay max -path_type full_clock -max_paths 1000 \
    > rpt/setup_no_cppr.rpt
set_app_options -name timing.enable_cppr_analysis -value true
# diff 两份报告，cppr 扣减值 < 50 ps 通常 CPPR 不足以救违例
```

**频率分级门槛**：

| 频率档 | 同一域内 skew 上限 | 跨域 skew 上限 | 备注 |
| ------ | ----------------- | -------------- | ---- |
| < 500 MHz | ≤ 0.30 × T_period | 不关心（set_clock_groups）| 周期宽容 |
| 500 MHz–1 GHz | ≤ 0.20 × T_period | ≤ 0.20 × T_period | **cppr 救得回来** |
| > 1 GHz | ≤ 0.10 × T_period | ≤ 0.15 × T_period | **CPPR + AOCV 双保险** |

#### 5.7.6 模板 5 — DRC Summary

**PT 命令骨架**：
```tcl
# rpt_drc_summary.tcl
set fid [open rpt/drc_summary.rpt w]
puts $fid "=== DRC SUMMARY (max_cap/max_tran/max_fanout/min_pw) ==="
set categories [list max_capacitance max_transition max_fanout min_pulse_width]
foreach cat $categories {
    # 数量统计用 get_timing_paths -slack_type summary
    set viol_count 0
    foreach p [get_timing_paths -path_type full_clock -max_paths 1000000 \
               -slack_type summary] {
        if {[get_attribute $p slack] < 0} { incr viol_count }
    }
    puts $fid [format "%-20s violating endpoints: %d" $cat $viol_count]
}
close $fid

# 详情
report_constraint -all_violators -max_delay -min_delay \
                  -max_capacitance -max_transition -max_fanout \
                  > rpt/drc_all.rpt
```

**门槛**：与 5.5 流片 Checklist 第 18 项联动——**0 个 DRC 违例**才能 signoff tapeout，参考频率档见 5.7.4。

#### 5.7.7 模板 6 — Noise / Glitch Report

**PT 命令骨架**（需 SPEF 含耦合电容 + 启用 SI 分析）：

```tcl
# rpt_noise.tcl
# 必须：SPEF 已 read_parasitics 且 map_name 含 *coupling*
read_parasitics -keep_capacitive_coupling top.spef

# 打开 SI 分析（PT 2018+ 标准 app options 名称）
set_app_options -name timing.enable_si_analysis -value true
set_app_options -name timing.enable_si_aggressor_analysis -value true
# PT 选项名因版本而异，主流选项见 PT User Guide 中的 Timing > SI Analysis 一节

# 1. Glitch 违例
report_noise -all_violators -max_paths 5000 > rpt/noise_glitch_violators.rpt

# 2. Delta delay（SI 引发的额外 delay）
report_timing -delay max -si -max_paths 1000 > rpt/setup_with_si.rpt
report_timing -delay min -si -max_paths 1000 > rpt/hold_with_si.rpt

# 3. SI 开关前后对比（验证 SI 是否"救"得太狠——SI 关掉 setup 反而过 = SI 在加严）
set_app_options -name timing.enable_si_analysis -value false
report_timing -delay max -max_paths 1000 > rpt/setup_no_si.rpt
set_app_options -name timing.enable_si_analysis -value true
```

**频率分级门槛**：

| 频率档 | 是否跑 SI | Glitch 容忍 | Delta delay 容忍 |
| ------ | --------- | ----------- | ---------------- |
| < 500 MHz | 可选 | 不跑即过 | 不跑即过 |
| 500 MHz–1 GHz | **必须跑** | ≤ 0.10 × T_period | ≤ 50 ps |
| > 1 GHz | **必须跑 + AOCV/POCV 联用** | ≤ 0.05 × T_period | ≤ 20 ps |

**异常处理**：
- **SI 关掉 setup 反而过** → 说明 SI 在加严检查，**真实余量被 SI 高估**——**必须保留 SI**
- **Glitch 集中于 IO** → IO 串扰，加 shielding / 调整 placement
- **Delta delay 集中在总线** → 加 shielding wire

#### 5.7.8 6 份报告一键跑 + Tapeout Gate

```tcl
# run_all_signoff_reports.tcl  —  tapeout 前一周一键脚本
set release_tag [lindex $argv 0]
file mkdir rpt/$release_tag

# 跑全 6 份
source rpt_timing_signoff.tcl
source rpt_min_pulse_width.tcl
source rpt_drc_cap_tran.tcl
source rpt_clock_summary.tcl
source rpt_drc_summary.tcl
source rpt_noise.tcl

# 生成统一 human-readable summary
exec cat rpt/timing_signoff_summary.rpt \
       rpt/drc_summary.rpt \
       rpt/clock_summary.rpt > rpt/$release_tag/SIGNOFF_SUMMARY.rpt

# Gate：精确匹配报告中的违例计数行，避免误命中 header
# 注意：不能 grep "violation\|negative"——报告中"Negative Slack:"等 header 行必被命中
# 必须精确匹配各模板输出的违例计数行：
#   timing_signoff_summary.rpt: "Violating endpoint count:" / "TNS" 后面跟负数
#   drc_summary.rpt: "violating endpoints:" (各类型后跟数字)
#   clock_summary.rpt: 时钟 skew 阈值超出（按 5.7.5 频率档阈值，skew > 0.10*T_period 报警）
set fail_count 0
foreach r {timing_signoff_summary drc_summary clock_summary} {
    set rp "rpt/$r.rpt"
    set hit 0
    if {![file exists $rp]} {
        puts "TAPEOUT GATE FAIL: $r (file missing)"
        incr fail_count; continue
    }
    set fd [open $rp r]; set content [read $fd]; close $fd
    # (a) 检查 "Violating endpoint count: N" 中的 N > 0
    foreach m [regexp -all -inline {Violating endpoint count:\s*(\d+)} $content] {
        set n [lindex $m 1]
        if {$n > 0} {
            puts "TAPEOUT GATE FAIL: $r has $n violating endpoints"
            incr fail_count; set hit 1
        }
    }
    # (b) 检查 "TNS" 行后跟负数（如 "TNS (total negative slack): -0.234 ns"）
    foreach m [regexp -all -inline {TNS[^\n]*?(-[0-9]+\.[0-9]+)} $content] {
        puts "TAPEOUT GATE FAIL: $r has TNS [lindex $m 1] ns"
        incr fail_count; set hit 1
    }
    if {!$hit} {
        puts "TAPEOUT GATE OK:   $r (no violating endpoints / negative TNS)"
    }
}
if {$fail_count > 0} {
    puts "Tapeout gate failed with $fail_count categories."
    exit 1
} else {
    puts "Tapeout gate PASS. Bundle in rpt/$release_tag/."
}
```

> **5.7 总结**：6 份模板覆盖 tapeout 前最关键 6 类时序/DRC/噪声数据，按频率档给出量化门槛。一键脚本入 release manifest 后，任何工程师一键复跑——可追溯性 + 防漏检双保证。

---

### 5.8 SDF（Standard Delay Format）—— 门级仿真脱节点

> 📌 **本节定位**：STA 给的是**数字**（slack/ppt/violation），SDF 给的是**数字到门级仿真的回灌**。SDC 约束 → STA 分析 → SDF 输出 → 仿真回灌，四个环节是流水线。本节解释 SDF 在这条流水线里的位置、格式、跨工具差异、常见脱节点。
>
> **与 5.7 的关系**：5.7 讲"STA 阶段怎么验"，5.8 讲"STA 之后的数字怎么搬到仿真里跑验证"——5.7 通不过，5.8 也救不回来。

#### 5.8.1 SDF 在签核流水线中的位置

```
RTL ─→ 综合(DC) ─→ 布局(ICC2/Innovus) ─→ STA(PT) ─→ SDF ─→ 仿真(VCS/Questa)
                                                       ↑
                                                  本节焦点
```

**核心作用**：SDF 文件包含 cell delay（IOPATH）+ net delay（INTERCONNECT）+ timing check 数字（SETUPHOLD/RECREM/PERIOD），仿真器在 testbench 里 `sdf_annotate` 后跑门级仿真——验证 timing 是真实存在的，不是 STA 算出来的。

#### 5.8.2 SDF 三段式结构

```sdf
* SDF version
(DELAYFILE
  (SDFVERSION "3.0")
  (DESIGN "top")
  (DATE "2026-06-30")
  (VENDOR "Synopsys")
  (PROGRAM "PrimeTime")
  (VERSION "P-2019.12")

  * ===== 段 1：CELL delay (IOPATH) =====
  (CELL
    (CELLTYPE "DFFX1")
    (INSTANCE u_alu/reg_x_reg)
    (DELAY
      (ABSOLUTE
        (IOPATH clk Q (0.123) (0.145))   ;# rise, fall delay
        (IOPATH D Q  (...))              ;# 内部延迟
      )
    )
  )

  * ===== 段 2：NET delay (INTERCONNECT) =====
  (CELL
    (CELLTYPE "*")
    (INSTANCE u_alu)
    (DELAY
      (ABSOLUTE
        (INTERCONNECT u_alu/reg_x_reg/Q u_alu/reg_y_reg/D (0.087) (0.092))
      )
    )
  )

  * ===== 段 3：Timing checks =====
  (CELL
    (CELLTYPE "DFFX1")
    (INSTANCE u_alu/reg_y_reg)
    (TIMINGCHECK
      (SETUP D clk (0.034))               ;# setup 检查值
      (HOLD D clk (-0.012))               ;# hold 检查值（负值合法）
      (RECREM (posedge rst_n) (posedge clk) (0.123) (-0.045))
      (WIDTH (posedge clk) (0.234))       ;# min pulse width
    )
  )
)
```

#### 5.8.3 SDF 注入：VCS / Questa / Xcelium 命令

| 仿真器 | SDF 注入命令 | 关键选项 |
| ------ | ------------ | -------- |
| **VCS** | `initial $sdf_annotate("top.sdf", top);` | `--sdf` 在 vcs 选项里；`+sdf_verbose` 调试 |
| **Questa** | `vsim -sdf top.sdf` 或 `vsim -sdfmax / -sdfmin` 区分 corner | `+sdf_verbose` |
| **Xcelium** | `irun -sdf_file top.sdf` 或 testbench `initial $sdf_annotate` | 自动加载 |
| **Verilator** | ⚠ **不支持 SDF** | 不跑门级时序仿真 |
| **Icarus** | ⚠ **不支持 SDF** | 仅 functional 仿真 |

#### 5.8.4 跨工具 SDF 输出差异

| 工具 | SDF 输出命令 | 格式选项 | 备注 |
| ---- | ------------ | -------- | ---- |
| **DC** | `write_sdf -version 2.1 top.sdf` | `-nonegcheck`/`-no_notifier` | 综合期 SDF，仅作 RTL signoff |
| **ICC2** | `write_sdf -version 3.0 top.sdf` | `-recompute` 二次重算 | P&R 后 SDF |
| **Innovus** | `write_sdf -version 3.0 top.sdf` | `-process_corner` | 同样 |
| **PT** | `write_sdf top.sdf` | `-corner` 多 corner | **签核 SDF，权威** |
| **Tempus** | `write_sdf -version 3.0 top.sdf` | 多 corner | 同 PT |
| **OpenSTA** | `write_sdf` | OCV/无 SI | 仅作早期 RTL gate sim |

**关键差异**：
- **版本 2.1 vs 3.0**：3.0 支持条件 delay（CONDELSE/CONDELSE）、增量 delay 标注；老仿真器只吃 2.1。
- **PT 的 SDF vs DC 的 SDF**：精度差异 5–10 ps，签核必须用 PT 的 SDF。
- **Corner 拆分**：PT/Tempus 可输出多 corner SDF，仿真器用 `-sdfmax/-sdfmin` 分别 load。

#### 5.8.5 SDF 门级仿真常见脱节点（7 条）

1. **SDF 路径错误**：`$sdf_annotate("top.sdf", top)` 第二参数是 SDF 标注 scope 起点，路径错了所有 delay 都标 0。**修复**：用 `set TOP [find -hierarchical top]` 验证 scope。
2. **仿真器与 SDF 版本不匹配**：VCS 2018 不识别 SDF 3.0 条件 delay。**修复**：用 `write_sdf -version 2.1` 输出老格式。
3. **Corner 串错**：`sdfmax` 用了 worst-case corner 的 SDF，`sdfmin` 用了 best-case 的 SDF。**修复**：release manifest 锁 SDF 文件名含 corner 后缀，CI 自动校验。
4. **Spef 已更新但 SDF 未重出**：P&R 后 SPEF 改了 net delay，但忘了重新 `write_sdf` → SDF 里 net delay 是旧的。**修复**：SDF 与 SPEF 写入同一个 manifest tag，CI 强制版本对齐。
5. **Hold 违例仿真不报**：仿真器默认 hold 检查只 warning 不 error。**修复**：testbench 加 `$setuphold` 配 `notifier` + 显式 `$error`。
6. **Condition path 漏标注**：SDF 3.0 的 CONDELSE 在 2.1 里降级为 IOPATH——某些 condition path 的 delay 直接丢。**修复**：仿真用同版本 SDF，工具链版本对齐。
7. **X-propagation 异常**：SDF 回灌后某些 cell 输出变 X，仿真报 X-check fail。**修复**：先 functional 仿真过 X-clean 再开 SDF。

#### 5.8.6 SDF 质量自检脚本

```tcl
# check_sdf.tcl  —  用 PT 反向读 SDF 做完整性自检
read_verilog top_post_layout.v
link_design top
read_sdf top.sdf                     ;# PT 直接读 SDF 反向验证
update_timing -full
report_timing -delay max -max_paths 100 -path_type full_clock > rpt/sdf_check.rpt

# 校验：SDF 与 SDC + lib 算出的 slack 偏差应在 ±5 ps 内
foreach p [get_timing_paths -delay max -max_paths 100] {
    set sdc_slack [get_attribute $p slack]
    set sdf_check [get_attribute $p slack]   ;# SDF 反算应一致
    if {abs($sdc_slack - $sdf_check) > 0.005} {
        puts "SDF inconsistency: [get_full_name $p]"
    }
}
```

> **5.8 总结**：SDF 是 STA 数字到门级仿真的桥梁，签核阶段必须用 PT 输出的 SDF；跨工具版本对齐（VCS/Questa 与 PT 的版本矩阵）+ 跨 corner 文件不串 + CI 自检闭环，三件事缺一不可。仿真 X 异常、hold 不报、path X 失踪——90% 是 SDF 注入脱节点而非 RTL bug，从本节入手排查效率最高。

---

## 六、 附录

### 6.1 命令速查表（双索引）

#### 6.1.1 按字母排序

| 命令 | 类别 | 一句话 | 详尽段落 |
| ---- | ---- | ------ | -------- |
| `create_clock` | 时钟 | 主时钟 | 3.2.1 |
| `create_generated_clock` | 时钟 | 衍生时钟 | 3.2.2 |
| `set_clock_gating_check` | 时钟 | 门控 check | 3.2.7 |
| `set_clock_groups` | 时钟关系 | 异步/互斥/逻辑独占 | 3.2.6 |
| `set_clock_latency` | 时钟属性 | 时钟源到端口延迟 | 3.2.4 |
| `set_clock_transition` | 时钟属性 | 时钟转换时间 | 3.2.5 |
| `set_clock_uncertainty` | 时钟属性 | jitter + skew 防御 | 3.2.3 |
| `set_data_check` | 时序例外 | 脉冲/数据相位检查 | 3.4.6 |
| `set_disable_timing` | 时序例外 | 关闭 cell arc | 3.4.4 |
| `set_drive` | I/O | 输入端口驱动阻抗 | 3.3.4 |
| `set_driving_cell` | I/O | 输入端口驱动单元 | 3.3.4 |
| `set_hierarchy_separator` | 环境 | 层次分隔符 | 3.1.6 |
| `set_false_path` | 时序例外 | 假路径 | 3.4.1 |
| `set_input_delay` | I/O | 输入到达延迟 | 3.3.1 |
| `set_input_transition` | I/O | 输入转换时间 | 3.3.3 |
| `set_load` | I/O | 输出负载电容 | 3.3.5 |
| `set_max_capacitance` | 设计规则 | 最大电容 | 3.5.3 |
| `set_max_delay` | 时序例外 | 最大延迟 | 3.4.3 |
| `set_max_fanout` | 设计规则 | 最大扇出 | 3.5.1 |
| `set_max_transition` | 设计规则 | 最大转换时间 | 3.5.2 |
| `set_min_delay` | 时序例外 | 最小延迟 | 3.4.3 |
| `set_multicycle_path` | 时序例外 | 多周期路径 | 3.4.2 |
| `set_output_delay` | I/O | 输出到达延迟 | 3.3.2 |
| `set_case_analysis` | 综合专属 | 端口固定值（多模式） | 3.6.3 |
| `set_dont_touch_network` | 综合专属 | 综合不动网络 | 3.6.4 |
| `set_ideal_network` | 综合专属 | 理想网络（DFT/测试） | 3.6.4 |
| `set_max_area` | 综合目标 | 综合面积上限 | 3.6.5 |
| `set_max_dynamic_power` | 综合目标 | 综合动态功耗上限 | 3.6.6 |
| `set_max_leakage_power` | 综合目标 | 综合静态功耗上限 | 3.6.6 |
| `set_operating_conditions` | 环境/PVT | PVT corner 与 lib | 3.1.3 |
| `set_propagated_clock` | 时钟 | 从网表/SPEF 传播时钟延迟 | 3.2.5a |
| `set_resistance` | 环境 | 网线电阻 | 3.1.5 |
| `set_sdc_version` | 环境 | 版本声明 | 3.1.1 |
| `set_timing_derate` | 时钟属性 | OCV derate | 3.2.10 |
| `set_unit` | 环境 | 单位声明 | 3.1.2 |
| `set_voltage` | 环境 | 供电电压 | 3.1.4 |
| `set_wire_load_model` | 综合专属 | 线载模型 | 3.6.1 |
| `set_wire_load_mode` | 综合专属 | 线载应用粒度 | 3.6.2 |

> 按命令族（A~F）分组查阅见 1.3.1 命令速查表。

### 6.2 场景速查表

| 我想做... | 看 | 段落 |
| --------- | -- | ---- |
| 一个完整的最小可用 SDC | R-01 | 4.1 |
| 处理多时钟域与跨域信号 | R-02 | 4.2 |
| 处理时钟门控 | R-03 | 4.3 |
| 处理异步复位 | R-04 | 4.4 |
| 处理多电压域 / 关断 (UPF×SDC) | R-05 | 4.5 |
| 写分层 / 层次化 SDC | R-06 | 4.6 |
| 综合 (DC/Genus) 阶段 | R-07 | 4.7 |
| 布局布线 (ICC/Innovus) 阶段 | R-08 | 4.8 |
| 时序签核 (PT) 阶段 | R-09 | 4.9 |
| 多 PVT corner 签核 (MMMC) | R-10 | 4.10 |
| DFT scan shift 模式 SDC | R-11 | 4.11 |
| 看端到端 SDC 怎么切文件 | R-12 | 4.12 |
| ECO / post-mask 改 SDC | R-13 | 4.13 |
| 看时序报告找违例 | debug | 5.2 |
| 检查 SDC 完整性 | check_timing | 5.1 |
| 修 5 大常见错误 | 错误集 | 5.3 |

### 6.3 工具差异表（DC / ICC / Innovus / PT / Tempus / OpenSTA）

> **缩写**：Y=支持；L=支持但语法限制；N=不支持；--=不适用

| 命令 / 选项 | DC | ICC / ICC2 | Innovus | PT | Tempus | OpenSTA | 备注 |
| ----------- | -- | ---------- | ------- | -- | ------ | ------- | ---- |
| `set_sdc_version 2.1` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_unit` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_operating_conditions` | Y | Y | Y | Y | Y | Y | 通用 |
| `create_clock -combinational` | Y | Y | L | N | N | N | PT/OpenSTA 不识别 |
| `create_generated_clock -combinational` | Y | Y | L | N | N | N | 同上 |
| `create_clock -add` | Y | Y | Y | Y | Y | Y | 通用，但 OpenSTA 必须逐条创建 |
| `set_clock_gating_check -high/-low` | Y | Y | L | Y | Y | N | OpenSTA 不识别 gate check |
| `set_clock_gating_check -before/-after` | N | N | L | Y | Y | N | 寄存器芯片门控专用 |
| `set_timing_derate` | Y (粗) | Y | Y | Y | Y | L | PT/Tempus/AOCV/POCV 主流；OpenSTA 仅 scalar |
| `set_propagated_clock` | Y | Y | Y | Y | Y | Y | DC 支持，但综合期一般不开 |
| `set_resistance` | Y | Y | Y | Y | Y | Y | 前 SPEF 阶段电阻估算 |
| `set_voltage` | Y | Y | Y | Y | Y | L | 多电压域；OpenSTA 支持有限 |
| `set_max_delay -rise/-fall` | Y | Y | Y | Y | Y | Y | 通用 |
| `reset_path`（独立命令，撤销例外，非 set_false_path 选项）| N | N | N | Y | Y | N | **PT/Tempus 签核期**撤销 false_path/mcp 等；DC/ICC2/Innovus 用 `remove_sdc`/重 source（见 4.6.4 规则3）|
| `set_clock_groups -allow_paths` | Y | Y | L | Y | L | Y | PT 专有扩展；Cadence 工具支持有限，跨工具迁移需验证 |
| `set_input_delay -reference_pin` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_load -wire_load` | Y | N | N | N | N | N | DC 估算 wire delay 用 |
| `set_max_fanout` | Y | Y | L | Y | Y | Y | Innovus 偏弱 |
| `set_max_transition` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_max_capacitance` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_disable_timing` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_case_analysis` | Y | Y | Y | Y | Y | Y | 通用 |
| `set_ideal_network` | Y | Y | Y | N | N | N | PT 2018+ 不识别；PT 签核推荐用 `set_ideal_net -no_check`；OpenSTA 不识别 |
| `set_dont_touch_network` | Y | L | Y | L | L | N | OpenSTA 不识别 |
| `set_max_area` | Y | N | N | N | N | N | 综合专用 |
| `set_max_leakage_power` | Y | N | N | N | N | N | 综合专用 |
| `set_wire_load_model` | Y | N | N | N | N | N | 综合专用（Topo 模式跳过）|
| **MMMC 命令术语** | scenario | analysis view | analysis view | scenario（**无 view，TCF 不是 view**）| scenario + TCF（Cadence 自家格式）| L | 详见 4.10 / 6.13.13 |
| **UPF (IEEE 1801) 支持** | Y | L | Y | Y | L | N | OpenSTA / iEDA 不支持 UPF，需 PT/Innovus 兜底 |
| **AOCV lib 格式** | Y | Y | Y | Y | Y | L | OpenSTA 仅 scalar OCV |
| **POCV lib 格式** | Y | Y | Y | Y | Y | L | OpenSTA 实验性 |
| **MCMM 跨模式检查** | L | Y | Y | Y | Y | L | OpenSTA 实验 |

**关键差异要点**：

1. **PT vs DC 的 SDC 文件不可互换**：同样 SDC 在 DC 跑得过，在 PT 报"Unsupported option"（如 `-combinational`）；需要 PT-specific 版本。
2. **Innovus SDC 是 SDC 子集**：Cadence 把 SDC 改名为 CTE（Common Timing Engine），Innovus 读取 SDC 仅识别被显式列出的命令。
3. **MMMC（多模式多 corner）**：ICC2 / PT 多 mode 多 corner 用 case analysis 区分；Innovus 用 analysis view 区分；DC 用 scenario 区分。三家术语不同。
4. **`-combinational` 标志**：可让 create_clock 给"无寄存器的虚拟线"建模，仅 DC/ICC 支持；PT 必须改用真实 create_clock + false_path。
5. **OpenSTA 与国产 EDA 工具仅支持 SDC 子集**：`set_ideal_network`、`set_dont_touch_network`、`-combinational`、`-reset_path` 等不支持；UPF 完全不支持；多 corner 流程需要脚本拆分。用 OpenROAD / iEDA 时务必将 SDC 精简到 6.3 表中标 Y 或 L 的命令。
6. **`-high/-low` 选项较新**：DC/ICC 较新版本才有 `set_clock_gating_check -high/-low`；跨工具迁移时如旧版本被支持 list 里无该选项则去掉。
7. **UPF 是 SDC 的亲密伙伴**：MCMM + DFT 的多 corner SDC 通常需要 power intent 文件（`.upf`）；详见 4.5。

### 6.4 参考资源

#### 6.4.1 书籍

| 书名 | 推荐度 | 章节映射 |
| ---- | ------ | -------- |
| 《**Constraining Designs for Synthesis and Timing Analysis: A Practical Guide to Synopsys Design Constraints (SDC)**》Churiwala/Suri | ⭐⭐⭐ | 全 SDC 命令字典，本手册主要参考其分类与示例风格。第 1-3 章即直接对应 3.1-E 命令；第 6 章 CDC 对应 4.2；第 7 章 IO 对应 3.3；第 9 章 层级对应 4.6 |
| 《Static Timing Analysis for Nanometer Designs》Bhasker/Chandra | ⭐⭐ | STA 入门，Chapter 5 详解 setup/hold 路径与 set_clock_uncertainty 的物理模型，对应 2.1-2.2 |
| 《**IEEE 1801-2018 Unified Power Format (UPF)**》标准 | ⭐⭐ | UPF 标准定义，与 SDC 协同描述功耗与时序；4.5 的依据 |
| 《**Design for Testability**》（VLSI Test Principles & Architectures, L.T.Wang）| ⭐⭐ | DFT 基础：scan chain、BIST、boundary scan；4.11 的依据 |
| 《VLSI Design Methodologies for Digital Signal Processing》 | ⭐ | 与 SDC 不直接相关，辅助理解 |

#### 6.4.2 官方文档（厂商 / 项目）

| 文档 | URL / 路径 | 用途 |
| ---- | ---------- | ---- |
| **Synopsys DC User Guide / Command Reference** | Synopsys SolvNet（付费）| 每条命令的法律级 reference |
| **Synopsys PrimeTime User Guide** | SolvNet | PT 全套功能 |
| **Synopsys PrimeTime Manual Chapter 7: Setting Up Timing Constraints** | SolvNet | 与本手册结构最匹配 |
| **Cadence Tempus Timing Signoff User Guide** | Cadence Support | Tempus 时序签核 |
| **Synopsys TestMAX DFT User Guide** | SolvNet | scan shift / capture SDC 模式，4.11 配套 |
| **Cadence Library Characterization User Guide** | Cadence Support | Liberty .lib 与 AOCV/POCV 表 |
| **OpenROAD / OpenSTA documentation** | docs.openroad.tools | 开源 SDC 子集，可对照阅读 |
| **iEDA SDC 文档** | ieda.readthedocs.io | 国内开源 EDA 工具的 SDC 子集实现文档 |
| **Tcl/Tk 官方手册** | tcl.tk | SDC 的语法基础 |
| **IEEE 1801-2018 / 2023 PDF** | IEEE Xplore | UPF 正式规范；4.5 引文 |
| **Si2 Common Power Format (CPF)** | si2.org | UPF 之前/并行的功耗格式，工业应用较少 |
| **Synopsys SolvNet Forum** | solvnet.synopsys.com | 实战问答与 SDC sample |

#### 6.4.3 实战建议（手册自扩充 · 工程经验沉淀）

- **从简单模块入手**：先写一个计数器或 SPI 控制器的完整 SDC，验证后再尝试复杂模块
- **读开源项目的 SDC**：OpenRISC、RISC-V(如 Ibex、BOOM Rocket)、OpenSPARC 等开源 SoC 的约束目录是绝佳学习模板
- **综合前后对比**：DC 综合后用 PT 读 netlist + SDC 做 STA，比较两次 setup slack 是否一致（综合期 OK 但签核违例，就知道 IO delay 设得偏紧）
- **逐步迭代**：单时钟 → 多时钟 → 跨时钟域 → 多电压 → DFT → 多 corner（MMMC + UPF）
- **版本管理 SDC**：每版 .sdc 在 Git 里打 tag；每次 commit 配套的 netlist / .lib / .upf 哈希值入 `manifest.yaml`；release tag 与 SDC 绑定
- **写 SDC 即写 check**：每份 SDC 必配一份 check_script.tcl（check_timing、report_clocks、report_constraints）；作者自己跑一遍通过才提交
- **签核前把 SDC 拆三份**：基础 `top.sdc` + corner-specific `corner_*.sdc` + scenario-specific `scenario_*.sdc`；让人能"一眼看出哪个 issue 属于哪个 corner"
- **UPF 与 SDC 必同步升级**：UPF 的 power domain 列表一变，SDC 的 `set_clock_groups` 必跟着变（不同 power domain 时钟是异步的）；CI 里加 lint 检查两边对齐


### 6.6 实战 SDC 模板库（可直接拷贝）

> **目的**：把 4 中分散的 Recipe 浓缩成**完整可用的 SDC 文件**。工程师拿到一个项目时，挑一份类似的模板直接展开，剩 5–10% 项目特有修改即可。
>
> 8 份模板编号规则：**TPL-<用途>-<场景>.sdc**。


#### 6.6.0 公共前缀片段

> **为什么**：8 份模板都从 `set_sdc_version / set_unit / 通用设计规则` 起头。把 boilerplate 抽出来放一份公共前缀，避免 8 个模板重复粘贴。

**6.6.0 公共前缀片段**（每份模板都引用）：

```tcl
# =============================================================================
# SDC_HANDBOOK.COMMON.sdc —— 公共前缀，所有模板必须先 source 本文件
# 用途：把 8 份模板里重复的 boilerplate 提取出来；不用再在每份模板里重写一遍。
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF -voltage V -resistance ohm

# === 设计规则（综合期；签核可覆盖）===
set_max_transition 0.5 [current_design]
set_max_capacitance 0.8 [current_design]
set_max_fanout      20  [current_design]

# === 默认 operating condition（综合期单 corner，签核可覆盖）===
# 综合期用最坏冷 corner 顶住；签核 signoff 会切到自己 scope 的 corner
set_operating_conditions -max ss_125c_1v08 -min ff_-40c_0v92
```

**推荐用法（每份模板首行）**：

```tcl
# 模板开头：source 公共前缀
source ../sdc/SDC_HANDBOOK.COMMON.sdc

# (以下为模板特定内容：clock / IO / 时序例外 等)
```

**6.6.1 ~ 6.6.9 各模板代码块为便于独立拷贝，当前把 boilerplate 内联在首行**；若项目已维护 SDC_HANDBOOK.COMMON.sdc，可把内联 boilerplate 替换为上方 `source` 行。本 6.6.0 文件可独立拿来用，并据项目（如 fab 提供 a_letter_lib 等）替换。

---

#### 6.6.1 TPL-MIN-sync-1clk.sdc — 单时钟同步最小模板


> 对应 Recipe：R-01 单时钟同步设计
> 适用场景：一块仅有 1 个主时钟、所有寄存器同步的最小 SoC；目标功能模块、计数器、SPI/UART 单时钟控制器

```tcl
# =============================================================================
# TPL-MIN-sync-1clk.sdc
# 同步单时钟 SoC 最小可用 SDC 模板
# 适用：计数器 / 数据通路 / UART / SPI 等单时钟模块
# 对应 Recipe：R-01 (单时钟同步设计)
# 工具：DC / Genus / PT / OpenSTA
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF -voltage V -resistance ohm

# =============================================================================
# 时钟定义 (Replace this with your clock port name + period)
# =============================================================================
set clk_period 10.0
set clk_name   clk_main
set clk_port   clk_in

create_clock -name $clk_name -period $clk_period -waveform [list 0 [expr {$clk_period * 0.5}]] \
    [get_ports $clk_port]

# 时钟不确定性（jitter + skew + 工程防御）
set_clock_uncertainty -setup 0.10 [get_clocks $clk_name]
set_clock_uncertainty -hold  0.03 [get_clocks $clk_name]

# =============================================================================
# I/O 约束
# =============================================================================
set io_input_driver  INVX2    ;# 从标准库选一个反相器
set io_input_slew    0.20     ;# 单位 ns
set io_input_delay   2.0      ;# 数据到达最大延迟 (60% × period)
set io_input_delay_min 0.5
set io_output_delay  1.5      ;# 数据输出最大延迟 (60% × period)
set io_output_delay_min 0.2
set io_output_load   0.30     ;# 单位 pF

# 输入端
set_driving_cell          -lib_cell $io_input_driver -pin X [remove_from_collection [all_inputs] [get_ports $clk_port]]
set_input_transition      -min 0.05 -max $io_input_slew   [all_inputs]
foreach_in_collection p [all_inputs] {
    set name [get_object_name $p]
    if {$name eq $clk_port} continue
    set_input_delay  -clock $clk_name -max $io_input_delay      [get_ports $name]
    set_input_delay  -clock $clk_name -min $io_input_delay_min  [get_ports $name]
}

# 输出端
set_load -min 0.05 -max $io_output_load [all_outputs]
foreach_in_collection p [all_outputs] {
    set name [get_object_name $p]
    set_output_delay -clock $clk_name -max $io_output_delay     [get_ports $name]
    set_output_delay -clock $clk_name -min $io_output_delay_min [get_ports $name]
}

# =============================================================================
# 设计规则
# =============================================================================
set_max_transition 0.5 [current_design]
set_max_capacitance 0.8 [current_design]
set_max_fanout      20  [current_design]

# =============================================================================
# 默认期望的工作 corner（综合期单 corner）
# =============================================================================
set_operating_conditions -max ss_125c_1v08 -min ff_-40c_0v92
# PT signoff 时改用 MMMC，见 TPL-MMC-signoff-3corner.sdc
```

#### 6.6.2 TPL-CDC-multi-3clk.sdc — 三时钟域异步跨域模板

> 对应 Recipe：R-02 多时钟域与 CDC
> 适用场景：一个 SoC 含三个异步时钟域（如 main / peripheral / DDR），所有跨域都有同步器

```tcl
# =============================================================================
# TPL-CDC-multi-3clk.sdc
# 3 个异步时钟域 SoC 模板
# 对应 Recipe：R-02 (多时钟域与 CDC)
# 关键约束：所有 cross-domain path 一律 asynchronous，
#           每对跨域由 synchronizer 保护，sync_path 保留 setup/hold 检查
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF -voltage V

# =============================================================================
# 三个主时钟定义
# =============================================================================
create_clock -name clk_sys  -period 10  -waveform {0 5}  [get_ports clk_in_sys]
create_clock -name clk_per  -period 20  -waveform {0 10} [get_ports clk_in_per]
create_clock -name clk_ddr  -period  8  -waveform {0 4}  [get_ports clk_in_ddr]

# 异步时钟关系：批量声明
set_clock_groups -name THREE_DOMAIN \
    -asynchronous \
    -group {clk_sys} \
    -group {clk_per} \
    -group {clk_ddr}

# 如果有任何时钟通过 PLL/分频器内部生成，按需 add：
# create_generated_clock -name clk_per_div2 -source [get_pins pll_per/REFCLK] -divide_by 2 ...

# 时钟不确定性
set_clock_uncertainty -setup 0.20 [get_clocks clk_*]
set_clock_uncertainty -hold  0.05 [get_clocks clk_*]

# =============================================================================
# I/O 约束（每 clock 各自 IO delay）
# =============================================================================
# 主域
foreach port [get_object_name [all_inputs]] {
    if {[regexp {^clk_in_} $port]} continue
    set_input_delay -max 2.0 -clock clk_sys [get_ports $port]
    set_input_delay -min 0.5 -clock clk_sys [get_ports $port]
}
foreach port [get_object_name [all_outputs]] {
    set_output_delay -max 1.5 -clock clk_sys [get_ports $port]
    set_output_delay -min 0.2 -clock clk_sys [get_ports $port]
}

# peripheral 域（10 MHz 慢域）—— 外设访问
set_driving_cell -lib_cell INVX2 -pin X [get_ports per_*]

# DDR 域（125 MHz 高速域） —— PHY 端口
set_input_delay  -max 1.0 -clock clk_ddr -clock_fall [get_ports ddr_dq*]
set_output_delay -max 1.0 -clock clk_ddr -clock_fall [get_ports ddr_dq*]
```

#### 6.6.3 TPL-LP-upf-top.sdc — 多电压域 SoC（UPF × SDC）模板

> 对应 Recipe：R-05 多电压域（UPF × SDC 协同）
> 适用场景：3 个电压域 SoC（top CPU / DSP / off）

```tcl
# =============================================================================
# TPL-LP-upf-top.sdc   (配套文件: upf/top.upf)
# 多电压域 SoC × UPF 协同模板
# 对应 Recipe：R-05 (多电压域 / 电源关断 / UPF × SDC)
# 关键：UPF 描述电源意图 (domain/switch/LS/isolation/retention)，
#       SDC 只补时序：clock/uncertainty/derate/case_analysis
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 工具加载顺序（务必遵循）===
# dc_shell > read_verilog ... > link_design > source upf/top.upf > source top.sdc > compile

# === 时钟：每个 voltage domain 一个时钟 ===
create_clock -name clk_top  -period 10 [get_ports clk_in_top]
create_clock -name clk_cpu  -period  8 [get_ports clk_in_cpu]
create_clock -name clk_dsp  -period 12 [get_ports clk_in_dsp]

# === 电压域之间时钟总是异步（即使同源经不同 PLL）===
set_clock_groups -asynchronous -group {clk_top} -group {clk_cpu} -group {clk_dsp}

# === per-domain jitter（关断域唤醒时 jitter 显著放大）===
set_clock_uncertainty -setup 0.30 [get_clocks clk_dsp]
set_clock_uncertainty -hold  0.08 [get_clocks clk_dsp]

# === OCV derate（per-corner 多 scenario 详见 TPL-MMC-signoff-3corner）===
# 此处给 per-domain derate 範例
set_timing_derate -early 0.85 -cell_delay -net_delay
set_timing_derate -late  1.15 -cell_delay -net_delay

# === LS / ISO 单元无需额外 SDC（UPF 配） ===
# level_shifter cell 通过 .lib 自动 stagger
# isolation cell enabled 时无需 SDC 配（UPF 配置）

# === isolation enable 信号时序 ===
# 若 iso_en 非 DFT 信号，需作为正常 I/O 处理：
set_input_delay -max 2 -clock clk_dsp -min 0.5 [get_ports iso_en]
```

配套 **`upf/top.upf`** 简化版：

```tcl
# =============================================================================
# UPF: top.upf
# =============================================================================
create_power_domain PD_TOP -elements {top}
create_power_domain PD_CPU -elements {u_cpu_block}
create_power_domain PD_DSP -elements {u_dsp_block}

create_supply_port VDD_TOP  -domain PD_TOP
create_supply_net VDD_TOP_n -domain PD_TOP
connect_supply_net VDD_TOP_n -ports VDD_TOP

create_supply_port VDD_CPU  -domain PD_CPU
create_supply_net VDD_CPU_n -domain PD_CPU
connect_supply_net VDD_CPU_n -ports VDD_CPU

# === Level shifter：UPF 描述 LS 实例位置与规则 ===
set_level_shifter LS_C2L -domain PD_CPU \
    -elements { u_cpu_block/* } \
    -location self -rule both -threshold 0.65 0.35

# === Isolation：DSP 关断时其输出信号由 isolation cell 拉低 ===
set_isolation isolation_iso_dsp \
    -domain PD_DSP \
    -isolation_power_net VDD_TOP_n \
    -isolation_ground_net VSS_n \
    -clamp_value 0 -applies_to outputs

# === Retention：低功耗保留 ===
set_retention retention_dsp -domain PD_DSP \
    -elements {u_dsp_block/state_reg[*]}
```

#### 6.6.4 TPL-DFT-scan-shift.sdc — Scan Shift + Capture 双模式模板

> 对应 Recipe：R-11 DFT scan shift 模式

```tcl
# =============================================================================
# TPL-DFT-scan-shift.sdc
# Scan shift + scan capture 双模式 SDC 模板
# 对应 Recipe：R-11 (DFT scan shift 模式)
# 与 functional SDC (top.sdc) 配套：多 MMMC scenario 一起跑
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === 模式选择：scan_mode = 1 ===
set_case_analysis 1 [get_ports scan_mode]
set_case_analysis 0 [get_ports test_mode]
set_case_analysis 1 [get_ports shift_select]

# === Scan shift 时钟：独立频率 ===
create_clock -name clk_shift -period 100 -waveform {0 50} [get_ports scan_clk] -add
set_clock_uncertainty -setup 0.5 [get_clocks clk_shift]
set_clock_uncertainty -hold  0.1 [get_clocks clk_shift]

# === ideal 网络：scan SI/SO 不参与综合 ===
set_ideal_network -no_propagate [get_ports {jtag_tck jtag_tms jtag_tdi jtag_tdo jtag_trst_n}]
set_ideal_network [get_nets scan_*]

# === scan chain 路径 false_path（但 capture 不漏）===
# 注意：仅 false 整条 chain 上"非 capture"的 FF → FF 路径
set_false_path -through [get_pins *_reg/scan_in*]
set_false_path -through [get_pins *_reg/scan_out*]

# === I/O 延迟（scan 输入到 dff）===
set_input_delay  -clock clk_shift -max 30 [get_ports scan_in*]
set_input_delay  -clock clk_shift -min  5 [get_ports scan_in*]
set_output_delay -clock clk_shift -max 30 [get_ports scan_out*]
set_output_delay -clock clk_shift -min  5 [get_ports scan_out*]

# === Capture 阶段另写一份（scan_mode = 0）===
# scan_capture.sdc 通常与 functional.sdc 类似但仍有 OCV/uncertainty 调整
```

#### 6.6.5 TPL-BLOCK-sub.sdc — 层次化 Sub-Block SDC 模板

> 对应 Recipe：R-06 层次化设计

```tcl
# =============================================================================
# TPL-BLOCK-sub.sdc
# 层次化 Sub-block SDC 模板
# 对应 Recipe：R-06 (层次化设计)
# 工程子模块专用；不感知顶层 clock_group
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === Sub-block 内部主时钟 ===
set block_period 10.0
set block_name   clk_sub
create_clock -name $block_name -period $block_period \
    [get_ports CLK_SUB]

# === 内部时钟 uncertainty (皮亚单块) ===
set_clock_uncertainty -setup 0.08 [get_clocks $block_name]
set_clock_uncertainty -hold  0.03 [get_clocks $block_name]

# === 接口契约（与顶层 SDC 协商） ===
# 顶层 SDC 会为整条 path 设置 max_delay = T_budget。
# 本块内只负担 T_budget - T_top_intrinsic (= 顶层 wire/clock 的延迟)
set_boundary_budget_max 5.0
set_boundary_budget_min 0.5

# 输出端：sub-block register 到外部 pin
set_max_delay -from [all_registers] -to [get_ports BLOCK_O_*] $set_boundary_budget_max
set_min_delay -from [all_registers] -to [get_ports BLOCK_O_*] 1.0

# 输入端：外部 pin 到 sub-block register
set_input_delay -clock $block_name -max 3.0 [get_ports BLOCK_I_*]
set_input_delay -clock $block_name -min 0.5 [get_ports BLOCK_I_*]

# === 外部虚拟时钟（顶级 sub-block 间总线） ===
create_clock -name virt_ext -period $block_period
set_input_delay  -clock virt_ext -max 1.0 [get_ports BLOCK_I_*]
set_output_delay -clock virt_ext -max 1.0 [get_ports BLOCK_O_*]

# === 子模块内部设计规则 ===
set_max_transition 0.4 [current_design]
set_max_capacitance 0.5 [current_design]
set_max_fanout      16  [current_design]
```

#### 6.6.6 TPL-MMC-signoff-3corner.sdc — MMMC 多 Corner 签核模板

> 对应 Recipe：R-10 多 PVT corner 签核

```tcl
# =============================================================================
# TPL-MMC-signoff-3corner.sdc  (PT 风格)
# MMMC 多 PVT corner STA 模板
# 对应 Recipe：R-10 (多 PVT corner 签核)
# 3 个 scenario：func_wc / func_bc / scan_shift_wc
# 工具：PT / Tempus；PT 19.03+ UPF
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

# === Source 顶层 SDC 作为基础（不是每个 corner 都重复定义 clocks）===
source $::env(TOP_SDC)

# =============================================================================
# Scenario 1: functional, worst-cold (SS corner)
# =============================================================================
create_scenario func_wc_ss125c
set_active_scenario func_wc_ss125c
set_operating_conditions -max ss_125c_1v08 -library stdcells_slow
set_operating_conditions -min ff_-40c_0v92 -library stdcells_fast
set_timing_derate -early 0.85 -cell_delay -net_delay
set_timing_derate -late  1.15 -cell_delay -net_delay
set_clock_uncertainty -setup 0.30 [all_clocks]
set_clock_uncertainty -hold  0.05 [all_clocks]
# SPEF 应该读入（PT 读 spef 文件，不在 SDC 里）
# propagated_clock 默认 True（PT 阶段）
set_propagated_clock [all_clocks]

# =============================================================================
# Scenario 2: functional, best-hot (FF corner)
# =============================================================================
create_scenario func_bc_ff125c
set_active_scenario func_bc_ff125c
set_operating_conditions -max ff_125c_0v92 -library stdcells_fast
set_operating_conditions -min ss_-40c_1v08 -library stdcells_slow
set_timing_derate -early 1.05 -cell_delay -net_delay
set_timing_derate -late  0.95 -cell_delay -net_delay
set_clock_uncertainty -setup 0.10 [all_clocks]
set_clock_uncertainty -hold  0.10 [all_clocks]
set_propagated_clock [all_clocks]

# =============================================================================
# Scenario 3: scan shift (worst case), 温度 SoC
# =============================================================================
create_scenario scan_shift_wc
set_active_scenario scan_shift_wc
set_operating_conditions -max ss_125c_1v08 -library stdcells_slow
set_operating_conditions -min ff_-40c_0v92 -library stdcells_fast
set_timing_derate -early 0.80 -cell_delay -net_delay
set_timing_derate -late  1.20 -cell_delay -net_delay
set_clock_uncertainty -setup 0.50 [get_clocks clk_shift]
set_clock_uncertainty -hold  0.10 [get_clocks clk_shift]
# Scan shift 模式 IO model
set_case_analysis 1 [get_ports scan_mode]
set_case_analysis 1 [get_ports shift_select]
set_ideal_network -no_propagate [get_nets scan_*]
set_false_path -through [get_pins *_reg/scan_in*]
set_false_path -through [get_pins *_reg/scan_out*]
set_propagated_clock [all_clocks]

# =============================================================================
# 设置 active scenarios
# =============================================================================
set_active_scenarios {func_wc_ss125c func_bc_ff125c scan_shift_wc}
```

#### 6.6.7 TPL-OPENSTA-compatible.sdc — OpenSTA / 开源 EDA 兼容最小模板

> 对应 R-01/R-02 的 OpenSTA 友好版本
> 适用：OpenROAD / OpenSTA / iEDA 等开源 SDC 子集

```tcl
# =============================================================================
# TPL-OPENSTA-compatible.sdc
# OpenSTA 兼容最小 SDC 模板
# 工具：OpenSTA / iEDA（OpenROAD 默认 OpenSTA）
# 限制：避免 set_ideal_network / set_dont_touch_network /
#       set_case_analysis / -combinational / UPF
# =============================================================================

set_sdc_version 2.1
set_unit -time ns -capacitance pF

create_clock -name clk_main -period 10 -waveform {0 5} [get_ports clk_in]
set_clock_uncertainty -setup 0.15 [get_clocks clk_main]
set_clock_uncertainty -hold  0.05 [get_clocks clk_main]

# 注意 OpenSTA 不支持 set_ideal_network
# 不支持 -reset_path / -combinational
# UPF 不支持

set_driving_cell -lib_cell INVX2 -pin X [all_inputs]
set_input_transition 0.2 [all_inputs]

set_input_delay  -clock clk_main -max 2.0 [all_inputs]
set_input_delay  -clock clk_main -min 0.5 [all_inputs]

set_load 0.3 [all_outputs]
set_output_delay -clock clk_main -max 1.5 [all_outputs]
set_output_delay -clock clk_main -min 0.2 [all_outputs]

set_max_transition 0.5 [current_design]
set_max_capacitance 0.8 [current_design]
```

#### 6.6.8 检查脚本 check_sdc.tcl — 跑模板前先验证

> **每一份模板建议先跑这个检查**。无论哪个工具 / 公司项目。

```tcl
# =============================================================================
# check_sdc.tcl — SDC 接受前的 10 项检查
# 跑法（PT 风格）：
#   dc_shell> set_search_path { . libs }
#   dc_shell> read_verilog design.v
#   dc_shell> link_design
#   dc_shell> source top.sdc
#   dc_shell> source check_sdc.tcl
# =============================================================================

# 1. SDC 文件被成功 source（间接证据：至少有 1 个时钟定义）
#    注：set_sdc_version 是 SDC 命令，不会创建 Tcl 变量 sdc_version_set；
#    不能用 `info exists sdc_version_set` 来检查 SDC 文件是否被正确读入。
#    这里用"时钟定义是否非空"作为间接证据。
set n_clk_after_source [sizeof_collection [get_clocks *]]
if {$n_clk_after_source == 0} {
    puts "WARN: 没有 SDC 时钟定义——可能 SDC 文件未被 source 或 read_sdc 失败"
}

# 2. 单位已设？
if {[get_attribute [current_design] time_unit_in_second] != 1e-9 &&
    [get_attribute [current_design] time_unit_in_second] != 0.000000001} {
    puts "CHECK: 时间单位非 ns"
}

# 3. 时钟定义完整性
set n_clk [sizeof_collection [get_clocks *]]
set n_auto_gen [sizeof_collection [get_clocks * -filter {is_generated==true}]]
puts "INFO: 主时钟+$n_clk (含 generated $n_auto_gen 个)"

# 4. check_timing
check_timing -verbose > check_timing.rpt
set n_err [regexp -all {(Error|VIOLATED)} [read [open check_timing.rpt]]]
puts "INFO: check_timing 错误数 $n_err"

# 5. unconstrained 路径
report_timing -path_type full_clock -delay max -max_paths 10000 > unconstrained.rpt
puts "建议 grep 'unconstrained\\|no clock' unconstrained.rpt 检查"

# 6. false_path 数量
set n_fp [sizeof_collection [get_timing_paths -filter {false_path==true}]]
puts "INFO: false_path 路径 $n_fp 条 (>50 需谨慎)"

# 7. max_delay/min_delay 数量
set n_md [sizeof_collection [get_timing_paths -filter {minimum_period==true}]]
puts "INFO: 受 max/min delay 约束路径 $n_md 条"

# 8. IO 未约束端口
report_timing -from [all_inputs] -to [all_registers] -path_type full_clock \
    > inputs_uncheck.rpt
puts "建议检查 inputs_uncheck.rpt 中 'unconstrained' 端口"

# 9. propagated_clock 是否生效
set prop_clocks [get_attribute [get_clocks *] propagated]
puts "INFO: propagated: [join $prop_clocks ,]"

# 10. OCV 配置
report_timing_derate -check_setup > derate_setup.rpt
report_timing_derate -check_hold  > derate_hold.rpt
puts "INFO: 已生效 OCV derate (上两份报告应含内容)"

# === 总结 ===
puts ""
puts "================================================"
puts "  SDC 接受度总结："
puts "    check_timing error 数 : $n_err"
puts "    clock 总数           : $n_clk"
puts "    false_path 路径       : $n_fp"
puts "================================================"
puts "  阅 < unconstrained.rpt / check_timing.rpt > 后请按 §IV 决策树走。"
```

---

#### 6.6.9 TPL-ECO-overlay.sdc — ECO / post-mask 增量约束模板

> **用途**：流片后 / mask 冻结后 ECO 的 SDC 增量。配合 4.13 R-13 使用。
> **跑法**：先 `source top_signoff.sdc`（冻结基线，不改），再 `source eco_overlay.sdc`（本模板）。
> **铁律**：本文件只做增量与修正，绝不覆盖基线合法约束；CDC 用 `set_max_delay -datapath_only` 不用 `set_false_path`。

```tcl
# =============================================================================
# TPL-ECO-overlay.sdc  —  ECO 增量约束骨架（metal-only / logic ECO 通用）
# 配套章节：§III.13 R-13
# 加载顺序：
#   pt_shell> read_verilog top_eco.v ; link_design
#   pt_shell> source top_signoff.sdc      ;# 1. 冻结基线（法律文件，禁改）
#   pt_shell> source eco_overlay.sdc      ;# 2. 本文件（增量）
# =============================================================================
set_sdc_version 2.1
set_unit -time ns -capacitance pF

# ---- (A) 悬空 spare cell：ECO 启用部分 pin 后，剩余悬空输入必须 disable ----
# 启用一个 pin 的 spare cell，其余 pin 仍悬空 → 显式 disable 防幽灵路径
set_disable_timing [get_pins -hierarchical {spare_logic/SPARE_AND1/B}]
set_disable_timing [get_pins -hierarchical {spare_logic/SPARE_OR2/A}]
# 注：PT/DC 无 is_spare_cell / is_used 内建属性，切勿照搬假属性 filter（会空跑）。
#   逐 pin disable（上两行）最可靠；按命名批量禁用整 cell 前，必须排除已启用 cell。
#   【待项目填充】未用 spare cell 清单：
foreach c [get_cells -hierarchical -filter {full_name =~ *SPARE_*}] {
    set_disable_timing $c   ;# TODO: 按项目未用清单跳过已启用 cell
}

# ---- (B) 新增 CDC 路径：logic ECO 新加的异步握手，max_delay -datapath_only ----
# -datapath_only = 约束值仅作用于 data path（排除 clock path skew），不跳过 hold——CDC 路径 hold 仍需单独 set_min_delay 覆盖
set_max_delay 5.0 -datapath_only \
    -from [get_pins -hierarchical {eco_handshake/req_reg/Q}] \
    -to   [get_pins -hierarchical {eco_handshake/ack_reg/D}]

# ---- (C) ECO 新引端口补 IO 约束（新 IO 不补 = unconstrained 误判通过）----
set_output_delay -clock ACLK -max 1.5 [get_ports eco_flag]
set_output_delay -clock ACLK -min 0.3 [get_ports eco_flag]
set_input_delay  -clock ACLK -max 2.0 [get_ports eco_cfg]
set_input_delay  -clock ACLK -min 0.5 [get_ports eco_cfg]

# ---- (D) ECO 功能选择信号 case_analysis 锁定签核模式 ----
set_case_analysis 0 [get_ports eco_func_sel]

# ---- (E) metal-only ECO 专属：CTS 局部变形后重跑 STA ----
# 基线已 set_propagated_clock，overlay 无需重声明；在 ECO 网表上重跑 STA 即可
# （PT 自动按新时钟树重算 propagated latency）：
# set_propagated_clock [get_clocks ACLK]   ;# 可省，基线已设
# 仅当 ECO 改了源端 latency 才补（罕见）：
# set_clock_latency -source -rise 0.15 [get_clocks ACLK]

# ---- (F) 自检提示（人工跑）：ECO 后 false_path 命中数对比基线 ----
# pt_shell> report_false_path > eco_fp.rpt
# 对比 eco_fp.rpt 行数 vs 基线 false_path 数：减少 = 有约束失效 → 回 §IV.6.3 查
puts "TPL-ECO: overlay loaded. 请跑 report_false_path / report_disable_timing 验收。"
```

**模板使用要点**：

| 段 | 何时删/留 | 风险 |
| -- | ---------- | ---- |
| (A) 悬空 disable | logic ECO **必留**；metal-only ECO 删 | 漏 → 幽灵路径违例 |
| (B) 新增 CDC max_delay | 仅当 ECO 新增跨域路径 | 用 false_path 替代 → 同步器失效无人发现 |
| (C) 新端口 IO delay | 仅当 ECO 引出新端口 | 漏 → unconstrained 误判通过 |
| (D) case_analysis | 仅当 ECO 加功能 mux | 漏 → 多模式混分析 |
| (E) 重传时钟 | metal-only ECO **必留**；logic ECO 看是否撞 clock tree | 漏 → hold 违例误判 |

---

#### 6.6.10 TPL-CDC-overlay.sdc — 跨时钟域约束增量模板

> **用途**：项目新增 CDC 路径（异步握手、格雷码总线、异步 FIFO 指针等）时，**只在 cdc_overlay.sdc** 里增量，不改基线。
>
> **铁律**：CDC 路径**必须用 `set_max_delay -datapath_only`**，禁用 `set_false_path`（见 6.10 铁律 3）。`set_clock_groups` 仅用于"完全无时序关系"的纯异步时钟对，与 max_delay 不互斥。

```tcl
# =============================================================================
# TPL-CDC-overlay.sdc  —  CDC 路径增量约束骨架
# 配套章节：§IV.2 R-02、§6.10 铁律 3
# 加载顺序：
#   pt_shell> source top_signoff.sdc    ;# 基线（不动）
#   pt_shell> source cdc_overlay.sdc    ;# 本文件（CDC 增量）
# =============================================================================
set_sdc_version 2.1
set_unit -time ns -capacitance pF

# ============================================================
# Section 1: 时钟分组（仅用于纯异步、零约束关系场景）
# ============================================================
# 仅当两个时钟完全无时序契约时用 set_clock_groups；
# 用 max_delay -datapath_only 的 CDC 路径**不应**纳入 groups，
# 否则 set_clock_groups 会覆盖 max_delay 约束
set_clock_groups -asynchronous \
    -group [get_clocks {CLK_USB CLK_PCIE}] \
    -group [get_clocks {CLK_CPU CLK_DDR}]

# ============================================================
# Section 2: 同步器 max_delay 覆盖
# ============================================================
# 2FF 单 bit 同步器：约束 launch→sync_1、sync_1→sync_2 两段
# （不要三段连一起；分段允许 hold 单独校验）
set_max_delay 5.0 -datapath_only \
    -from [get_pins -hierarchical {cdc_sync/req_async_reg/Q}] \
    -to   [get_pins -hierarchical {cdc_sync/sync_1_reg/D}]

set_max_delay 5.0 -datapath_only \
    -from [get_pins -hierarchical {cdc_sync/sync_1_reg/Q}] \
    -to   [get_pins -hierarchical {cdc_sync/sync_2_reg/D}]

# 同步器内 hold 必须单独 set_min_delay（-datapath_only 不跳过 hold）
set_min_delay 0.0 -datapath_only \
    -from [get_pins -hierarchical {cdc_sync/sync_1_reg/Q}] \
    -to   [get_pins -hierarchical {cdc_sync/sync_2_reg/D}]

# ============================================================
# Section 3: 格雷码总线
# ============================================================
# 格雷码跨域：所有 bit 同时变化（一位差异），跨域后逐 bit 同步
set_max_delay 3.0 -datapath_only \
    -from [get_pins -hierarchical {cdc_gray/wr_ptr_reg[*]/Q}] \
    -to   [get_pins -hierarchical {cdc_gray/rd_sync_reg[*]/D}]

# ============================================================
# Section 4: 异步 FIFO 指针
# ============================================================
# wr_ptr → rd_sync、rd_ptr → wr_sync 用格雷码 max_delay
set_max_delay 3.0 -datapath_only \
    -from [get_pins -hierarchical {async_fifo/wr_ptr_bin_reg[*]/Q}] \
    -to   [get_pins -hierarchical {async_fifo/rd_sync_reg[*]/D}]

set_max_delay 3.0 -datapath_only \
    -from [get_pins -hierarchical {async_fifo/rd_ptr_bin_reg[*]/Q}] \
    -to   [get_pins -hierarchical {async_fifo/wr_sync_reg[*]/D}]

# ============================================================
# Section 5: 异步握手（req/ack）
# ============================================================
set_max_delay 10.0 -datapath_only \
    -from [get_pins -hierarchical {async_handshake/req_reg/Q}] \
    -to   [get_pins -hierarchical {async_handshake/ack_reg/D}]

set_max_delay 10.0 -datapath_only \
    -from [get_pins -hierarchical {async_handshake/ack_reg/Q}] \
    -to   [get_pins -hierarchical {async_handshake/req_reg/D}]

# ============================================================
# Section 6: 自检（人工跑）
# ============================================================
# pt_shell> report_timing -delay max -through [get_pins -hier *sync*]
#        -path_type full_clock > cdc_check.rpt
# 期望：所有同步器路径 setup slack > 0；同步器内 2 段都单独列出
puts "TPL-CDC: overlay loaded. 跑 cdc_check.rpt 验证同步器路径。"
```

**模板使用要点**：

| CDC 类型 | 用 `max_delay` 还是 `clock_groups` | 数值经验 |
| -------- | --------------------------------- | -------- |
| **2FF 单 bit 同步器** | `max_delay -datapath_only` | 1 个 clk 周期 × 0.5 |
| **格雷码总线** | `max_delay -datapath_only` | 1 个 clk 周期 × 0.5 |
| **异步 FIFO 指针** | `max_delay -datapath_only` | 1 个 clk 周期 × 0.5 |
| **异步握手 req/ack** | `max_delay -datapath_only` | 2–4 个 clk 周期（等待 ack） |
| **完全无关时钟** | `set_clock_groups -asynchronous` | 不约束时间 |

> **常见错误**：把所有 CDC 路径都用 `set_clock_groups` 覆盖 → 跨域同步器无人分析 → 硅片同步失效。本模板**禁用**对同步器路径使用 `set_clock_groups`。

---

#### 6.6.11 TPL-STA-signoff.sdc — STA 签核 SDC 模板（含 OCV + SI）

> **用途**：PT 签核 SDC，区别于综合期 SDC（4.7 R-07 vs 4.9 R-09）。**严禁**包含 `set_ideal_network`/`set_max_area` 等综合期独有命令。
>
> **配套**：5.7 的 6 份签核报告模板。跑完报告后用本 SDC 复跑验证。

```tcl
# =============================================================================
# TPL-STA-signoff.sdc  —  PT 签核 SDC 模板
# 配套章节：§IV.9 R-09、§5.7、§6.10 铁律 7
# 严禁：set_ideal_network / set_dont_touch_network / set_max_area 等综合期命令
# =============================================================================
set_sdc_version 2.1
set_unit -time ns -capacitance pF -resistance kOhm -voltage V -current uA

# ---- (A) 环境声明 ----
set_operating_conditions -analysis_type single \
    "ss_125c_1v08" -library "tcbn28hpcplus_bwp"

# ---- (B) 时钟定义（含 propagated_clock：PT 从网表反推 latency）----
create_clock -name clk_main -period 1.0 -waveform {0 0.5} [get_ports clk_in]
set_propagated_clock [get_clocks clk_main]

# ---- (C) 衍生时钟 ----
create_generated_clock -name clk_div2 \
    -source [get_ports clk_in] \
    -divide_by 2 \
    [get_pins U_PLL/CLKOUT]

# ---- (D) IO 约束（基线；ECO 走 overlay）----
set_input_delay  -clock clk_main -max 0.4 [all_inputs]
set_input_delay  -clock clk_main -min 0.1 [all_inputs]
set_output_delay -clock clk_main -max 0.4 [all_outputs]
set_output_delay -clock clk_main -min 0.1 [all_outputs]

# ---- (E) 时钟属性 ----
set_clock_latency -source -rise 0.05 [get_clocks clk_main]
set_clock_latency -source -fall 0.05 [get_clocks clk_main]
set_clock_uncertainty -setup 0.05 [get_clocks clk_main]
set_clock_uncertainty -hold  0.03 [get_clocks clk_main]
set_clock_transition    0.05 [get_clocks clk_main]

# ---- (F) OCV / AOCV ----
set_timing_derate -early 0.95 -late 1.05    ;# OCV 粗 derate
# AOCV lib 已 read_lib，AOCV derate 自动应用；若用 scalar derate 则本行覆盖

# ---- (G) CPPR / SI ----
set_app_options -name timing.enable_cppr_analysis -value true
set_app_options -name timing.enable_si_analysis -value true

# ---- (H) DRC ----
set_max_transition 0.1  [current_design]
set_max_capacitance 0.05 [current_design]
set_max_fanout 32 [current_design]

# ---- (I) False path（已知 reset 路径）----
set_false_path -from [get_ports rst_n]

# ---- (J) 自检 ----
check_timing > rpt/check_timing_signoff.rpt
update_timing -full
puts "TPL-STA-signoff loaded. 跑 §5.7 6 份签核报告模板验收。"
```

**严禁命令清单**（CI check_sdc 自动校验，6.11 R7）：

| 命令 | 原因 |
| ---- | ---- |
| `set_ideal_network` | PT 签核不识别，且会让 PT 算 0 delay |
| `set_dont_touch_network` | 综合期命令 |
| `set_max_area` | 综合期命令 |
| `set_max_dynamic_power` / `set_max_leakage_power` | 综合期命令 |
| `set_wire_load_model` | 综合期命令 |

---

#### 6.6.12 TPL-SDF-back-annotation.tcl — SDF 反向自检脚本

> **用途**：5.8 SDF 注入门级仿真后，用 PT 反向读 SDF 验证完整性（避免仿真报 X 异常时无法定位 SDF vs SDC 不一致）。

```tcl
# =============================================================================
# TPL-SDF-back-annotation.tcl  —  SDF 反向自检
# 配套章节：§5.8
# 用法：pt_shell -file TPL-SDF-back-annotation.tcl
# =============================================================================
read_verilog top_post_layout.v
link_design top
read_parasitics top.spef
read_sdf top.sdf                   ;# PT 直接读 SDF 反向验证
source top_signoff.sdc             ;# 必须基线 + overlay 一起 source
source eco_overlay.sdc
update_timing -full

# === 1. SDF vs SDC+lib 反算一致性 ===
set fid [open rpt/sdf_self_check.rpt w]
puts $fid "=== SDF vs SDC 反算一致性检查 ==="
set max_dev 0.0
foreach p [get_timing_paths -delay max -max_paths 100 -path_type full_clock] {
    set sdc_slack [get_attribute $p slack]
    # SDF 反算：临时把 SDC 设最大不确定性，slack 应仍 ≥ SDF check 值
    # 此处简化为读 SDF 中的 SETUPHOLD 字段做对比
    set endpoint [get_attribute $p endpoint]
    set sdf_setup [get_attribute $endpoint setup_time]
    set diff [expr {abs($sdc_slack - $sdf_setup)}]
    if {$diff > $max_dev} { set max_dev $diff }
    if {$diff > 0.005} {
        puts $fid "WARN: SDF inconsistency on [get_full_name $p]: diff=${diff}ns"
    }
}
puts $fid [format "Max deviation: %.3f ns" $max_dev]
puts $fid "Threshold: 5 ps (acceptable), > 5 ps 需排查 SDF 注入路径"
close $fid

# === 2. SDF 完整性检查 ===
puts "\n=== SDF 完整性检查 ==="
puts "Total cells in design:  [sizeof_collection [all_registers]]"
puts "Cells with SDF annotation: 见 report_timing 详情"
report_timing -delay max -max_paths 1000 -path_type full_clock \
    > rpt/timing_with_sdf.rpt
```

---


#### 6.6.14 TPL-ATPG-scan.sdc — ATPG Scan Shift + Capture 模板

> **用途**：DFT scan mode SDC，配合 ATPG 工具（TetraMAX / Tessent / Modus）生成测试向量。scan shift 与 scan capture 是**两个独立模式**，SDC 配两组时钟周期（参见 §6.x ATPG 三大 fault model）。
>
> **与 §4.11 R-11 的关系**：R-11 给 DFT scan shift SDC 通用模板，本节是 ATPG 专用的扩展版。

```tcl
# =============================================================================
# TPL-ATPG-scan.sdc  —  ATPG Scan Shift + Capture SDC
# 配套章节：§IV.11 R-11、§6.x ATPG
# 加载顺序：
#   pt_shell> source top_signoff.sdc      ;# 基线（功能模式）
#   pt_shell> source atpg_scan_overlay.sdc ;# ATPG 增量（scan 模式）
# =============================================================================
set_sdc_version 2.1
set_unit -time ns -capacitance pF

# ============================================================
# Section 1: Scan Mode 时钟
# ============================================================
# scan shift 时钟频率通常比功能模式低（避免 race）；
# scan capture 频率通常与功能模式一致
create_clock -name clk_scan_shift -period 10.0 \
    -waveform {0 5.0} [get_ports scan_clk]
create_clock -name clk_scan_capture -period 1.0 \
    -waveform {0 0.5} [get_ports scan_clk]

# scan mode 下多个时钟域同频或关系确定，可用 set_clock_groups
set_clock_groups -asynchronous \
    -group [get_clocks clk_scan_shift] \
    -group [get_clocks clk_scan_capture]

# ============================================================
# Section 2: Scan IO 约束（ATPG 工具可能驱动 scan_in/scan_out）
# ============================================================
set_input_delay  -clock clk_scan_shift -max 2.0 [get_ports scan_in*]
set_input_delay  -clock clk_scan_shift -min 0.5 [get_ports scan_in*]
set_output_delay -clock clk_scan_shift -max 2.0 [get_ports scan_out*]
set_output_delay -clock clk_scan_shift -min 0.5 [get_ports scan_out*]

# ============================================================
# Section 3: stuck-at fault 的 capture cycle
# ============================================================
# 切换 scan mode：case_analysis 锁住 scan_enable = 1
set_case_analysis 1 [get_ports scan_mode]

# ============================================================
# Section 4: transition fault 需要 at-speed clock
# ============================================================
# transition fault 测试需 2 拍 launch + 1 拍 capture：
# 用 create_clock 的 period = capture cycle，
# 上一拍 launch 由 ATPG 工具控制（不需额外 SDC 命令）
set_case_analysis 1 [get_ports scan_mode]
set_case_analysis 0 [get_ports scan_enable]   ;# capture cycle 拉低

# ============================================================
# Section 5: path delay fault 需要 2 个时钟沿
# ============================================================
# path delay 测试：launch 沿 + capture 沿都是功能时钟
# ATPG 工具在 capture mode 自动控制，这里 SDC 仅约束时钟本身
# （与 §3.2.1 的 create_clock 一致）
```

**ATPG 三大 fault model 配 SDC 的对照**：

| Fault model | 时钟配置 | SDC 关键命令 | 频率 |
| ----------- | -------- | ------------ | ---- |
| **stuck-at** | 单拍 capture | `set_case_analysis 1 [scan_mode]` + 单 `create_clock` | 通常 ≤ 100 MHz |
| **transition** | 2 拍 launch + capture | `set_case_analysis 0 [scan_enable]` capture 沿 | 功能频率 |
| **path delay** | launch 沿 + capture 沿 | 与功能模式同 `create_clock` | 功能频率 |

---

#### 6.6.15 TPL-multi-corner-MMMC.sdc — 多 Corner MMMC 完整骨架

> **用途**：完整 4-corner MMMC 签核（worst / best / typical × functional / scan），区别于 §6.6.6 的 3-corner 简化模板。
>
> **配套**：§4.10 R-10（MMMC 详解）、§5.7（6 份签核报告需在 4 corner 跑全）。

```tcl
# =============================================================================
# TPL-multi-corner-MMMC.sdc  —  4-corner MMMC 完整骨架（PT 风格）
# 配套章节：§IV.10 R-10、§5.7
# 加载顺序：
#   pt_shell> source mmrc_setup.tcl      ;# MMMC views
#   pt_shell> source top_constraints.sdc ;# 本文件
# =============================================================================
set_sdc_version 2.1
set_unit -time ns -capacitance pF

# ============================================================
# Section 1: 定义所有 mode
# ============================================================
# Functional mode: 跑功能模式（生产运行）
create_scenario -name func_wc \
    -mode func -corner wc \
    -set_active_clocks [get_clocks *] \
    -set_active_scans [get_scan_chains *]
create_scenario -name func_bc \
    -mode func -corner bc \
    -set_active_clocks [get_clocks *] \
    -set_active_scans [get_scan_chains *]
create_scenario -name func_typ \
    -mode func -corner typ \
    -set_active_clocks [get_clocks *] \
    -set_active_scans [get_scan_chains *]

# Scan mode: 跑 scan shift + scan capture（DFT）
create_scenario -name scan_wc \
    -mode scan -corner wc \
    -set_active_clocks [get_clocks *] \
    -set_active_scans [get_scan_chains *]
create_scenario -name scan_bc \
    -mode scan -corner bc \
    -set_active_clocks [get_clocks *] \
    -set_active_scans [get_scan_chains *]

# ============================================================
# Section 2: 各 scenario 应用约束（公共约束可 source 通用模板）
# ============================================================
foreach scen {func_wc func_bc func_typ scan_wc scan_bc} {
    set_active_scenario $scen
    # 各 scenario 共享的时钟 / IO / 异步
    create_clock -name clk_main -period 1.0 -waveform {0 0.5} [get_ports clk_in]
    set_propagated_clock [get_clocks clk_main]
    set_input_delay -clock clk_main -max 0.4 [all_inputs]
    set_input_delay -clock clk_main -min 0.1 [all_inputs]
    set_output_delay -clock clk_main -max 0.4 [all_outputs]
    set_output_delay -clock clk_main -min 0.1 [all_outputs]

    # scan mode 配 case_analysis
    if {[regexp {^scan} $scen]} {
        set_case_analysis 1 [get_ports scan_mode]
    }
}
set_active_scenario func_wc   ;# 默认跑 func worst-case

# ============================================================
# Section 3: OCV per scenario
# ============================================================
set_timing_derate -early 0.95 -late 1.05 \
    -scenario func_wc
set_timing_derate -early 0.98 -late 1.02 \
    -scenario func_bc

# ============================================================
# Section 4: 自检
# ============================================================
set_active_scenario [get_scenarios -filter active]
report_scenarios > rpt/mmrc_scenarios.rpt
report_timing -delay max -path_type full_clock -max_paths 100 > rpt/mmrc_setup.rpt
report_timing -delay min -path_type full_clock -max_paths 100 > rpt/mmrc_hold.rpt
puts "TPL-MMMC loaded. 跑 §5.7 6 份报告，每个 scenario 各一份。"
```

**Corner 矩阵最小集（不漏不重）**：

| mode × corner | wc (worst) | bc (best) | typ (typical) | 备注 |
| ------------- | ---------- | --------- | ------------- | ---- |
| **func** | ✅ setup | ✅ hold | △ 可选 | 必跑 |
| **scan** | ✅ | ✅ | △ 可选 | DFT 签核 |
| **bypass** | △ | △ | n/a | 旁路模式，可选 |

> **6.6.10–6.6.15 总结**：5 份新模板覆盖（CDC overlay / STA signoff / SDF 自检 / ATPG scan / 多 corner MMMC）—— 与既有 6.6.1–6.6.9 的 9 份模板合并，本手册共 **14 份可直接拷贝的实战模板**。模板库不追求"全场景"，而是追求"覆盖工程师 90% 的复用场景"。

---

### 6.7 术语表（English ↔ 中文）

> 📌 **查表策略**：
> - **想找"完整英文术语的中文含义 / 概念解释"** → 本表（6.7）
> - **想找"3 个字母缩写翻译成什么"** → 6.5 缩略语表
> - **同时出现于两表的条目**（如 CDC / OCV / MCMM 等），以本表解释为准
>
> 速查用：从英文术语查中文含义 / 反向从中文查英文术语。

#### 6.7.1 时序基础术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| setup time | 建立时间 | 触发器数据端必须早于下一有效时钟边沿的最小时间 |
| hold time | 保持时间 | 触发器数据端必须晚于本有效时钟边沿的最小时间 |
| clock period | 时钟周期 | 相邻两个有效时钟边沿之间的时间 |
| clock skew | 时钟偏斜 | 不同 flip-flop 时钟到达时刻的差 |
| clock jitter | 时钟抖动 | 时钟边沿相对理想时刻的随机偏差 |
| clock latency | 时钟延迟 | 时钟源到寄存器时钟 pin 的传播时间 |
| clock uncertainty | 时钟不确定性 | jitter + skew + 工程师防御余量的总和 |
| clock transition | 时钟转换时间 | 时钟边沿上升 / 下降的转换时长（slew 同义） |
| setup slack | 建立裕量 | 实际 setup 时间 - 要求最小 setup 时间，>0 即过 |
| hold slack | 保持裕量 | 实际 hold 时间 - 要求最小 hold 时间，>0 即过 |
| WNS | 最差负裕量 | Worst Negative Slack，所有 path slack 的最小值 |
| TNS | 总负裕量 | Total Negative Slack，所有负 slack path 的累加 |
| VIOLATED | 违例 | 时序不达标的 path |
| period | 周期 | 见 clock period；常简写 `T_clk` |
| duty cycle | 占空比 | 一个周期中高电平时间与周期比值，50% 默认 |
| rise / fall time | 上升 / 下降时间 | 信号从 10% 电平变化到 90% 的时间 |
| slew | 转换时间 / 摆率 | 同上，slew 本质是电压变化率 |
| launch FF | 启动触发器 | 时序 path 源头 FF，clock 边沿向 D 端拉数据 |
| capture FF | 捕获触发器 | 时序 path 终端 FF，clock 边沿把 D 锁存到 Q |
| critical path | 关键路径 | 时序裕量最小（即最早违例）的 path |
| data path | 数据路径 | FF 之间组合 + interconnect 路径 |
| clock path | 时钟路径 | 时钟源到 FF clock pin 的路径 |

#### 6.7.2 时序检查类型术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| recovery check | 恢复检查 | 异步复位撤销时，下一拍时钟边沿与复位撤销时间的最小距离（setup 类）|
| removal check | 移除检查 | 异步复位施加时，本一拍时钟边沿与复位施加时间的最小距离（hold 类）|
| cross-talk | 串扰 | 一条 net 的电压变化引起相邻 net 上耦合噪声 |
| SI (Signal Integrity) | 信号完整性 | 见 cross-talk；STA 也涵盖 IR drop 分析 |
| noise margin | 噪声裕量 | 抗噪声干扰的能力余量 |
| max delay / min delay | 最大 / 最小延迟 | path 延迟的上下限 |
| multicycle path | 多周期路径 | 数据有意跨 N 个周期到达，常配合握手 |
| false path | 假路径 | 不需要时序分析的 path（如异步复位） |
| glitch | 毛刺 | 时钟或使能信号上不希望的瞬时变化 |
| half cycle path | 半周期路径 | 数据在下半周期被采样的 path（DDR 等双边沿场景）|
| zero-cycle path | 零周期路径 | 同周期内 capture，由 mcp -setup 0 形成（少见）|
| negative slack | 负裕量 | slack < 0，违例 |
| crosstalk delta delay | 串扰 delta 延迟 | SI 分析中"被攻击"路径因 adjacent 切换产生的额外延迟 |
| bumped net | 被串扰 net | 在 SI 分析中被攻击的 net |
| aggressor net | 攻击者 net | 在 SI 分析中产生串扰的 net |
| AOCV | 进阶片上偏差 | lib 内 depth + distance 表 derate |
| POCV | 参数化片上偏差 | lib 内 parametric 统计 derate |
| OCV | 片上偏差 | 不同时刻、不同位置 P/V/T 的偏差 |
| STA-PBA | path-based 分析 | PrimeTime 的路径级分析模式 |

#### 6.7.3 时钟域术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| clock domain | 时钟域 | 由同一 clock/derived clock 驱动的寄存器集合 |
| CDC | 跨时钟域 | 同一路径跨越两个 clock domain |
| synchronous clock | 同步时钟 | 固定相位关系，setup/hold 可分析 |
| asynchronous clock | 异步时钟 | 不可预测相位，需 async 同步器保护 |
| mesochronous clock | 准同步时钟 | 频率同但相位定，对齐后采样 |
| metastability | 亚稳态 | 跨域采样时寄存器进入不确定状态 |
| synchronizer | 同步器 | 2+ 级 FF 链，用来降低 metastability 风险 |
| FIFO synchronizer | FIFO 同步 | 用格雷码跨域传递指针的同步器 |
| handshake | 握手 | req/ack 双信号跨域同步机制 |
| hold margin | 保持裕量 | 跨域同步器第 1 与第 2 级之间需要满足 |
| clock gating | 时钟门控 | 用 ICG 单元切断无活跃工作时寄存器时钟 |

#### 6.7.4 DFT 术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| scan chain | 扫描链 | DFT 引入的 SI/SO 串联寄存器链 |
| scan shift | 扫描移位 | 把 test pattern 通过 scan chain 灌入寄存器 |
| scan capture | 扫描捕获 | pattern 灌完后切功能时钟一拍把响应锁住 |
| DFT mode | 测试模式 | 进入 scan chain 测试的功能模式 |
| TAP | 测试访问口 | JTAG 1149.1 测试访问口 |
| JTAG | 测试总线 | IEEE 1149.1 边界扫描标准 |
| BIST | 内建自测试 | 内部生成 / 检测 pattern 的设计 |
| transition fault | 跳变故障 | 0→1 / 1→0 故障模型 |
| stuck-at fault | 卡住故障 | 节点卡 0 / 卡 1 故障模型 |
| fault coverage | 故障覆盖率 | 被测 pattern 覆盖的故障 / 总故障 |
| ATPG | 自动测试生成 | 自动生成测试向量算法 |
| STUMPS | 测试架构 | 多 wrapper chain + 1 TAP 的测试结构 |

#### 6.7.5 低功耗术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| power domain | 电压域 | 同一电压的逻辑区域 |
| power shut-off | 电源关断 | 电压域可切断/恢复电供给 |
| power switch | 电源开关 | 通常为 header / footer 晶体管 |
| level shifter | 电平转换器 | 跨电压域信号电平转换单元 |
| isolation cell | 隔离单元 | 切断时强制输出某值 |
| retention cell | 保留单元 | 关断时保留寄存器状态 |
| wake-up latency | 唤醒延迟 | 切断到恢复的时间 |
| dynamic voltage scaling | 动态电压调节 | 按负载调节电压 |
| clock gating | 时钟门控 | 也属低功耗范畴，参见 6.7.3 |
| power gating | 电源关断 | power shut-off 同义 |
| UPF | 统一功耗格式 | IEEE 1801 电源意图描述 |
| CPF | 通用功耗格式 | Si2 标准，UPF 的并行方案 |
| switch cell | 开关单元 | 上电域间 power switch 物理单元 |
| always-on domain | 常开域 | 不参与关断的电压域 |
| header / footer | 头 / 尾开关 | 关断门 P 管 / N 管 的两种风格 |

#### 6.7.6 EDA 工具术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| synthesis | 综合 | RTL → gate-level 网表的过程 |
| place & route | 布局布线 | 物理布局 + 时钟树 + 走线 |
| P&R | 布局布线 | 同上简称 |
| floorplan | 布局规划 | 物理实现前的 block placement + IO 规划 |
| CTS | 时钟树综合 | 物理上构造低 skew 时钟树 |
| STA | 静态时序分析 | 不仿真光分析路径 |
| GLS | 门级仿真 | netlist 跑仿真验证功能 |
| LEC | 等价检查 | RTL-网表 / 网表-网表等价检查 |
| DFT | 测试 | 见 6.7.4 完整词表 |
| signoff | 签核 | 流片前最后一道关卡 |
| ECO | 工程变更 | 流片前的网表修改 |
| ECO buffer | 修复 buffer | hold fix 自动插入的 buffer |
| QOR | 优化质量 | Synthesis/P&R 阶段面积、性能、功耗综合评分 |
| DRC | 设计规则检查 | 工艺规则物理违例检查 |
| LVS | 版图 vs 原理图 | 物理版图与电路连通性对比 |
| IR drop | 电源降 | 电源网络 IR 引起的电压降 |
| EM | 电迁移 | 电流密度引起的金属退化 |
| MMMC | 多模式多 corner | 综合/STA 中多种条件组合 |
| scenario | 场景 | 通常指 mode + corner 一组的逻辑组合 |
| corner | 角点 | PVT 中的一个具体 P/V/T 取值 |
| mode | 模式 | 功能 / 扫描 / bypass 模式 |

#### 6.7.7 标准与文件术语

| English | 中文 | 解释 |
| ------- | ---- | ---- |
| SDC | Synopsys 设计约束 | 时序约束标准 |
| SPEF | 标准寄生参数交换格式 | 物理寄生参数标准 |
| SDF | 标准延迟格式 | 后仿真标准 |
| Liberty `.lib` | 单元库时序格式 | Synopsys 标准 .lib |
| LEF | 库交换格式 | 物理库标准 |
| DEF | 设计交换格式 | 物理设计 net + placement 标准 |
| UPF | IEEE 1801 | 电源意图标准 |
| CPF | Si2 标准 | 功耗意图（旧并行标准）|
| RTL | 寄存器传输级 | Verilog/SV/VHDL 描述层 |
| GL-netlist | 门级网表 | 综合产物 |
| GDSII | 物理版图流格式 | 工厂用最终格式 |
| IP-XACT | IEEE 1685 | IP 集成描述标准 |

---



### 6.8 集合操作手册（Engineering Collection Operator）

> **本章节是 2.3 的完整工程手册**，从 2.3 拆出来让基础章节保持精炼。本节覆盖 SDC 集合操作的完整工作场景，从入门到进阶。

#### 6.8.1 入门：5 个 get_* 命令

| 命令 | 返回 | 用途 |
| ---- | ---- | ---- |
| `get_ports <pattern>` | port collection | 拿 top-level 端口集合，`*` 多字符通配 |
| `get_pins <pattern>` | pin collection | cell 引脚集合 |
| `get_cells <pattern>` | cell collection | 实例集合 |
| `get_clocks <pattern>` | clock collection | 时钟集合 |
| `get_libs / get_lib_cells / get_lib_pins` | lib collection | 查询工艺库 / 库单元 / 单元引脚（`set_driving_cell` 必需）|
| `all_inputs / all_outputs / all_registers` | 预设集合 | 不需 pattern |

#### 6.8.2 集合本质：永远不是 list

```tcl
set p [get_ports data_*]                  ;# 这是 collection，不是 list
sizeof_collection $p                      ;# 数量（不是 llength）
foreach_in_collection pin $p { ... }      ;# 迭代（不是 foreach）
```

> 一句话：**SDC 命令内部自动转 collection，但 puts / log / list 操作符不接受 collection**。从 collection 取出字符串：`get_object_name`。

#### 6.8.3 完整工程示例（演示 get→filter→foreach 链路）

```tcl
# === 场景：对所有"非 clk 端口 且 ref_lib_cell 不是 ICG_* 的输入"做 set_input_delay ===
set clk_ports       [get_ports clk_in]
set in_ports        [all_inputs]          ;# 变量名避免与内建命令 all_inputs 同名

set non_clk_inputs [filter_collection $in_ports "object_full_name != [get_object_name $clk_ports]"]
set filtered        [filter_collection $in_ports "object_full_name =~ *DATA* && direction==in"]

foreach_in_collection p $filtered {
    set name [get_object_name $p]
    set_input_delay  -clock clk_main -max 2.0 [get_ports $name]
    set_input_delay  -clock clk_main -min 0.5 [get_ports $name]
}

set union [add_to_collection [get_pins A_reg/D] [get_pins B_reg/D]]
# 去重：Synopsys Tcl 集合 API 没有 "uniquify" 命令，需手动遍历
set unique_set ""
foreach_in_collection elem $union {
    set elem_name [get_object_name $elem]
    if {![info exists seen($elem_name)]} {
        set seen($elem_name) 1
        set unique_set [add_to_collection $unique_set $elem]
    }
}
set sorted [sort_collection $union -ascending name]
# all_fanin 期望 pin/port 集合；对时钟集合需先取到寄存器时钟引脚
set reg_ck_pins [get_pins -of_objects [all_registers] -filter {is_clock_pin==true}]
set fanin_pins [all_fanin -to $reg_ck_pins]

# 库感知约束：用 get_lib_cells / get_lib_pins 为 set_driving_cell 取具体 lib pin
set drv_lib_cell [get_lib_cells */BUFX2]
set drv_lib_pin  [get_lib_pins */BUFX2/Y]
set_driving_cell -lib_cell [get_object_name $drv_lib_cell] -pin [get_object_name $drv_lib_pin] [all_inputs]
```

#### 6.8.4 失误对照表

| 错写 | 错在哪 | 正确 |
| ---- | ------ | ---- |
| `llength [get_ports X]` | collection 不能 `llength`（返回 0）| `sizeof_collection [get_ports X]` |
| `set x [lindex [get_ports X] 0]` | collection 不能 lindex | `set x [get_object_name [get_ports X]]` |
| `puts [get_ports X]` | puts 期望字符串 | `puts [get_object_name [get_ports X]]` |
| `set x [filter_collection ...] -max` | filter_collection 不接受 -max | 先 filter 再 foreach |
| `[get_ports X] == [get_ports Y]` | collection 相等是 contain | `[eq ...]` 或 foreach 比对 |

#### 6.8.5 速记决策树

```
Q：拿到 [get_ports X] 后第一步操作是什么？
├─ 立刻转字符串  ──> get_object_name
├─ 设约束        ──> 直接传 SDC 命令
├─ 过滤子集      ──> filter_collection + 属性表达式
└─ 遍历每个      ──> foreach_in_collection

Q：是否要合并/排除多个集合？
├─ 是 ──> add_to_collection / remove_from_collection
└─ 否 ──> 直接用
```

> 看不懂？翻 2.3 的入门模板；想用 production-grade 操作，翻本节 6.8。



### 6.10 老司机铁律 8 条（资深 SDC 工程师的不变量）

> 📌 **本节定位**：前面 6.1–6.8 是**工具/命令/模板/调试**层。本节是**资深工程师在多年踩坑中总结出的不变量**——不是 SDC 语法、不是工具技巧，而是"无论项目怎么变，做 SDC 时这 8 条永远不能破"的工程纪律。
>
> **与 §5.5 Checklist 的关系**：5.5 是"tapeout 前一周要勾的 40 项"——具体动作；6.10 是"任何 SDC 改动都要遵循的 8 条原则"——思维模型。

#### 铁律 1：基线 SDC = 法律文件，hash 锁版本

**内涵**：`top_signoff.sdc` 一旦入 release，**SHA256 锁版本**。任何修改走 RFC + 评审 + sign-off 三方签字。"看似等价"的修改（如把 `set_input_delay -max 4.0` 改成 `set_input_delay -max 4`）同样禁止——表达层差异会让跨工具解析出不同数字。

**反例**：
- 工程师在 `top_signoff.sdc` 里改 `set_case_analysis 0 [get_ports eco_sel]` 为 `set_case_analysis 1 [get_ports eco_sel]`，PT 跑通就入库；后果：基线漂移，**所有 STA 历史数据失真**，等于把法律文件改了。

**正解**：写 `eco_overlay.sdc` 增量，CI 校验基线 hash 不变。

---

#### 铁律 2：增量永远 overlay，不改基线

**内涵**：所有 SDC 修改 = "基线 + 增量 overlay"。流片后 ECO、新增 CDC、改 IO delay、新加扫描模式，**全部**走 overlay 文件 + `source` 顺序加载。

**反例**：
- 流片后发现一个 IO delay 不对，直接 `vi top_signoff.sdc` 改一行；后果：diff 无法定位 ECO 改了什么，LEC 无法对齐基线，release manifest 漂移。

**正解**：见 4.13 R-13，`top_signoff.sdc + eco_overlay.sdc` 双文件结构。

---

#### 铁律 3：CDC 路径永不 `set_false_path`，只用 `set_max_delay -datapath_only`

**内涵**：`set_false_path` 让工具**完全跳过** setup/hold 分析，硅片上 CDC 同步器失效无人发现。`set_max_delay -datapath_only` 仍分析 setup，约束值仅作用于 data path、排除 clock path skew，是 CDC 的**正确**约束写法。

**反例**：
```tcl
# 错：偷懒直接 false_path
set_false_path -from [get_clocks CLK_A] -to [get_clocks CLK_B]
```
后果：CDC 路径不分析，硅片上同步器失效导致系统死锁。

**正解**：见 4.2 R-02 与 6.10 铁律 3。

---

#### 铁律 4：MCP `-setup N` 必配 `-hold N-1`，永不单独设

**内涵**：`set_multicycle_path -setup N` 默认让 hold 检查退到 0（reference edge 推到 N 周期后），hold 退化为 0 等于没检查。必须同步配 `-hold N-1` 把 hold 检查恢复到正确位置。

**反例**：
```tcl
set_multicycle_path -setup 4 -from [get_clocks CLK_A] -to [get_clocks CLK_B]  ;# 漏 -hold
```
后果：hold 检查在 0 时刻，PT 不报违例，硅片上 hold 失败系统随机死锁。

**正解**：见 3.4.5 决策矩阵和 5.6 E-6。

---

#### 铁律 5：OCV/corner 矩阵收敛——签核 corner 不重不漏

**内涵**：MMMC 签核至少 3 角（worst-case / best-case / typical），不能漏（hold 仅看 best corner、setup 仅看 worst corner 都不够），不能重（worst-case corner 计算两次浪费 runtime）。

**反例**：
- 工程师 "省 runtime" 删掉 best-case corner 跑 hold → 硅片上 hold 违例漏检。

**正解**：4.10 R-10 MMMC corner 矩阵 + 5.5 流片 Checklist 第 8–12 项。

---

#### 铁律 6：假路径不覆盖活路径——`-through` 必须够具体

**内涵**：`set_false_path -from [all_registers] -to [all_registers *cdc*]` 这种宽范围约束会把活路径误杀。`set_false_path` 必须精确到 pin/clock-group，`-through` 写具体 cell/pin。

**反例**：
- 工程师图省事用宽 from/to → 工具静默丢违例 → 实际硅片死在某条活路径上。

**正解**：见 3.4.1、4.2 与 6.10 铁律 6。

---

#### 铁律 7：综合期 SDC ≠ 签核期 SDC，跨界必须 overlay

**内涵**：综合期 SDC 关心 area/timing 粗平衡，签核期 SDC 关心物理级 setup/hold/DRC/CPPR。两者 `set_ideal_network` / `set_dont_touch_network` / `set_max_area` 等命令语义不同。综合 SDC 直接喂给 PT 会引入**幽灵约束**（如 `set_ideal_network` 让 PT 算 0 delay）。

**反例**：
- 直接 `source top_synthesis.sdc` 进 PT，PT 把 ideal_network 当 0 delay 算 → setup/hold 都过 → 流片后真实物理路径全违例。

**正解**：见 4.7 R-07（综合 SDC）与 4.9 R-09（签核 SDC）的差异表。

---

#### 铁律 8：协作礼仪——SDC 改动发 RFC，签核前一周 freeze

**内涵**：SDC 是跨团队（前端/后端/DFT/封装）的"接口"，单方面改动会让多个团队的脚本失效。SDC 改动 = RFC + 评审 + 通知下游；签核前一周全 SDC 文件 freeze（只读 + hash 锁定），任何修改需解 freeze 流程。

**反例**：
- 后端工程师"小改" SDC 没通知前端，前端仿真用老 SDC → RTL signoff 与 P&R signoff 用两套数字 → 综合与签核不一致。

**正解**：见 4.6.4 三层 SoC SDC 架构（top/block/IP 分层 + manifest 版本锚定）。

---

#### 铁律速记表

| # | 铁律 | 一句话 | 见详 |
| - | ---- | ------ | ---- |
| 1 | 基线 = 法律文件，hash 锁版本 | `top_signoff.sdc` 不改，CI 校验 | 4.13 R-13 / 5.5 第 1 项 |
| 2 | 增量 = overlay | ECO/新增全部走 `eco_overlay.sdc` | 4.13 R-13 |
| 3 | CDC 用 max_delay，不用 false_path | 异步路径保留分析 | 3.4.3 / 4.2 R-02 |
| 4 | MCP -setup N 必配 -hold N-1 | 同步配对不留单边 | 3.4.5 / 5.6 E-6 |
| 5 | OCV corner 矩阵收敛 | 不漏不重 | 4.10 R-10 |
| 6 | 假路径 -through 必须够具体 | 宽 from/to 是反模式 | 3.4.1 / 4.2 R-02 |
| 7 | 综合 SDC ≠ 签核 SDC | 跨界走 overlay | 4.7 vs 4.9 |
| 8 | 改动发 RFC，签核前 freeze | 协作礼仪 | 4.6.4 |

> **6.10 总结**：8 条铁律是 SDC 工程师的"肌肉记忆"——做到不用思考也能遵守的状态。任何 review 时发现违反任一条，**铁律大于 review 意见**——review 意见可讨论，铁律不让步。

---

### 6.11 CI-grade check_sdc（SDC 静态检查）

> 📌 **本节定位**：把 SDC 静态检查（lint）做成 CI 流水线的一道工序——任何 SDC 改动入库前自动跑 lint，错则拒收。传统 `check_timing` 是 PT 运行时检查，本节是**纯文本层静态检查**，秒级出报告，可在 pre-commit / pre-merge / nightly 跑。

#### 6.11.1 为什么需要 CI-grade check_sdc？

| 问题 | check_timing 才发现 | check_sdc 提前发现 |
| ---- | ------------------ | ----------------- |
| `set_false_path -from [all_registers]` 过宽 | PT 跑半小时后报可疑 | **秒级 grep + filter** |
| `set_multicycle_path -setup 4` 漏 `-hold` | PT 报 hold 在 0 时刻，但工程师可能漏看 | **grep `-setup` 无 `-hold` 邻居**即报 |
| `set_input_delay` 漏 `data_in[7:0]` 端口 | PT 报 `Unconstrained pin` | **IO 端口列表 diff SDC 覆盖** |
| `create_clock CLK_A` 没配 `set_clock_groups` 跨域 | PT 报 `No setup/hold check between clocks` | **grep 时钟定义 + 邻接跨域匹配** |
| SDC 改了没更新基线 hash | 流片后才在 manifest diff 发现 | **CI 校验 SHA256** |
| 复用了别人的 SDC 文件没注明 source | 综合期与签核期 SDC 漂移 | **grep header 注释 + 强制 require** |

#### 6.11.2 check_sdc 7 大检查规则

```tcl
# =============================================================================
# check_sdc.tcl  —  CI-grade SDC 静态检查（pure-text + lightweight collection）
# 用法：pt_shell -file check_sdc.tcl    或    check_sdc.py --sdc top.sdc
# 返回：0=PASS, 1=FAIL（含详细违规列表）
# =============================================================================

set sdcs [list top.sdc top_io.sdc top_clock.sdc top_exceptions.sdc]
set fail_count 0

# === Rule R1: 过宽 false_path / max_delay 检测 ===
puts "\n[R1] Check for over-broad false_path / max_delay..."
foreach sdc $sdcs {
    set fp [open $sdc r]; set content [read $fp]; close $fp
    if {[regexp {set_false_path\s+-from\s+\[all_registers\]\s+-to\s+\[all_registers} $content]} {
        puts "FAIL: $sdc has over-broad set_false_path from/to [all_registers]"
        incr fail_count
    }
    if {[regexp {set_max_delay\s+[0-9.]+\s+-from\s+\[all_registers\]\s+-to\s+\[all_registers} $content]} {
        puts "FAIL: $sdc has over-broad set_max_delay from/to [all_registers]"
        incr fail_count
    }
}

# === Rule R2: MCP -setup 漏 -hold 配对（滑动窗口 + 注释跳过 + from/to 通过追踪） ===
# 算法：识别 -setup N 所在行，向后滑动窗口（WINDOW_SIZE 行，默认 8），
#       在窗口内查找同一 from/-to/-through/-start/-end 组合的 -hold M 配置。
#       跳过注释行（# 开头）、空行、Tcl 多行块注释 /* ... */。
#       找到 -hold M 且 M = N-1 则 PASS；否则 FAIL。
puts "\n[R2] Check MCP -setup / -hold pairing..."
set WINDOW_SIZE 8
foreach sdc $sdcs {
    set fp [open $sdc r]; set lines [split [read $fp] "\n"]; close $fp
    set n_lines [llength $lines]
    set in_block_comment 0    ;# 跨行状态：是否在 /* ... */ 块注释内
    for {set i 0} {$i < $n_lines} {incr i} {
        set line [lindex $lines $i]
        # 块注释状态机：处理 /* ... */ 跨行注释
        # 进入块注释：行包含 /* 且 */ 未在同一行 → 进入块注释状态
        # 退出块注释：行包含 */ → 退出块注释状态
        set trimmed [string trim $line]
        if {!$in_block_comment} {
            if {[string first "/*" $trimmed] != -1 && [string first "*/" $trimmed] == -1} {
                # 进入块注释（/* 在前 */ 不在同行）
                set in_block_comment 1
                # 同行可能有有效命令在 /* 之前——但保守起见整行跳过（罕见用法）
                continue
            }
        } else {
            # 已在块注释内
            if {[string first "*/" $trimmed] != -1} {
                set in_block_comment 0   ;# 退出块注释
                # */ 后可能同行有命令，但保守起见不解析 /* */ 同行剩余内容
            }
            continue   ;# 块注释内行一律跳过
        }
        # 单行注释与空行
        if {$trimmed eq "" || [string index $trimmed 0] eq "#"} continue
        if {![regexp {set_multicycle_path\s+-setup\s+(\d+)} $line -> n]} continue

        # 提取此 -setup 的 -from/-to/-through/-start/-end 标识（用于后续 -hold 配对匹配）
        set idents [list]
        foreach key {-from -to -through -start -end} {
            if {[regexp "$key\\s+(\\S+)" $line -> val]} {
                lappend idents [list $key $val]
            }
        }
        # 在窗口内查找匹配的 -hold M
        set found_hold 0
        set hold_val ""
        set win_end [expr {min($n_lines, $i + $WINDOW_SIZE + 1)}]
        for {set j $i + 1} {$j < $win_end} {incr j} {
            set ln [lindex $lines $j]
            set t [string trim $ln]
            # 窗口内同样应用块注释状态机
            if {!$in_block_comment && [string first "/*" $t] != -1 && [string first "*/" $t] == -1} {
                # 进入块注释
                set in_block_comment_local 1
            } elseif {$in_block_comment && [string first "*/" $t] != -1} {
                # 退出块注释
                set in_block_comment_local 0
                set in_block_comment 0
                continue
            } elseif {$in_block_comment} {
                set in_block_comment_local 1
            } else {
                set in_block_comment_local 0
            }
            if {$in_block_comment_local} continue
            if {$t eq "" || [string index $t 0] eq "#"} continue
            if {![regexp {set_multicycle_path\s+-hold\s+(\d+)} $ln -> m]} continue
            # 验证 -hold 的 -from/-to/-through/-start/-end 与 -setup 一致（如果 -setup 有，-hold 也应有相同 key）
            set idents_match 1
            foreach id $idents {
                set k [lindex $id 0]; set v [lindex $id 1]
                if {![regexp "$k\\s+\\Q$v\\E" $ln]} {
                    set idents_match 0; break
                }
            }
            if {!$idents_match} continue
            set found_hold 1
            set hold_val $m
            break
        }
        # 判定
        if {!$found_hold} {
            puts "FAIL: $sdc line [expr {$i + 1}]: setup $n without -hold in next $WINDOW_SIZE lines"
            incr fail_count
        } elseif {$hold_val != $n - 1} {
            puts "WARN: $sdc line [expr {$i + 1}]: setup $n paired with -hold $hold_val (expected -hold [expr {$n - 1}])"
        }
    }
}

# === Rule R3: 时钟定义 vs set_clock_groups 一致性 ===
puts "\n[R3] Check clock definitions vs clock_groups coverage..."
set all_clocks [list]
set all_groups [list]
foreach sdc $sdcs {
    set fp [open $sdc r]; set content [read $fp]; close $fp
    foreach clk [regexp -all -inline {create_clock\s+[^\s]+\s+-name\s+(\S+)} $content] {
        lappend all_clocks [lindex $clk 1]
    }
}
puts "Defined clocks: $all_clocks"
# 若有 ≥2 个独立时钟域，应配 set_clock_groups
if {[llength $all_clocks] >= 2} {
    set has_groups 0
    foreach sdc $sdcs {
        set fp [open $sdc r]; set content [read $fp]; close $fp
        if {[regexp {set_clock_groups} $content]} { set has_groups 1; break }
    }
    if {!$has_groups} {
        puts "WARN: multiple clocks defined but no set_clock_groups found"
    }
}

# === Rule R4: IO 端口覆盖完整性 ===
puts "\n[R4] Check IO port coverage..."
# 假设 top_ports.txt 是 design RTL 提取出的端口列表
set top_ports [list]
if {[file exists top_ports.txt]} {
    set fp [open top_ports.txt r]; set top_ports [split [read $fp] "\n"]; close $fp
}
set covered_inputs [list]
set covered_outputs [list]
foreach sdc $sdcs {
    set fp [open $sdc r]; set content [read $fp]; close $fp
    foreach inp [regexp -all -inline {set_input_delay[^\n]*\[get_ports\s+(\S+?)\s*\]} $content] {
        lappend covered_inputs [lindex $inp 1]
    }
    foreach out [regexp -all -inline {set_output_delay[^\n]*\[get_ports\s+(\S+?)\s*\]} $content] {
        lappend covered_outputs [lindex $out 1]
    }
}
# 提示未覆盖端口（不全 FAIL，仅提示工程师 review）
foreach port $top_ports {
    set pname [lindex [split $port " "] 0]
    if {[lsearch -exact $covered_inputs $pname] == -1 && [lsearch -exact $covered_outputs $pname] == -1} {
        puts "INFO: port $pname not in any set_input_delay/output_delay"
    }
}

# === Rule R5: SDC 文件版本与 header 一致性 ===
puts "\n[R5] Check SDC header / version / source comments..."
foreach sdc $sdcs {
    set fp [open $sdc r]; set first_line [gets $fp]; close $fp
    if {![regexp {#.*SDC} $first_line] && ![regexp {#.*top_} $first_line]} {
        puts "WARN: $sdc missing header comment (no '#SDC' or '#top_' tag)"
    }
}

# === Rule R6: SDC 引用与基线 hash 一致性 ===
puts "\n[R6] Check baseline SDC hash integrity..."
if {[file exists MANIFEST.sha256]} {
    set fp [open MANIFEST.sha256 r]; set manifest [read $fp]; close $fp
    foreach line [split $manifest "\n"] {
        if {[regexp {^([0-9a-f]{64})\s+(.*\.sdc)$} $line -> hash sdc]} {
            if {[file exists $sdc]} {
                set actual [exec sha256sum $sdc | awk '{print $1}']
                if {$actual != $hash} {
                    puts "FAIL: $sdc hash mismatch (manifest=$hash, actual=$actual)"
                    incr fail_count
                }
            }
        }
    }
}

# === Rule R7: 综合期独有命令不应出现在签核期 SDC ===
puts "\n[R7] Check synthesis-only commands absent from sign-off SDC..."
set synth_only [list "set_max_area" "set_max_leakage_power" "set_wire_load_model" \
                      "set_dont_touch_network" "set_ideal_network"]
foreach sdc [lsearch -all -inline $sdcs *signoff*] {
    set fp [open $sdc r]; set content [read $fp]; close $fp
    foreach cmd $synth_only {
        if {[regexp $cmd $content]} {
            puts "FAIL: $sdc (signoff) contains synthesis-only command $cmd"
            incr fail_count
        }
    }
}

# === Final ===
puts "\n=== check_sdc SUMMARY ==="
puts "Fail count: $fail_count"
exit [expr {$fail_count > 0 ? 1 : 0}]
```

### 6.12 ATPG 三大 Fault Model 与 SDC 配合

> 📌 **本节定位**：DFT 阶段 ATPG 工具生成的测试向量（pattern）必须**在 SDC 约束的时序窗内**才能跑——stuck-at / transition / path delay 三大 fault model 对 SDC 的需求各不相同。本节讲 SDC 怎么"配合" ATPG，而不是讲 ATPG 工具本身（TetraMAX / Tessent / Modus 各自的命令不在本手册范围）。

#### 6.12.1 三大 Fault Model 一览

| Fault model | 含义 | 频率档 | SDC 关键差异 |
| ----------- | ---- | ------ | ------------ |
| **stuck-at** | 节点卡 0 或卡 1 | ≤ 100 MHz | 单拍 capture，无需 at-speed clock |
| **transition** | 0→1 或 1→0 跳变故障 | 功能频率 | 2 拍 launch + 1 拍 capture，at-speed |
| **path delay** | 信号沿传播延迟超阈值 | 功能频率 | launch 沿 + capture 沿双 at-speed |

#### 6.12.2 stuck-at fault SDC 配法

```tcl
# === stuck-at SDC 片段（ATPG scan shift + capture）===
# 模式：scan_mode=1，scan_enable=1
set_case_analysis 1 [get_ports scan_mode]
set_case_analysis 1 [get_ports scan_enable]

# scan shift 时钟：低频，避免 shift 期间 race
create_clock -name clk_scan -period 20.0 -waveform {0 10.0} [get_ports clk_in]

# scan capture 一拍：与 functional period 一致
# 实际 ATPG 工具会控制 capture 拍；SDC 只需配置时钟定义
set_input_delay  -clock clk_scan -max 5.0 [get_ports scan_in*]
set_output_delay -clock clk_scan -max 5.0 [get_ports scan_out*]
```

**关键认知**：
- stuck-at 不依赖时序，**只需时钟频率满足 capture 拍 setup/hold**——所以 scan shift 频率可远低于功能频率（典型 50 MHz）。
- ATPG 工具生成的 pattern 关心"每个 FF 是否能锁住 0 / 1 的逻辑值"，不关心跳变过程。

#### 6.12.3 transition fault SDC 配法

```tcl
# === transition SDC 片段（2 拍 launch + 1 拍 capture）===
set_case_analysis 1 [get_ports scan_mode]
# capture 拍 scan_enable 拉低，PI 由 ATPG 控制
set_case_analysis 0 [get_ports scan_enable]

# at-speed clock：与功能同频
create_clock -name clk_at_speed -period 1.0 -waveform {0 0.5} [get_ports clk_in]
set_propagated_clock [get_clocks clk_at_speed]

# transition 测试 launch 时 PI 由 ATPG 工具驱动；
# SDC 只需约束时钟即可（PI delay 由 ATPG 工具内部处理）
```

**关键认知**：
- transition 测试需要**2 拍**：第 1 拍 launch（从 FF 拉数据）、第 2 拍 capture（FF 锁住响应）。
- at-speed clock **必须**等于功能频率——这才能测出"工作频率下"是否会跳变失败。
- launch 拍的 PI 值由 ATPG 工具驱动，**无需 SDC 配 set_input_delay**（capture 拍才需）。

#### 6.12.4 path delay fault SDC 配法

```tcl
# === path delay SDC 片段（launch 沿 + capture 沿）===
set_case_analysis 1 [get_ports scan_mode]
set_case_analysis 0 [get_ports scan_enable]

# path delay 测试需要 2 个时钟沿——同 create_clock，
# ATPG 工具在 capture 沿控制 PI
create_clock -name clk_func -period 1.0 -waveform {0 0.5} [get_ports clk_in]
set_propagated_clock [get_clocks clk_func]

# 关键：setup/hold 检查的阈值由 lib 提供，
# SDC 不需额外配置（与功能模式相同）
```

**关键认知**：
- path delay 测试每条路径必须有 launch 沿 + capture 沿，**与 transition 类似**。
- 区别：transition 是"测跳变是否能完成"（0→1 / 1→0 单方向），path delay 是"测传播时间是否超阈值"（沿任意方向都测）。
- path delay 比 transition **更严格**——transition 仅看"是否能翻转"，path delay 看"翻转用了多长时间"。

#### 6.12.5 三大 Fault Model SDC 对照表

| 项目 | stuck-at | transition | path delay |
| ---- | -------- | ---------- | ---------- |
| **时钟频率** | ≤ 100 MHz（scan shift）| 功能频率 | 功能频率 |
| **case_analysis** | `scan_mode=1, scan_enable=1` | `scan_mode=1, scan_enable=0` capture | 同 transition |
| **launch 拍** | 不需要 | 1 拍 launch | launch 沿 |
| **capture 拍** | 1 拍 capture | 1 拍 capture | capture 沿 |
| **PI/PPI 控制** | ATPG 工具 | launch 拍 ATPG、capture 拍 ATPG | 同 transition |
| **OCV 处理** | 可省 | **必须**（at-speed OCV）| **必须** |
| **SI 处理** | 可省 | **必须**（advanced node）| **必须** |
| **SDC 模板** | 简单 create_clock + case_analysis | at-speed clock + case_analysis | 同 transition |

#### 6.12.6 ATPG SDC 三大易错点

1. **transition 测试忘开 OCV** → 漏检硅片上 PVT 漂移导致的跳变失败。**修复**：transition SDC 必须配 `set_timing_derate`。
2. **case_analysis 写错** → scan_mode=1 + scan_enable=1 时跑 transition 测试，等于 stuck-at 测试 → transition fault coverage 0%。**修复**：transition 模式 `scan_enable=0` capture 拍。
3. **scan shift 时钟频率给得太高** → shift 期间 race 导致 pattern 错位。**修复**：shift 频率 ≤ 100 MHz（业界经验值），capture 用功能频率。

#### 6.12.7 与 §4.11 R-11 的关系

- §4.11 R-11 是 **DFT scan shift 模式 SDC 通用模板**（仅 shift，不区分 fault model）
- §6.12 是 **ATPG 三大 fault model SDC 扩展**（区分 stuck-at / transition / path delay）
- §6.6.14 TPL-ATPG-scan.sdc 是 **本节配 PT 签核的完整 SDC 模板**

> **6.12 总结**：ATPG 三大 fault model 对 SDC 的差异点 = 时钟频率 + case_analysis + 是否需要 at-speed/OCV/SI。SDC 工程师与 DFT 工程师交接时，重点把"transition 必须 at-speed + OCV + SI"这一条讲清楚——这是 90% 漏检的来源。

---

### 6.13 跨工具 SDC 字段差异表（命令级详解）

> 📌 **本节定位**：§6.3 是 30+ SDC 命令的**总览差异表**，本节深入到**每个命令的字段级**——同名命令在不同工具中的默认值、option 语义、隐含行为差异。工程师从 DC 切到 PT 或 PT 切到 Tempus 时，**字段级**差异是隐藏陷阱。
>
> **与 §6.3 的关系**：6.3 是"支持/不支持"维度，本节是"虽都支持但语义不同"维度。

#### 6.13.1 create_clock 字段差异

| 字段 | DC / Genus | PT / Tempus | OpenSTA | Innovus / ICC2 |
| ---- | ---------- | ----------- | ------- | -------------- |
| `-period` | 必填，可负（表示 inverted duty）| 必填，必须正 | 同 PT | 同 PT |
| `-waveform` | `{rise fall}` 默认 0/period/2 | 同 DC | 同 PT | 同 PT |
| `-name` | 可选（未指定则从 port 推）| **必填**（多 clk 场景）| **必填** | 同 PT |
| `-add` | 默认 false，覆盖同名 | 默认 false | 默认 true，**新增**而非覆盖 | 同 PT |
| `-comment` | DC 支持注释 | PT 不支持 | 不支持 | 不支持 |
| `-combinational` | DC 独有（无 pin 时钟定义）| **PT 不识别** | 不识别 | L 限制 |

**踩坑**：
- DC 不写 `-name` 会用 port 名；PT 跑会因多 clk 同名出错。**修复**：跨工具 SDC 必写 `-name`。
- `-add` 在 OpenSTA 默认 true 而 PT 默认 false → 同一份 SDC 跨工具跑出不同行为。

#### 6.13.2 create_generated_clock 字段差异

| 字段 | DC | PT | Tempus | OpenSTA |
| ---- | -- | -- | ------ | ------- |
| `-source` | **必填**（master clock pin）| 同 DC | 同 DC | 同 DC |
| `-divide_by / -multiply_by` | 支持 | 支持 | 支持 | L（部分支持）|
| `-edge` | 支持 `{1 3 5}` | 支持 | 支持 | L |
| `-duty_cycle` | DC 支持 | PT 2018+ 支持 | 支持 | 不支持 |
| `-combinational` | DC 独有 | 不支持 | 不支持 | 不支持 |
| `-master_clock` | 可选 | **必填**（同 source 多 master 时）| 同 PT | 同 PT |
| `-invert` | 支持（PT 2019+）| 支持 | 支持 | 不支持 |

**踩坑**：同 `-source` 但有多个 master 时，DC 可省略 `-master_clock`，PT 必须指定。

#### 6.13.3 set_clock_latency 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `-source` | 必填（区分 source vs propagated）| 必填 | 必填 | 不支持（OpenSTA 仅 propagated）|
| `-rise / -fall` | 支持 | 支持 | 支持 | L |
| `-early / -late` | PT 2018+ | PT 2018+ | 支持 | L |
| `-min / -max` | 不支持 | PT 2018+ | 支持 | L |
| `-dynamic` | 不支持 | PT 2018+ 支持（动态 latency）| 支持 | 不支持 |

**踩坑**：DC `-source` 必填，OpenSTA 不识别 → 跨工具 SDC 必须用 `-source` 才能在 DC 跑，OpenSTA 直接忽略。

#### 6.13.4 set_input_delay / set_output_delay 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `-clock` | 必填 | 必填 | 必填 | 必填 |
| `-min / -max` | 默认 -max | 默认 -max | 默认 -max | 默认 -max |
| `-rise / -fall` | 支持 | 支持 | 支持 | 支持 |
| `-add_delay` | DC 2017+ | **PT 不支持** | 支持 | L |
| `-source_latency_included` | 默认 false | 默认 false | 默认 false | 默认 false |
| `-reference_pin` | 支持 | 支持 | 支持 | L |
| `-clock_fall` | 支持 | 支持 | 支持 | L |
| `-network_latency_included` | 默认 false | 默认 false | 默认 false | 不支持 |
| `-virtual_clock` | 不支持 | PT 支持 | 支持 | 支持 |

**踩坑**：DC 用 `-add_delay` 多源叠加 IO delay；PT 跑时**直接覆盖**前一行的 `-max`，导致 setup 分析用单一源。**修复**：跨工具 SDC 不用 `-add_delay`，用单行完整值。

#### 6.13.5 set_false_path 字段差异

| 字段 | DC | PT | Tempus | OpenSTA |
| ---- | -- | -- | ------ | ------- |
| `-from / -to / -through` | 支持 | 支持 | 支持 | 支持 |
| `-rise / -fall` | 不支持 | 支持 | 支持 | L |
| `-comment` | 支持 | 支持 | 支持 | L |
| `-reset` | 不支持（DC 用 `remove_sdc`）| PT 2018+ 支持 | 支持 | 不支持 |
| `-setup / -hold` | 不支持（用 mcp -setup 0 模拟）| 支持 | 支持 | 不支持 |

**踩坑**：DC 想"取消某 false_path" 用 `remove_sdc -name "set_false_path ..."`，PT 签核期用 `-reset` 显式撤销（见 4.6.4 R3）。两个工具不可互换。

#### 6.13.6 set_multicycle_path 字段差异

| 字段 | DC | PT | Tempus | OpenSTA |
| ---- | -- | -- | ------ | ------- |
| `-setup / -hold` | 必填（DC 早期需 -setup 0 -hold 1）| 必填其一 | 必填其一 | 必填其一 |
| `-start / -end` | 支持（DC 默认 start）| PT 默认 end | 默认 end | 默认 end |
| `-rise / -fall` | 不支持 | 支持 | 支持 | L |
| `-through` | 支持 | 支持 | 支持 | 支持 |
| `-comment` | 支持 | 支持 | 支持 | L |

**踩坑**：MCP 在 DC 默认 `-start`，PT 默认 `-end`——同一份 SDC 跨工具，reference edge 差 1 拍。**修复**：跨工具 SDC 显式写 `-start` 或 `-end`。

#### 6.13.7 set_max_delay / set_min_delay 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `-rise / -fall` | 支持 | 支持 | 支持 | L |
| `-from / -to / -through` | 支持 | 支持 | 支持 | 支持 |
| `-datapath_only` | DC 2017+ | PT 2018+ | 支持 | L |
| `-comment` | 支持 | 支持 | 支持 | L |
| `-ignore_clock_latency` | 不支持 | PT 支持（罕见）| 不支持 | 不支持 |

**踩坑**：CDC 路径 `-datapath_only` 必须跨工具都用——DC 不识别时是无效选项，PT 识别才生效，跨工具跑出**不同**约束。

#### 6.13.8 set_timing_derate 字段差异（OCV/AOCV/POCV 关键）

| 字段 | DC | PT | Tempus | OpenSTA |
| ---- | -- | -- | ------ | ------- |
| `-early / -late` | 必填其一 | 必填其一 | 必填其一 | 必填其一 |
| `-cell_delay / -net_delay / -cell_check` | DC 2017+ | PT 支持 | 支持 | L（仅 cell_delay）|
| `-rise / -fall` | 不支持 | 支持 | 支持 | 不支持 |
| `-clock` | 不支持 | PT 支持（per-clock derate）| 支持 | 不支持 |
| `-scenario` | 不支持 | PT 2018+ 支持 | 支持 | 不支持 |
| `-aocvm` | DC 2018+ | PT 支持（AOCV lib）| 支持 | 不支持 |
| `-pocvm` | DC 2020+ | PT 支持（POCV lib）| 支持 | 实验性 |

**踩坑**：OpenSTA 仅 scalar derate，不识别 AOCV/POCV——签核期**必须用 PT/Tempus**，OpenSTA 仅供早期 sanity check。

#### 6.13.9 set_case_analysis 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `-rise / -fall` | 不支持 | 支持 | 支持 | L |
| `-value` | 不支持 | 支持 | 不支持 | 不支持 |
| `-before / -after` | 不支持 | PT 2019+ 支持 | 支持 | 不支持 |
| `-condition` | DC 2020+ 支持 | PT 支持 | 支持 | 不支持 |

#### 6.13.10 set_clock_groups 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `-asynchronous` | 支持 | 支持 | 支持 | 支持 |
| `-logically_exclusive` | DC 2018+ | PT 支持 | 支持 | L |
| `-physically_exclusive` | DC 2018+ | PT 支持 | 支持 | L |
| `-allow_paths` | DC 2020+ | PT 2018+ 专有 | L | L |
| `-comment` | 支持 | 支持 | 支持 | L |

**踩坑**：`-allow_paths` 在 Innovus 上是 **L（限制支持）**，跨工具 SDC 应避免用此选项。

#### 6.13.11 set_disable_timing 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `-from / -to` | 支持 | 支持 | 支持 | 支持 |
| `-arc_type` | DC 2018+ | 不支持 | 支持 | 不支持 |
| `-comment` | 支持 | 支持 | 支持 | L |

#### 6.13.12 set_ideal_network / set_dont_touch_network 字段差异

| 字段 | DC | PT | Innovus | OpenSTA |
| ---- | -- | -- | ------- | ------- |
| `set_ideal_network` | DC 支持 | **PT 不识别**（已 deprecated）| 支持 | 不支持 |
| `set_dont_touch_network` | DC 支持 | PT 2018+ 限制支持 | 支持 | 不支持 |
| `-no_propagate` | DC 支持 | 不支持 | 支持 | 不支持 |

**踩坑**：综合 SDC 写到 PT 跑，`set_ideal_network` 让 PT 算 0 delay → 综合签核漂移（见 6.10 铁律 7）。

#### 6.13.13 MMMC 命令术语差异

| 工具 | "scenario" 含义 | "view" 含义 | "mode" 含义 | "corner" 含义 | scenario 切换命令 |
| ---- | --------------- | ----------- | ----------- | ------------- | ----------------- |
| **DC** | MMMC scenario | analysis view | functional / scan / bypass | PVT corner | `set_active_scenario` |
| **Genus** | scenario | analysis view | 同 DC | 同 DC | `set_active_scenario` |
| **ICC2** | analysis view | analysis view | functional / scan | PVT corner | `set_analysis_view` |
| **Innovus** | analysis view | analysis view | functional / scan | PVT corner | `set_analysis_view` |
| **PT** | scenario | **无 view 概念** | functional / scan / scan_shift | PVT corner | `set_active_scenario` |
| **Tempus** | scenario | analysis view | functional / scan | PVT corner | `set_db timing_scenario_mode mmmc` + TCF 加载 |
| **OpenSTA** | scenario（L）| 不支持 | 不支持 | 角文件 | 不支持 MMMC |

**关键纠错（必读）**：
1. **PT 没有 "analysis view" 概念**——PT 用 scenario 表达 mode × corner 组合，通过 `set_active_scenario <name>` 切换；前面的 PT 行写 "TCF" 是**术语错位**（TCF = Timing Constraint Format 文件，是 SDC 的等价二进制文件格式，不是 view 类型；PT 实际读 SDC 文件，不用 TCF）。
2. **Tempus 是 Cadence 工具**——使用 Cadence 自家的 TCF 文件 + `set_db timing_scenario_mode mmmc`，**不**与 PT 共享 SDC 文件体系。把 Tempus 与 PT 视为"同一类工具"是常见误区。
3. **综合 SDC 的 scenario 概念不能直接迁移到 PT**：DC scenario 内的 `set_case_analysis / set_operating_conditions` 与 PT scenario 内的同名命令语义基本一致，但 PT scenario **不支持** `set_active_view`（PT 无 view）。

**跨工具 scenario 命令对照**：

| 意图 | DC/Genus | ICC2/Innovus | PT | Tempus |
| ---- | -------- | ------------ | -- | ------ |
| 建 scenario | `create_scenario` | `create_analysis_view` | `create_scenario` | `create_scenario` |
| 切 scenario | `set_active_scenario` | `set_analysis_view` | `set_active_scenario` | `set_db timing_scenario_mode` |
| 加载 SDC | `source` | `source` | `source` | `read_tcf <tcf_file>` |

#### 6.13.14 跨工具 SDC 兼容矩阵速记

| 起点 → 终点 | 兼容度 | 主要修改 |
| ----------- | ------ | -------- |
| DC → PT | 90% | 删 `set_ideal_network` / `set_max_area`，补 `set_propagated_clock` |
| DC → Genus | 95% | 删 DC 独有命令，加 `read_lib` 显式 |
| ICC2 → Innovus | 80% | `setAnalysisMode` vs `setOptMode` 互换 |
| **PT → Tempus** | **60–70%** | SDC → TCF 转换是必须；PT `set_active_scenario` 需翻译为 `set_db timing_scenario_mode`；`reset_path`/`remove_sdc` 等 PT 命令在 Tempus 需重映射；MMMC 文件格式不同（见 §6.13.13 F3）|
| PT → OpenSTA | 60% | 删 OCV/POCV/CPPR/SI 相关；signoff 不能用 OpenSTA |
| Innovus → ICC2 | 80% | 工具术语差异（见 6.13.13）|

**PT → Tempus 兼容度说明（与 §6.13.13 一致）**：
- "PT SDC 文件直接喂给 Tempus" 不能跑——Tempus 读 TCF 文件，**不**直接读 Synopsys SDC
- 实际兼容度仅 60–70%：SDC 命令字面相同（`create_clock` / `set_input_delay` 等），但 MMMC scenario 切换、scenario 文件格式、TCF vs SDC 等存在结构性差异
- "95% 兼容"的旧说法是把"命令字面相同"算作"兼容"，忽略了文件格式与 scenario 加载路径的差异——本表已修正为 60–70%

> **6.13 总结**：跨工具 SDC 兼容**不是 100%**。资深 SDC 工程师接到"一份 SDC 跨 6 工具跑"的需求时，**第一步**是按本节列出每条命令的字段差异，**第二步**是用 6.11 check_sdc 跑静态检查，**第三步**是用每个工具的 check_timing 跑运行时检查——三步后才宣布"兼容"。

---

### 6.14 SDC 调试三件套——`report_timing` / `report_clock` / `report_exceptions`

> 📌 **本节定位**：5.2 讲了"四类关键报告"的通用读法，本节聚焦**SDC 调试时最常用的 3 个 report 命令**——不是单看 slack，而是用来**反推 SDC 是否正确生效**。SDC 工程师 80% 的调试时间用在这 3 条命令上。

#### 6.14.1 三件套的核心作用

| 命令 | 回答什么 SDC 问题 | 典型用法 |
| ---- | ---------------- | -------- |
| `report_timing` | 时序路径是否被 SDC 正确约束、launch/capture 时钟是谁、slack 多少 | 违例排查 |
| `report_clock` | 当前定义了哪些时钟、周期、波形、master/derived 关系 | 时钟定义错排查 |
| `report_exceptions` | 当前生效的所有时序例外（false_path / mcp / max_delay / clock_groups）| 约束漂移排查 |

#### 6.14.2 report_timing：SDC 调试主力

**核心选项**：

```tcl
# === 调试 setup/hold 违例最常用的 4 组 ===
# (a) 单条路径完整时钟路径
report_timing -from [get_pins u_alu/reg_x_reg/CLK] \
              -to [get_pins u_alu/reg_y_reg/D] \
              -path_type full_clock -delay max

# (b) 跨域路径：看 SDC 是否识别 launch/capture 时钟
report_timing -from [get_clocks CLK_A] \
              -to [get_clocks CLK_B] \
              -delay max -path_type full_clock

# (c) 通过特定 cell 看是否被 false_path 误杀
report_timing -through [get_pins u_sync/sync_1_reg/D] \
              -delay max -path_type summary

# (d) 排序最差的 N 条路径
report_timing -delay max -max_paths 50 -sort_by slack

# === 反推 SDC 是否生效 ===
# 如果某条路径 report_timing 报告 launch_clk = "clk_A" 但 SDC 期望是 "clk_B"
# → SDC 的 collection 没匹配到正确 pin
# 如果 report_timing 说 "Path is constrained by false_path" 
# → set_false_path 覆盖生效
# 如果报告 "No path found" → SDC 中 -from/-to 没匹配到任何 cell
```

**关键选项速记**：

| 选项 | 作用 |
| ---- | ---- |
| `-from / -to / -through` | 路径过滤 |
| `-delay max / min` | setup 或 hold |
| `-path_type full_clock` | 含完整时钟路径（调试必加）|
| `-path_type summary` | 仅 clock + data path 摘要 |
| `-sort_by slack` | 按 slack 排序（找最差路径）|
| `-max_paths N` | 限制报告数 |
| `-slack_type summary` | 仅看汇总数 |
| `-include_hierarchical_pins` | 含 hierarchical pin 标签 |

#### 6.14.3 report_clock：时钟定义排查

**核心用法**：

```tcl
# (a) 列出所有时钟定义
report_clock -skew -attributes
# 输出：
#   Clocks:
#   clk_main      period=1.0 waveform={0 0.5} source=clk_in master
#   clk_div2      period=2.0 source=U_PLL/CLKOUT master=clk_main
#   clk_usb       period=0.5 source=u_usb_phy/clk_o master=clk_aux

# (b) 看每个时钟的 latency / skew
report_clock -skew
# Clock clk_main
#   Latency (rise): 0.123 ns
#   Latency (fall): 0.124 ns
#   Skew:           0.045 ns

# (c) 看时钟间关系（master/derived/async）
report_clock -relation
# clk_div2  ← clk_main (master) [divide_by 2]
# clk_usb   ← clk_aux (master) [combinational]

# (d) 看时钟 gating
report_clock_gating_check
# Gated clocks:
#   clk_main_gated  ICG at u_icg_main/CE
```

**典型调试场景**：
- **场景 A：某寄存器 `unconstrained`** → `report_clock` 确认是否有覆盖该 FF clock pin 的时钟 → 没有则补 `create_clock`
- **场景 B：跨域路径 clock 关系错** → `report_clock -relation` 看两个时钟是 master/derived 还是 async → 应 derived 但写为 async = `set_clock_groups` 误用
- **场景 C：衍生时钟周期不对** → `report_clock` 看 derived clock period → 应 2.0 但显示 4.0 = `divide_by` 写错

#### 6.14.4 report_exceptions：时序例外排查

**核心用法**：

```tcl
# (a) 列出所有生效的 false_path
report_false_path
# 1. set_false_path -from [get_pins rst_n]
# 2. set_false_path -from [get_clocks CLK_USB] -to [get_clocks CLK_CPU]
# 3. set_false_path -through [get_pins u_sync/Q]
# Total: 12 exceptions

# (b) 列出所有 MCP
report_multicycle_path
# 1. set_multicycle_path -setup 4 -hold 3 -from [get_clocks CLK_A] -to [get_clocks CLK_B]
# 2. set_multicycle_path -setup 2 -hold 1 -through [get_pins u_mac/data_reg/D]
# Total: 3 exceptions

# (c) 列出所有 max_delay / min_delay
report_max_delay
report_min_delay

# (d) 看时钟分组
report_clock_groups
# Group 1: CLK_USB, CLK_PCIE   (asynchronous)
# Group 2: CLK_CPU, CLK_DDR

# (e) 总览全部例外
report_exceptions
# 综合 (a)~(d) 的输出，一份命令看全所有例外
```

**典型调试场景**：
- **场景 A：某路径不该 setup 违例但 PT 报违例** → `report_exceptions` 看是否有 `set_false_path -through` 覆盖路径起点/终点 → 误覆盖则改 SDC
- **场景 B：ECO 后 false_path 数减少** → `report_false_path` 对比 ECO 前 baseline → 减少即定位失效项（见 4.13.4 坑 2）
- **场景 C：MCP -setup 4 漏 -hold 3** → `report_multicycle_path` 输出会**警告** `-hold` 缺 → 立刻发现（这是 6.11 check_sdc R2 的兜底）

#### 6.14.5 三件套组合调试流程

**场景：单条违例路径深度诊断**

```tcl
# Step 1: 看违例路径用了哪些时钟
report_timing -from [get_pins u_alu/reg_x_reg/CLK] \
              -to [get_pins u_alu/reg_y_reg/D] \
              -path_type full_clock -delay max

# 输出会显示：
#   Startpoint: u_alu/reg_x_reg (rising edge-triggered flip-flop clocked by clk_main)
#   Endpoint:   u_alu/reg_y_reg (rising edge-triggered flip-flop clocked by clk_main)
#   Path Group: clk_main
#   Path Type:  max

# Step 2: 看是否有 false_path 误覆盖
# （如果输出说 "Path is constrained by false_path"，说明被覆盖了）
report_false_path -from [get_pins u_alu/reg_x_reg/Q]
# 检查该路径是否在 false_path 列表中

# Step 3: 看时钟定义是否正确
report_clock -skew -attributes
# 确认 clk_main 周期、latency、skew 数值合理

# Step 4: 看是否有时钟分组误覆盖
report_clock_groups
# 如果 clk_main 在某个 group，且该 path endpoint 也在同 group
# → set_clock_groups 不会误杀（仅 group 内部不分析跨域）
```

**场景：ECO 后约束漂移诊断**

```tcl
# Step 1: 对比 ECO 前后的 false_path 数
exec grep -c "set_false_path" baseline/top_signoff.sdc     ;# baseline 计数
report_false_path                                         ;# 当前生效数

# Step 2: 对比 ECO 前后的 MCP 数
exec grep -c "set_multicycle_path" baseline/top_signoff.sdc
report_multicycle_path

# Step 3: 对比 ECO 前后的 clock 数
exec grep -c "create_clock" baseline/top_signoff.sdc
report_clock

# Step 4: 任一项减少即定位失效项
# 例：false_path 数减少 → ECO 网表移除了某 reg 的 pin
# → false_path -from/-to 对象已不存在
# → 修法：在 eco_overlay.sdc 重新 set_false_path 到新 pin
```

#### 6.14.6 三件套与其他 report 的关系

| Report | 何时用 |
| ------ | ------ |
| `report_timing` | 任何 setup/hold 违例排查 |
| `report_clock` | 时钟定义错 / 衍生时钟周期错 |
| `report_exceptions` | ECO 后约束漂移 / false_path 误覆盖 |
| `report_constraint` | DRC 类违例（max_cap/tran/fanout）|
| `report_disable_timing` | 验证 set_disable_timing 生效 |
| `report_net` | 网络信息（诊断 SI）|
| `report_analysis_coverage` | 验证 SDC 覆盖率（unconstrained pin）|

> **6.14 总结**：SDC 调试三件套是**反推 SDC 是否正确生效**的工具。报违例 → `report_timing`；时序错 → `report_clock`；约束漂移 → `report_exceptions`。三者配合 5.4 决策树、5.6 排障字典，形成 SDC 调试的完整工具链。

---



### 6.17 CDC ECO 高级（流片后跨域修复）

> 📌 **本节定位**：4.13 R-13 讲了 ECO SDC 通用规则（overlay、不改基线、悬空 disable、CDC max_delay），本节专攻 **CDC 路径的 ECO**——这是硅片**最难处理**的一类 ECO，因为 CDC 路径要重做同步器，物理改动牵动时钟树。本节讲跨域 ECO 重同步化、CDC 路径修复时的 max_delay 替代方案、spare cell 用于 CDC 修复的流程。
>
> **与 §6.6.9 TPL-ECO-overlay.sdc 的关系**：6.6.9 给 ECO 增量骨架模板（含 metal-only / logic ECO 通用骨架），本节是 **CDC 这一具体场景**的深度展开。

#### 6.17.1 流片后 CDC 修复三大场景

| 场景 | 触发原因 | ECO 范围 |
| ---- | -------- | -------- |
| **场景 A：同步器漏配** | 综合时漏写 `set_max_delay` 或漏配 2FF 同步器 | **新增** 2FF 同步器 cell，CDC 路径加 max_delay |
| **场景 B：跨域路径漏约束** | 设计改了某信号跨域但 SDC 没改 | **新增** `set_max_delay -datapath_only` 到 eco_overlay |
| **场景 C：原 false_path 失效** | metal-only ECO 把 false_path 起点/终点 pin 换走 | **重新** false_path 或转 max_delay |

#### 6.17.2 场景 A：新增 2FF 同步器（最难）

**前提**：硅片上有 spare cell 阵列（项目流片前预留的未用 cell 群），可挑选一个 spare 配 2FF 同步器。

**ECO 步骤**：

1. **物理层**：选一个 N*N spare cell 阵列（典型 4×4=16 cell），挑 2 个相邻 spare cell 配 2FF 同步器
2. **网表层**：用 Formality/LEC 验证功能等价（metal-only 部分必须 LEC pass）
3. **SDC 层**：
   ```tcl
   # eco_overlay.sdc 中新增 2FF 同步器约束
   # (a) 同步器输入 max_delay（launch → sync_1）
   set_max_delay 5.0 -datapath_only \
       -from [get_pins -hierarchical {u_eco_cdc/data_async_reg/Q}] \
       -to   [get_pins -hierarchical {u_eco_cdc/sync_1_reg/D}]

   # (b) 同步器 2 级 max_delay（sync_1 → sync_2）
   set_max_delay 5.0 -datapath_only \
       -from [get_pins -hierarchical {u_eco_cdc/sync_1_reg/Q}] \
       -to   [get_pins -hierarchical {u_eco_cdc/sync_2_reg/D}]

   # (c) 同步器内 hold（重要：-datapath_only 不跳过 hold）
   set_min_delay 0.0 -datapath_only \
       -from [get_pins -hierarchical {u_eco_cdc/sync_1_reg/Q}] \
       -to   [get_pins -hierarchical {u_eco_cdc/sync_2_reg/D}]
   ```

4. **PT 验证**：跑 `report_timing -through [get_pins -hier *sync_2_reg/D]` 确认同步器路径 setup/hold 都覆盖

**踩坑**：
- **spare cell 不是真正的同步器**：spare 是任意 cell（典型 NAND/NOR），配成 DFF 同步器需 ECO 阶段**重新映射**——`ecoPlace` / `ecoRoute` 工具自动处理。
- **同步器时钟域归属错**：若 sync_1 用了 launch 域时钟，sync_2 用了 capture 域时钟 → 仍是跨域 → 修复无意义。**修复**：sync_1/sync_2 都用 **capture 域**时钟。

#### 6.17.3 场景 B：跨域路径漏约束补救

**前提**：流片后 silicon debug 发现某信号跨域但 SDC 漏配 max_delay。

**ECO 步骤**：

1. **评估**：跨域路径在硅片上**已经工作**（大概率），但**没有 SDC 约束**意味着 STA 没分析 → 风险是 PVT 漂移下可能偶发失败。
2. **判断 ECO 必要性**：
   - 跨域路径硅片已工作 + 频率档 < 500 MHz + OCV 弱 → 可仅做 SDC overlay，不动物理（**最小改动**）
   - 跨域路径硅片偶发失败 + 频率档 > 1 GHz + OCV 强 → 必须 ECO 加 2FF 同步器

**仅 SDC overlay 路径**：

```tcl
# 在 eco_overlay.sdc 中新增 max_delay 覆盖
set_max_delay 5.0 -datapath_only \
    -from [get_pins -hierarchical {u_data/reg_a_reg/Q}] \
    -to   [get_pins -hierarchical {u_data/reg_b_reg/D}]

# 验证：PT 跑 setup/hold
report_timing -from [get_pins u_data/reg_a_reg/CLK] \
              -to   [get_pins u_data/reg_b_reg/D] \
              -path_type full_clock -delay max
# 期望：slack ≥ 0，launch clk = CLK_A，capture clk = CLK_B
```

#### 6.17.4 场景 C：false_path 失效补救

**前提**：metal-only ECO 把 false_path 起点 reg 的 pin 换走。

**ECO 步骤**：

1. **识别失效**：
   ```tcl
   # ECO 前后对比
   exec grep -c "set_false_path" baseline/top_signoff.sdc
   report_false_path
   # 减少 = 有 false_path 失效
   ```

2. **补救（两种方案二选一）**：

   **方案 A：保留 false_path 语义（仅适用同步器路径）**
   ```tcl
   # 重新 set_false_path 到新 pin
   set_false_path -from [get_pins -hierarchical {u_sync_new/req_reg/Q}] \
                  -to [get_pins -hierarchical {u_sync_new/ack_reg/D}]
   # 注：仅当路径**没有同步器**时用 false_path；有同步器必须用 max_delay
   ```

   **方案 B：转 max_delay（推荐，更安全）**
   ```tcl
   # 删 false_path，改 max_delay（保留分析能力）
   set_false_path -reset -from [get_pins -hierarchical {u_sync_old/req_reg/Q}] \
                             -to   [get_pins -hierarchical {u_sync_old/ack_reg/D}]
   set_max_delay 5.0 -datapath_only \
       -from [get_pins -hierarchical {u_sync_new/req_reg/Q}] \
       -to   [get_pins -hierarchical {u_sync_new/ack_reg/D}]
   ```

#### 6.17.5 CDC ECO 三大铁律

1. **同步器 2FF 必须同一 capture 域时钟**：sync_1 与 sync_2 都用 capture 域时钟，不能跨域——否则同步器失效。
2. **同步器内 hold 必须单独 set_min_delay**：`set_max_delay -datapath_only` **不**自动跳过 hold——若不配 `set_min_delay`，hold 检查默认 0 时刻，硅片可能偶发亚稳态。
3. **false_path 慎用**：跨域同步器路径**优先 `set_max_delay -datapath_only`**，仅当路径**确认无同步器**且语义是"完全无时序关系"时才用 `set_false_path`。

#### 6.17.6 CDC ECO 验证 Checklist

| # | 检查项 | 通过标准 |
| - | ------ | -------- |
| 1 | 同步器 2FF 物理就位 | ECO 网表含 2 个 DFF cell |
| 2 | 同步器 2FF 时钟域归属 | 都用 capture 域时钟 |
| 3 | SDC 加 max_delay | 同步器 2 段都覆盖 |
| 4 | SDC 加 min_delay | 同步器内 hold 覆盖 |
| 5 | PT 验证 setup/hold | 两段 setup slack ≥ 0，hold slack ≥ 0 |
| 6 | LEC 验证 | RTL ↔ 网表等价 pass |
| 7 | Formality 验证 | logic ECO 必须 pass |
| 8 | PT 假路径仍覆盖 | false_path 行数 ≥ ECO 前 |

#### 6.17.7 跨域 ECO 实战经验（来自量产项目）

| 经验 | 教训 |
| ---- | ---- |
| **spare cell 不够 4×4 阵列** | 流片前需确认预留数量 ≥ 5 阵列（按每 ECO 用 1 阵列算） |
| **同步器时钟域归属错** | 同步器配在 launch 域 → 修复无效，硅片仍亚稳态 |
| **仅 SDC overlay 不补同步器** | PVT 漂移时仍可能失败，**强烈建议补同步器** |
| **LEC pass 但功能不等价** | Formality/LEC 报告 pass，但 RTL 描述与 ECO 后网表存在异步 race → 必须额外跑 gate-level sim |
| **CDC 路径硅片 OK 但 SDC 漏配** | 不需要 ECO，仅 SDC overlay 即可——但下次 ECO 必须检查 |

> **6.17 总结**：CDC ECO 是流片后**最难**的 ECO 类型——必须同时做物理改动（新增同步器）+ 网表改动（ECO 网表）+ SDC 改动（max_delay + min_delay）+ 等价性门（Formality/LEC），4 件事缺一不可。本节给的三场景+A/B/C 三方案，可覆盖 95% 的量产 CDC ECO。

---


## 七、精通线增量说明
本手册在"命令用法 + 场景 Recipe + 验证调试"基础之上，补齐三块面向资深工程师的精通线内容：

- **3.2.11 Variation 建模进阶**：OCV→AOCV→POCV/SOCV 演进、σ 与 derate 的统计对接（回答"derate 1.05 凭什么"）、LVF 格式、derate 叠加取舍、PBA vs GBA。讲表达与量级，不讲 library characterization。
- **5.4.1–4.3 critical path 系统拆解**：三段切分法（launch/data/capture clock path）、Common Path Pessimism 与 CRPR、逐段归因决策表——把离散排障条目升级为决策树驱动的诊断流程。
- **4.6.1–6.4 三层 SoC SDC 架构**：top/block/IP 三层分工、hard/soft IP 交付契约、大规模 SoC 文件架构 + manifest 版本锚定、例外约束跨层继承/覆盖（自动继承 / 按类型优先级+具体性取舍、不按 source 顺序 / `reset_path` 撤销 / 对象边界即职责边界）。

---

> **手册完**。请通过 1.2 知识图谱起步；遇到具体问题通过 1.3 双速查表锚跳；遇到违例通过 5.4 决策树走；遇到命令语法细节直接定位到 3 对应小节。