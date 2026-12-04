# 课程要求与实现对照

[← 项目首页](../README.md) · [课程 PDF 原文](数据分析和可视化-题目2.pdf) · [演示路线](../docs/demo-guide.md)

本项目选择《数据分析与可视化实践》课程设计题目二的 **选项 B：可视交互系统**。以下对照题目二 PDF 第 5–9 页的系统组要求、评分表及学术诚信规定逐项列出仓库入口。

## 一、提交成果结构对照（PDF 第 7 页“系统组”）

| 课程示例路径 | 仓库实际入口 | 说明 |
|---|---|---|
| `README.md` | [README.md](../README.md) | 快速运行、交互入口、研究设计、五项发现、复现与 AI 声明 |
| `app/` 可运行系统 | [app/](../app/README.md) · [单文件离线版](../app/知微_可视分析系统.html) | 支持双击单文件离线运行或 `python3 app/launch.py --port 8770` 启动 |
| `data/raw/` | [data/raw/](../data/raw/) | 原始冻结实验材料（大文件经 Git LFS 保存，见[下载说明](../data/DOWNLOAD.md)） |
| `data/processed/` | [data/processed/](../data/processed/) | 清洗结果与 21 列统一匿名特征表 |
| `data/data_dictionary.md` | [data/data_dictionary.md](../data/data_dictionary.md) | 字段含义、单位、来源与缺失原因说明 |
| `report/案例报告.pdf` | [课程报告.pdf](../report/课程报告.pdf)（120 页）· [case_report.pdf](../report/case_report.pdf)（10 页） | 提供完整 120 页紫系精排报告（含 LaTeX 源码）及 10 页精简案例版 |
| `presentation/答辩PPT.pdf` | [defense_slides.pdf](../presentation/defense_slides.pdf) | 12 页答辩 PPT PDF 及对应讲稿 |

## 二、系统组必要功能核对（PDF 第 5–6 页）

| 要求 | 实现与对应证据 |
|---|---|
| 明确分析目标 | 输出表达、证据位置与执行反馈如何影响模型质量与开销（[研究设计](../README.md#research)） |
| 至少 2–3 类任务 | 数学与选择题（GSM8K/MATH500/MMLU-Pro）、多文档问答（NQ-Open）、代码生成与修复（CodePromptEval/HumanEval+） |
| 完整数据管道 | 日志解析 → 行为/形态规则分类 → 21 列统一结构化特征（[scripts/cleaning/](../scripts/cleaning/) · [方法说明](../docs/methodology.md)） |
| 至少 3 个核心交互视图 | 主站 5 屏 7 幅核心原生 SVG 图版 + 同页探索台 **13 类交互视图** + **45 幅报告图册**（[系统路径](../README.md#interaction)） |
| 至少一种有效交互联动 | 策略矩阵联动指令与热力格；模型/题库/口径切换联动图版与区间；散点与平行坐标框选联动详情、数据表与代码差异抽屉 |
| 案例洞察与报告 | [120 页完整课程报告](../report/课程报告.pdf) · [10 页案例报告](../report/case_report.pdf) · [原始统计证据](../reports/) |
| 可运行交付 | 单文件离线 HTML + Python 标准库本地启动 + 自动化交付物检验 |

## 三、五项分析结论核对（PDF 第 6 页第七部分）

| 要求分类 | 本项目对应结论 |
|---|---|
| 低维发现 1（一维/二维） | 温和简洁表达（`BeConcise`）在 17/17 组省 Token 且 15/17 组不降分 |
| 低维发现 2（一维/二维） | 中文作答模板在 MATH500 上使多数受测模型同步提分并缩短输出 |
| 多维发现 1（三维及以上） | 模型 × 证据位置 × 问答命中率：Qwen3 的领先优势随证据后移由 +16.5 pp 收窄至 +2.5 pp |
| 多维发现 2（三维及以上） | 模型 × 反馈粒度 × 修改轮次 × 完整测试通过率：具体失败反例对 Qwen3 提升最大（+8.5 pp） |
| 异常 / 局限 | 极端长度限制（10 字母）在 9/12 组触发输出反弹（最高 ×6.8）并损害得分；明确区分相关性与因果 |

## 四、选项 B 系统组评分表映射（PDF 第 8 页）

| 评分项目 | 分值 | 仓库核验入口 |
|---|---:|---|
| 研究问题与选题 | 8 | [README 研究设计](../README.md#research) · [完整报告第一章](../report/课程报告.pdf) |
| 数据采集与伦理 | 8 | [来源与 AI 辅助声明](../docs/collection-and-ai-use.md) · [伦理与匿名化规范](../docs/ethics-and-data-handling.md) |
| 数据清洗与分类 | 15 | [数据字典](../data/data_dictionary.md) · [清洗与分类代码](../scripts/cleaning/) |
| 指标计算与分析 | 15 | [统计方法](../docs/methodology.md) · [分析代码](../scripts/analysis/) · [统计结果](../reports/) |
| 可视化质量 | 15 | [单文件交互系统](../app/知微_可视分析系统.html) · [45 幅统计图册](../app/assets/atlas/) |
| 系统功能与交互 | 20 | [系统源码](../app/README.md) · [测试说明](../tests/README.md) |
| 洞察与案例 | 9 | [完整课程报告](../report/课程报告.pdf) · [案例报告](../report/case_report.pdf) |
| 代码与可复现性 | 5 | [复现说明](../docs/reproducibility.md) · [离线流水线](../scripts/pipeline.py) |
| 文档与答辩 | 5 | [答辩 PPT](../presentation/defense_slides.pdf) · [演示路线](../docs/demo-guide.md) |
| **合计** | **100** | |

## 五、学术诚信与最终提交事项（PDF 第 7、9 页）

- [x] 系统源码、单文件离线版、数据目录、数据字典、120 页课程报告、10 页案例报告与 12 页答辩 PPT 均已就位。
- [x] README 给出完整运行与复现说明，全部脚本使用相对路径；大体积原始数据提供 Git LFS 获取说明。
- [x] 明确声明生成式 AI 辅助范围（见[docs/collection-and-ai-use.md](../docs/collection-and-ai-use.md)），未伪造数据或人工标签。
- [ ] 小组人工录制并提交 **5–6 分钟、1080P** 系统实机演示汇报视频。
