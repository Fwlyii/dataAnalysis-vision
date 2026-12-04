# 知微 · AI 对话数据与模型行为可视分析系统

《数据分析与可视化实践》课程设计题目二（**选项 B：可视交互系统**）。本项目围绕 **267,610 条**主分析响应（仓库累计 **273,186 条**）系统研究：**输出表达、证据位置与执行反馈，如何影响大模型回答的质量和开销？**

系统采用纯原生 SVG 与前端交互实现（零第三方图表框架、零模型 API 调用），集成了**五球入口**、**主站五屏**、**同页 13 类视图探索台**与**45 幅报告统计图册**，并额外打包了**单文件离线 HTML 分享版**，双击即可离线体验。

> **快捷查阅入口：** [单文件离线网页（双击即用）](app/知微_可视分析系统.html) · [120 页完整课程报告 PDF](report/课程报告.pdf) · [10 页案例报告 PDF](report/case_report.pdf) · [12 页答辩 PPT](presentation/defense_slides.pdf) · [课程要求逐项对照](guide/README.md) · [数据字典](data/data_dictionary.md)

<a id="contents"></a>
## 导航

| 想做什么 | 入口 |
|---|---|
| 30 秒打开体验系统 | [快速运行](#quick-start) → [系统交互路径](#interaction) |
| 按课程评分表验收 | [仓库结构（对应系统组要求）](#layout) · [评分逐项对照](guide/README.md) |
| 了解研究设计、发现与口径 | [研究设计](#research) → [五项核心发现](#findings) → [数据口径](#data) |
| 复算数据、校验仓库与伦理声明 | [复现与检验](#reproduce) · [来源与 AI 辅助声明](docs/collection-and-ai-use.md) |
| 查阅报告与答辩材料 | [交付材料汇总](#delivery) · [演示顺序](docs/demo-guide.md) |

<a id="quick-start"></a>
## 快速运行

### 方式一：单文件离线版（无需 Python / 命令行，推荐直接转发）

直接下载并双击打开 **[`app/知微_可视分析系统.html`](app/知微_可视分析系统.html)**（约 3.8 MB，内嵌全部交互界面、6 份匿名数据快照、界面字体及 45 幅报告统计图），在任意现代浏览器中离线即可体验完整交互。

### 方式二：本地启动源码版（Python 3.10+ 标准库，零外部依赖）

```bash
git clone https://github.com/Fwlyii/dataAnalysis-vision.git
cd dataAnalysis-vision
python3 app/launch.py --port 8770
```

在浏览器中访问 **http://127.0.0.1:8770/**（macOS 也可直接双击 `app/启动系统.command`）。

### 方式三：仅重新构建静态站 / 单文件 HTML

```bash
python3 scripts/system/build_web_app.py              # 构建 app/dist/（适用于本地服务或 GitHub Pages）
python3 scripts/system/build_web_app.py --standalone # 同时更新 app/知微_可视分析系统.html
```

<a id="interaction"></a>
## 系统交互路径

| 模块 | 路径 | 核心交互能力 |
|---|---|---|
| 五球入口 | `/` 或 `/#gateway` | 跳过/重播开场、点击光球进入板块、键盘方向键与无障碍支持 |
| 01 研究问题 | `/#s1` | 切换 4 个模型，交互探索 31 项提示策略在三个题库上的径向切片 |
| 02 实验设计 | `/#s2` | 点选策略矩阵，联动实际发送指令、条件统计与 5 组实验规模台账 |
| 03 数据处理 | `/#s3` | 点选字段，联动原始来源映射、转换规则与 21 列统一匿名结构 |
| 04 核心发现 | `/#s4` | 三页七幅交互图版，切换模型/题库/测试口径，支持数据表与真实代码差异抽屉 |
| 05 结论与反思 | `/#s5` | 五项实践建议、研究局限与伦理声明、课程报告与答辩材料直达 |
| 同页探索台 | `/#explore` | **13 类原生 SVG 视图**，支持多维筛选、散点/平行坐标框选联动、典型记录与 SVG/CSV 导出 |
| 同页图册 | `/#atlas` | 按 5 个分卷归档报告全部 **45 幅统计图**，支持关键词搜索、灯箱放大与一键下载 |

<a id="layout"></a>
## 按课程要求组织的仓库结构

严格对应[《数据分析与可视化实践》课程设计题目二（第 6–8 页“系统组”）](guide/数据分析和可视化-题目2.pdf)要求，清理全部历史冗余文件后结构如下：

```text
dataAnalysis-vision/
├── README.md                      运行指南、研究结论与课程验收总览
├── app/                           【核心交付】知微可视交互系统（零第三方框架）
│   ├── 知微_可视分析系统.html      单文件离线分享版（双击即用，3.8 MB）
│   ├── index.html                 模块化主入口 + 3 份 CSS + src/ 下 3 份 JS
│   ├── launch.py                  Python 标准库一键启动脚本
│   ├── data/                      6 份匿名聚合研究快照 JSON
│   └── assets/                    界面字体与 45 幅统计图册 WebP
├── data/                          【核心交付】原始数据、清洗结果与数据字典
│   ├── raw/                       冻结原始实验材料与采集清单（大文件通过 Git LFS 存储）
│   ├── processed/                 清洗结果与 21 列统一匿名特征表
│   ├── quality/                   缺失、环境排除、评分一致性质量记录
│   ├── inventory/                 原始与处理产物 SHA-256 校验清单
│   ├── data_dictionary.md         字段含义、单位、来源与缺失规则
│   └── DOWNLOAD.md                Git LFS 原始数据获取说明
├── report/                        【核心交付】课程报告与案例报告
│   ├── 课程报告.pdf                120 页紫系精排完整课程报告（含附录 A–D）
│   ├── case_report.pdf            10 页精简案例报告（呼应课设结构示例）
│   ├── case_report.md             案例报告正文
│   └── src_tex/                   120 页课程报告完整 LaTeX 源码与紫系矢量图
├── presentation/                  【核心交付】答辩 PPT
│   ├── defense_slides.pdf         12 页答辩 PPT PDF
│   └── defense_slides.md          答辩讲稿
├── guide/                         课程题目原文 PDF 与系统组评分逐项对照表
├── scripts/                       采集、清洗、统计推断、绘图与静态站构建脚本
├── experiments/                   专项实验协议与代码修复沙箱评测实现
├── reports/                       支撑报告与图表的 CSV/JSON 统计证据与置信区间
├── configs/                       实验配置示例（不含任何 API 密钥）
├── requirements/                  按离线分析、采集与文档生成划分的依赖清单
├── docs/                          方法、复现、伦理与 AI 使用范围、演示及部署说明
└── tests/                         代码修复 9 组单元测试与新版知微浏览器回归测试
```

<a id="research"></a>
## 研究设计与数据管道

围绕五个可由数据回答的问题展开对照实验：温和简洁表达能否保留得分？中文作答模板如何影响数学推理？极端限长为何出现反弹？证据位置如何改变模型优势？具体执行反馈如何提升代码修复？

| 实验方向 | 对照维度 | 原批次物理响应数 |
|---|---|---:|
| 推理与选择题 | 4 模型 × 3 题库 × 31 提示策略 | 74,400 |
| 多文档问答 | 2 模型 × 31 提示 × 2 文档数 × 3 位置 + 闭卷 | 74,800 |
| 代码生成 | 3 模型 × 31 提示 × 5 次独立采样 | 90,210 |
| 证据位置扫描专项 | 2 模型 × 200 题 × 9 个证据位置 | 3,600 |
| 代码修复预实验（历史） | 2 模型 × 4 反馈方式 × 修改轮次（不混入主结论） | 5,576 |
| 代码修复正式补充实验 | 164 题 × 2 模型 × 3 份共享初稿 × 六种反馈 × 4 轮 | 24,600 |

数据处理管道：**原始冻结备份 → 字段解析与匿名化 → 规则行为分类与质量核验 → 21 列统一特征 → 按题配对 Bootstrap 统计 → 匿名快照 → 交互式可视分析**。缺失值不填 0，评测环境排除与模型错误分离，共享初稿只计一次。详见[数据字典](data/data_dictionary.md)与[统计方法](docs/methodology.md)。

<a id="findings"></a>
## 五项核心发现（对应课设第七部分要求）

| 课设类别 | 核心发现 | 统计与方法入口 |
|---|---|---|
| 低维发现 1 | 温和简洁表达（`BeConcise`）在 17/17 组中均显著省 Token，且 15/17 组不降分 | [提示策略结果](reports/prompt_variants/) · [完整报告](report/课程报告.pdf) |
| 低维发现 2 | 中文作答模板在 MATH500 上使 3 个模型同步提分（Qwen3 +11.5 pp）并缩短输出 | [推理结果](reports/prompt_variants/) · [统计方法](docs/methodology.md) |
| 多维发现 1 | 多文档问答中 Qwen3 对 Qwen2.5 的领先优势随证据位置由首至末显著收窄（+16.5 → +2.5 pp） | [位置统计](reports/document_positions/) · [专项说明](docs/document_positions.md) |
| 多维发现 2 | 代码修复收益由反馈粒度、模型与轮次共同决定，具体失败反例（`counterexample`）提升最大（Qwen3 +8.5 pp） | [补充批次结果](reports/code_repair_extension/) · [分析协议](experiments/code_repair_v2/ANALYSIS.md) |
| 异常 / 局限 | 极端长度上限（10 字母）在 9/12 组中触发输出反弹（最高 ×6.8）并伴随得分骤降 | [限长统计](reports/prompt_variants/) · [案例报告](report/case_report.pdf) |

<a id="data"></a>
## 数据规模与统计口径

| 口径 | 物理响应数 | 说明 |
|---|---:|---|
| 原五项实验统一表 | 248,586 | 含历史 5,576 条预实验代码修复批次 |
| 正式代码修复补充批次 | 24,600 | `164 × 2 × 3 × (1 + 6 × 4)`，独立保存 |
| 仓库累计响应 | 273,186 | 上述两批之和 |
| 主页面与报告正式分析选用 | **267,610** | `248,586 − 5,576 + 24,600`（预实验仅用于确定协议，不混入结论） |

<a id="reproduce"></a>
## 复现、校验与学术诚信声明

1. **课程交付物与文档链接校验**（仅需 Python 标准库）：
   ```bash
   python3 scripts/system/check_coursework.py
   ```
2. **代码修复协议单元测试**：
   ```bash
   python3 -m unittest discover -s tests -p "test_repair_v2_*.py"
   ```
3. **从匿名特征复算条件汇总**（需先按 [data/DOWNLOAD.md](data/DOWNLOAD.md#download) 拉取 LFS 数据）：
   ```bash
   python3 scripts/reproduce_anonymous.py
   python3 scripts/pipeline.py all --plan
   ```
4. **伦理匿名化与生成式 AI 辅助使用声明**：仓库遵循不公开原始对话全文原则，所有前端快照均为匿名统计或脱敏特征；生成式 AI 辅助代码整理、图表排版与文字润色，全部数据与统计结论均源于真实保存的实验记录，详见[来源与 AI 辅助声明](docs/collection-and-ai-use.md)与[数据处理规范](docs/ethics-and-data-handling.md)。

<a id="delivery"></a>
## 交付材料清单

| 材料 | 入口 | 说明 |
|---|---|---|
| 可运行交互系统 | [单文件离线版](app/知微_可视分析系统.html) · [源码目录](app/README.md) | 流畅优化版，支持双击离线或本地启动 |
| 完整课程报告 | [课程报告 PDF](report/课程报告.pdf) · [LaTeX 源码](report/src_tex/README.md) | 120 页紫系精排版，含问题形式化、五项发现与附录 A–D |
| 精简案例报告 | [案例报告 PDF](report/case_report.pdf) · [正文](report/case_report.md) | 10 页精简版，呼应课设结构示例 |
| 答辩 PPT | [答辩 PPT PDF](presentation/defense_slides.pdf) · [讲稿](presentation/defense_slides.md) | 12 页，配套[演示路线](docs/demo-guide.md) |
| 课程对照与文档索引 | [评分对照表](guide/README.md) · [文档导航](docs/README.md) | 逐条映射题目二系统组评分细则 |
| 汇报视频（小组提交项） | 5–6 分钟 1080P 系统演示录屏 | 录屏文件体积较大，按学校要求单独提交至指定位置 |
