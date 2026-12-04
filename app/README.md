# 知微 · 可视交互系统 (`app/`)

[← 项目首页](../README.md) · [课程要求对照](../guide/README.md) · [演示路线](../docs/demo-guide.md)

## 两种运行方式（均零外部依赖、断网可用）

### 方式一：单文件离线版（直接转发 / 双击即用）

直接双击打开本目录下的 **[知微_可视分析系统.html](知微_可视分析系统.html)**（约 3.8 MB，内嵌全部 6 份匿名研究快照、4 套字体及 45 幅报告统计图），无需安装 Python、无需启动本地服务，可直接发给老师或同学在任意现代浏览器（Chrome / Edge / Safari / Firefox）中离线浏览。

### 方式二：本地服务启动（源码模式）

在仓库根目录执行（仅需 Python 3.10+ 标准库）：

```bash
python3 app/launch.py --port 8770
```

在浏览器访问 **http://127.0.0.1:8770/**（macOS 也可双击 `启动系统.command`）。构建脚本会自动将页面与 PDF 交付材料打包到 `app/dist/`（构建产物不提交到 Git）。

## 目录结构

| 路径 | 职责 |
|---|---|
| `知微_可视分析系统.html` | 单文件离线分享版（由 `python3 scripts/system/build_web_app.py --standalone` 生成） |
| `index.html` | 模块化单页主入口（五球入口 + 主站五屏 + 同页探索台 + 同页图册） |
| `launch.py` / `启动系统.command` | Python 标准库一键本地启动入口 |
| `zhiwei.css` / `src/zhiwei.js` | 主站五屏布局、七幅原生 SVG 交互图版、配对比较卡、数据表与代码差异抽屉 |
| `zhiwei-gate.css` / `src/zhiwei-gate.js` | 五球开场与导航、键盘支持及减少动态效果适配 |
| `zhiwei-explore.css` / `src/zhiwei-explore.js` | 同页探索台（13 类原生 SVG 视图、框选/筛选联动、SVG & CSV 导出）与图册（45 幅统计图） |
| `data/` | 6 份匿名研究快照 JSON（不含原始对话文本或 API 密钥） |
| `assets/fonts/` | 界面字体（`ZW Serif`、`Geist` 及 OFL 开源许可） |
| `assets/atlas/` | 45 幅报告统计图（`.webp`，与 120 页课程报告编号一一对应） |
