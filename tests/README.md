# 自动化校验与测试 (`tests/`)

[← 项目首页](../README.md#reproduce) · [复现说明](../docs/reproducibility.md)

## 1. 课程交付物与文档链接检查（标准库，零依赖）

```bash
python3 scripts/system/check_coursework.py
```

检查全部必需的课程交付物（交互系统、单文件离线版、数据目录、数据字典、120 页课程报告、10 页案例报告、12 页答辩 PPT、45 幅统计图册）以及所有 Markdown 文档中的本地链接与锚点。

## 2. 代码修复协议单元测试（9 个测试模块）

覆盖代码规范化、保留测试隔离（防止保留测试用例泄漏进模型提示）、按题配对 Bootstrap 统计、资源策略与发布完整性：

```bash
python3 -m unittest discover -s tests -p "test_repair_v2_*.py"
```

（运行需在虚拟环境中安装 `requirements/analysis.txt`，特别是 `psutil` 与 `numpy`。）

## 3. 前端无头浏览器回归测试（可选）

核对五球入口、主站五屏、七幅核心图版、模型/题库切换、数据表、代码差异抽屉与多视口布局：

```bash
npm ci --prefix tests
npm run browser:install --prefix tests
python3 app/launch.py --port 8770 --no-open &
BASE_URL=http://127.0.0.1:8770/ node tests/browser/zhiwei.mjs
BASE_URL=http://127.0.0.1:8770/ node tests/browser/zhiwei-gate.mjs
```
