# 课程报告 LaTeX 源码

主文件为 `tjumain.tex`。正文六章沿用模板，各章连续排版：

| 章 | 文件 | 内容 |
|---|---|---|
| 一、实验目的 | `body/part1-purpose.tex` | 选题与课程要求的对应、研究背景、问题的形式化（5 条定义与符号表）、研究问题与预期、主要工作、报告结构 |
| 二、小组分工 | `body/part2-team.tex` | 成员分工、协作方式、推进过程 |
| 三、项目介绍 | `body/part3-project.tex` | “知微”系统：分析任务、可视化设计、交互设计、实现、架构与测试 |
| 四、实验过程 | `body/part4-process.tex`、`body/sections/cleaning.tex`、`body/sections/methods.tex` | 实验设计（含预实验）、数据采集、清洗与行为分类、指标与统计方法 |
| 五、实验结论 | `body/part5-conclusions.tex` | 结果总览、五项发现（低维 2、异常 1、高维 2）、系统探索案例、综合讨论、局限 |
| 六、实验体会 | `body/part6-experience.tex` | 实验总结、遇到的问题及讨论、致谢 |

其后为参考文献与四个附录（`body/appendix.tex` 中定义各附录标题，原十个附录文件作为节并入）：

| 附录 | 包含的文件 | 内容 |
|---|---|---|
| A 数据与实验配置 | `app-a-data-dict`、`app-b-prompts` | 数据字典、提示原文、反馈条件与实验配置 |
| B 统计方法与完整结果 | `app-vizspec`、`app-f-stats`、`app-i-atlas` | 完整符号表与绘图规范、完整统计表、预实验与补充分析 |
| C 典型案例原文 | `app-d-cases` | 正文引用的案例原文（案例 C-1 至 C-8） |
| D 系统实现与运行记录 | `app-g-environment`、`app-c-code`、`app-h-validation`、`app-e-evidence` | 运行环境与模块清单、核心源码、运行与测试记录、系统截图 |

附录在目录中只列到节（`appendix.tex` 中把 `tocdepth` 设为 1）。

任课教师姓名在 `setup/info.tex` 的 `\TeacherName` 中设置，只在致谢中使用。

## 编译方式

需要安装 TeX Live（含 `xelatex`、`xdvipdfmx`、`ctex`、`xecjk`、`fandol`、`newtx`、`ntheorem`、`float`、`enumitem` 等宏包）。
遇到 Fandol 宋体缺字时，报告会使用已安装的 Noto Serif CJK SC、macOS 宋体（Songti SC）或 Noto Sans CJK SC。Linux 上可安装 Noto Serif CJK SC 以补足缺字。

编译前需要为 Python 3 安装 FontTools。脚本会先在 `setup/report-fonts/` 生成用于 PDF 嵌入的 TrueType 字体，保留 Fandol 的字宽与字形。生成目录不纳入版本控制。

在本目录下运行：

```sh
sh build.sh
```

脚本编译三遍以刷新目录、图表索引、公式编号与交叉引用，最终输出至上一级目录的 `课程报告.pdf`。
本轮没有引入新的宏包依赖：“定义”环境用模板已加载的 `ntheorem` 实现，算法框用 `float` 实现。

`tools/sandbox-preview/` 下是生成预览版时用的替身宏包，本地编译不需要，说明见该目录的 README。

## 排版自检

`tools/layout_check.py` 检查两类问题：占位不足或有大块空白的页面，以及段落末行只有两三个字的情况。
需要 Python 3、`numpy`、`Pillow` 与 poppler（`pdftoppm`、`pdftotext`）。

```sh
FILL=0.75 python3 tools/layout_check.py ../课程报告.pdf 5 74
```

第二、三个参数为检查的起止页码。换字体编译后断行会变化，建议每次正式编译后运行一次。

## 统计图

报告中的全部统计图（系统截图除外）由两个脚本从数据包直接生成，输出为矢量 PDF：

```sh
python3 figures/src/make_charts.py <数据包根目录> figures/charts           # 正文 35 幅
python3 figures/src/make_appendix_charts.py <数据包根目录> figures/charts  # 附录 11 幅
# 只重画其中几幅：第三个参数为逗号分隔的图名
python3 figures/src/make_charts.py <数据包根目录> figures/charts f-icc,f-repair-stop
```

- `figures/src/zwstyle.py` 是两个脚本共用的样式：以紫色 `#4A39B8`（与系统界面主色一致）为唯一强调色，其余为黑、白与中性灰，
  直角条形、细坐标轴、浅灰网格；四个模型同时用颜色、线型与标记区分。图例自动放在图的上方或下方。
- 需要 `pandas`、`numpy`、`matplotlib`、`scipy` 与 Noto Sans CJK SC 字体（没有时依次回退到思源黑体、黑体）。
- 脚本运行时会打印正文引用的几组派生数值（题内相关系数与设计效应、截断率变化与准确率变化的相关系数、
  逐轮增量与逐轮 Token、提前停止的开销与通过率），便于与正文核对。

## 示意图

`figures/diagrams/src/` 下为全部 TikZ 示意图源码，共用 `diagram-style.tex`（黑白线稿，强调色为紫色 `#4A39B8`）。修改后运行
`sh figures/diagrams/src/build.sh`，生成的 PDF 会覆盖 `figures/diagrams/` 下的同名文件。
预览版中的示意图是用替代字体编译的，建议在本地运行一次该脚本换成 Fandol 字体。
