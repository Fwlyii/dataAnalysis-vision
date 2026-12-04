# 脚本入口 (`scripts/`)

[← 项目首页](../README.md) · [复现说明](../docs/reproducibility.md)

- `acquisition/`：5 个方向的批量采集入口（默认不调用 API，仅明确执行时发起请求）。
- `cleaning/`：原始数据校验、基线解析、代码/位置/修复清洗、行为与形态分类审计、21 列统一匿名特征构建。
- `analysis/`：基线配对比较、提示变体分析、代码诊断与统计汇总。
- `figures/`：离线科研统计图绘制脚本。
- `system/`：
  - `build_web_app.py`：Python 标准库构建静态站点 `app/dist/`（加 `--standalone` 同步生成单文件离线版 `app/知微_可视分析系统.html`）。
  - `check_coursework.py`：交付物、单文件 HTML 与全部文档链接静态检验。
  - `export_baseline_features.py` / `export_special_records.py`：匿名特征导出。
- `delivery/`：10 页案例报告与 12 页答辩 PPT 生成脚本。
- `pipeline.py`：离线分析总流水线入口（`python3 scripts/pipeline.py all --plan`）。
- `reproduce_anonymous.py`：从统一匿名表复算各方向条件汇总。
