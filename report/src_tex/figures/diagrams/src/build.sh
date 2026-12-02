#!/bin/sh
# 编译全部 TikZ 示意图，并把生成的 PDF 覆盖到 figures/diagrams/ 下。
set -eu
cd "$(dirname "$0")"
if [ -d "$HOME/.texlive/2026/bin/x86_64-linux" ]; then
  export PATH="$HOME/.texlive/2026/bin/x86_64-linux:$PATH"
fi
for f in d01-roadmap d03-architecture d04-data-pipeline d05-repair-protocol d06-frontend-modules d07-qa-matrix d08-research-cube d09-collab-git d10-ast-v2-pipeline d13-interaction d15-collect-flow; do
  xelatex -interaction=nonstopmode -halt-on-error "${f}.tex" > /dev/null
  cp "${f}.pdf" "../${f}.pdf"
done
echo "ALL_DIAGRAMS_BUILT"
