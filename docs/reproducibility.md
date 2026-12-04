# 复算与可复现性

[← 项目首页](../README.md#reproduce) · [数据下载](../data/DOWNLOAD.md#download) · [测试](../tests/README.md)

## 1. 运行交互系统（零外部依赖）

- **单文件离线版**：直接双击 [`app/知微_可视分析系统.html`](../app/知微_可视分析系统.html)。
- **本地服务模式**（仅需 Python 3.10+ 标准库）：
  ```bash
  python3 app/launch.py --port 8770
  ```
- **仅构建静态产物与单文件版**：
  ```bash
  python3 scripts/system/build_web_app.py --standalone
  ```

上述操作均只读取保存的匿名快照，不调用任何模型 API，也不会执行模型生成的外部代码。

## 2. 从匿名特征重算条件汇总

先按[数据下载说明](../data/DOWNLOAD.md#download)拉取 Git LFS 文件 `data/processed/all_records.csv.gz`，再执行：

```bash
python3 scripts/reproduce_anonymous.py
```

脚本仅用标准库读取 248,586 条原批次匿名特征并输出 `reports/reproduced/condition_summary.csv` 与 `summary.json`。正式代码修复补充批次（24,600 条）按[独立分析协议](../experiments/code_repair_v2/ANALYSIS.md)复算，结果位于 [reports/code_repair_extension/](../reports/code_repair_extension/)。

## 3. 完整离线分析管道

建议使用 Python 3.12 虚拟环境安装 `requirements/analysis.txt`（重绘案例报告和 PPT 另需 `requirements/documents.txt`；重编译 120 页完整课程报告见 [report/src_tex/README.md](../report/src_tex/README.md)）。先查看执行计划：

```bash
python3 scripts/pipeline.py all --plan
```

| 阶段 | 功能与前提 |
|---|---|
| `clean` | 校验原始制品、解析与清洗（需拉取 LFS 原始数据） |
| `analyze` | 按题配对比较、Bootstrap 区间与各专项统计（需 `requirements/analysis.txt`） |
| `figures` | 生成科研统计图（需分析依赖与字体） |
| `web` | 从保存快照构建 `app/dist/`（仅需标准库） |
| `documents` | 重绘 10 页案例报告与 12 页答辩 PPT PDF（需 `requirements/documents.txt`） |

## 4. 交付物校验与单元测试

```bash
python3 scripts/system/check_coursework.py
python3 -m unittest discover -s tests -p "test_repair_v2_*.py"
```

采集入口位于 `scripts/acquisition/`，默认不调用外部模型接口；仅明确执行采集命令时才发起请求。
