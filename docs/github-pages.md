# 在线部署与离线分发

[← 项目首页](../README.md) · [系统说明](../app/README.md) · [测试说明](../tests/README.md)

## 1. 离线单文件分发（推荐直接分享）

仓库内直接提供自包含的 **[`app/知微_可视分析系统.html`](../app/知微_可视分析系统.html)**（内嵌优化后的 HTML/CSS/JS、6 份匿名快照 JSON、字体与 45 幅统计图）。发给他人后双击即可离线打开，无需安装任何运行环境。

修改源码后可通过以下标准库命令重新打包：

```bash
python3 scripts/system/build_web_app.py --standalone
```

## 2. GitHub Pages 在线发布

仓库地址为 <https://github.com/Fwlyii/dataAnalysis-vision>，主分支为 `main`，启用 Pages 后站点地址为 <https://fwlyii.github.io/dataAnalysis-vision/>。

每次推送 `main` 后，[.github/workflows/pages.yml](../.github/workflows/pages.yml) 会自动执行：

1. `python3 scripts/system/check_coursework.py`（核对交付物、单文件 HTML 与全部本地链接）
2. `python3 scripts/system/build_web_app.py`（使用 Python 标准库构建静态产物 `app/dist/`）
3. 若仓库 Settings → Pages 已将来源设为 **GitHub Actions**，则自动部署 `app/dist/`；未启用时保留校验结果并跳过发布。

## 3. 页面直达路径（本地服务与 Pages 通用）

| 视图 | 相对路径 |
|---|---|
| 五球入口 | `/` 或 `/#gateway` |
| 主站五屏 | `/#s1` · `/#s2` · `/#s3` · `/#s4` · `/#s5` |
| 同页探索台（13 类交互视图） | `/#explore` |
| 同页图册（45 幅统计图） | `/#atlas` |
| 完整课程报告 / 课程要求 / 案例报告 / 答辩 PPT | `/data/course-report.pdf` · `/data/course-assignment.pdf` · `/data/case-report.pdf` · `/data/defense-slides.pdf` |
