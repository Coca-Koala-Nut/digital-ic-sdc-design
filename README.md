# 数字IC的SDC设计——从入门到精通

一本面向数字 IC 设计工程师的 **SDC（Synopsys Design Constraints）实战手册**。

> 按"命令全解 + 场景 Recipe"双轨编排：3 命令族全解 + 4 场景 Recipes，覆盖从综合到 STA signoff 的全流程约束实践。

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `数字IC的SDC设计——从入门到精通.md` | 手册源文件（Markdown），建议从此文件开始阅读或编辑 |
| `数字IC的SDC设计——从入门到精通.html` | 由 `md_to_html.py` 生成的单文件 HTML 版，含侧边栏导航、Mermaid 图表、代码高亮与一键复制 |
| `md_to_html.py` | Markdown → 单文件 HTML 转换脚本 |

---

## 在线阅读

直接打开 `数字IC的SDC设计——从入门到精通.html` 即可在浏览器中阅读，无需联网（外部 CDN 仅用于 Mermaid 与 highlight.js）。



---

## 内容概览

手册共六章，采用"命令全解 + 场景 Recipe"双轨编排：先系统讲解 38 条 SDC 命令的语义与陷阱，再通过 13 个真实工程场景给出可直接落地的约束模板。

### 一、序言与导读

说明手册的覆盖边界、阅读路径建议、章节知识图谱，以及 SDC 在数字 IC 全流程中的定位。

### 二、基础前置

集中补齐阅读后续章节所需的基础知识：数字电路时序（Setup / Hold / Skew / Jitter）、Tcl 语法要点、HDL 时序路径基础，为理解 SDC 命令做好铺垫。

### 三、SDC 核心命令（6 个命令族）

逐条拆解全部 38 条 SDC 命令，每条命令包含：用途、语法、必选/可选参数、跨工具差异、典型陷阱、与其他命令的关系。

| 命令族 | 代表命令 |
|--------|----------|
| **时钟约束族** | `create_clock`、`create_generated_clock`、`set_clock_uncertainty`、`set_clock_latency`、`set_clock_transition`、`set_propagated_clock`、`set_clock_groups` |
| **端口延迟族** | `set_input_delay`、`set_output_delay`、`set_input_transition`、`set_driving_cell`、`set_load` |
| **时序例外族** | `set_false_path`、`set_multicycle_path`、`set_max_delay`、`set_min_delay`、`set_disable_timing` |
| **设计规则族** | `set_max_fanout`、`set_max_transition`、`set_max_capacitance`、`set_max_area`、`set_max_leakage_power` |
| **特殊约束族** | `set_ideal_network`、`set_case_analysis`、`set_data_check`、`set_clock_gating_check` |
| **环境设置族** | `set_operating_conditions`、`set_voltage`、`set_wire_load_model`、`set_unit`、`set_hierarchy_separator` |

本章还包含 OCV / AOCV / POCV / LVF / PBA-GBA 等进阶专题的"精通线"内容。

### 四、全流程应用（13 个场景 Recipes）

按真实工程问题组织，每个 Recipe 给出可直接 copy 进项目的 SDC 片段、验证方法与踩坑提示：

- R-01：单时钟系统（MCU / 简单数字模块）
- R-02：跨时钟域（CDC）约束
- R-03：低功耗设计（UPF × SDC 协同）
- R-04：层次化设计与 block 级交付
- R-05：综合阶段 SDC
- R-06：P&R 阶段 SDC
- R-07：STA signoff 阶段 SDC
- R-08：DFT / ATPG 时序约束
- R-09：IO 时序与接口约束
- R-10：复位与时钟门控约束
- R-11：多电压 / 多 Corner（MMMC）约束
- R-12：ECO 与约束增量更新
- R-13：SDC 版本管理与 diff 检查

### 五、验证与调试

讲解如何验证 SDC 是否正确生效：

- 四类关键报告（`report_timing`、`report_timing_summary`、`report_constraints`、`check_timing`）的读法
- 5 大常见错误模式与决策树
- Setup / Hold Slack 公式拆解与 SDC 命令偏导分析
- CRPR、OCV、POCV 悲观释放的调试思路
- STA signoff 6 报告与 tapeout 前 Checklist
- PT 排障字典（常见 Warning/Error 与修复方法）

### 六、附录

- 速查表与缩略语表
- DC / Genus / PT / Tempus / Innovus / ICC2 / OpenSTA 命令级差异对照
- 14 份实战模板库（CDC overlay、UPF 协同、MMMC、ATPG scan 等）
- 术语表与集合操作速查
- 参考书籍与官方文档推荐

---

## 重新生成 HTML

### 环境要求

- Python 3.8+
- `markdown` 库

### 安装依赖

```bash
pip install markdown
```

### 生成 HTML

```bash
python md_to_html.py
```

运行后会输出：

```
✓ 转换完成: 数字IC的SDC设计——从入门到精通.html
  文件大小: x.xx MB
  标题数:   xxx (H2-H5)
  Mermaid 块: xx
  代码块:   xx
  表格:     xx
```

### 跨工具一致性

手册在讲解命令时同步标注 DC / Genus / PT / Tempus / Innovus / ICC2 / OpenSTA 的行为差异，避免"在 A 工具没问题，到 B 工具报错"的迁移踩坑。

### 实战模板库

附录提供 14 份以上可直接拷贝的代码片段，覆盖 CDC overlay、UPF 协同、4-corner MMMC、ATPG scan、层次化 block 交付等高频场景。

---

## 适用工具

DC / ICC / Innovus / PT / Tempus / Genus / ICC2 / SpyGlass / OpenSTA / Yosys 等支持 SDC 的主流 EDA 工具。

---

## 贡献与反馈

如发现内容错误、链接失效或希望补充新场景，欢迎提交 Issue 或 Pull Request。
