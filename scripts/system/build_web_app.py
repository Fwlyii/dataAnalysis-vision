"""Build the clean Zhiwei interactive web app (app/dist/) and optional single-file HTML.

Uses only the Python standard library; zero third-party packages or API calls.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import base64
import hashlib
import json
import re
import shutil

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'project.json').is_file())
APP = ROOT / 'app'

CORE_CSS = ('zhiwei.css', 'zhiwei-gate.css', 'zhiwei-explore.css')
CORE_JS = ('src/zhiwei.js', 'src/zhiwei-gate.js', 'src/zhiwei-explore.js')
CORE_DATA = (
    'summary.json',
    'research-charts.json',
    'research-content.json',
    'code-feedback-extension.json',
    'explore-extra.json',
    'atlas.json',
)
FONT_MIME = {'.woff2': 'font/woff2', '.ttf': 'font/ttf', '.woff': 'font/woff'}


def _sha12(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def _inline_fonts(css: str) -> str:
    def repl(match: re.Match) -> str:
        rel = match.group(1)
        font_path = APP / rel
        if not font_path.is_file():
            return match.group(0)
        mime = FONT_MIME.get(font_path.suffix.lower(), 'application/octet-stream')
        encoded = base64.b64encode(font_path.read_bytes()).decode('ascii')
        return f'url("data:{mime};base64,{encoded}")'

    return re.sub(r'url\(["\']?(assets/fonts/[^)"\']+)["\']?\)', repl, css)


def _safe_json(obj) -> str:
    text = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    return text.replace('</', '<\\/').replace('<!--', '<\\!--')


def build() -> Path:
    """Assemble static app/dist/ with content-hashed CSS/JS and linked course PDFs."""
    dist = APP / 'dist'
    if dist.exists():
        shutil.rmtree(dist)
    (dist / 'src').mkdir(parents=True)
    (dist / 'data').mkdir(parents=True)
    (dist / 'assets').mkdir(parents=True)

    for rel in CORE_CSS:
        shutil.copy2(APP / rel, dist / rel)
    for rel in CORE_JS:
        shutil.copy2(APP / rel, dist / rel)
    for name in CORE_DATA:
        shutil.copy2(APP / 'data' / name, dist / 'data' / name)

    for sub in ('fonts', 'atlas'):
        src_sub = APP / 'assets' / sub
        if src_sub.is_dir():
            shutil.copytree(src_sub, dist / 'assets' / sub, dirs_exist_ok=True)

    # Copy course deliverables for local / Pages PDF viewing
    pdf_map = {
        ROOT / 'report/课程报告.pdf': dist / 'data/course-report.pdf',
        ROOT / 'guide/数据分析和可视化-题目2.pdf': dist / 'data/course-assignment.pdf',
        ROOT / 'report/case_report.pdf': dist / 'data/case-report.pdf',
        ROOT / 'presentation/defense_slides.pdf': dist / 'data/defense-slides.pdf',
    }
    for src_pdf, dst_pdf in pdf_map.items():
        if src_pdf.is_file():
            shutil.copy2(src_pdf, dst_pdf)

    markup = (APP / 'index.html').read_text(encoding='utf-8')
    for asset in (*CORE_CSS, *CORE_JS):
        digest = _sha12(dist / asset)
        markup = re.sub(
            r'(["\'])' + re.escape(asset) + r'(?:\?v=[a-f0-9]+)?(["\'])',
            lambda m, a=asset, d=digest: f'{m.group(1)}{a}?v={d}{m.group(2)}',
            markup,
        )
    (dist / 'index.html').write_text(markup, encoding='utf-8')
    print('知微交互系统已构建：app/dist（请通过本地 HTTP 服务或 GitHub Pages 打开）。')
    return dist


def build_standalone(output: Path | None = None) -> Path:
    """Bundle HTML + CSS + JS + 6 JSON + fonts + 45 WebP atlas charts into one offline HTML file."""
    target = output or (APP / '知微_可视分析系统.html')
    html = (APP / 'index.html').read_text(encoding='utf-8')

    all_css = '\n'.join(
        f'/* === {name} === */\n' + _inline_fonts((APP / name).read_text(encoding='utf-8'))
        for name in CORE_CSS
    )
    summary = json.loads((APP / 'data/summary.json').read_text(encoding='utf-8'))
    charts = json.loads((APP / 'data/research-charts.json').read_text(encoding='utf-8'))
    content = json.loads((APP / 'data/research-content.json').read_text(encoding='utf-8'))
    feedback = json.loads((APP / 'data/code-feedback-extension.json').read_text(encoding='utf-8'))
    explore_extra = json.loads((APP / 'data/explore-extra.json').read_text(encoding='utf-8'))
    atlas_raw = json.loads((APP / 'data/atlas.json').read_text(encoding='utf-8'))

    atlas_embedded = []
    for item in atlas_raw:
        entry = dict(item)
        img_path = APP / entry['img']
        entry['img'] = 'data:image/webp;base64,' + base64.b64encode(img_path.read_bytes()).decode('ascii')
        atlas_embedded.append(entry)

    data_script = (
        'window.__ZW_DATA__=' + _safe_json({'summary': summary, 'charts': charts, 'content': content, 'feedback': feedback})
        + ';\nwindow.__ZW_EXT__=' + _safe_json(explore_extra)
        + ';\nwindow.__ZW_ATLAS__=' + _safe_json(atlas_embedded) + ';'
    )
    all_js = '\n'.join(
        f'/* === {rel} === */\n' + (APP / rel).read_text(encoding='utf-8').replace('</script>', '<\\/script>')
        for rel in CORE_JS
    )

    html = re.sub(r'<link rel="stylesheet" href="zhiwei(?:-gate|-explore)?\.css">\s*', '', html)
    html = re.sub(r'<script defer src="src/zhiwei(?:-gate|-explore)?\.js"></script>\s*', '', html)

    # Point PDF links to GitHub so the standalone file has zero broken relative links
    gh_base = 'https://github.com/Fwlyii/dataAnalysis-vision/blob/main'
    replacements = {
        'href="data/course-report.pdf"': f'href="{gh_base}/report/%E8%AF%BE%E7%A8%8B%E6%8A%A5%E5%91%8A.pdf"',
        'href="data/course-assignment.pdf"': f'href="{gh_base}/guide/%E6%95%B0%E6%8D%AE%E5%88%86%E6%9E%90%E5%92%8C%E5%8F%AF%E8%A7%86%E5%8C%96-%E9%A2%98%E7%9B%AE2.pdf"',
        'href="data/case-report.pdf"': f'href="{gh_base}/report/case_report.pdf"',
        'href="data/defense-slides.pdf"': f'href="{gh_base}/presentation/defense_slides.pdf"',
        '<li><b>运行</b><span><code>python3 app/launch.py</code></span></li>': '<li><b>运行</b><span>单文件离线 HTML，双击即用</span></li>',
    }
    for old, new in replacements.items():
        html = html.replace(old, new)

    html = html.replace('</head>', f'<style>\n{all_css}\n</style>\n</head>', 1)
    html = html.replace('</body>', f'<script>\n{data_script}\n</script>\n<script>\n{all_js}\n</script>\n</body>', 1)
    target.write_text(html, encoding='utf-8')
    size_mb = target.stat().st_size / (1024 * 1024)
    print(f'单文件离线版已生成：{target.relative_to(ROOT)}（{size_mb:.2f} MB）')
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--standalone', action='store_true', help='同时重新生成 app/知微_可视分析系统.html 单文件离线版')
    args = parser.parse_args()
    build()
    if args.standalone:
        build_standalone()


if __name__ == '__main__':
    main()
