/* 知微 · 探索台与图册（与主站共用景深背景与玻璃展板，原生 SVG 绘制，无第三方依赖）
   读取 data/summary.json、data/research-content.json、data/explore-extra.json 与 data/atlas.json。
   视图写在网址的 # 后（#explore-scatter、#atlas-code），筛选条件写在 ? 后，刷新或分享链接都能复现。
   五球入口由 src/zhiwei-gate.js 负责，这里只在打开探索台或图册时把入口收起。 */
(async function () {
  'use strict';
  const $ = (q, r = document) => r.querySelector(q), $$ = (q, r = document) => Array.from(r.querySelectorAll(q));
  const getJSON = async path => { const r = await fetch(path); if (!r.ok) throw new Error(path + ' 读取失败（HTTP ' + r.status + '）'); return r.json(); };
  let D, X, ATLAS;
  if (window.__ZW_DATA__ && window.__ZW_EXT__ && window.__ZW_ATLAS__) {
    D = window.__ZW_DATA__; X = window.__ZW_EXT__; ATLAS = window.__ZW_ATLAS__;
  } else {
    try {
      const [summary, content, extra, atlas] = await Promise.all(['data/summary.json', 'data/research-content.json', 'data/explore-extra.json', 'data/atlas.json'].map(getJSON));
      D = window.__ZW_DATA__ || { summary, content }; X = extra; ATLAS = atlas;
    } catch (err) {
      console.error('[知微] 探索台与图册的数据没有读到', err);
      D = window.__ZW_DATA__ || {}; X = window.__ZW_EXT__ || null; ATLAS = window.__ZW_ATLAS__ || [];
      if (!X) { document.querySelectorAll('#zw-explore .ext-wrap, #zw-atlas .ext-wrap').forEach(w => w.prepend(Object.assign(document.createElement('p'), { className: 'ex-error', textContent: '探索台数据没有读到。请在项目根目录运行 python3 app/launch.py，再用它打开的地址访问。' }))); X = { codegen: [], passk: {}, coverage: {}, depgap: {}, codedep: [], codeerr: [], docqa: [], posheat: [], pos9: [], concise17: [], box: [], style: [], cases: [] }; }
    }
  }
  const NS = 'http://www.w3.org/2000/svg';
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function h(tag, attrs, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'text') n.textContent = v; else if (k === 'html') n.innerHTML = v;
      else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v === true ? '' : v);
    }
    for (const c of kids.flat()) if (c != null) n.append(c.nodeType ? c : document.createTextNode(String(c)));
    return n;
  }
  function s(tag, attrs, ...kids) {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'text') n.textContent = v; else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
    }
    for (const c of kids.flat()) if (c != null) n.append(c.nodeType ? c : document.createTextNode(String(c)));
    return n;
  }
  const fmt = (v, d = 1) => (v == null || isNaN(v) ? '—' : Number(v).toFixed(d));
  const pct = (v, d = 1) => fmt(v, d) + '%';
  const int = v => Math.round(v).toLocaleString('en-US');
  const sgn = (v, d = 1) => (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(v).toFixed(d);

  /* ---------- 模型与提示 ---------- */
  const MODELS = [
    { id: 'qwen', name: 'Qwen2.5 7B', short: 'Qwen2.5', color: '#a9a5fc', line: '#a9a5fc' },
    { id: 'qwen3', name: 'Qwen3 8B', short: 'Qwen3', color: '#fb9257', line: '#fb9257' },
    { id: 'deepseek', name: 'DeepSeek Flash', short: 'DeepSeek', color: '#69c7a1', line: '#69c7a1' },
    { id: 'hy4', name: 'HY4 preview', short: 'HY4', color: '#ff81b5', line: '#ff81b5' },
  ];
  const M = Object.fromEntries(MODELS.map(m => [m.id, m]));
  const PROMPTS = ((D.content && D.content.prompts) || []).slice();
  const PL = Object.fromEntries(PROMPTS.map(p => [p.id, p.label]));
  const PDIM = Object.fromEntries(PROMPTS.map(p => [p.id, p.dimensions || []]));
  const ORDER = ['NoCoT', 'DefaultCoT', 'BeConcise', 'StepLimit(1)', 'StepLimit(2)', 'StepLimit(5)', 'ChineseCoT', 'ChineseCoT(10)', 'ChineseCoT(50)', 'ChineseCoT(100)', 'ChineseCoT(500)', 'WordLimit(1)', 'WordLimit(5)', 'WordLimit(10)', 'WordLimit(15)', 'WordLimit(25)', 'WordLimit(50)', 'WordLimit(100)', 'CharLimit(10)', 'CharLimit(50)', 'CharLimit(100)', 'CharLimit(500)', 'TokenLimit(10)', 'TokenLimit(50)', 'TokenLimit(100)', 'TokenLimit(500)', 'BulletPoints', 'AbbreviateWords', 'NoProperGrammar', 'NoSpaces', 'OnlyNumbers'];
  const FAMILY = p => (p.startsWith('Chinese') ? '作答语言' : /^(NoCoT|DefaultCoT|BeConcise|StepLimit)/.test(p) ? '回答组织' : /Limit/.test(p) ? '长度预算' : '表达格式');
  const TASKS = [{ id: 'gsm8k', name: 'GSM8K' }, { id: 'math500', name: 'MATH500' }, { id: 'mmlu', name: 'MMLU-Pro' }];
  const TN = Object.fromEntries(TASKS.map(t => [t.id, t.name]));
  const CELLS = ((D.summary && D.summary.cells) || []).filter(c => c.dataset === 'reasoning').map(c => ({
    m: c.model, t: c.task, p: c.prompt, n: c.n, acc: c.scores[0] / c.n * 100, tok: c.tokens / c.token_n,
    tr: c.truncated / c.n * 100, un: Math.max(0, c.unresolved - c.truncated) / c.n * 100,
  }));
  const cell = (m, t, p) => CELLS.find(c => c.m === m && c.t === t && c.p === p);

  /* ---------- 浮层提示（GPU transform + 内容去重，零鼠标移动重排） ---------- */
  const tip = h('div', { class: 'tooltip', role: 'status', hidden: true });
  document.body.append(tip);
  let tipKey = '', tipW = 0, tipH = 0;
  function showTip(e, title, rows, note) {
    const key = title + '|' + (note || '') + '|' + (rows || []).map(r => r[0] + ':' + r[1]).join(',');
    if (key !== tipKey || tip.hidden) {
      tipKey = key;
      tip.replaceChildren(h('div', { class: 'tip-title', text: title }), ...(rows || []).map(([k, v, c]) => h('div', { class: 'tip-row' },
        c ? h('span', { class: 'swatch-dot', style: `background:${c}` }) : null, h('span', { text: k }), h('span', { class: 'tip-value', text: v }))),
        note ? h('div', { class: 'tip-note', text: note }) : null);
      tip.hidden = false;
      tipW = tip.offsetWidth; tipH = tip.offsetHeight;
    }
    let x = e.clientX + 16, y = e.clientY + 14;
    if (x + tipW > innerWidth - 8) x = e.clientX - tipW - 16;
    if (y + tipH > innerHeight - 8) y = e.clientY - tipH - 14;
    tip.style.transform = `translate3d(${Math.max(8, Math.round(x))}px, ${Math.max(8, Math.round(y))}px, 0)`;
  }
  const hideTip = () => { if (!tip.hidden) { tip.hidden = true; tipKey = ''; } };

  /* ---------- 比例尺与坐标轴 ---------- */
  const lin = (d0, d1, r0, r1) => { const f = v => r0 + (v - d0) / (d1 - d0) * (r1 - r0); f.inv = p => d0 + (p - r0) / (r1 - r0) * (d1 - d0); return f; };
  const logS = (d0, d1, r0, r1) => { const a = Math.log(d0), b = Math.log(d1); const f = v => r0 + (Math.log(Math.max(v, d0)) - a) / (b - a) * (r1 - r0); f.inv = p => Math.exp(a + (p - r0) / (r1 - r0) * (b - a)); return f; };
  function ticks(a, b, n = 5) {
    const span = b - a, step0 = span / n, mag = Math.pow(10, Math.floor(Math.log10(step0))), err = step0 / mag;
    const step = (err >= 7.5 ? 10 : err >= 3.5 ? 5 : err >= 1.5 ? 2 : 1) * mag, out = [];
    for (let v = Math.ceil(a / step) * step; v <= b + step * 1e-9; v += step) out.push(+v.toFixed(10));
    return out;
  }
  function yAxis(g, y, tk, x0, x1, f = v => v, title) {
    const ax = s('g', { class: 'ax' });
    tk.forEach(v => { ax.append(s('line', { class: 'gridl', x1: x0, x2: x1, y1: y(v), y2: y(v) }), s('text', { x: x0 - 8, y: y(v) + 4, 'text-anchor': 'end', text: f(v) })); });
    if (title) ax.append(s('text', { x: x0 - 44, y: (y(tk[0]) + y(tk[tk.length - 1])) / 2, transform: `rotate(-90 ${x0 - 44} ${(y(tk[0]) + y(tk[tk.length - 1])) / 2})`, 'text-anchor': 'middle', text: title }));
    g.append(ax);
  }
  function xAxis(g, x, tk, y0, f = v => v, title, xm) {
    const ax = s('g', { class: 'ax' });
    ax.append(s('line', { x1: x(tk[0]), x2: x(tk[tk.length - 1]), y1: y0, y2: y0 }));
    tk.forEach(v => ax.append(s('line', { x1: x(v), x2: x(v), y1: y0, y2: y0 + 4 }), s('text', { x: x(v), y: y0 + 17, 'text-anchor': 'middle', text: f(v) })));
    if (title) ax.append(s('text', { x: xm != null ? xm : (x(tk[0]) + x(tk[tk.length - 1])) / 2, y: y0 + 36, 'text-anchor': 'middle', text: title }));
    g.append(ax);
  }
  const seqFill = t => { t = Math.max(0, Math.min(1, t)); return `hsl(252, ${24 + t * 48}%, ${95 - t * 49}%)`; };
  const seqText = t => (t > .56 ? '#2b1b51' : '#eae8f6');
  const SHAPES = { '数学推理与多选': 'circle', '开放域多文档问答': 'diamond', '代码生成 (Pass@1)': 'square' };
  function shape(kind, x, y, r, attrs) {
    if (kind === 'square') return s('rect', Object.assign({ x: x - r * .88, y: y - r * .88, width: r * 1.76, height: r * 1.76, rx: 2 }, attrs));
    if (kind === 'diamond') return s('path', Object.assign({ d: `M${x} ${y - r * 1.2}L${x + r * 1.2} ${y}L${x} ${y + r * 1.2}L${x - r * 1.2} ${y}Z` }, attrs));
    return s('circle', Object.assign({ cx: x, cy: y, r }, attrs));
  }

  /* ---------- 导出 ---------- */
  function download(name, blob) {
    const a = h('a', { href: URL.createObjectURL(blob), download: name });
    document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function exportSVG(svg, name) {
    if (!svg) return;
    const c = svg.cloneNode(true), vb = (svg.getAttribute('viewBox') || '0 0 800 500').split(' ').map(Number);
    c.setAttribute('xmlns', NS);
    c.insertBefore(s('style', { text: '.ax text,.lbl{fill:#b6b4c2;font:11px sans-serif}.lbl-strong{fill:#eae8f6;font:600 12px sans-serif}.ax line,.ax path{stroke:rgba(234, 232, 246, 0.276)}.gridl{stroke:rgba(234, 232, 246, 0.081)}.brush-rect{fill:rgba(169, 165, 252, 0.162);stroke:#a7a6fc;stroke-dasharray:4 3}text{font-family:sans-serif}' }), c.firstChild);
    c.insertBefore(s('rect', { x: vb[0], y: vb[1], width: vb[2], height: vb[3], fill: '#2b1b51' }), c.childNodes[1]);
    download(name + '.svg', new Blob([new XMLSerializer().serializeToString(c)], { type: 'image/svg+xml' }));
  }
  function exportCSV(rows, name) {
    if (!rows || !rows.length) return;
    const esc = v => { const t = String(v == null ? '' : v); return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; };
    const keys = Object.keys(rows[0]);
    download(name + '.csv', new Blob(['\ufeff' + [keys.join(','), ...rows.map(r => keys.map(k => esc(r[k])).join(','))].join('\n')], { type: 'text/csv;charset=utf-8' }));
  }
  function openTable(caption, rows) {
    const dlg = $('#table-dialog'); if (!dlg || !rows || !rows.length) return;
    const keys = Object.keys(rows[0]);
    const t = $('#table-dialog-title'); if (t) t.textContent = caption;
    $('#table-dialog-body').replaceChildren(h('div', { class: 'table-wrap' }, h('table', { class: 'data-table' },
      h('thead', {}, h('tr', {}, keys.map(k => h('th', { scope: 'col', text: k })))),
      h('tbody', {}, rows.map(r => h('tr', {}, keys.map((k, i) => (i ? h('td', { text: String(r[k]) }) : h('th', { scope: 'row', text: String(r[k]) })))))))));
    if (typeof dlg.showModal === 'function' && !dlg.open) dlg.showModal();
  }

  /* ---------- 记录抽屉 ---------- */
  const drawer = $('#rec-drawer');
  function openRecords() {
    const body = $('#rec-body');
    body.replaceChildren(h('p', { class: 'muted', text: '代码提取失败的两条典型记录（原文见报告附录 C 的案例 C-5、C-6）。提取失败指评测器没能从回答中取出完整函数，代码本身未必有错。' }),
      ...(X.cases || []).map(c => h('div', { class: 'rec-card' },
        h('div', {}, h('span', { class: 'pill bad', text: c.verdict }), h('b', { text: c.title })),
        h('div', { class: 'meta', text: `${M[c.model] ? M[c.model].name : c.model} · ${c.prompt} · 记录 ${c.id}` }),
        h('p', { class: 'muted', text: c.text }), c.code ? h('pre', { text: c.code }) : null)));
    drawer.classList.add('is-open'); drawer.setAttribute('aria-hidden', 'false'); $('#rec-close').focus();
  }
  function closeRecords() { drawer.classList.remove('is-open'); drawer.setAttribute('aria-hidden', 'true'); }
  $('#rec-close').addEventListener('click', closeRecords);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeRecords(); closeLight(); } });

  /* =====================================================================
     探索台：13 类视图
     ===================================================================== */
  const ST = { view: 'scatter', metric: 'p1', models: null, task: 'math500', prompt: 'DefaultCoT', brush: null, k: 5, sel: null, docs: '20', fmodel: 'qwen3', fprompt: 'all', heat: 'ex', axes: {}, kinds: null, dep: 'p1' };
  const GROUPS = [
    { name: '代码生成', views: ['scatter', 'errors', 'sampling', 'deps', 'concise'] },
    { name: '数学与选择题', views: ['models', 'box', 'facets', 'parallel', 'radar', 'behavior'] },
    { name: '文档问答', views: ['position', 'flow'] },
  ];
  const V = {};
  let curRows = [], curSVG = null, curName = 'zhiwei';

  function seg(label, opts, val, on) {
    return h('div', { class: 'fl' }, h('span', { text: label }), h('div', { class: 'segmented small', role: 'group', 'aria-label': label },
      opts.map(([v, t]) => h('button', { type: 'button', 'aria-pressed': String(String(val) === String(v)), text: t, onclick: () => on(v) }))));
  }
  function chips(label, list, active, on) {
    return h('div', { class: 'fl' }, h('span', { text: label }), h('div', { class: 'chip-row' }, list.map(m => h('button', {
      type: 'button', class: 'chip', 'aria-pressed': String(active.includes(m.id)),
      onclick: () => { const a = active.includes(m.id) ? active.filter(x => x !== m.id) : active.concat(m.id); if (a.length) on(a); },
    }, h('span', { class: 'swatch-dot', style: `background:${m.color}` }), m.short || m.name))));
  }
  function select(label, opts, val, on) {
    return h('div', { class: 'fl' }, h('span', { text: label }), h('select', { class: 'ex-select', 'aria-label': label, onchange: e => on(e.target.value) },
      opts.map(([v, t]) => h('option', { value: v, selected: String(v) === String(val), text: t }))));
  }
  const set = patch => { Object.assign(ST, patch); renderExplore(); };
  const chartH = W => Math.round(Math.max(340, Math.min(430, W * .5)));
  const activeModels = list => (ST.models || list).filter(id => list.includes(id));

  function frame(host, W, H) {
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img' });
    host.replaceChildren(svg); return svg;
  }
  function legendHTML(list) { return h('div', { class: 'chart-legend' }, list.map(id => h('span', { class: 'legend-item' }, h('span', { class: 'swatch-dot', style: `background:${M[id].color}` }), M[id].name))); }
  function compRows(rows) {
    return h('div', { class: 'comp' }, rows.map(([k, n, tot, col]) => h('div', { class: 'comp-row' }, h('span', { text: k }),
      h('div', { class: 'bar' }, h('span', { style: `width:${tot ? n / tot * 100 : 0}%;background:${col}` })),
      h('span', { class: 'v' }, (tot ? (n / tot * 100).toFixed(2) : '0') + '%', h('small', { text: int(n) })))));
  }

  /* 1 代码开销与通过率散点 + 框选 */
  V.scatter = {
    no: 1, title: '输出开销与测试表现', sub: '93 个（模型，提示）条件，每个条件 193 题 × 5 次采样 = 965 条可评回答',
    filters() {
      return [seg('指标', [['p1', 'Pass@1'], ['p5', 'Pass@5']], ST.metric, v => set({ metric: v })),
        chips('模型', MODELS.filter(m => m.id !== 'hy4'), activeModels(['deepseek', 'qwen', 'qwen3']), a => set({ models: a })),
        h('button', { type: 'button', class: 'table-toggle', text: '清除框选', onclick: () => set({ brush: null }) }),
        h('button', { type: 'button', class: 'table-toggle', text: '复现案例框选', title: '一键框选左下角 4 个低通过率条件（报告 5.8 节的探索案例）', onclick: () => set({ brush: [40, 150, 0, 6.5] }) }),
        h('span', { class: 'note', text: '在图上拖动即可框选' })];
    },
    render(host, W) {
      const H = chartH(W), m = { l: 62, r: 22, t: 18, b: 52 }, key = ST.metric;
      const svg = frame(host, W, H);
      const pts = X.codegen.filter(c => activeModels(['deepseek', 'qwen', 'qwen3']).includes(c.m));
      const ymax = key === 'p5' ? 45 : 40;
      const x = lin(0, 700, m.l, W - m.r), y = lin(0, ymax, H - m.b, m.t);
      yAxis(svg, y, ticks(0, ymax, 5), m.l, W - m.r, v => v + '%', key === 'p5' ? 'Pass@5（%）' : 'Pass@1（%）');
      xAxis(svg, x, [0, 100, 200, 300, 400, 500, 600, 700], H - m.b, v => v, '平均输出 Token（每次调用）');
      const b = ST.brush, inB = c => b && c.t >= b[0] && c.t <= b[1] && c[key] >= b[2] && c[key] <= b[3];
      if (b) {
        svg.append(s('rect', { class: 'brush-rect', x: x(b[0]), y: y(b[3]), width: x(b[1]) - x(b[0]), height: y(b[2]) - y(b[3]), rx: 4 }));
      } else if (key === 'p1') {
        const hint = s('g', { 'pointer-events': 'none' });
        hint.append(
          s('rect', { x: x(42), y: y(6.4), width: x(142) - x(42), height: y(0) - y(6.4) - 2, rx: 6, fill: 'rgba(251, 146, 87, 0.108)', stroke: 'rgba(250, 147, 85, 0.878)', 'stroke-dasharray': '4 3', 'stroke-width': 1.15 }),
          s('text', { x: x(150), y: y(3.0), fill: '#f8945d', 'font-size': 11, 'font-weight': 500, text: '← 左下角：通过率极低，输出却不长' })
        );
        svg.append(hint);
      }
      const gp = s('g'); svg.append(gp);
      pts.forEach(c => {
        const on = !b || inB(c);
        const dot = s('circle', { cx: x(c.t), cy: y(c[key]), r: on ? 5.2 : 4, fill: M[c.m].line, 'fill-opacity': on ? .9 : .2, stroke: on ? '#2b1b51' : 'none', 'stroke-width': 1.1 });
        dot.addEventListener('pointermove', e => showTip(e, `${M[c.m].name} · ${c.p}`, [['Pass@1', pct(c.p1), M[c.m].line], ['Pass@5', pct(c.p5)], ['平均 Token', fmt(c.t, 0)], ['代码提取失败', pct(c.ex / c.n * 100)]], PL[c.p]));
        dot.addEventListener('pointerleave', hideTip);
        gp.append(dot);
      });
      // 框选
      const ov = s('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: 'transparent', style: 'cursor:crosshair' });
      svg.insertBefore(ov, gp);
      let st = null, rect = null;
      const pt = e => { const r = svg.getBoundingClientRect(), k = W / r.width; return [(e.clientX - r.left) * k, (e.clientY - r.top) * k]; };
      ov.addEventListener('pointerdown', e => { st = pt(e); rect = s('rect', { class: 'brush-rect', x: st[0], y: st[1], width: 0, height: 0 }); svg.append(rect); ov.setPointerCapture(e.pointerId); });
      ov.addEventListener('pointermove', e => { if (!st) return; const p = pt(e); rect.setAttribute('x', Math.min(st[0], p[0])); rect.setAttribute('y', Math.min(st[1], p[1])); rect.setAttribute('width', Math.abs(p[0] - st[0])); rect.setAttribute('height', Math.abs(p[1] - st[1])); });
      ov.addEventListener('pointerup', e => {
        if (!st) return; const p = pt(e); const a = st; st = null;
        if (Math.abs(p[0] - a[0]) < 6 || Math.abs(p[1] - a[1]) < 6) { set({ brush: null }); return; }
        set({ brush: [x.inv(Math.min(a[0], p[0])), x.inv(Math.max(a[0], p[0])), y.inv(Math.max(a[1], p[1])), y.inv(Math.min(a[1], p[1]))].map(v => +v.toFixed(2)) });
      });
      const sel = b ? pts.filter(inB) : pts;
      curRows = sel.map(c => ({ 模型: M[c.m].name, 提示: c.p, 'Pass@1(%)': c.p1, 'Pass@5(%)': c.p5, 平均Token: c.t, 可评回答: c.n, 代码提取失败: c.ex }));
      return { svg, legend: legendHTML(activeModels(['deepseek', 'qwen', 'qwen3'])), sel, b };
    },
    detail(r) {
      const sel = r.sel, n = sel.reduce((a, c) => a + c.n, 0);
      const exact = sel.length && sel.every(c => c.exact);
      const passN = exact ? sel.reduce((a, c) => a + Math.round(c.p1 / 100 * c.n), 0) : sel.reduce((a, c) => a + c.p1 / 100 * c.n, 0);
      const exN = sel.reduce((a, c) => a + c.ex, 0), other = Math.max(0, n - passN - exN);
      const pk = X.passk || {}, full = !r.b && sel.length === 93;
      const avg = full ? (pk.deepseek.v[0] + pk.qwen.v[0] + pk.qwen3.v[0]) / 3 : (n ? passN / n * 100 : 0);
      const list = sel.slice().sort((a, b) => a.p1 - b.p1).slice(0, 5);
      return [h('h4', { text: r.b ? '框选结果' : '全部条件' }),
        h('div', { class: 'big' }, String(sel.length), h('small', { text: `个条件 · ${int(n)} 条可评回答` })),
        h('div', { class: 'kv' }, h('span', { text: '平均 Pass@1' }), h('b', { text: avg.toFixed(2) + '%' }),
          h('span', { text: '平均输出 Token' }), h('b', { text: sel.length ? fmt(sel.reduce((a, c) => a + c.t, 0) / sel.length, 0) : '—' })),
        h('h4', { text: '结果构成' }),
        compRows([['通过', passN, n, '#6fc5a1'], ['代码提取失败', exN, n, '#ff81b5'], ['断言与运行失败', other, n, '#a9a5fc']]),
        h('h4', { text: r.b ? '所选条件（按 Pass@1 升序）' : 'Pass@1 最低的条件' }),
        h('div', { class: 'mini-list' }, list.map(c => h('div', {}, h('span', { class: 'swatch-dot', style: `background:${M[c.m].color}` }), h('span', { text: c.p }), h('b', { text: pct(c.p1) }), h('em', { text: '提取 ' + pct(c.ex / c.n * 100, 0) })))),
        h('button', { type: 'button', class: 'ghost-btn', text: '查看典型记录', onclick: openRecords })];
    },
    read(r) {
      const sel = r.sel, n = sel.reduce((a, c) => a + c.n, 0), exN = sel.reduce((a, c) => a + c.ex, 0), sh = n ? exN / n * 100 : 0;
      if (!r.b) return '多数条件聚集在中间的带状区域，左下角虚线框里另有几个条件<b>通过率极低、输出却不长</b>。框选它们，看看右侧的失败原因会怎样变化，再点“查看典型记录”下钻到原文。';
      return sh > 50 ? `所选 ${sel.length} 个条件中，<b>${sh.toFixed(2)}% 的回答在代码提取阶段失败</b>：模型按提示改写了表达或省略了代码块标记，评测器取不出完整函数，算法逻辑本身未必有错。`
        : `所选 ${sel.length} 个条件中，代码提取失败只占 ${sh.toFixed(2)}%，<b>失败主要发生在断言与运行阶段</b>，属于逻辑或接口错误。`;
    },
    src: '数据：代码生成实验，CodePromptEval 193 题 × 31 种提示 × 3 个模型 × 5 次采样',
  };

  /* 2 代码失败的来源 */
  V.errors = {
    no: 2, title: '代码失败的来源', sub: '31 种提示 × 3 个模型的提取失败率，以及默认分步下的主要失败类别',
    filters() { return [seg('热力图', [['ex', '代码提取失败率'], ['p1', 'Pass@1']], ST.heat, v => set({ heat: v })), seg('右侧模型', [['deepseek', 'DeepSeek'], ['qwen', 'Qwen2.5'], ['qwen3', 'Qwen3']], ST.fmodel === 'hy4' ? 'qwen3' : ST.fmodel, v => set({ fmodel: v }))]; },
    render(host, W) {
      const rows = ORDER, mids = ['deepseek', 'qwen', 'qwen3'], rowH = 15.2, m = { l: 150, r: 92, t: 40, b: 14 };
      const H = m.t + rows.length * rowH + m.b, svg = frame(host, W, H), cw = (W - m.l - m.r) / 3;
      mids.forEach((id, j) => svg.append(s('text', { class: 'lbl-strong', x: m.l + cw * j + cw / 2, y: m.t - 12, 'text-anchor': 'middle', text: M[id].name })));
      let fam = '';
      rows.forEach((p, i) => {
        const yy = m.t + i * rowH;
        if (FAMILY(p) !== fam) { fam = FAMILY(p); if (i) svg.append(s('line', { x1: m.l - 146, x2: W - m.r + 80, y1: yy, y2: yy, stroke: 'rgba(234, 232, 246, 0.138)' })); svg.append(s('text', { class: 'lbl', x: W - m.r + 12, y: yy + 12, text: fam })); }
        svg.append(s('text', { class: 'lbl', x: m.l - 8, y: yy + rowH * .72, 'text-anchor': 'end', text: p }));
        mids.forEach((id, j) => {
          const c = X.codegen.find(d => d.m === id && d.p === p), v = ST.heat === 'ex' ? c.ex / c.n * 100 : c.p1, t = ST.heat === 'ex' ? v / 100 : v / 40;
          const r = s('rect', { x: m.l + cw * j + 1, y: yy + 1, width: cw - 2, height: rowH - 2, rx: 3, fill: seqFill(t) });
          r.addEventListener('pointermove', e => showTip(e, `${M[id].name} · ${p}`, [['代码提取失败', pct(c.ex / c.n * 100)], ['Pass@1', pct(c.p1)], ['平均 Token', fmt(c.t, 0)]], PL[p]));
          r.addEventListener('pointerleave', hideTip);
          svg.append(r, s('text', { x: m.l + cw * j + cw / 2, y: yy + rowH * .72, 'text-anchor': 'middle', 'font-size': 10.5, fill: seqText(t), text: fmt(v, 0) }));
        });
      });
      curRows = X.codegen.map(c => ({ 模型: M[c.m].name, 提示: c.p, '提取失败率(%)': +(c.ex / c.n * 100).toFixed(1), 'Pass@1(%)': c.p1 }));
      return { svg, legend: h('div', { class: 'chart-legend' }, h('span', { class: 'legend-item', text: ST.heat === 'ex' ? '颜色越亮，提取失败率越高（%）' : '颜色越亮，Pass@1 越高（%）' })) };
    },
    detail() {
      const id = ST.fmodel === 'hy4' ? 'qwen3' : ST.fmodel, rows = X.codeerr.filter(r => r.model === id), tot = rows.length ? rows[0].fails : 0;
      const NAME = { assertion_failure: '断言失败', attribute_error: '属性错误', type_error: '类型错误', extraction_error: '代码提取失败', key_error: '键错误', syntax_error: '语法错误' };
      return [h('h4', { text: `${M[id].name} · 默认分步下的失败构成` }), h('div', { class: 'big' }, int(tot), h('small', { text: '条失败（965 条可评回答）' })),
        compRows(rows.map(r => [NAME[r.kind] || r.kind, r.count, tot, r.kind === 'extraction_error' ? '#ff81b5' : '#a9a5fc'])),
        h('p', { class: 'muted', text: '占比以该模型在默认分步下的全部失败为分母，只列前五类。提取失败在默认分步下很少，集中出现在少数改写表达的提示上（左图亮格）。' })];
    },
    read() { return '提取失败几乎只出现在少数提示上：Qwen2.5-7B 的 NoProperGrammar 为 <b>95%</b>，Qwen3-8B 的 OnlyNumbers 为 79%，NoCoT 下 Qwen3-8B 也有 44% 的回答省略了代码块标记。默认分步下，三个模型的失败都以<b>断言失败</b>为主。'; },
    src: '数据：代码生成实验；左图每格 965 条可评回答，描述性；右图为默认分步下的前五类失败',
  };

  /* 3 Pass@K 逐步揭示 */
  let playTimer = null;
  V.sampling = {
    no: 3, title: '独立采样的收益', sub: '同一提示重复采样 K 次，至少一次通过的概率（31 种提示合并，误差线为 95% 区间）',
    filters() {
      return [seg('采样次数 K', [[1, 'K = 1'], [3, 'K = 3'], [5, 'K = 5']], ST.k, v => set({ k: +v })),
        h('button', { type: 'button', class: 'table-toggle', text: '▶ 逐步揭示', onclick: () => { clearInterval(playTimer); let i = 0; const ks = [1, 3, 5]; set({ k: 1 }); playTimer = setInterval(() => { i++; if (i >= ks.length) { clearInterval(playTimer); return; } set({ k: ks[i] }); }, reduce ? 10 : 900); } })];
    },
    render(host, W) {
      const H = chartH(W), m = { l: 62, r: 120, t: 20, b: 52 }, svg = frame(host, W, H);
      const x = lin(1, 5, m.l + 20, W - m.r), y = lin(20, 38, H - m.b, m.t), ks = [1, 3, 5].filter(k => k <= ST.k);
      yAxis(svg, y, ticks(20, 38, 6), m.l, W - m.r + 30, v => v + '%', 'Pass@K（%）');
      xAxis(svg, x, [1, 2, 3, 4, 5], H - m.b, v => 'K=' + v, '同一提示的采样次数 K');
      ['deepseek', 'qwen', 'qwen3'].forEach(id => {
        const d = X.passk[id], idx = ks.map(k => d.k.indexOf(k));
        svg.append(s('path', { d: idx.map((i, j) => (j ? 'L' : 'M') + x(d.k[i]) + ' ' + y(d.v[i])).join(''), fill: 'none', stroke: M[id].line, 'stroke-width': 2.4 }));
        idx.forEach(i => {
          svg.append(s('line', { x1: x(d.k[i]), x2: x(d.k[i]), y1: y(d.lo[i]), y2: y(d.hi[i]), stroke: M[id].line, 'stroke-width': 1.4, 'stroke-opacity': .7 }));
          const c = s('circle', { cx: x(d.k[i]), cy: y(d.v[i]), r: 5, fill: M[id].line, stroke: '#2b1b51', 'stroke-width': 1.8 });
          c.addEventListener('pointermove', e => showTip(e, `${M[id].name} · K=${d.k[i]}`, [['Pass@K', pct(d.v[i], 2), M[id].line], ['95% 区间', `${fmt(d.lo[i])}～${fmt(d.hi[i])}`]]));
          c.addEventListener('pointerleave', hideTip); svg.append(c);
        });
        const L = idx[idx.length - 1];
        svg.append(s('text', { x: x(d.k[L]) + 12, y: y(d.v[L]) + 4, fill: M[id].line, 'font-size': 12, 'font-weight': 600, text: `${M[id].short} ${fmt(d.v[L], 2)}%` }));
      });
      curRows = ['deepseek', 'qwen', 'qwen3'].flatMap(id => X.passk[id].k.map((k, i) => ({ 模型: M[id].name, K: k, 'Pass@K(%)': X.passk[id].v[i], 区间下限: X.passk[id].lo[i], 区间上限: X.passk[id].hi[i] })));
      return { svg, legend: legendHTML(['deepseek', 'qwen', 'qwen3']) };
    },
    detail() {
      const W = 290, H = 210, m = { l: 34, r: 6, t: 14, b: 40 }, svg = s('svg', { viewBox: `0 0 ${W} ${H}`, width: '100%' });
      const groups = ['全部 31 种', '常规 7 种', '常规 6 种'], ids = ['deepseek', 'qwen', 'qwen3'], gw = (W - m.l - m.r) / 3, y = lin(0, 8, H - m.b, m.t);
      yAxis(svg, y, [0, 2, 4, 6, 8], m.l, W - m.r, v => v);
      groups.forEach((g, j) => {
        ids.forEach((id, k) => { const v = X.coverage[id][j], bx = m.l + gw * j + 8 + k * (gw - 16) / 3; svg.append(s('rect', { x: bx, y: y(v), width: (gw - 16) / 3 - 3, height: y(0) - y(v), rx: 2, fill: M[id].line }), s('text', { x: bx + ((gw - 16) / 3 - 3) / 2, y: y(v) - 4, 'text-anchor': 'middle', 'font-size': 9.5, fill: 'var(--ink-2)', text: fmt(v) })); });
        svg.append(s('text', { class: 'lbl', x: m.l + gw * j + gw / 2, y: H - m.b + 16, 'text-anchor': 'middle', text: g }));
      });
      svg.append(s('text', { class: 'lbl', x: m.l + (W - m.l) / 2, y: H - 6, 'text-anchor': 'middle', text: '换用 5 种不同提示的覆盖率增益（百分点）' }));
      const d = X.passk.deepseek;
      return [h('h4', { text: '重复采样与换提示' }), h('div', { class: 'kv' },
        h('span', { text: 'DeepSeek：K 由 3 增到 5' }), h('b', { text: sgn(d.v[2] - d.v[1], 2) + ' pp' }),
        h('span', { text: 'Qwen2.5：K 由 3 增到 5' }), h('b', { text: sgn(X.passk.qwen.v[2] - X.passk.qwen.v[1], 2) + ' pp' }),
        h('span', { text: 'Qwen3：K 由 3 增到 5' }), h('b', { text: sgn(X.passk.qwen3.v[2] - X.passk.qwen3.v[1], 2) + ' pp' })), svg,
        h('p', { class: 'muted', text: '调用次数与期望开销相同时，换用 5 种不同提示比同一提示采样 5 次多覆盖一些题目；常规 6 种为常规 7 种去掉 NoCoT。' })];
    },
    read() { return 'K 从 1 增到 3 时通过率上升明显，从 3 到 5 只再增加 1.2～1.7 个百分点，<b>重复采样的收益很快到顶</b>。失败往往在多次采样中以同一种方式重复出现。'; },
    src: '数据：代码生成实验，193 题 × 31 种提示 × 5 次采样，以题为单位的 95% 区间',
  };

  /* 4 输出 Token 分组箱线图 */
  V.box = {
    no: 4, title: '输出长度分布', sub: 'MATH500 上七种提示的单次回答输出 Token（每箱 200 条回答，描述性）',
    filters() { return [chips('模型', MODELS, activeModels(['qwen', 'qwen3', 'deepseek', 'hy4']), a => set({ models: a })), select('提示', ['NoCoT', 'DefaultCoT', 'BeConcise', 'ChineseCoT', 'WordLimit(10)', 'WordLimit(1)', 'CharLimit(10)'].map(p => [p, p]), ST.sel || 'DefaultCoT', v => set({ sel: v }))]; },
    render(host, W) {
      const P = ['NoCoT', 'DefaultCoT', 'BeConcise', 'ChineseCoT', 'WordLimit(10)', 'WordLimit(1)', 'CharLimit(10)'], ids = activeModels(['qwen', 'qwen3', 'deepseek', 'hy4']);
      const H = chartH(W), m = { l: 62, r: 18, t: 26, b: 46 }, svg = frame(host, W, H);
      const y = lin(0, 850, H - m.b, m.t), gw = (W - m.l - m.r) / P.length;
      yAxis(svg, y, [0, 200, 400, 600, 800], m.l, W - m.r, v => v, '单次回答的输出 Token');
      svg.append(s('line', { x1: m.l, x2: W - m.r, y1: y(800), y2: y(800), stroke: '#a9a5fc', 'stroke-dasharray': '5 4', 'stroke-width': 1.2 }), s('text', { x: W - m.r - 4, y: y(800) - 6, 'text-anchor': 'end', 'font-size': 11, fill: '#a7a6fc', text: '输出上限 800' }));
      P.forEach((p, i) => {
        const gx = m.l + gw * i, isSel = p === (ST.sel || 'DefaultCoT');
        if (isSel) svg.append(s('rect', { x: gx + 2, y: m.t, width: gw - 4, height: H - m.t - m.b, rx: 8, fill: 'rgba(169, 165, 252, 0.088)' }));
        const t = s('text', { class: isSel ? 'lbl-strong' : 'lbl', x: gx + gw / 2, y: H - m.b + 18, 'text-anchor': 'middle', text: p, style: 'cursor:pointer' });
        t.addEventListener('click', () => set({ sel: p })); svg.append(t);
        const bw = Math.min(22, (gw - 16) / ids.length - 4);
        ids.forEach((id, k) => {
          const b = X.box.find(d => d.model === id && d.prompt === p); if (!b) return;
          const cx = gx + gw / 2 + (k - (ids.length - 1) / 2) * (bw + 4), col = M[id].line, c = cell(id, 'math500', p);
          const g = s('g');
          g.append(s('line', { x1: cx, x2: cx, y1: y(b.lo), y2: y(b.q1), stroke: col, 'stroke-width': 1.2 }), s('line', { x1: cx, x2: cx, y1: y(b.q3), y2: y(b.hi), stroke: col, 'stroke-width': 1.2 }),
            s('line', { x1: cx - bw * .3, x2: cx + bw * .3, y1: y(b.hi), y2: y(b.hi), stroke: col }), s('line', { x1: cx - bw * .3, x2: cx + bw * .3, y1: y(b.lo), y2: y(b.lo), stroke: col }),
            s('rect', { x: cx - bw / 2, y: y(b.q3), width: bw, height: Math.max(1.5, y(b.q1) - y(b.q3)), rx: 2, fill: col, 'fill-opacity': .24, stroke: col, 'stroke-width': 1.3 }),
            s('line', { x1: cx - bw / 2, x2: cx + bw / 2, y1: y(b.median), y2: y(b.median), stroke: '#eae8f6', 'stroke-width': 2 }));
          if (c) g.append(s('path', { d: `M${cx} ${y(c.tok) - 4}l4 4l-4 4l-4 -4z`, fill: '#2b1b51', stroke: col, 'stroke-width': 1.5 }));
          g.addEventListener('pointermove', e => showTip(e, `${M[id].name} · ${p}`, [['中位数', fmt(b.median, 0)], ['四分位距', `${fmt(b.q1, 0)}～${fmt(b.q3, 0)}`], ['须线', `${fmt(b.lo, 0)}～${fmt(b.hi, 0)}`], ['平均（◆）', c ? fmt(c.tok, 0) : '—'], ['截断率', c ? pct(c.tr) : '—']], '方块为均值'));
          g.addEventListener('pointerleave', hideTip); svg.append(g);
        });
      });
      curRows = X.box.map(b => ({ 模型: M[b.model].name, 提示: b.prompt, 下须: b.lo, Q1: b.q1, 中位数: b.median, Q3: b.q3, 上须: b.hi }));
      return { svg, legend: h('div', { class: 'chart-legend' }, legendHTML(ids), h('span', { class: 'legend-item', text: '◆ 均值　— 中位数' })) };
    },
    detail() {
      const p = ST.sel || 'DefaultCoT', ids = ['qwen', 'qwen3', 'deepseek', 'hy4'];
      return [h('h4', { text: `${p} · ${PL[p] || ''}` }), h('table', { class: 'ex-table' }, h('thead', {}, h('tr', {}, ['模型', '中位数', '均值', '截断率'].map(t => h('th', { text: t })))),
        h('tbody', {}, ids.map(id => { const b = X.box.find(d => d.model === id && d.prompt === p), c = cell(id, 'math500', p); return h('tr', {}, h('td', {}, h('span', { class: 'swatch-dot', style: `background:${M[id].color};margin-right:6px` }), M[id].short), h('td', { text: fmt(b.median, 0) }), h('td', { text: c ? fmt(c.tok, 0) : '—' }), h('td', { text: c ? pct(c.tr) : '—' })); }))),
        h('p', { class: 'muted', text: '均值明显高于中位数时，说明少数超长回答把平均值拉高；箱体上沿贴住 800 的条件截断较多。' })];
    },
    read() { return '默认分步的上须几乎都触到 800 Token 的输出上限；改用中文作答后分布整体下移；上限收紧到 1 个词或 10 个字母时，<b>除 Qwen2.5-7B 外的三个模型分布反而上移</b>。'; },
    src: '数据：推理与选择实验，MATH500，每箱 200 条回答；须线为 1.5 倍四分位距',
  };

  /* 5 依赖层级 */
  V.deps = {
    no: 5, title: '按依赖层级的通过率', sub: 'CodePromptEval 的六个依赖层级（31 种提示合计，误差线为 95% 区间）',
    filters() { return [seg('指标', [['p1', 'Pass@1'], ['p5', 'Pass@5']], ST.dep, v => set({ dep: v }))]; },
    render(host, W) {
      const L = ['独立函数', '仅依赖标准库', '依赖第三方包', '类内依赖', '文件内依赖', '跨文件工程依赖'], ids = ['deepseek', 'qwen', 'qwen3'];
      const H = chartH(W), m = { l: 58, r: 16, t: 20, b: 58 }, svg = frame(host, W, H), y = lin(0, 80, H - m.b, m.t), gw = (W - m.l - m.r) / L.length;
      yAxis(svg, y, [0, 20, 40, 60, 80], m.l, W - m.r, v => v + '%', ST.dep === 'p5' ? 'Pass@5（%）' : 'Pass@1（%）');
      L.forEach((lv, i) => {
        const gx = m.l + gw * i, bw = (gw - 22) / 3;
        ids.forEach((id, k) => {
          const d = X.codedep.find(r => r.model === id && r.level === lv), v = ST.dep === 'p5' ? d.pass5 : d.pass1, bx = gx + 11 + k * bw;
          const r = s('rect', { x: bx + 1, y: y(v), width: bw - 3, height: y(0) - y(v), rx: 3, fill: M[id].line, 'fill-opacity': .85 });
          r.addEventListener('pointermove', e => showTip(e, `${M[id].name} · ${lv}`, [['题数', d.n], ['Pass@1', pct(d.pass1, 2)], ['95% 区间', `${fmt(d.lo)}～${fmt(d.hi)}`], ['Pass@5', pct(d.pass5, 2)], ['至少解出一次', d.solved + ' 题']]));
          r.addEventListener('pointerleave', hideTip); svg.append(r);
          if (ST.dep === 'p1') svg.append(s('line', { x1: bx + bw / 2, x2: bx + bw / 2, y1: y(d.lo), y2: y(d.hi), stroke: '#eae8f6', 'stroke-opacity': .55, 'stroke-width': 1.2 }));
        });
        svg.append(s('text', { class: 'lbl', x: gx + gw / 2, y: H - m.b + 18, 'text-anchor': 'middle', text: lv }), s('text', { class: 'ax', x: gx + gw / 2, y: H - m.b + 34, 'text-anchor': 'middle', fill: 'var(--ink-3)', 'font-size': 11, text: X.codedep.find(r => r.level === lv).n + ' 题' }));
      });
      curRows = X.codedep.map(r => ({ 模型: M[r.model].name, 层级: r.level, 题数: r.n, 'Pass@1(%)': r.pass1, 下限: r.lo, 上限: r.hi, 'Pass@5(%)': r.pass5, 至少解出: r.solved }));
      return { svg, legend: legendHTML(ids) };
    },
    detail() {
      return [h('h4', { text: '默认分步：独立函数 − 跨文件工程' }), h('div', { class: 'comp' }, ['deepseek', 'qwen', 'qwen3'].map(id => h('div', { class: 'comp-row' }, h('span', { text: M[id].short }), h('div', { class: 'bar' }, h('span', { style: `width:${X.depgap[id] / 60 * 100}%;background:${M[id].line}` })), h('span', { class: 'v', text: fmt(X.depgap[id], 2) + ' pp' })))),
        h('p', { class: 'muted', text: '类内依赖与文件内依赖分别有 51 道与 58 道题，合计超过一半，三个模型在这两层上的 Pass@1 只有 17%～25%，整体通过率主要被它们拉低。' })];
    },
    read() { return '通过率随依赖层级加深而下降：独立函数上 DeepSeek Flash 的 Pass@1 为 58.88%，<b>跨文件工程依赖只有 11.92%</b>，三个模型在 21 道跨文件题中都只解出 4～5 道。'; },
    src: '数据：代码生成实验，193 题按依赖层级分组；以题为单位的 95% 区间',
  };

  /* 6 简洁分步对照 */
  V.concise = {
    no: 6, title: '简洁分步：更少输出，评分多数不降', sub: '17 组 BeConcise 相对 DefaultCoT 的 Token 节省率与同题配对差值',
    filters() { const K = ['数学推理与多选', '开放域多文档问答', '代码生成 (Pass@1)']; const act = ST.kinds || K; return [h('div', { class: 'fl' }, h('span', { text: '任务' }), h('div', { class: 'chip-row' }, K.map(k => h('button', { type: 'button', class: 'chip', 'aria-pressed': String(act.includes(k)), onclick: () => { const a = act.includes(k) ? act.filter(x => x !== k) : act.concat(k); if (a.length) set({ kinds: a }); } }, k.replace(' (Pass@1)', ''))))), h('span', { class: 'note', text: '形状表示任务：● 推理　◆ 问答　■ 代码' })]; },
    render(host, W) {
      const act = ST.kinds || ['数学推理与多选', '开放域多文档问答', '代码生成 (Pass@1)'], pts = X.concise17.filter(d => act.includes(d.task));
      const H = chartH(W), m = { l: 62, r: 24, t: 22, b: 50 }, svg = frame(host, W, H);
      const x = lin(0, 60, m.l, W - m.r), y = lin(-4, 13, H - m.b, m.t);
      svg.append(s('rect', { x: x(0), y: y(13), width: x(60) - x(0), height: y(0) - y(13), fill: 'rgba(111, 197, 161, 0.074)' }), s('text', { x: x(59), y: y(12.2), 'text-anchor': 'end', 'font-size': 11.5, fill: '#6fc5a1', text: '省 Token，评分不降' }));
      yAxis(svg, y, [-4, 0, 4, 8, 12], m.l, W - m.r, v => (v > 0 ? '+' : '') + v, '配对差值 Δ（百分点）');
      xAxis(svg, x, [0, 10, 20, 30, 40, 50, 60], H - m.b, v => v + '%', 'Token 节省率 ρ');
      svg.append(s('line', { x1: m.l, x2: W - m.r, y1: y(0), y2: y(0), stroke: 'rgba(234, 232, 246, 0.414)' }));
      pts.forEach(d => {
        const nd = shape(SHAPES[d.task], x(d.saving), y(d.delta), 6, { fill: M[d.model].line, 'fill-opacity': .9, stroke: '#2b1b51', 'stroke-width': 1.2 });
        nd.addEventListener('pointermove', e => showTip(e, `${M[d.model].name} · ${d.bench}`, [['Token 节省率', pct(d.saving, 2), M[d.model].line], ['配对差值', sgn(d.delta, 2) + ' pp']], d.task));
        nd.addEventListener('pointerleave', hideTip); svg.append(nd);
        if (Math.abs(d.delta) > 4 || d.saving > 50) svg.append(s('text', { x: x(d.saving) + 9, y: y(d.delta) + 4, 'font-size': 11, fill: 'var(--ink-2)', text: `${M[d.model].short} · ${d.bench}` }));
      });
      curRows = pts.map(d => ({ 模型: M[d.model].name, 题库: d.bench, 任务: d.task, '节省率(%)': d.saving, '差值(pp)': d.delta }));
      return { svg, legend: legendHTML(['deepseek', 'hy4', 'qwen', 'qwen3']), pts };
    },
    detail(r) {
      const pts = r.pts, up = pts.filter(d => d.delta >= 0).length;
      return [h('h4', { text: '所选组合' }), h('div', { class: 'big' }, `${up}/${pts.length}`, h('small', { text: '组评分不降' })),
        h('div', { class: 'kv' }, h('span', { text: '节省率范围' }), h('b', { text: `${fmt(Math.min(...pts.map(d => d.saving)))}%～${fmt(Math.max(...pts.map(d => d.saving)))}%` }), h('span', { text: '差值范围' }), h('b', { text: `${sgn(Math.min(...pts.map(d => d.delta)))}～${sgn(Math.max(...pts.map(d => d.delta)))} pp` })),
        h('div', { class: 'mini-list' }, pts.slice().sort((a, b) => b.delta - a.delta).slice(0, 8).map(d => h('div', {}, h('span', { class: 'swatch-dot', style: `background:${M[d.model].color}` }), h('span', { text: `${M[d.model].short} · ${d.bench}` }), h('b', { text: sgn(d.delta) }), h('em', { text: '省 ' + fmt(d.saving, 0) + '%' }))))];
    },
    read() { return '“分步但简洁”只在默认分步后加了半句 “but be concise”。17 组全部节省了 Token，<b>15 组评分不降</b>，下降的两组都不到 1 个百分点；提分最多的组合都在截断较多的 MATH500 上。'; },
    src: '数据：推理与选择（12 组）、多文档问答（2 组）、代码生成（3 组）',
  };

  /* 7 模型对比柱图 */
  V.models = {
    no: 7, title: '模型对比', sub: '同一题库、同一提示下四个模型的准确率与截断率（每格 200 题）',
    filters() { return [seg('题库', TASKS.map(t => [t.id, t.name]), ST.task, v => set({ task: v })), select('提示', ORDER.map(p => [p, `${p}　${PL[p] || ''}`]), ST.prompt, v => set({ prompt: v }))]; },
    render(host, W) {
      const ids = ['qwen', 'qwen3', 'deepseek', 'hy4'], H = chartH(W), m = { l: 60, r: 20, t: 34, b: 50 }, svg = frame(host, W, H);
      const y = lin(0, 100, H - m.b, m.t), gw = (W - m.l - m.r) / 4, bw = Math.min(96, gw * .46);
      yAxis(svg, y, [0, 25, 50, 75, 100], m.l, W - m.r, v => v + '%', '准确率（%）');
      ids.forEach((id, i) => {
        const c = cell(id, ST.task, ST.prompt), b = cell(id, ST.task, 'DefaultCoT'), cx = m.l + gw * i + gw / 2;
        if (!c) return;
        svg.append(s('rect', { x: cx - bw / 2, y: y(c.acc), width: bw, height: y(0) - y(c.acc), rx: 6, fill: M[id].line, 'fill-opacity': .88 }));
        if (b && ST.prompt !== 'DefaultCoT') svg.append(s('line', { x1: cx - bw / 2 - 8, x2: cx + bw / 2 + 8, y1: y(b.acc), y2: y(b.acc), stroke: '#eae8f6', 'stroke-dasharray': '4 3', 'stroke-width': 1.4 }));
        svg.append(s('text', { class: 'lbl-strong', x: cx, y: y(c.acc) - 8, 'text-anchor': 'middle', 'font-size': 14, text: pct(c.acc) }),
          s('text', { class: 'lbl', x: cx, y: H - m.b + 18, 'text-anchor': 'middle', text: M[id].name }),
          s('text', { x: cx, y: H - m.b + 34, 'text-anchor': 'middle', 'font-size': 11, fill: c.tr > 10 ? '#fa9355' : 'var(--ink-3)', text: `截断 ${pct(c.tr)} · ${fmt(c.tok, 0)} Token` }));
        if (b && ST.prompt !== 'DefaultCoT') svg.append(s('text', { x: cx + bw / 2 + 10, y: y(b.acc) + 4, 'font-size': 10.5, fill: 'var(--ink-3)', text: '默认分步' }));
      });
      curRows = ids.map(id => { const c = cell(id, ST.task, ST.prompt); return { 模型: M[id].name, 题库: TN[ST.task], 提示: ST.prompt, '准确率(%)': +c.acc.toFixed(1), 平均Token: +c.tok.toFixed(1), '截断率(%)': +c.tr.toFixed(1) }; });
      return { svg, legend: h('div', { class: 'chart-legend' }, h('span', { class: 'legend-item', text: '虚线：同一模型在默认分步下的准确率' })) };
    },
    detail() {
      const ids = ['qwen', 'qwen3', 'deepseek', 'hy4'];
      return [h('h4', { text: `${ST.prompt} · ${PL[ST.prompt] || ''}` }), h('p', { class: 'muted', text: (PROMPTS.find(p => p.id === ST.prompt) || {}).instruction || '' }),
        h('table', { class: 'ex-table' }, h('thead', {}, h('tr', {}, ['模型', '准确率', '相对默认', '截断'].map(t => h('th', { text: t })))),
          h('tbody', {}, ids.map(id => { const c = cell(id, ST.task, ST.prompt), b = cell(id, ST.task, 'DefaultCoT'); return h('tr', {}, h('td', {}, h('span', { class: 'swatch-dot', style: `background:${M[id].color};margin-right:6px` }), M[id].short), h('td', { text: pct(c.acc) }), h('td', { text: sgn(c.acc - b.acc) }), h('td', { text: pct(c.tr) })); })))];
    },
    read() { const c = MODELS.map(m => cell(m.id, ST.task, ST.prompt)).filter(Boolean); const best = c.reduce((a, b) => (b.acc > a.acc ? b : a)); return `${TN[ST.task]} 上，${ST.prompt} 下准确率最高的是 <b>${M[best.m].name}（${pct(best.acc)}）</b>。切换提示可以看到，同一个提示对四个模型的影响并不一样。`; },
    src: '数据：推理与选择实验，每格 200 题',
  };

  /* 8 预算—准确率分面 */
  function fitLog(pts) {
    const xs = pts.map(p => Math.log(Math.max(p.tok, 1))), ys = pts.map(p => p.acc), n = xs.length, mx = xs.reduce((a, b) => a + b) / n, my = ys.reduce((a, b) => a + b) / n;
    let sxy = 0, sxx = 0, syy = 0; xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; syy += (ys[i] - my) ** 2; });
    const b1 = sxy / sxx, b0 = my - b1 * mx; return { b0, b1, r2: (sxy * sxy) / (sxx * syy) };
  }
  V.facets = {
    no: 8, title: '预算—准确率分面', sub: '每个（模型，题库）一格，每点一种提示；横轴为平均输出 Token（对数刻度），曲线为对数拟合',
    filters() { return [seg('高亮提示族', [['all', '全部'], ['回答组织', '回答组织'], ['作答语言', '作答语言'], ['长度预算', '长度预算'], ['表达格式', '表达格式']], ST.fam || 'all', v => set({ fam: v }))]; },
    render(host, W) {
      const ids = ['qwen', 'qwen3', 'deepseek', 'hy4'], cols = TASKS, pw = (W - 70) / 3, ph = 132, H = 30 + ph * 4 + 44, svg = frame(host, W, H);
      cols.forEach((t, j) => svg.append(s('text', { class: 'lbl-strong', x: 70 + pw * j + pw / 2, y: 16, 'text-anchor': 'middle', text: t.name })));
      const rows = [];
      ids.forEach((id, i) => {
        svg.append(s('text', { x: 14, y: 30 + ph * i + ph / 2, 'font-size': 12, fill: M[id].line, 'font-weight': 600, text: M[id].short }));
        cols.forEach((t, j) => {
          const ox = 70 + pw * j + 8, oy = 30 + ph * i + 6, w = pw - 20, hh = ph - 26;
          const x = logS(1, 800, ox, ox + w), y = lin(0, 100, oy + hh, oy), pts = CELLS.filter(c => c.m === id && c.t === t.id);
          svg.append(s('rect', { x: ox, y: oy, width: w, height: hh, rx: 6, fill: '#25134a', stroke: 'rgba(234, 232, 246, 0.103)' }));
          [25, 50, 75].forEach(v => svg.append(s('line', { class: 'gridl', x1: ox, x2: ox + w, y1: y(v), y2: y(v) })));
          if (i === 3) [1, 10, 100, 800].forEach(v => svg.append(s('text', { x: x(v), y: oy + hh + 14, 'text-anchor': 'middle', 'font-size': 10, fill: 'var(--ink-3)', text: v })));
          if (j === 0) [0, 50, 100].forEach(v => svg.append(s('text', { x: ox - 4, y: y(v) + 3, 'text-anchor': 'end', 'font-size': 9.5, fill: 'var(--ink-3)', text: v })));
          const f = fitLog(pts);
          const xs = pts.map(p => p.tok), lo = Math.max(1, Math.min(...xs)), hi = Math.max(...xs), path = [];
          for (let k = 0; k <= 24; k++) { const tv = Math.exp(Math.log(lo) + (Math.log(hi) - Math.log(lo)) * k / 24); path.push((k ? 'L' : 'M') + x(tv) + ' ' + y(Math.max(0, Math.min(100, f.b0 + f.b1 * Math.log(tv))))); }
          svg.append(s('path', { d: path.join(''), fill: 'none', stroke: M[id].line, 'stroke-width': 1.8, 'stroke-opacity': .85 }));
          pts.forEach(p => { const hl = !ST.fam || ST.fam === 'all' || FAMILY(p.p) === ST.fam; const c = s('circle', { cx: x(p.tok), cy: y(p.acc), r: hl ? 3.2 : 2.2, fill: hl ? M[id].line : 'rgba(234, 232, 246, 0.23)', 'fill-opacity': hl ? .9 : .45 }); c.addEventListener('pointermove', e => showTip(e, `${M[id].name} · ${t.name} · ${p.p}`, [['准确率', pct(p.acc)], ['平均 Token', fmt(p.tok, 1)], ['截断率', pct(p.tr)]])); c.addEventListener('pointerleave', hideTip); svg.append(c); });
          svg.append(s('text', { x: ox + w - 6, y: oy + hh - 8, 'text-anchor': 'end', 'font-size': 10.5, fill: f.r2 > .6 ? '#eae8f6' : 'var(--ink-3)', 'font-weight': f.r2 > .6 ? 600 : 400, text: `R² = ${f.r2.toFixed(2)}` }));
          rows.push({ 模型: M[id].name, 题库: t.name, 截距: +f.b0.toFixed(2), 斜率: +f.b1.toFixed(2), R2: +f.r2.toFixed(3) });
        });
      });
      svg.append(s('text', { class: 'lbl', x: 70 + (W - 70) / 2, y: H - 6, 'text-anchor': 'middle', text: '平均输出 Token（对数刻度）　纵轴：准确率（%）' }));
      curRows = rows; return { svg, legend: null, rows };
    },
    detail(r) {
      return [h('h4', { text: '对数拟合（全部 31 种提示）' }), h('table', { class: 'ex-table' }, h('thead', {}, h('tr', {}, ['模型 · 题库', '斜率', 'R²'].map(t => h('th', { text: t })))),
        h('tbody', {}, r.rows.map(x => h('tr', {}, h('td', { text: `${x.模型.split(' ')[0]} · ${x.题库}` }), h('td', { text: fmt(x.斜率, 2) }), h('td', { text: fmt(x.R2, 2) }))))),
        h('p', { class: 'muted', text: 'R² 为样本内的描述性指标。HY4 preview 在 MATH500 上斜率为负：提示要求的输出越长，越容易在上限处截断。' })];
    },
    read() { return '对数关系在 <b>Qwen2.5-7B</b> 上最清楚（R² 为 0.75～0.91），两个稀疏模型的点聚在高准确率处，拟合线平缓，<b>HY4 preview 在 MATH500 上甚至向下倾斜</b>。'; },
    src: '数据：推理与选择实验，每点 200 题',
  };

  /* 9 平行坐标 */
  V.parallel = {
    no: 9, title: '平行坐标', sub: '每条折线是一个（模型，提示）条件，穿过准确率、平均 Token、截断率与无法解析率四条轴；在轴上拖动可框选范围',
    filters() { return [seg('题库', TASKS.map(t => [t.id, t.name]), ST.task, v => set({ task: v, axes: {} })), chips('模型', MODELS, activeModels(['qwen', 'qwen3', 'deepseek', 'hy4']), a => set({ models: a })), h('button', { type: 'button', class: 'table-toggle', text: '清除轴上框选', onclick: () => set({ axes: {} }) })]; },
    render(host, W) {
      const H = chartH(W), m = { l: 60, r: 60, t: 34, b: 34 }, svg = frame(host, W, H);
      const AX = [{ k: 'acc', n: '准确率（%）', d: [0, 100] }, { k: 'tok', n: '平均输出 Token', d: [1, 800], log: true }, { k: 'tr', n: '截断率（%）', d: [0, 60] }, { k: 'un', n: '无法解析率（%）', d: [0, 30] }];
      const xs = AX.map((a, i) => m.l + (W - m.l - m.r) * i / (AX.length - 1));
      const sc = AX.map(a => (a.log ? logS(a.d[0], a.d[1], H - m.b, m.t) : lin(a.d[0], a.d[1], H - m.b, m.t)));
      const ids = activeModels(['qwen', 'qwen3', 'deepseek', 'hy4']), data = CELLS.filter(c => c.t === ST.task && ids.includes(c.m));
      const inR = c => AX.every((a, i) => { const r = ST.axes[a.k]; if (!r) return true; const v = Math.min(Math.max(c[a.k], a.d[0]), a.d[1]); return v >= r[0] && v <= r[1]; });
      const lines = s('g');
      data.forEach(c => { const on = inR(c); lines.append(s('path', { d: AX.map((a, i) => (i ? 'L' : 'M') + xs[i] + ' ' + sc[i](Math.min(Math.max(c[a.k], a.d[0]), a.d[1]))).join(''), fill: 'none', stroke: on ? M[c.m].line : 'rgba(234, 232, 246, 0.092)', 'stroke-width': on ? 1.4 : 1, 'stroke-opacity': on ? .65 : 1 })); });
      svg.append(lines);
      AX.forEach((a, i) => {
        const g = s('g', { class: 'ax' }), tk = a.log ? [1, 10, 100, 800] : ticks(a.d[0], a.d[1], 4);
        g.append(s('line', { x1: xs[i], x2: xs[i], y1: m.t, y2: H - m.b, stroke: 'rgba(234, 232, 246, 0.322)' }));
        tk.forEach(v => g.append(s('text', { x: xs[i] - 6, y: sc[i](v) + 4, 'text-anchor': 'end', text: v })));
        g.append(s('text', { class: 'lbl-strong', x: xs[i], y: m.t - 14, 'text-anchor': 'middle', text: a.n }));
        const r = ST.axes[a.k];
        if (r) g.append(s('rect', { class: 'brush-rect', x: xs[i] - 9, y: sc[i](r[1]), width: 18, height: sc[i](r[0]) - sc[i](r[1]), rx: 4 }));
        const hit = s('rect', { x: xs[i] - 14, y: m.t, width: 28, height: H - m.t - m.b, fill: 'transparent', style: 'cursor:ns-resize' });
        let st = null, tmp = null;
        const py = e => { const b = svg.getBoundingClientRect(); return (e.clientY - b.top) * W / b.width; };
        hit.addEventListener('pointerdown', e => { st = py(e); tmp = s('rect', { class: 'brush-rect', x: xs[i] - 9, y: st, width: 18, height: 0 }); svg.append(tmp); hit.setPointerCapture(e.pointerId); });
        hit.addEventListener('pointermove', e => { if (st == null) return; const p = py(e); tmp.setAttribute('y', Math.min(st, p)); tmp.setAttribute('height', Math.abs(p - st)); });
        hit.addEventListener('pointerup', e => { if (st == null) return; const p = py(e), a0 = st; st = null; const axes = Object.assign({}, ST.axes); if (Math.abs(p - a0) < 5) delete axes[a.k]; else { const v1 = sc[i].inv(Math.max(a0, p)), v2 = sc[i].inv(Math.min(a0, p)); axes[a.k] = [+v1.toFixed(2), +v2.toFixed(2)]; } set({ axes }); });
        g.append(hit); svg.append(g);
      });
      const sel = data.filter(inR);
      curRows = sel.map(c => ({ 模型: M[c.m].name, 题库: TN[c.t], 提示: c.p, '准确率(%)': +c.acc.toFixed(1), 平均Token: +c.tok.toFixed(1), '截断率(%)': +c.tr.toFixed(1), '无法解析率(%)': +c.un.toFixed(1) }));
      return { svg, legend: legendHTML(ids), sel, data };
    },
    detail(r) {
      const sel = r.sel.slice().sort((a, b) => b.tr - a.tr).slice(0, 9);
      return [h('h4', { text: Object.keys(ST.axes).length ? '轴上框选结果' : '截断率最高的条件' }), h('div', { class: 'big' }, String(r.sel.length), h('small', { text: `/ ${r.data.length} 个条件` })),
        h('div', { class: 'mini-list' }, sel.map(c => h('div', {}, h('span', { class: 'swatch-dot', style: `background:${M[c.m].color}` }), h('span', { text: c.p }), h('b', { text: pct(c.acc, 0) }), h('em', { text: '截断 ' + pct(c.tr, 0) })))),
        h('p', { class: 'muted', text: '平行坐标只用于找出几项指标同时异常的条件，精确比较请回到带区间的图或数据表。' })];
    },
    read() { return '在截断率轴的上段拖动，可以找出<b>截断多、准确率又低</b>的条件；它们的平均 Token 大多贴近 800 的输出上限。'; },
    src: '数据：推理与选择实验，每个条件 200 题；无法解析率不含已截断的回答',
  };

  /* 10 雷达图 */
  V.radar = {
    no: 10, title: '多策略概览雷达图', sub: '六类提示在同一 0～100% 尺度上的平均准确率，只用于概览',
    filters() { return [seg('题库', TASKS.map(t => [t.id, t.name]), ST.task, v => set({ task: v })), chips('模型', MODELS, activeModels(['qwen', 'qwen3', 'deepseek', 'hy4']), a => set({ models: a }))]; },
    render(host, W) {
      const FAM = [['回答组织', p => /^(NoCoT|DefaultCoT|BeConcise|StepLimit)/.test(p)], ['作答语言', p => p.startsWith('Chinese')], ['词数上限', p => p.startsWith('WordLimit')], ['字母上限', p => p.startsWith('CharLimit')], ['Token 上限', p => p.startsWith('TokenLimit')], ['表达格式', p => FAMILY(p) === '表达格式']];
      const H = chartH(W), svg = frame(host, W, H), cx = W / 2, cy = H / 2 + 8, R = Math.min(W, H) * .36, ids = activeModels(['qwen', 'qwen3', 'deepseek', 'hy4']);
      const ang = i => -Math.PI / 2 + i * 2 * Math.PI / FAM.length, P = (i, v) => [cx + Math.cos(ang(i)) * R * v / 100, cy + Math.sin(ang(i)) * R * v / 100];
      [25, 50, 75, 100].forEach(v => { svg.append(s('path', { d: FAM.map((f, i) => (i ? 'L' : 'M') + P(i, v).join(' ')).join('') + 'Z', fill: v === 100 ? 'rgba(169, 165, 252, 0.034)' : 'none', stroke: 'rgba(234, 232, 246, 0.138)' })); svg.append(s('text', { x: cx + 4, y: P(0, v)[1] + 12, 'font-size': 10, fill: 'var(--ink-3)', text: v + '%' })); });
      FAM.forEach((f, i) => { const [x2, y2] = P(i, 100), [lx, ly] = P(i, 116); svg.append(s('line', { x1: cx, y1: cy, x2, y2, stroke: 'rgba(234, 232, 246, 0.161)' }), s('text', { class: 'lbl-strong', x: lx, y: ly + 4, 'text-anchor': 'middle', text: f[0] })); });
      const rows = [];
      ids.forEach(id => {
        const vals = FAM.map(f => { const cs = CELLS.filter(c => c.m === id && c.t === ST.task && f[1](c.p)); return cs.reduce((a, c) => a + c.acc, 0) / cs.length; });
        svg.append(s('path', { d: vals.map((v, i) => (i ? 'L' : 'M') + P(i, v).join(' ')).join('') + 'Z', fill: M[id].line, 'fill-opacity': .1, stroke: M[id].line, 'stroke-width': 2 }));
        vals.forEach((v, i) => { const c = s('circle', { cx: P(i, v)[0], cy: P(i, v)[1], r: 3.6, fill: M[id].line }); c.addEventListener('pointermove', e => showTip(e, `${M[id].name} · ${FAM[i][0]}`, [['平均准确率', pct(v)]])); c.addEventListener('pointerleave', hideTip); svg.append(c); });
        rows.push(Object.assign({ 模型: M[id].name }, Object.fromEntries(FAM.map((f, i) => [f[0], +vals[i].toFixed(1)]))));
      });
      curRows = rows; return { svg, legend: legendHTML(ids), rows };
    },
    detail(r) { const keys = Object.keys(r.rows[0] || {}).slice(1); return [h('h4', { text: `${TN[ST.task]} · 各类提示的平均准确率` }), h('table', { class: 'ex-table' }, h('thead', {}, h('tr', {}, h('th', { text: '提示类别' }), r.rows.map(x => h('th', { text: x.模型.split(' ')[0] })))), h('tbody', {}, keys.map(k => h('tr', {}, h('td', { text: k }), r.rows.map(x => h('td', { text: fmt(x[k]) })))))), h('p', { class: 'muted', text: '雷达图中面积与角度都难以精确比较，结论以带区间的图为准。' })]; },
    read() { return '两个稀疏模型的多边形更饱满，<b>Qwen2.5-7B 在词数、字母上限与表达格式上明显内缩</b>，限长与改写格式的提示让它大幅失分。'; },
    src: '数据：推理与选择实验，每类提示内取各提示准确率的平均',
  };

  /* 11 输出形态与约束 */
  V.behavior = {
    no: 11, title: '输出形态与约束', sub: '各提示族的回答外显形态构成与截断率；点选一行查看该组合的结果',
    filters() { return [h('span', { class: 'note', text: '外显形态由确定性规则标注：显式步骤 / 项目符号 / 无标记多行 / 单行短答' })]; },
    render(host, W) {
      const K = [['steps', '显式步骤'], ['bullets', '项目符号'], ['multiline', '无标记多行'], ['single', '单行短答']], rows = X.style, rowH = 26, m = { l: 138, r: 120, t: 36, b: 12 };
      const H = m.t + rows.length * rowH + m.b, svg = frame(host, W, H), cw = (W - m.l - m.r) / 4, sel = ST.grp || '分步推理';
      K.forEach(([k, n], j) => svg.append(s('text', { class: 'lbl-strong', x: m.l + cw * j + cw / 2, y: m.t - 12, 'text-anchor': 'middle', text: n })));
      svg.append(s('text', { class: 'lbl-strong', x: W - m.r + 60, y: m.t - 12, 'text-anchor': 'middle', text: '截断率' }));
      rows.forEach((r, i) => {
        const yy = m.t + i * rowH, on = r.group === sel;
        const g = s('g', { style: 'cursor:pointer' });
        if (on) g.append(s('rect', { x: 4, y: yy, width: W - 8, height: rowH, rx: 8, fill: 'rgba(169, 165, 252, 0.121)', stroke: 'rgba(169, 165, 252, 0.54)' }));
        g.append(s('text', { class: on ? 'lbl-strong' : 'lbl', x: m.l - 10, y: yy + rowH * .66, 'text-anchor': 'end', text: r.group }));
        K.forEach(([k], j) => { const v = r[k] || 0; g.append(s('rect', { x: m.l + cw * j + 2, y: yy + 3, width: cw - 4, height: rowH - 6, rx: 5, fill: seqFill(v / 100) }), s('text', { x: m.l + cw * j + cw / 2, y: yy + rowH * .66, 'text-anchor': 'middle', 'font-size': 11, fill: seqText(v / 100), text: v >= .5 ? fmt(v, 1) : '·' })); });
        g.append(s('rect', { x: W - m.r + 14, y: yy + 8, width: Math.max(1, r.trunc / 16 * (m.r - 30)), height: rowH - 16, rx: 3, fill: r.trunc > 10 ? '#fb9257' : 'rgba(234, 232, 246, 0.276)' }), s('text', { x: W - m.r + 18 + r.trunc / 16 * (m.r - 30), y: yy + rowH * .66, 'font-size': 11, fill: 'var(--ink-2)', text: fmt(r.trunc) }));
        g.addEventListener('click', () => set({ grp: r.group }));
        svg.append(g);
      });
      curRows = rows.map(r => ({ 提示族: r.group, '显式步骤(%)': r.steps, '项目符号(%)': r.bullets, '无标记多行(%)': r.multiline, '单行短答(%)': r.single, '截断率(%)': r.trunc }));
      return { svg, legend: null };
    },
    detail() {
      const r = X.style.find(x => x.group === (ST.grp || '分步推理'));
      const cols = { steps: '#a9a5fc', bullets: '#b1a2fa', multiline: '#c5bce8', single: '#170238' };
      return [h('h4', { text: r.group }), h('div', { class: 'big' }, pct(r.trunc), h('small', { text: '截断率' })),
        h('div', { style: 'display:flex;height:14px;border-radius:999px;overflow:hidden;margin:4px 0' }, ['steps', 'bullets', 'multiline', 'single'].map(k => h('span', { style: `width:${r[k]}%;background:${cols[k]}` }))),
        h('div', { class: 'kv' }, h('span', { text: '显式步骤' }), h('b', { text: pct(r.steps) }), h('span', { text: '项目符号' }), h('b', { text: pct(r.bullets) }), h('span', { text: '无标记多行' }), h('b', { text: pct(r.multiline) }), h('span', { text: '单行短答' }), h('b', { text: pct(r.single) })),
        h('p', { class: 'muted', text: '限制步骤数的提示最容易让模型写出显式步骤；直接要求分步推理时显式步骤只有约四成，截断率却最高。' })];
    },
    read() { return '分步推理的截断率为 <b>15.3%</b>，简洁分步降到 10.7%，只给答案为 3.5%。外显形态的分布随提示变化很大，<b>只给答案时 61.2% 是单行短答</b>。'; },
    src: '数据：推理与选择实验，74,400 条回答；外显形态由确定性规则标注',
  };

  /* 12 位置矩阵 */
  V.position = {
    no: 12, title: '证据位置矩阵', sub: '19 种常规提示在不同文档数量与证据位置下的末段包含率（每格 200 条回答）',
    filters() { return [seg('模型', [['qwen', 'Qwen2.5 7B'], ['qwen3', 'Qwen3 8B']], ST.fmodel === 'qwen' ? 'qwen' : 'qwen3', v => set({ fmodel: v })), seg('文档数', [['10', '10 篇'], ['20', '20 篇']], ST.docs, v => set({ docs: v }))]; },
    render(host, W) {
      const blocks = [['qwen', '10'], ['qwen', '20'], ['qwen3', '10'], ['qwen3', '20']], rows = X.posheat, rowH = 19, m = { l: 112, r: 10, t: 52, b: 10 };
      const H = m.t + rows.length * rowH + m.b, svg = frame(host, W, H), bw = (W - m.l - m.r) / 4, cw = (bw - 14) / 3;
      const fm = ST.fmodel === 'qwen' ? 'qwen' : 'qwen3', selP = ST.sel && rows.find(r => r.prompt === ST.sel) ? ST.sel : 'NoCoT';
      blocks.forEach(([id, d], b) => {
        const bx = m.l + bw * b, act = id === fm && d === ST.docs;
        if (act) svg.append(s('rect', { x: bx - 4, y: m.t - 44, width: bw - 6, height: H - m.t + 40, rx: 10, fill: 'rgba(169, 165, 252, 0.081)', stroke: 'rgba(169, 165, 252, 0.486)' }));
        svg.append(s('text', { class: act ? 'lbl-strong' : 'lbl', x: bx + (bw - 14) / 2, y: m.t - 26, 'text-anchor': 'middle', text: `${M[id].short} · ${d} 篇` }));
        ['首部', '中部', '尾部'].forEach((t, k) => svg.append(s('text', { x: bx + cw * k + cw / 2, y: m.t - 8, 'text-anchor': 'middle', 'font-size': 10.5, fill: 'var(--ink-3)', text: t })));
        rows.forEach((r, i) => {
          const v = r[id + d], yy = m.t + i * rowH;
          v.forEach((val, k) => {
            const t = (val - 44) / 30, cr = s('rect', { x: bx + cw * k + 1, y: yy + 1, width: cw - 2, height: rowH - 2, rx: 3, fill: seqFill(t), stroke: r.prompt === selP && act ? '#eae8f6' : 'none', 'stroke-width': 1.2, style: 'cursor:pointer' });
            cr.addEventListener('click', () => set({ sel: r.prompt, fmodel: id, docs: d }));
            cr.addEventListener('pointermove', e => showTip(e, `${M[id].name} · ${d} 篇 · ${r.prompt}`, [['首部', v[0] + '%'], ['中部', v[1] + '%'], ['尾部', v[2] + '%']]));
            cr.addEventListener('pointerleave', hideTip);
            svg.append(cr, s('text', { x: bx + cw * k + cw / 2, y: yy + rowH * .7, 'text-anchor': 'middle', 'font-size': 10, fill: seqText(t), 'pointer-events': 'none', text: val }));
          });
          if (b === 0) svg.append(s('text', { class: r.prompt === selP ? 'lbl-strong' : 'lbl', x: m.l - 8, y: yy + rowH * .7, 'text-anchor': 'end', text: r.prompt }));
          if (v[1] < v[0] && v[1] < v[2]) svg.append(s('circle', { cx: bx + bw - 8, cy: yy + rowH / 2, r: 2.6, fill: '#fb9257' }));
        });
      });
      curRows = rows.flatMap(r => blocks.map(([id, d]) => ({ 提示: r.prompt, 模型: M[id].name, 文档数: d, '首部(%)': r[id + d][0], '中部(%)': r[id + d][1], '尾部(%)': r[id + d][2] })));
      return { svg, legend: h('div', { class: 'chart-legend' }, h('span', { class: 'legend-item' }, h('span', { class: 'swatch-dot', style: 'background:#fb9257' }), '中部低于首尾两端的行')) };
    },
    detail() {
      const W = 290, H = 190, m = { l: 30, r: 8, t: 12, b: 30 }, svg = s('svg', { viewBox: `0 0 ${W} ${H}`, width: '100%' }), x = lin(1, 20, m.l, W - m.r), y = lin(45, 75, H - m.b, m.t);
      yAxis(svg, y, [45, 55, 65, 75], m.l, W - m.r, v => v);
      [1, 5, 10, 15, 20].forEach(v => svg.append(s('text', { x: x(v), y: H - m.b + 14, 'text-anchor': 'middle', 'font-size': 10, fill: 'var(--ink-3)', text: v })));
      ['qwen', 'qwen3'].forEach(id => { svg.append(s('path', { d: X.pos9.map((p, i) => (i ? 'L' : 'M') + x(p.pos) + ' ' + y(p[id])).join(''), fill: 'none', stroke: M[id].line, 'stroke-width': 2 })); X.pos9.forEach(p => svg.append(s('circle', { cx: x(p.pos), cy: y(p[id]), r: 2.6, fill: M[id].line }))); });
      svg.append(s('text', { class: 'lbl', x: W / 2, y: H - 4, 'text-anchor': 'middle', text: '证据位置（20 篇，NoCoT）' }));
      const r = X.posheat.find(q => q.prompt === (ST.sel || 'NoCoT')) || X.posheat[0], fm = ST.fmodel === 'qwen' ? 'qwen' : 'qwen3', v = r[fm + ST.docs];
      return [h('h4', { text: `${r.prompt} · ${M[fm].name} · ${ST.docs} 篇` }), h('div', { class: 'kv' }, h('span', { text: '首部' }), h('b', { text: v[0] + '%' }), h('span', { text: '中部' }), h('b', { text: v[1] + '%' }), h('span', { text: '尾部' }), h('b', { text: v[2] + '%' }), h('span', { text: '首部 − 尾部' }), h('b', { text: sgn(v[0] - v[2], 0) + ' pp' })),
        h('h4', { text: '九个位置的精确扫描' }), svg, legendHTML(['qwen', 'qwen3'])];
    },
    read() { return 'Qwen3-8B 在 20 篇文档时几乎每一行都是<b>首部最深、向右变浅</b>；Qwen2.5-7B 的多数行是中部最浅。右侧九个位置的扫描显示，第 1 位上两代模型相差 16.5 个百分点，第 20 位只差 2.5 个百分点。'; },
    src: '数据：多文档问答与证据位置扫描实验；末段包含口径，描述性',
  };

  /* 13 评分分歧流图 */
  V.flow = {
    no: 13, title: '评分分歧流图', sub: '同一批回答在三套嵌套评分口径下的判定：末行精确匹配 ⊂ 末段包含 ⊂ 全文包含',
    filters() { return [seg('模型', [['qwen', 'Qwen2.5 7B'], ['qwen3', 'Qwen3 8B']], ST.fmodel === 'qwen' ? 'qwen' : 'qwen3', v => set({ fmodel: v })), select('提示', [['all', '全部 31 种提示']].concat(ORDER.map(p => [p, p])), ST.fprompt, v => set({ fprompt: v }))]; },
    counts() {
      const id = ST.fmodel === 'qwen' ? 'qwen' : 'qwen3', rows = X.docqa.filter(r => r.model === id && (ST.fprompt === 'all' || r.prompt === ST.fprompt));
      const n = rows.length * 1200, c = k => rows.reduce((a, r) => a + Math.round(r[k] * 12), 0);
      return { id, n, strict: c('strict'), final: c('final'), full: c('full'), first: c('firstline') };
    },
    render(host, W) {
      const C = this.counts(), H = chartH(W), m = { l: 30, r: 30, t: 50, b: 30 }, svg = frame(host, W, H);
      const cols = [['末行精确匹配', C.strict], ['末段包含', C.final], ['全文包含', C.full]], nw = 18, gap = 10, x = i => m.l + (W - m.l - m.r - nw) * i / 2, hh = H - m.t - m.b - gap, k = hh / C.n;
      const node = (i, ok) => ({ x: x(i), y: ok ? m.t : m.t + cols[i][1] * k + gap, h: (ok ? cols[i][1] : C.n - cols[i][1]) * k });
      const band = (a, ay, b, by, hgt, col, op, label) => { const x0 = a.x + nw, x1 = b.x, mx = (x0 + x1) / 2; const p = s('path', { d: `M${x0} ${ay}C${mx} ${ay} ${mx} ${by} ${x1} ${by}L${x1} ${by + hgt}C${mx} ${by + hgt} ${mx} ${ay + hgt} ${x0} ${ay + hgt}Z`, fill: col, 'fill-opacity': op }); if (label) { p.addEventListener('pointermove', e => showTip(e, label[0], [['回答数', int(label[1])], ['占全部回答', pct(label[1] / C.n * 100, 2)]])); p.addEventListener('pointerleave', hideTip); } svg.append(p); };
      for (let i = 0; i < 2; i++) {
        const okA = node(i, true), noA = node(i, false), okB = node(i + 1, true), noB = node(i + 1, false), gain = cols[i + 1][1] - cols[i][1];
        band(okA, okA.y, okB, okB.y, okA.h, '#6fc5a1', .16, [`${cols[i][0]}判对 → ${cols[i + 1][0]}判对`, cols[i][1]]);
        band(noA, noA.y, okB, okB.y + okA.h, gain * k, '#a9a5fc', .55, [`${cols[i][0]}判错 → ${cols[i + 1][0]}判对`, gain]);
        band(noA, noA.y + gain * k, noB, noB.y, noB.h, 'rgba(234, 232, 246, 0.276)', .14, [`两套口径都判错`, C.n - cols[i + 1][1]]);
      }
      cols.forEach(([n, v], i) => {
        const ok = node(i, true), no = node(i, false);
        svg.append(s('rect', { x: ok.x, y: ok.y, width: nw, height: ok.h, rx: 3, fill: '#6fc5a1' }), s('rect', { x: no.x, y: no.y, width: nw, height: no.h, rx: 3, fill: '#6a6485' }));
        const anc = i === 0 ? 'start' : i === 2 ? 'end' : 'middle', tx = i === 0 ? ok.x : i === 2 ? ok.x + nw : ok.x + nw / 2;
        svg.append(s('text', { class: 'lbl-strong', x: tx, y: m.t - 26, 'text-anchor': anc, text: n }), s('text', { x: tx, y: m.t - 10, 'text-anchor': anc, 'font-size': 11.5, fill: '#6fc5a1', 'font-weight': 500, text: `判对 ${int(v)}（${pct(v / C.n * 100)}）` }));
      });
      curRows = [{ 口径: '首行匹配', 判对: C.first, 占比: +(C.first / C.n * 100).toFixed(2) }, { 口径: '末行精确匹配', 判对: C.strict, 占比: +(C.strict / C.n * 100).toFixed(2) }, { 口径: '末段包含', 判对: C.final, 占比: +(C.final / C.n * 100).toFixed(2) }, { 口径: '全文包含', 判对: C.full, 占比: +(C.full / C.n * 100).toFixed(2) }];
      return { svg, legend: h('div', { class: 'chart-legend' }, h('span', { class: 'legend-item' }, h('span', { class: 'swatch-dot', style: 'background:#6fc5a1' }), '判对'), h('span', { class: 'legend-item' }, h('span', { class: 'swatch-dot', style: 'background:#a9a5fc' }), '前一口径判错、后一口径判对'), h('span', { class: 'legend-item' }, h('span', { class: 'swatch-dot', style: 'background:#6a6485' }), '判错')), C };
    },
    detail(r) {
      const C = r.C;
      return [h('h4', { text: `${M[C.id].name} · ${ST.fprompt === 'all' ? '全部 31 种提示' : ST.fprompt}` }), h('div', { class: 'big' }, int(C.full - C.strict), h('small', { text: '条全文已含答案，却被末行精确匹配判错' })),
        h('div', { class: 'kv' }, h('span', { text: '回答数' }), h('b', { text: int(C.n) }), h('span', { text: '首行匹配' }), h('b', { text: pct(C.first / C.n * 100) }), h('span', { text: '末行精确匹配' }), h('b', { text: pct(C.strict / C.n * 100) }), h('span', { text: '末段包含（主指标）' }), h('b', { text: pct(C.final / C.n * 100) }), h('span', { text: '全文包含' }), h('b', { text: pct(C.full / C.n * 100) })),
        h('p', { class: 'muted', text: '三套口径逐级放宽，前一套判对的回答在后一套中一定判对。首行匹配不在这条嵌套链上，只列出比例。计数由各提示的比例换算，与逐条统计相差不超过 2 条。' })];
    },
    read() { return '末行精确匹配会因为多一个句号而判错，全文包含又会把推理中顺带提到的候选算作答对。<b>紫色流带</b>就是两套口径判定不一致的回答，问答任务因此以居中的<b>末段包含</b>为主指标。'; },
    src: '数据：多文档问答实验，每个模型 31 种提示 × 1,200 条回答',
  };

  /* ---------- 探索台的骨架与路由 ---------- */
  const ALL = GROUPS.flatMap(g => g.views);
  const SHORT = { '代码生成': '代码', '数学与选择题': '数学', '文档问答': '文档' };
  const two = n => String(n).padStart(2, '0');
  function renderSide() {
    const g = GROUPS.find(x => x.views.includes(ST.view)) || GROUPS[0];
    $('#ex-groups').replaceChildren(...GROUPS.map(gr => h('button', {
      type: 'button', role: 'tab', 'aria-selected': String(gr === g), tabindex: gr === g ? null : '-1',
      onclick: () => { location.hash = '#explore-' + gr.views[0]; },
    }, gr.name, h('small', { text: `${two(ALL.indexOf(gr.views[0]) + 1)}–${two(ALL.indexOf(gr.views[gr.views.length - 1]) + 1)}` }))));
    $('#ex-views').replaceChildren(h('div', { class: 'segmented', role: 'group', 'aria-label': g.name + '的视图' }, g.views.map(id => h('button', {
      type: 'button', 'aria-pressed': String(id === ST.view), onclick: () => { location.hash = '#explore-' + id; },
    }, h('b', { class: 'vn', text: two(ALL.indexOf(id) + 1) }), V[id].title))));
    $('#ex-no').textContent = two(ALL.indexOf(ST.view) + 1);
    $('#ex-group').textContent = SHORT[g.name] || g.name;
  }
  $$('#zw-explore [data-step]').forEach(b => b.addEventListener('click', () => {
    const k = ALL.indexOf(ST.view), n = ALL[(k + Number(b.dataset.step) + ALL.length) % ALL.length];
    location.hash = '#explore-' + n;
  }));
  function readQuery() {
    const q = new URLSearchParams(location.search);
    const num = k => (q.get(k) || '').split(',').filter(Boolean).map(Number);
    if (q.get('metric')) ST.metric = q.get('metric');
    if (q.get('brush')) { const b = num('brush'); if (b.length === 4) ST.brush = b; }
    if (q.get('models')) ST.models = q.get('models').split(',');
    ['task', 'prompt', 'docs', 'fmodel', 'fprompt', 'heat', 'sel', 'grp', 'fam', 'dep'].forEach(k => { if (q.get(k)) ST[k] = q.get(k); });
    if (q.get('k')) ST.k = +q.get('k');
    if (q.get('axes')) { ST.axes = {}; q.get('axes').split(';').forEach(t => { const [k, lo, hi] = t.split(':'); if (k) ST.axes[k] = [+lo, +hi]; }); }
  }
  function writeQuery() {
    const q = new URLSearchParams();
    if (ST.brush) q.set('brush', ST.brush.join(','));
    if (ST.models) q.set('models', ST.models.join(','));
    ['metric', 'task', 'prompt', 'docs', 'fmodel', 'fprompt', 'heat', 'sel', 'grp', 'fam', 'dep'].forEach(k => { if (ST[k] != null) q.set(k, ST[k]); });
    q.set('k', ST.k);
    const ax = Object.entries(ST.axes || {}).map(([k, r]) => `${k}:${r[0]}:${r[1]}`).join(';'); if (ax) q.set('axes', ax);
    try { history.replaceState(null, '', location.pathname + '?' + q.toString() + location.hash); } catch (e) { /* file:// 下个别浏览器不允许改写 */ }
  }
  function renderExplore() {
    const v = V[ST.view] || V.scatter, host = $('#ex-chart');
    $('#ex-title').textContent = v.title; $('#ex-sub').textContent = v.sub;
    renderSide();
    $('#ex-filters').replaceChildren(...v.filters());
    const W = Math.max(320, Math.floor(host.clientWidth || 800));
    const r = v.render(host, W) || {};
    curSVG = r.svg; curName = 'zhiwei-' + ST.view;
    if (r.legend) host.prepend(r.legend);
    const det = v.detail ? v.detail(r) : null;
    $('#ex-body').classList.toggle('is-wide', !det);
    $('#ex-detail').replaceChildren(...(det || []).filter(Boolean));
    $('#ex-detail').hidden = !det;
    $('#ex-read').replaceChildren(h('span', { class: 'rk', text: '读图' }), h('p', { html: v.read(r) }));
    $('#ex-src').replaceChildren(h('span', { class: 'ex-srcline', text: v.src }), h('span', { class: 'src', text: '框选与筛选写入网址，可直接分享' }));
    writeQuery();
  }
  $('#ex-svg').addEventListener('click', () => exportSVG(curSVG, curName));
  $('#ex-csv').addEventListener('click', () => exportCSV(curRows, curName));
  $('#ex-table').addEventListener('click', () => openTable(`${(V[ST.view] || {}).title}（当前筛选）`, curRows));

  /* =====================================================================
     图册
     ===================================================================== */
  const VOLS = [['all', '全部'], ['method', '数据与方法'], ['reasoning', '数学与选择题'], ['docqa', '文档问答'], ['code', '代码生成'], ['repair', '代码修复']];
  let atVol = 'all', lastAtKey = '';
  function renderAtlas() {
    const q = ($('#at-search').value || '').trim().toLowerCase();
    const key = atVol + '|' + q;
    if (key === lastAtKey && $('#at-grid').childElementCount > 0) return;
    lastAtKey = key;
    const list = ATLAS.filter(a => (atVol === 'all' || a.vol === atVol) && (!q || (`图 ${a.no} ${a.caption}`).toLowerCase().includes(q)));
    $('#at-title').textContent = `${ATLAS.length} 幅统计图，按分卷归档`;
    $('#at-sub').textContent = `当前显示 ${list.length} 幅。图与报告正文中的编号一致，点击放大，或下载图片。`;
    $('#at-tabs').replaceChildren(...VOLS.map(([v, n]) => h('button', { type: 'button', role: 'tab', 'aria-selected': String(v === atVol), tabindex: v === atVol ? null : '-1', onclick: () => { location.hash = v === 'all' ? '#atlas' : '#atlas-' + v; } }, n, h('small', { text: String(v === 'all' ? ATLAS.length : ATLAS.filter(a => a.vol === v).length) }))));
    $('#at-grid').replaceChildren(...list.map(a => h('article', { class: 'panel at-card' },
      h('div', { class: 'at-paper', role: 'button', tabindex: '0', 'aria-label': '放大查看', onclick: () => openLight(a), onkeydown: e => { if (e.key === 'Enter') openLight(a); } }, h('img', { src: a.img, alt: a.caption, loading: 'lazy', decoding: 'async', width: a.w, height: a.h })),
      h('header', { class: 'at-head' }, h('p', { class: 'tag' }, h('b', { text: a.no }), (VOLS.find(v => v[0] === a.vol) || [])[1] || ''), h('a', { class: 'table-toggle', href: a.img, download: `figure-${a.no}.webp`, text: '下载' })),
      h('h3', { text: a.caption.replace(/（[^（）]*(数据|每|描述性)[^（）]*）\s*$/, '') }))));
  }
  function openLight(a) { const L = $('#at-light'); $('img', L).src = a.img; $('img', L).alt = a.caption; $('figcaption', L).textContent = `图 ${a.no}　${a.caption}`; L.classList.add('is-open'); }
  function closeLight() { const L = $('#at-light'); if (L) L.classList.remove('is-open'); }
  $('#at-light').addEventListener('click', closeLight);
  let searchT = 0;
  $('#at-search').addEventListener('input', () => { clearTimeout(searchT); searchT = setTimeout(renderAtlas, 120); });

  /* =====================================================================
     顶栏与路由
     ===================================================================== */
  const views = { explore: $('#zw-explore'), atlas: $('#zw-atlas') };
  function hideGate() {
    const g = $('#gateway');
    if (g && !g.hidden) { g.hidden = true; document.documentElement.classList.remove('zw-gate-open'); }
    const mn = $('#main'); if (mn) mn.inert = false;
  }
  function show(which) {
    if (which) hideGate();
    Object.entries(views).forEach(([k, el]) => el.classList.toggle('is-on', k === which));
    document.body.classList.toggle('ext-on', !!which);
    document.documentElement.classList.toggle('ext-lock', !!which);
    $$('.app-nav a').forEach(a => a.classList.toggle('is-active', a.dataset.v === which));
    if (which) views[which].scrollTop = 0;
  }
  let resizeT = 0;
  addEventListener('resize', () => { clearTimeout(resizeT); resizeT = setTimeout(() => { if (views.explore.classList.contains('is-on')) renderExplore(); }, 160); });
  function route() {
    const hsh = location.hash.slice(1);
    hideTip(); closeRecords();
    if (hsh === 'explore' || hsh.startsWith('explore-')) {
      const v = hsh.slice(8); const next = V[v] ? v : (ST.view || 'scatter');
      if (next !== ST.view) { ST.sel = null; }
      ST.view = next; show('explore'); renderExplore(); return;
    }
    if (hsh === 'atlas' || hsh.startsWith('atlas-')) { const v = hsh.slice(6); atVol = VOLS.some(x => x[0] === v) ? v : 'all'; show('atlas'); renderAtlas(); return; }
    const wasOn = document.body.classList.contains('ext-on');
    show(null);
    if (wasOn && /^s[1-5]$/.test(hsh)) { const t = document.getElementById(hsh); if (t) requestAnimationFrame(() => t.scrollIntoView({ behavior: 'auto' })); }
  }
  /* 点“知微”回到五球入口时，先把探索台或图册收起；入口里选定板块后主站会发出 zhiwei:enter */
  document.addEventListener('click', e => { if (e.target.closest('.brand') && document.body.classList.contains('ext-on')) show(null); }, true);
  document.addEventListener('zhiwei:enter', () => { if (document.body.classList.contains('ext-on')) show(null); });
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#s"]'); if (a && document.body.classList.contains('ext-on') && a.getAttribute('href') === location.hash) { route(); } });
  readQuery();
  addEventListener('hashchange', route);
  route();
})();


/* === 讲解工具：光标高亮、点击波纹与快捷键 ===
   录屏讲解时打开“讲解光标”（快捷键 L），观众能看清鼠标停在哪里、点了什么；
   1–5 跳章节，G 回入口，E 探索台，A 图册，F 全屏，? 显示快捷键卡。 */
(() => {
  'use strict';
  const html = document.documentElement;
  const btn = document.getElementById('pointer-btn');
  const card = document.getElementById('zw-keys');
  const dot = document.createElement('div');
  dot.className = 'zw-pointer'; dot.setAttribute('aria-hidden', 'true');
  document.body.append(dot);
  let on = false;
  try { on = localStorage.getItem('zw-pointer') === '1'; } catch (e) {}
  const sync = () => { html.classList.toggle('zw-pointer-on', on); if (btn) btn.setAttribute('aria-pressed', String(on)); };
  const toggle = () => { on = !on; try { localStorage.setItem('zw-pointer', on ? '1' : '0'); } catch (e) {} sync(); };
  sync();
  if (btn) btn.addEventListener('click', toggle);
  let raf = 0, px = 0, py = 0;
  addEventListener('pointermove', e => {
    if (!on || e.pointerType !== 'mouse') return;
    px = e.clientX; py = e.clientY; dot.classList.add('is-live');
    if (!raf) raf = requestAnimationFrame(() => { raf = 0; dot.style.transform = `translate3d(${px}px, ${py}px, 0)`; });
  }, { passive: true });
  html.addEventListener('mouseleave', () => dot.classList.remove('is-live'));
  addEventListener('pointerdown', e => {
    if (!on || e.pointerType !== 'mouse') return;
    dot.classList.add('is-down');
    const r = document.createElement('div');
    r.className = 'zw-ripple'; r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
    document.body.append(r); setTimeout(() => r.remove(), 680);
  }, { passive: true, capture: true });
  addEventListener('pointerup', () => dot.classList.remove('is-down'), { passive: true });
  const typing = el => el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
  const press = sel => { const el = document.querySelector(sel); if (el) el.click(); };
  addEventListener('keydown', e => {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || typing(e.target)) return;
    if (document.querySelector('dialog[open]') || (window.__zwPrologue && window.__zwPrologue.active)) return;
    const k = e.key;
    if (/^[1-5]$/.test(k)) { e.preventDefault(); press(`.deck-nav a[href="#s${k}"]`); }
    else if (k === 'g' || k === 'G' || k === '0') { e.preventDefault(); press('.brand'); }
    else if (k === 'e' || k === 'E') { e.preventDefault(); press('.app-nav a[data-v="explore"]'); }
    else if (k === 'a' || k === 'A') { e.preventDefault(); press('.app-nav a[data-v="atlas"]'); }
    else if (k === 'l' || k === 'L') { e.preventDefault(); toggle(); }
    else if (k === 'f' || k === 'F') { const pb = document.getElementById('present-btn'); if (pb && !pb.hidden) { e.preventDefault(); pb.click(); } }
    else if (k === '?' && card) { e.preventDefault(); card.hidden = !card.hidden; }
    else if (k === 'Escape' && card && !card.hidden) { card.hidden = true; }
  });
})();

/* === 缓动滚动：章节跳转时先加速后减速，滚轮或按键可随时打断 === */
(() => {
  'use strict';
  let raf = 0;
  const stop = () => { if (raf) { cancelAnimationFrame(raf); raf = 0; } };
  ['wheel', 'touchstart', 'pointerdown'].forEach(t => addEventListener(t, stop, { passive: true }));
  addEventListener('keydown', e => { if (/^(Arrow|Page|Home|End| )/.test(e.key)) stop(); });
  const ease = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  window.zwScrollTo = el => {
    stop();
    const max = document.documentElement.scrollHeight - innerHeight;
    const y0 = scrollY, y1 = Math.max(0, Math.min(max, el.getBoundingClientRect().top + scrollY));
    const dist = Math.abs(y1 - y0);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches || dist < 2) { scrollTo({ top: y1, behavior: 'instant' }); return; }
    const dur = Math.min(1250, 520 + dist * 0.22), t0 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      scrollTo({ top: y0 + (y1 - y0) * ease(k), behavior: 'instant' });
      raf = k < 1 ? requestAnimationFrame(step) : 0;
    };
    raf = requestAnimationFrame(step);
  };
})();
