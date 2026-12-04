"""Check course deliverables, standalone HTML, and local Markdown links using stdlib only."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]

DOCUMENTS = [
    'README.md',
    'app/README.md',
    'app/data/README.md',
    'guide/README.md',
    'data/DOWNLOAD.md',
    'data/data_dictionary.md',
    'report/README.md',
    'report/src_tex/README.md',
    'presentation/README.md',
    'scripts/README.md',
    'tests/README.md',
    'docs/README.md',
    'docs/methodology.md',
    'docs/reproducibility.md',
    'docs/collection-and-ai-use.md',
    'docs/ethics-and-data-handling.md',
    'docs/model-spec-sources.md',
    'docs/demo-guide.md',
    'docs/github-pages.md',
]

REQUIRED = [
    'app/index.html',
    'app/launch.py',
    'app/知微_可视分析系统.html',
    'app/zhiwei.css',
    'app/zhiwei-gate.css',
    'app/zhiwei-explore.css',
    'app/src/zhiwei.js',
    'app/src/zhiwei-gate.js',
    'app/src/zhiwei-explore.js',
    'app/data/summary.json',
    'app/data/research-charts.json',
    'app/data/research-content.json',
    'app/data/code-feedback-extension.json',
    'app/data/explore-extra.json',
    'app/data/atlas.json',
    'data/raw',
    'data/processed',
    'data/data_dictionary.md',
    'scripts/pipeline.py',
    'scripts/system/build_web_app.py',
    'guide/数据分析和可视化-题目2.pdf',
    'report/课程报告.pdf',
    'report/case_report.pdf',
    'presentation/defense_slides.pdf',
]


def anchors(source: str) -> set[str]:
    found = set(re.findall(r'<a\s+(?:id|name)="([^"]+)"', source))
    duplicates: dict[str, int] = {}
    for title in re.findall(r'^#{1,6}\s+(.+)$', source, flags=re.MULTILINE):
        slug = re.sub(r'[^\w\-\s]', '', title.lower()).replace(' ', '-')
        count = duplicates.get(slug, 0)
        found.add(slug + (f'-{count}' if count else ''))
        duplicates[slug] = count + 1
    return found


def check() -> bool:
    errors: list[str] = []
    link_count = 0

    for relative in [*DOCUMENTS, *REQUIRED]:
        path = ROOT / relative
        if not path.exists():
            errors.append(f'Missing course deliverable: {relative}')
        elif path.suffix == '.pdf' and not path.read_bytes().startswith(b'%PDF-'):
            errors.append(f'PDF is not hydrated: {relative}')

    atlas_images = list((ROOT / 'app/assets/atlas').glob('*.webp'))
    if len(atlas_images) != 45:
        errors.append(f'Expected 45 atlas WebP charts in app/assets/atlas/, found {len(atlas_images)}')

    standalone = ROOT / 'app/知微_可视分析系统.html'
    if standalone.is_file():
        content = standalone.read_text(encoding='utf-8')
        for marker in ('window.__ZW_DATA__=', 'window.__ZW_EXT__=', 'window.__ZW_ATLAS__=', 'data:image/webp;base64,'):
            if marker not in content:
                errors.append(f'Standalone HTML missing embedded marker: {marker}')

    for relative in DOCUMENTS:
        document = ROOT / relative
        if not document.is_file():
            continue
        source = document.read_text(encoding='utf-8')
        for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)', source):
            address = urlsplit(target.strip('<>'))
            if address.scheme or address.netloc:
                continue
            link_count += 1
            destination = (document.parent / unquote(address.path)).resolve() if address.path else document
            if not destination.is_relative_to(ROOT):
                errors.append(f'{relative}: link escapes repository: {target}')
            elif not destination.exists():
                errors.append(f'{relative}: broken link: {target}')
            elif address.fragment and destination.suffix == '.md':
                if unquote(address.fragment) not in anchors(destination.read_text(encoding='utf-8')):
                    errors.append(f'{relative}: missing anchor: {target}')

    if (ROOT / '.git').exists():
        for forbidden in ('submission', '.impeccable', 'app/dist', 'app/runtime'):
            res = subprocess.run(['git', 'ls-files', '-z', '--', forbidden], cwd=ROOT, capture_output=True, check=False)
            if res.returncode == 0 and res.stdout:
                errors.append(f'Generated/scratch directory still tracked: {forbidden}')

    print(json.dumps({
        'documents': len(DOCUMENTS),
        'local_links': link_count,
        'atlas_charts': len(atlas_images),
        'errors': errors,
        'manual_deliverables': ['member information', '5–6 min 1080P recording'],
    }, ensure_ascii=False, indent=2))
    return bool(errors)


if __name__ == '__main__':
    sys.exit(check())
