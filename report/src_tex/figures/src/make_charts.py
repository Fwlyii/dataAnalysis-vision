"""重绘报告正文中的全部统计图（第六轮的朴素版式，紫色为唯一强调色）。

用法：python3 make_charts.py <数据包根目录> <输出目录>
所有数值都直接读自数据包；区间为以题为单位的 Bootstrap 95% 区间（数据包已给出）。
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zwstyle import *

D = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'charts'
ONLY = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
setup()


def rd(p, **kw):
    return pd.read_csv(os.path.join(D, p), **kw)


def want(name):
    return ONLY is None or name in ONLY


prof = rd('reports/prompt_variants/reasoning-all-prompt-profiles.csv')
prof['m'] = prof['model'].map(mk); prof['t'] = prof['task'].map(tk)
fit = rd('reports/story/log-fit-diagnostics.csv'); fit['m'] = fit['model'].map(mk); fit['t'] = fit['task'].map(tk)
KS = [1, 5, 10, 15, 25, 50, 100]

# ================================================================ 5-x 输出 Token 分组箱线图
if want('f-token-box'):
    ar = pd.read_csv(os.path.join(D, 'data/processed/all_records.csv.gz'), usecols=['experiment_id', 'model_id', 'benchmark', 'prompt_id', 'output_tokens'])
    ar = ar[(ar.experiment_id == 'reasoning') & (ar.benchmark.astype(str).str.contains('math'))].copy(); ar['m'] = ar.model_id.map(mk)
    BP = ['NoCoT', 'DefaultCoT', 'BeConcise', 'ChineseCoT', 'WordLimit(10)', 'WordLimit(1)', 'CharLimit(10)']
    fig, a = plt.subplots(figsize=(W, 2.75))
    bw = 0.19
    for i, m in enumerate(M):
        data = [ar[(ar.m == m) & (ar.prompt_id == p)].output_tokens.dropna().values for p in BP]
        pos = np.arange(len(BP)) + (i - 1.5) * bw
        bp = a.boxplot(data, positions=pos, widths=bw * 0.78, whis=1.5, showfliers=False, patch_artist=True, manage_ticks=False,
                       medianprops=dict(color='white' if m in ('qwen', 'qwen3') else BLK, lw=1.0),
                       boxprops=dict(facecolor=MC[m], edgecolor=MC[m], lw=0.6),
                       whiskerprops=dict(color=MC[m], lw=0.7), capprops=dict(color=MC[m], lw=0.7))
        for b in bp['boxes']: b._zw_keep = True
    a.axhline(800, color=ACC, lw=0.8, ls='--', zorder=1)
    a.text(len(BP) - 0.45, 815, '输出上限 800', fontsize=6.8, color=BLK, ha='right', va='bottom')
    a.set_xticks(range(len(BP))); a.set_xticklabels(BP, fontsize=7.3); a.set_xlim(-0.5, len(BP) - 0.5)
    a.set_ylabel('单次回答的输出 Token'); a.set_ylim(0, 900); a.set_yticks([0, 200, 400, 600, 800]); a.grid(axis='x', visible=False)
    legend_top(fig, [Patch(color=MC[m], label=ML[m]) for m in M], handlelength=1.0, handleheight=1.0)
    finish(fig, 'f-token-box', OUT, rbar=False)

# ================================================================ 发现一：预算曲线 + 17 组简洁分步
if want('f-budget-concise'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.85), gridspec_kw=dict(wspace=0.32, width_ratios=[1, 1.02]))
    q = prof[(prof.m == 'qwen') & (prof.t == 'gsm8k')]
    wl = q[q.prompt.isin([f'WordLimit({k})' for k in KS])].copy()
    wl['k'] = wl.prompt.str.extract(r'(\d+)').astype(int); wl = wl.sort_values('k')
    f = fit[(fit.m == 'qwen') & (fit.t == 'gsm8k') & (fit.scope == 'WordLimit')].iloc[0]
    xs = np.geomspace(wl.mean_tokens.min() * 0.85, wl.mean_tokens.max() * 1.15, 60)
    a = ax[0]
    a.plot(xs, f.intercept + f.log_token_slope * np.log(xs), color=ACC, lw=1.0, ls='--', zorder=1)
    a.scatter(wl.mean_tokens, wl.score_pct, s=16, color=BLK, zorder=3)
    OFFK = {1: (-8, 0), 5: (1, -10), 10: (8, 1), 15: (8, -3), 25: (8, -3), 50: (-8, 3), 100: (-9, 3)}
    for _, r in wl.iterrows():
        dx, dy = OFFK[int(r.k)]
        a.annotate(f'{int(r.k)} 词', (r.mean_tokens, r.score_pct), xytext=(dx, dy), textcoords='offset points', fontsize=6.8, color=SUB,
                   ha='left' if dx > 1 else ('right' if dx < 0 else 'center'), va='center')
    for p, mk_, off, ha in [('DefaultCoT', 's', (2, -11), 'center'), ('BeConcise', 'D', (-8, 3), 'right'), ('NoCoT', 'o', (-3, 11), 'center')]:
        r = q[q.prompt == p].iloc[0]
        a.scatter(r.mean_tokens, r.score_pct, s=24, marker=mk_, facecolor='white', edgecolor=ACC if p != 'NoCoT' else G1, lw=1.1, zorder=4)
        a.annotate(p, (r.mean_tokens, r.score_pct), xytext=off, textcoords='offset points', fontsize=7, color=BLK, ha=ha, va='center')
    a.set_xscale('log'); a.set_xlim(0.9, 420); a.set_xticks([1, 3, 10, 30, 100, 300]); a.set_xticklabels(['1', '3', '10', '30', '100', '300'])
    a.set_xlabel('平均输出 Token（对数刻度）'); a.set_ylabel('准确率（%）'); a.set_ylim(0, 104); a.set_yticks([0, 25, 50, 75, 100])
    a.text(0.04, 0.93, f'词数上限的对数拟合  $R^2={f.in_sample_r2:.2f}$', transform=a.transAxes, fontsize=7.2, color=BLK, ha='left')
    ptitle(a, 'a', 'Qwen2.5-7B 在 GSM8K 上的输出预算')

    cc = rd('reports/story/concise-cross-task-points.csv'); cc['m'] = cc['model'].map(mk)
    a = ax[1]
    a.axhspan(0, 14, color=tint(ACC, 0.86), zorder=0, lw=0)._zw_keep = True
    zero_line(a)
    shp = {'Reasoning / MCQA': 'o', 'Document QA': 's', 'Code': '^'}
    for _, r in cc.iterrows():
        a.scatter(r.saving, r.delta, marker=shp.get(r.direction, 'o'), s=25, color=MC[r.m], edgecolor='white', lw=0.4, zorder=3, alpha=0.95)
    a.text(61, 13.2, '省 Token 且准确率不降', ha='right', va='top', fontsize=7.2, color=BLK)
    a.text(61, -2.3, '省 Token，但准确率略降（2 组）', ha='right', va='bottom', fontsize=6.8, color=SUB)
    a.set_xlim(0, 63); a.set_ylim(-3, 14); a.set_xlabel('Token 节省率 $\\hat\\rho$（%）'); a.set_ylabel('配对差值 $\\hat\\Delta$（百分点）')
    ptitle(a, 'b', 'BeConcise 相对 DefaultCoT：17 组', color=PUR)
    h1 = model_patches()
    h2 = [Line2D([], [], color=SUB, marker=v, ls='', markersize=4.2, label=k) for k, v in zip(['推理与选择', '文档问答', '代码生成'], ['o', 's', '^'])]
    legend_bottom(fig, h1 + h2, ncol=7, columnspacing=0.9, handletextpad=0.1)
    finish(fig, 'f-budget-concise', OUT)

# ================================================================ 发现二：中文作答
if want('f-chinese'):
    ch = rd('reports/story/chinese-template-comparison.csv'); ch['m'] = ch['model'].map(mk); ch['t'] = ch['task'].map(tk)
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.75), gridspec_kw=dict(wspace=0.5, width_ratios=[1, 1, 1.02]))
    bw = 0.19
    for k, (col, xl, ttl) in enumerate([('score_difference_pp', '准确率变化（百分点）', '准确率变化'), ('token_saving_pct', 'Token 节省率（%）', '输出压缩')]):
        a = ax[k]
        for i, m in enumerate(M):
            vals = [ch[(ch.m == m) & (ch.t == t)][col].iloc[0] for t in TASKS]
            bars = a.barh(np.arange(3) + (i - 1.5) * bw, vals, height=bw * 0.86, color=MC[m], label=ML[m])
            for b in bars: b._zw_horizontal = True
        zero_line(a, 'x'); a.set_yticks(range(3)); a.set_yticklabels([TASK[t] for t in TASKS]); a.invert_yaxis()
        a.set_xlabel(xl); ptitle(a, 'ab'[k], ttl); a.grid(axis='y', visible=False)
        if k == 0: a.set_xlim(-6.5, 13.5)
        else: a.set_xlim(0, 54)
    a = ax[2]
    for i, m in enumerate(M):
        r = ch[(ch.m == m) & (ch.t == 'math500')].iloc[0]
        a.plot([r.default_truncation_pct, r.chinese_truncation_pct], [i, i], color=G3, lw=2, zorder=1, marker='')
        a.scatter(r.default_truncation_pct, i, color='white', edgecolor=MC[m], s=22, zorder=3, lw=1.0)
        a.scatter(r.chinese_truncation_pct, i, color=MC[m], s=22, zorder=4)
        a.text(max(r.default_truncation_pct, r.chinese_truncation_pct) + 3.4, i, f'{r.default_truncation_pct:.1f} → {r.chinese_truncation_pct:.1f}', va='center', fontsize=6.6, color=SUB)
    a.set_yticks(range(4)); a.set_yticklabels([ML[m] for m in M]); a.invert_yaxis(); a.set_xlim(-2, 50); a.set_ylim(3.6, -0.6)
    a.set_xlabel('MATH500 截断率（%）'); ptitle(a, 'c', '截断：英文 → 中文'); a.grid(axis='y', visible=False)
    hs = [Patch(color=MC[m], label=ML[m]) for m in M] + [Line2D([], [], marker='o', mfc='white', mec=SUB, mew=1.4, ls='', label='英文作答'), Line2D([], [], marker='o', color=SUB, ls='', label='中文作答')]
    legend_bottom(fig, hs, ncol=6, columnspacing=1.0, handlelength=1.0)
    finish(fig, 'f-chinese', OUT)


# ================================================================ 对数拟合 R²（圆角色块）
def tiles(a, mat, cmap, vmin, vmax, fmt='{:.2f}', fs=7.6, size=0.9, thresh=0.58, r=3.2, skip_zero=False, text=True):
    """圆角色块热力图：行列均为类别，mat[i, j] 对应第 i 行第 j 列。"""
    nr, nc = mat.shape
    for i in range(nr):
        for j in range(nc):
            v = mat[i, j]
            if np.isnan(v): continue
            t = (v - vmin) / (vmax - vmin) if vmax > vmin else 0
            col = cmap(float(min(1.0, max(0.0, t))))
            b = a.bar(j, size, bottom=i - size / 2, width=size, color=col)[0]
            b._zw_round = 'all'; b._zw_r = r
            if text and not (skip_zero and v == 0):
                a.text(j, i, fmt(v) if callable(fmt) else fmt.format(v), ha='center', va='center', fontsize=fs, color='white' if t > thresh else INK)
    a.set_xlim(-0.5, nc - 0.5); a.set_ylim(nr - 0.5, -0.5); a.grid(False)
    a._zw_nocard = True


if want('f-budget-r2'):
    fig, a = plt.subplots(figsize=(W * 0.47, 2.0))
    mat = np.array([[fit[(fit.m == m) & (fit.t == t) & (fit.scope == 'WordLimit')].in_sample_r2.iloc[0] for t in TASKS] for m in M])
    tiles(a, mat, SEQ, 0, 1, size=0.92)
    a.set_xticks(range(3)); a.set_xticklabels([TASK[t] for t in TASKS]); a.set_yticks(range(4)); a.set_yticklabels([ML[m] for m in M]); a.xaxis.tick_top()
    a.tick_params(axis='both', pad=3)
    finish(fig, 'f-budget-r2', OUT, card=False)

# ================================================================ 发现三：词数上限反弹
if want('f-word-rebound'):
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.5), gridspec_kw=dict(wspace=0.3))
    for j, (a, t) in enumerate(zip(ax, TASKS)):
        a.axvspan(0.8, 10, color=ACC4, lw=0, zorder=0)
        for m in M:
            s = prof[(prof.m == m) & (prof.t == t) & prof.prompt.str.startswith('WordLimit')].copy()
            s['k'] = s.prompt.str.extract(r'(\d+)').astype(int); s = s.sort_values('k')
            a.plot(s.k, s.mean_tokens, **MS(m), label=ML[m], zorder=3)
        a.set_xscale('log'); a.set_xticks([1, 5, 10, 25, 50, 100]); a.set_xticklabels(['1', '5', '10', '25', '50', '100'], fontsize=7.2); a.minorticks_off(); a.set_xlim(0.8, 125)
        a.set_ylim(bottom=0); ptitle(a, 'abc'[j], TASK[t])
        if j == 1: a.set_xlabel('提示中的词数上限（对数刻度）')
    ax[0].set_ylabel('平均输出 Token')
    legend_bottom(fig, model_handles(line=True))
    finish(fig, 'f-word-rebound', OUT)

# ================================================================ 发现三：字母上限反弹倍数 + Token 上限遵从
tc = rd('reports/baseline/reasoning_token_instruction_compliance.csv'); tc['m'] = tc['model_id'].map(mk); tc['t'] = tc['benchmark'].map(tk)
if want('f-limit-ratio-compliance'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 3.0), gridspec_kw=dict(wspace=0.62, width_ratios=[1.12, 1]))
    rows = []
    for m in M:
        for t in TASKS:
            s = prof[(prof.m == m) & (prof.t == t)].set_index('prompt')
            rows.append((m, t, s.loc['CharLimit(10)', 'mean_tokens'] / s.loc['CharLimit(100)', 'mean_tokens']))
    rows.sort(key=lambda x: x[2])
    a = ax[0]
    a.barh(range(len(rows)), [v for _, _, v in rows], color=[ACC if v > 1 else G3 for _, _, v in rows], height=0.62)
    for i, (m, t, v) in enumerate(rows):
        a.text(v + 0.1, i, f'{v:.1f}×', va='center', ha='left', fontsize=6.6, color=G1)
    zero_line(a, 'x', 1, color=BLK, lw=0.8, ls='--')
    a.set_yticks(range(len(rows))); a.set_yticklabels([f'{ML[m]} · {TASK[t]}' for m, t, _ in rows], fontsize=6.9)
    a.set_xlabel('反弹倍数 $\\kappa$（> 1 表示输出反而变长）'); ptitle(a, 'a', '字母上限 100 → 10'); a.grid(axis='y', visible=False); a.set_xlim(0, 7.8); a.set_ylim(-0.7, len(rows) - 0.3)
    a = ax[1]
    lim = np.array([7, 700]); a.plot(lim, lim, color=G2, lw=0.8, ls='-', zorder=1, marker='')
    for m in M:
        s = tc[(tc.m == m) & (tc.t == 'math500')].sort_values('requested_tokens')
        a.plot(s.requested_tokens, s.mean_output_tokens, **MS(m), label=ML[m], zorder=3)
    a.text(11, 560, '参考线以上：超出名义上限', fontsize=6.8, color=G1, va='top'); a.text(260, 150, '$y=L$', fontsize=7.2, color=G1)
    a.set_xscale('log'); a.set_yscale('log'); a.set_xticks([10, 50, 100, 500]); a.set_xticklabels(['10', '50', '100', '500']); a.minorticks_off()
    a.set_yticks([10, 30, 100, 300]); a.set_yticklabels(['10', '30', '100', '300']); a.set_xlim(7, 700); a.set_ylim(7, 700)
    a.set_xlabel('名义 Token 上限 $L$'); a.set_ylabel('实测平均输出 Token'); ptitle(a, 'b', 'MATH500 上的 TokenLimit')
    legend_bottom(fig, model_handles(line=True))
    finish(fig, 'f-limit-ratio-compliance', OUT)

# ================================================================ 代码生成：失败类型
CAT = {'assertion_failure': '断言失败', 'attribute_error': '属性错误', 'extraction_error': '代码提取失败', 'type_error': '类型错误',
       'key_error': '键错误', 'name_error': '名称错误', 'value_error': '值错误', 'timeout': '超时', 'syntax_error': '语法错误',
       'runtime_error': '运行时错误', 'dependency_error': '依赖错误', 'index_error': '索引错误', 'file_error': '文件错误', 'resource_error': '资源错误'}
CM3 = ['deepseek', 'qwen', 'qwen3']
er = rd('data/raw/code_generation/source_scores/error_summary.csv'); er['m'] = er['model'].map(mk)
if want('f-code-errors'):
    top = er.groupby('error_category').error_count.sum().sort_values(ascending=False).index[:8]
    fig, a = plt.subplots(figsize=(W * 0.54, 2.9)); bw = 0.26
    for i, m in enumerate(CM3):
        v = [er[(er.m == m) & (er.error_category == c)].rate_of_evaluated.sum() * 100 for c in top]
        a.barh(np.arange(8) + (i - 1) * bw, v, height=bw * 0.88, color=MC[m], label=ML[m])
    a.set_yticks(range(8)); a.set_yticklabels([CAT.get(c, c) for c in top]); a.invert_yaxis(); a.grid(axis='y', visible=False)
    a.set_xlabel('占可评回答的比例（%）'); a.set_xlim(0, 40)
    a.legend(handles=[Patch(color=MC[m], label=ML[m]) for m in CM3], loc='lower right', handlelength=1.0)
    finish(fig, 'f-code-errors', OUT)

# ================================================================ 发现四：文档数量 × 位置
gpos = rd('reports/prompt_variants/document_qa-model-gain-by-position.csv')
if want('f-doccount'):
    gp = gpos[(gpos.scope == 'main19') & (gpos.metric == 'final_contains')]
    fig, ax = plt.subplots(1, 2, figsize=(W * 0.86, 2.55), sharey=True, gridspec_kw=dict(wspace=0.14))
    for a, n in zip(ax, [10, 20]):
        r = gp[gp.documents.astype(str) == str(n)].iloc[0]
        yq = [r['qwen_front_pct'], r['qwen_middle_pct'], r['qwen_back_pct']]; y3 = [r['qwen3_front_pct'], r['qwen3_middle_pct'], r['qwen3_back_pct']]
        a.fill_between([0, 1, 2], yq, y3, color=ACC4, lw=0, zorder=1)
        for m, ys, dy in [('qwen', yq, -11), ('qwen3', y3, 7)]:
            a.plot([0, 1, 2], ys, **MS(m), label=ML[m], zorder=3, markersize=4.2)
            for x, y in zip([0, 1, 2], ys): a.annotate(f'{y:.1f}', (x, y), xytext=(0, dy), textcoords='offset points', ha='center', fontsize=6.6, color=MC[m])
        for x in range(3):
            a.annotate(f'{y3[x] - yq[x]:+.1f}', (x + 0.13, (y3[x] + yq[x]) / 2), fontsize=6.6, color=SUB, va='center', ha='left')
        a.set_xticks([0, 1, 2]); a.set_xticklabels(['首部', '中部', '尾部']); a.set_xlim(-0.4, 2.55); ptitle(a, 'ab'[n == 20], f'{n} 篇文档')
        a.set_xlabel('含答案文档的位置')
    ax[0].set_ylabel('末段包含率（%）'); ax[0].set_ylim(50, 71)
    hs = model_handles(['qwen', 'qwen3'], line=True) + [Patch(color=ACC4, label='两代模型的差距（百分点）')]
    legend_bottom(fig, hs)
    finish(fig, 'f-doccount', OUT)

# ================================================================ 发现四：九个位置 + 差距
if want('f-docpos'):
    ps = rd('reports/document_positions/position-summary.csv'); ps = ps[ps.metric == 'final_contains'].copy(); ps['m'] = ps['model'].map(mk)
    pc = rd('reports/document_positions/paired-model-position-contrasts.csv'); pc = pc[pc.comparison.str.startswith('model_gain_at_position') & (pc.metric == 'final_contains')].copy()
    pc['k'] = pc.comparison.str.extract(r'(\d+)$').astype(int); pc = pc.sort_values('k')
    fig, ax = plt.subplots(2, 1, figsize=(W * 0.86, 4.1), sharex=True, gridspec_kw=dict(height_ratios=[1.35, 1], hspace=0.34))
    a = ax[0]
    for m in ['qwen', 'qwen3']:
        s = ps[ps.m == m].sort_values('position')
        a.fill_between(s.position, s.ci_low * 100, s.ci_high * 100, color=tint(MC[m], 0.82), lw=0, zorder=1, alpha=0.6)
        a.plot(s.position, s.rate * 100, **MS(m), label=ML[m], zorder=3, markersize=4.2)
    a.set_ylabel('命中率（%）'); a.set_ylim(40, 82); ptitle(a, 'a', '两个模型在 9 个位置的命中率（色带为 95% 区间）')
    a.legend(handles=model_handles(['qwen', 'qwen3'], line=True), loc='upper right', ncol=2)
    a = ax[1]
    a.axvspan(0.3, 5.6, color=ACC4, lw=0, zorder=0)
    a.axvspan(14.4, 20.7, color='#F2F2F2', lw=0, zorder=0)
    zero_line(a)
    errbar(a, pc.k, pc.difference_pp, pc.ci_low_pp, pc.ci_high_pp, ACC, lw=0.7)
    a.plot(pc.k, pc.difference_pp, color=ACC, lw=1.1, marker='s', markersize=3.8, zorder=3)
    for _, r in pc.iterrows():
        if r.k in (1, 20): a.annotate(f'{r.difference_pp:+.1f}', (r.k, r.ci_high_pp), xytext=(0, 3), textcoords='offset points', ha='center', fontsize=6.6, color=BLK)
    a.text(3, -9.2, '前段：第 1、3、5 位', ha='center', fontsize=6.8, color=BLK); a.text(17.6, -9.2, '后段：第 15、18、20 位', ha='center', fontsize=6.8, color=BLK)
    a.set_ylabel('$\\delta(k)$（百分点）'); a.set_ylim(-12, 28); a.set_xlabel('含答案文档的位置 $k$（共 20 篇）'); ptitle(a, 'b', '两代模型的差距 $\\delta(k)$ 及 95% 区间')
    a.set_xticks(sorted(pc.k)); a.set_xlim(0.3, 20.7)
    finish(fig, 'f-docpos', OUT)


# ================================================================ 发现五（上）：不给反馈时的代码生成
if want('f-codegen'):
    pk = rd('data/raw/code_generation/source_scores/pass_at_k.csv'); pk = pk[pk.prompt_id == 'ALL'].copy(); pk['m'] = pk['model'].map(mk)
    dv = rd('reports/prompt_variants/code-prompt-diversity.csv'); dv['m'] = dv['model'].map(mk)
    dp = rd('reports/prompt_variants/code-dependency-contrasts.csv'); dp['m'] = dp['model'].map(mk)
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.6), gridspec_kw=dict(wspace=0.52, width_ratios=[1, 1.15, 1.0]))
    a = ax[0]
    for m in CM3:
        s = pk[pk.m == m].sort_values('k')
        errbar(a, s.k, s.pass_at_k * 100, s.pass_at_k_ci95_low * 100, s.pass_at_k_ci95_high * 100, MC[m], lw=0.6)
        a.plot(s.k, s.pass_at_k * 100, **MS(m), label=ML[m], zorder=3)
        a.annotate(f'{s.pass_at_k.iloc[-1] * 100:.1f}', (5, s.pass_at_k.iloc[-1] * 100), xytext=(6, 0), textcoords='offset points', fontsize=6.6, color=BLK, va='center')
    a.set_xticks([1, 3, 5]); a.set_xlim(0.5, 6.1); a.set_xlabel('同一提示的采样次数 $K$'); a.set_ylabel('Pass@$K$（%）'); ptitle(a, 'a', '重复采样')
    a = ax[1]; sc = ['all31', 'regular7', 'regular6_without_NoCoT']; scl = ['全部\n31 种', '常规\n7 种', '常规 6 种\n（去 NoCoT）']; bw = 0.26
    for i, m in enumerate(CM3):
        s = dv[dv.m == m].set_index('scope').loc[sc]
        a.bar(np.arange(3) + (i - 1) * bw, s.difference_pp, width=bw * 0.86, color=MC[m])
        errbar(a, np.arange(3) + (i - 1) * bw, s.difference_pp, s.ci_low_pp, s.ci_high_pp, G1, lw=0.6, zorder=4)
    a.set_xticks(range(3)); a.set_xticklabels(scl, fontsize=7.2); a.set_ylabel('覆盖率增益（百分点）'); ptitle(a, 'b', '换用 5 种不同提示'); a.grid(axis='x', visible=False); a.set_ylim(0, None)
    a = ax[2]; s = dp[dp.scope == 'DefaultCoT'].set_index('m').loc[CM3]
    a.bar(range(3), s.self_contained_minus_project_pp, color=[MC[m] for m in CM3], width=0.58)
    errbar(a, range(3), s.self_contained_minus_project_pp, s.ci_low_pp, s.ci_high_pp, G1, lw=0.6, zorder=4)
    a.set_xticks(range(3)); a.set_xticklabels(['Deep\nSeek', 'Qwen\n2.5', 'Qwen\n3'], fontsize=6.8, linespacing=1.0); a.set_ylabel('Pass@1 差距（百分点）'); ptitle(a, 'c', '独立函数 − 工程依赖'); a.grid(axis='x', visible=False); a.set_ylim(0, None)
    legend_bottom(fig, model_handles(CM3, line=True))
    finish(fig, 'f-codegen', OUT)

# ================================================================ 代码修复：读取结果
RDIR = 'reports/code_repair_extension/code-repair-extension-free-full-20261105-3rep-v2'
R = json.load(open(os.path.join(D, RDIR, 'results.json')))
RM = ['Qwen/Qwen2.5-7B-Instruct', 'Qwen/Qwen3-8B']
sc_ = pd.DataFrame(R['strong_curves']); pc_ = pd.DataFrame(R['public_curves']); sm_ = pd.DataFrame(R['summary']); ct_ = pd.DataFrame(R['contrasts'])


def arm_handles(**kw):
    return [Line2D([], [], color=AC[x], ls=ALS[x], marker=AMK[x], label=AL[x], **kw) for x in ARMS]


if want('f-repair-traj'):
    fig, ax = plt.subplots(2, 2, figsize=(W, 4.3), sharex=True, sharey=True, gridspec_kw=dict(hspace=0.26, wspace=0.1))
    for i, (df, lab) in enumerate([(sc_, '强保留测试通过率（%）'), (pc_, '公开测试通过率（%）')]):
        for j, mm in enumerate(RM):
            a = ax[i, j]
            for arm in ARMS:
                s = df[(df.model == mm) & (df.arm == arm)].sort_values('round')
                a.plot(s['round'], s.rate * 100, color=AC[arm], ls=ALS[arm], marker=AMK[arm], markersize=3.8, lw=1.9 if arm == 'counterexample' else 1.5, zorder=3 + ARMS.index(arm))
            a.set_ylim(72, 95); a.set_xlim(-0.25, 4.25)
            ptitle(a, 'abcd'[2 * i + j], f'{ML[mk(mm)]} · {"强保留测试" if i == 0 else "公开测试"}')
            if j == 0: a.set_ylabel(lab)
            if i == 1: a.set_xlabel('修改轮次 $r$（第 0 轮为共享初稿）')
            a.set_xticks(range(5))
    legend_bottom(fig, arm_handles(), ncol=6, columnspacing=1.0, handlelength=2.0)
    finish(fig, 'f-repair-traj', OUT)

if want('f-repair-mech'):
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.95), gridspec_kw=dict(wspace=0.16, width_ratios=[1, 0.8, 1.25]))
    bw = 0.36; y = np.arange(6)
    for k, (num, den, ttl, xl) in enumerate([('repaired', 'initial_failures', '修复率 $R^{+}$', '修好的错误初稿（%）'), ('regressed', 'initial_correct', '回退率 $R^{-}$', '改坏的正确初稿（%）')]):
        a = ax[k]
        for i, mm in enumerate(RM):
            s = sm_[sm_.model == mm].set_index('arm').loc[ARMS]
            v = s[num] / s[den] * 100
            a.barh(y + (i - 0.5) * bw, v, height=bw * 0.86, color=MC[mk(mm)], label=ML[mk(mm)])
            for yy, vv, nn, dd in zip(y + (i - 0.5) * bw, v, s[num], s[den]):
                a.text(vv + (1.0 if k == 0 else 0.12), yy, f'{int(nn)}/{int(dd)}', va='center', fontsize=6.0, color=SUB)
        a.set_yticks(y); a.set_yticklabels([AL[x] for x in ARMS] if k == 0 else []); a.invert_yaxis(); a.grid(axis='y', visible=False)
        a.set_xlabel(xl); ptitle(a, 'ab'[k], ttl); a.set_xlim(0, 56 if k == 0 else 5.2)
    a = ax[2]
    pos = a.get_position(); a.set_position([pos.x0 + 0.075, pos.y0, pos.width - 0.075, pos.height])
    for mm in RM:
        cs, rs = [], []
        for arm in ARMS:
            cs.append(sm_[(sm_.model == mm) & (sm_.arm == arm)].mean_chain_total_tokens.iloc[0])
            rs.append(sc_[(sc_.model == mm) & (sc_.arm == arm) & (sc_['round'] == 4)].rate.iloc[0] * 100)
        a.scatter(cs, rs, s=22, marker=MK[mk(mm)], color=MC[mk(mm)], zorder=3)
        if 'Qwen3' in mm:
            OFF = {'resample': (5, -2, 'left'), 'self_review': (5, -3, 'left'), 'pass_fail': (-5, 2, 'right'), 'diagnostic': (-5, 1, 'right'), 'counterexample': (-5, 2, 'right'), 'multi_counterexample': (5, -2, 'left')}
            for arm, c, r in zip(ARMS, cs, rs):
                dx, dy, ha = OFF[arm]
                a.annotate(AL[arm], (c, r), xytext=(dx, dy), textcoords='offset points', fontsize=6.2, color=BLK, ha=ha)
    a.set_xlabel('累计 Token 开销 $C_f$（输入 + 输出）'); a.set_ylabel('终稿强保留通过率（%）'); ptitle(a, 'c', '开销与质量'); a.set_xlim(1200, 7600); a.set_ylim(75.5, 87)
    hs = [Line2D([], [], marker='o', color=MC['qwen'], ls='', markersize=5, label=ML['qwen']), Line2D([], [], marker='s', color=MC['qwen3'], ls='', markersize=5, label=ML['qwen3'])]
    legend_bottom(fig, hs)
    finish(fig, 'f-repair-mech', OUT)

# ================================================================ 错误恢复路径（冲积图）
tr = rd(RDIR + '/error-transitions.csv', encoding='utf-8-sig')
ST = ['pass', 'output_mismatch', 'runtime', 'timeout', 'load', 'syntax']
STL = {'pass': '通过', 'output_mismatch': '输出不匹配', 'runtime': '运行异常', 'timeout': '超时', 'load': '加载失败', 'syntax': '语法错误'}
STC = {'pass': ACC, 'output_mismatch': G1, 'runtime': G2, 'timeout': G2, 'load': G3, 'syntax': G3}


def flow_panel(a, model, arm):
    t = tr[(tr.model == model) & (tr.arm == arm)]
    rounds = sorted(int(x) for x in t['round'].unique()); gap = 16; nodew = 0.11
    sizes = {}
    t1 = t[t['round'] == rounds[0]]
    sizes[0] = {s: t1[t1['from'] == s]['count'].sum() for s in ST}
    for r in rounds: sizes[r] = {s: t[(t['round'] == r) & (t['to'] == s)]['count'].sum() for s in ST}
    ypos = {}
    for r, sz in sizes.items():
        y0 = 0; ypos[r] = {}
        for s in ST:
            ypos[r][s] = (y0, y0 + sz[s]); y0 += sz[s] + (gap if sz[s] > 0 else 0)
    for r in rounds:
        tt = t[t['round'] == r]; out_off = {s: ypos[r - 1][s][0] for s in ST}; in_off = {s: ypos[r][s][0] for s in ST}
        for fs_ in ST:
            for ts in ST:
                c = tt[(tt['from'] == fs_) & (tt['to'] == ts)]['count'].sum()
                if c == 0: continue
                y1a, y1b = out_off[fs_], out_off[fs_] + c; y2a, y2b = in_off[ts], in_off[ts] + c
                out_off[fs_] += c; in_off[ts] += c
                x1, x2 = r - 1 + nodew / 2, r - nodew / 2; xm = (x1 + x2) / 2
                verts = [(x1, y1a), (xm, y1a), (xm, y2a), (x2, y2a), (x2, y2b), (xm, y2b), (xm, y1b), (x1, y1b), (x1, y1a)]
                codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
                if fs_ != 'pass' and ts == 'pass': col, al = ACC, 0.8
                elif fs_ == 'pass' and ts != 'pass': col, al = BLK, 0.85
                elif fs_ == 'pass': col, al = ACC3, 0.5
                else: col, al = G3, 0.55
                a.add_patch(PathPatch(Path(verts, codes), facecolor=col, edgecolor='none', alpha=al, zorder=2 if col in (ACC, BLK) else 1))
    for r, yp in ypos.items():
        for s in ST:
            y0, y1 = yp[s]
            if y1 > y0:
                b = a.bar(r, y1 - y0, bottom=y0, width=nodew, color=STC[s], zorder=3)[0]; b._zw_round = 'all'; b._zw_r = 1.6
    for s in ST:
        y0, y1 = ypos[0][s]
        if y1 - y0 >= 8: a.text(-0.1, (y0 + y1) / 2, f'{STL[s]} {int(y1 - y0)}', ha='right', va='center', fontsize=6.8, color=INK)
        y0, y1 = ypos[max(rounds)][s]
        if y1 - y0 >= 8: a.text(max(rounds) + 0.1, (y0 + y1) / 2, f'{int(y1 - y0)}', ha='left', va='center', fontsize=6.8, color=INK, fontweight='bold')
    a.set_xlim(-1.08, max(rounds) + 0.42); a.set_ylim(max(yp[s][1] for yp in ypos.values() for s in ST) + 6, -6)
    a.set_xticks(range(0, max(rounds) + 1)); a.set_xticklabels([f'第 {r} 轮' for r in range(0, max(rounds) + 1)], fontsize=7.2)
    a.set_yticks([]); a.grid(False)


if want('f-repair-flow'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 3.25), gridspec_kw=dict(wspace=0.1))
    flow_panel(ax[0], 'Qwen/Qwen3-8B', 'self_review'); ptitle(ax[0], 'a', 'Qwen3-8B · 自行检查')
    flow_panel(ax[1], 'Qwen/Qwen3-8B', 'counterexample'); ptitle(ax[1], 'b', 'Qwen3-8B · 单个失败反例')
    hs = [Patch(color=ACC, alpha=0.8, label='失败 → 通过（修复）'), Patch(color=BLK, alpha=0.85, label='通过 → 失败（回退）'), Patch(color=ACC3, alpha=0.5, label='保持通过'), Patch(color=G3, alpha=0.55, label='保持失败或换一种失败')]
    legend_bottom(fig, hs, handlelength=1.2)
    finish(fig, 'f-repair-flow', OUT)

# ================================================================ 多文档问答：评分规则敏感性
if want('f-docqa-metric'):
    dc = rd('reports/baseline/document_qa_paired_contrasts.csv')
    dc = dc[(dc.scope == 'paired_prompts') & (dc['first'] == 'DefaultCoT') & (dc['second'] == 'NoCoT')]
    ME = ['paper_firstline', 'strict_final_em', 'final_contains', 'full_response_contains']; MEL = ['首行匹配', '末行精确匹配', '末段包含（主指标）', '全文包含']
    ds = rd('reports/baseline/document_qa_prompt_summary.csv'); ds = ds[ds.model_id.str.contains('Qwen3')].set_index('prompt_id')
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.75), gridspec_kw=dict(wspace=0.5, width_ratios=[1, 1.2]))
    a = ax[0]
    a.axhspan(1.5, 2.5, color=ACC4, lw=0, zorder=0)
    for mm, off in [('Qwen/Qwen2.5-7B-Instruct', -0.14), ('Qwen/Qwen3-8B', 0.14)]:
        s = dc[dc.model_id == mm].set_index('metric').loc[ME]; c = MC[mk(mm)]
        errbar(a, s.difference_pp, np.arange(4) + off, s.ci_low_pp, s.ci_high_pp, c, horizontal=True, lw=0.7)
        a.scatter(s.difference_pp, np.arange(4) + off, s=21, color=c, marker=MK[mk(mm)], edgecolor='white', lw=0.4, zorder=3)
    zero_line(a, 'x'); a.set_yticks(range(4)); a.set_yticklabels(MEL); a.invert_yaxis(); a.grid(axis='y', visible=False)
    a.set_xlabel('DefaultCoT − NoCoT（百分点）'); ptitle(a, 'a', '评分规则改变比较方向')
    a.legend(handles=model_handles(['qwen', 'qwen3']), loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=2, fontsize=7.2)
    a = ax[1]; pr = ['NoCoT', 'DefaultCoT', 'BeConcise', 'BulletPoints', 'NoSpaces', 'NoProperGrammar']; bw = 0.27
    for i, (col, lab, c) in enumerate([('paper_firstline', '首行命中率', G3), ('final_contains', '末段包含率', ACC), ('truncation_rate', '截断率', BLK)]):
        a.barh(np.arange(6) + (i - 1) * bw, ds.loc[pr, col] * 100, height=bw * 0.86, color=c, label=lab)
    a.set_yticks(range(6)); a.set_yticklabels(pr); a.invert_yaxis(); a.grid(axis='y', visible=False); a.set_xlabel('比例（%）'); a.set_xlim(0, 100)
    ptitle(a, 'b', 'Qwen3-8B 在格式类提示下'); a.legend(loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=3, fontsize=7.2, handlelength=1.0)
    finish(fig, 'f-docqa-metric', OUT)

# ================================================================ 缺失审计
if want('f-missing'):
    mi = rd('data/quality/missingness.csv')
    EX = ['reasoning', 'document_qa', 'document_positions', 'code_generation', 'code_repair']
    EXL = ['推理\n与选择', '多文档\n问答', '位置\n扫描', '代码\n生成', '代码修复\n（预实验）']
    fields = list(dict.fromkeys(mi.field))
    mat = np.array([[mi[(mi.experiment_id == e) & (mi.field == f)].missing_rate.sum() * 100 for e in EX] for f in fields])
    fig, a = plt.subplots(figsize=(W * 0.5, 4.3))
    a.imshow(mat, cmap=SEQ, vmin=0, vmax=100, aspect='auto')
    for i in range(len(fields)):
        for j in range(len(EX)):
            if mat[i, j] > 0: a.text(j, i, f'{mat[i, j]:.0f}' if mat[i, j] >= 1 else '<1', ha='center', va='center', fontsize=6.3, color=BLK)
    a.set_xticks(range(len(EX))); a.set_xticklabels(EXL, fontsize=6.6, linespacing=1.1); a.xaxis.tick_top()
    a.set_yticks(range(len(fields))); a.set_yticklabels(fields, fontsize=6.3, family='DejaVu Sans Mono')
    a.set_xticks(np.arange(len(EX) + 1) - 0.5, minor=True); a.set_yticks(np.arange(len(fields) + 1) - 0.5, minor=True)
    a.grid(False); a.grid(which='minor', color='white', lw=0.8); [s.set_visible(False) for s in a.spines.values()]; a.tick_params(which='both', length=0)
    finish(fig, 'f-missing', OUT, card=False)

# ================================================================ 回答外显形态分布
FAML = {'word_budget': '词数上限（7 种）', 'character_budget': '字母上限（4 种）', 'token_budget': 'Token 上限（4 种）',
        'chinese_character_budget': '中文字数上限（4 种）', 'step_budget': '步骤上限（3 种）', 'step_by_step_requested': '分步推理',
        'concise_steps_requested': '简洁分步', 'bullet_format': '只用要点', 'numeric_format': '只用数字与算式', 'space_format': '不用空格换行',
        'grammar_format': '不用规范语法', 'abbreviation_format': '删元音缩写', 'chinese_language': '中文作答', 'answer_only': '只给答案'}
mf = pd.read_csv(os.path.join(D, 'data/processed/reasoning/method_features.csv.gz'), usecols=['prompt_family', 'output_style', 'result_state'])
if want('f-style-dist'):
    STY = ['explicit_step_markers', 'bullet_list', 'multiline_unmarked', 'singleline']
    STYL = {'explicit_step_markers': '显式步骤', 'bullet_list': '项目符号', 'multiline_unmarked': '无标记多行', 'singleline': '单行短答'}
    STYC = [ACC, ACC3, G3, G1]
    tab = pd.crosstab(mf.prompt_family, mf.output_style, normalize='index')[STY] * 100
    trunc = mf.assign(t=(mf.result_state.astype(str).str.contains('trunc'))).groupby('prompt_family').t.mean() * 100
    order = tab.sort_values(STY[0]).index
    fig, ax = plt.subplots(1, 2, figsize=(W, 0.3 * len(order) + 0.8), gridspec_kw=dict(wspace=0.04, width_ratios=[4.6, 1]))
    a = ax[0]; left = np.zeros(len(order))
    for s, c in zip(STY, STYC):
        v = tab.loc[order, s].values
        bars = a.barh(range(len(order)), v, left=left, color=c, height=0.62, label=STYL[s], edgecolor='white', lw=0.4)
        for b in bars: b._zw_round = 'all'; b._zw_r = 1.8
        for i, (vv, ll) in enumerate(zip(v, left)):
            if vv >= 9: a.text(ll + vv / 2, i, f'{vv:.0f}', ha='center', va='center', fontsize=6.3, color='white' if c == G1 else BLK)
        left += v
    a.set_yticks(range(len(order))); a.set_yticklabels([FAML.get(f, f) for f in order]); a.set_xlim(0, 100); a.grid(False); a.set_ylim(-0.6, len(order) - 0.4)
    a.set_xlabel('回答外显形态占比（%）')
    b = ax[1]
    tv = trunc.loc[order].values
    b.barh(range(len(order)), tv, color=BLK, height=0.5)
    for i, v in enumerate(tv): b.text(v + 0.8, i, f'{v:.1f}', va='center', fontsize=6.6, color=INK)
    b.set_yticks([]); b.set_xlim(0, 24); b.set_ylim(-0.6, len(order) - 0.4); b.grid(axis='y', visible=False); b.set_xlabel('截断率（%）'); b.set_xticks([0, 10, 20])
    legend_top(fig, [Patch(color=c, label=STYL[s]) for s, c in zip(STY, STYC)] + [Patch(color=BLK, label='截断率（右栏）')], handlelength=1.0)
    finish(fig, 'f-style-dist', OUT)


# ====================================================================================================
#                                      以下为第七轮新增的图
# ====================================================================================================
PROMPTS = ['NoCoT', 'DefaultCoT', 'BeConcise', 'StepLimit(1)', 'StepLimit(2)', 'StepLimit(5)', 'ChineseCoT', 'ChineseCoT(10)', 'ChineseCoT(50)', 'ChineseCoT(100)', 'ChineseCoT(500)',
           'WordLimit(1)', 'WordLimit(5)', 'WordLimit(10)', 'WordLimit(15)', 'WordLimit(25)', 'WordLimit(50)', 'WordLimit(100)', 'CharLimit(10)', 'CharLimit(50)', 'CharLimit(100)', 'CharLimit(500)',
           'TokenLimit(10)', 'TokenLimit(50)', 'TokenLimit(100)', 'TokenLimit(500)', 'BulletPoints', 'AbbreviateWords', 'NoProperGrammar', 'NoSpaces', 'OnlyNumbers']
FAM_BREAKS = [(0, 6, '回答组织'), (6, 11, '作答语言'), (11, 26, '长度预算'), (26, 31, '表达格式')]

# ---------------------------------------------------------------- 实验规模构成
if want('f-composition'):
    src = [('推理与选择', 74400, '4 模型 × 3 题库 × 200 题 × 31 提示', ACC), ('多文档问答', 74800, '2 模型 × 200 题 ×（31 提示 × 2 文档数 × 3 位置 + 闭卷）', ACC),
           ('证据位置扫描', 3600, '2 模型 × 200 题 × 9 个位置', ACC), ('代码生成', 90210, '3 模型 × 194 题 × 31 提示 × 5 次采样', ACC), ('代码修复', 24600, '2 模型 × 164 题 × 3 份初稿 ×（1 + 6 反馈 × 4 轮）', ACC),
           ('代码修复预实验', 5576, '只用于确定协议，不参与结论', G2)]
    fig, a = plt.subplots(figsize=(W, 2.5))
    for i, (n, v, note, c) in enumerate(src):
        a.barh(i, v / 1000, color=c, height=0.6)
        a.text(v / 1000 + 1.6, i - 0.13, f'{v:,}', va='center', fontsize=7.6, color=BLK)
        a.text(v / 1000 + 1.6, i + 0.23, note, va='center', fontsize=6.6, color=SUB)
    a.set_yticks(range(len(src))); a.set_yticklabels([s[0] for s in src]); a.invert_yaxis(); a.set_xlim(0, 150); a.grid(axis='y', visible=False)
    a.set_xticks([0, 20, 40, 60, 80, 100]); a.set_xlabel('响应数（千条）')
    a.text(0.985, 0.08, '正式实验合计 267,610 条（预实验为灰色，不参与结论）', transform=a.transAxes, ha='right', fontsize=7, color=G1)
    finish(fig, 'f-composition', OUT)

# ---------------------------------------------------------------- 31 提示 × 4 模型 × 3 题库 全景
if want('f-landscape'):
    fig, ax = plt.subplots(1, 3, figsize=(W, 6.25), sharey=True, gridspec_kw=dict(wspace=0.05))
    for j, t in enumerate(TASKS):
        a = ax[j]
        mat = np.array([[prof[(prof.m == m) & (prof.t == t) & (prof.prompt == p)].score_pct.iloc[0] for m in M] for p in PROMPTS])
        tiles(a, mat, SEQ, 0, 100, fmt='{:.0f}', fs=6.2, size=0.9, thresh=0.6, r=2.0)
        a.set_xticks(range(4)); a.set_xticklabels(['Qwen\n2.5-7B', 'Qwen3\n-8B', 'Deep\nSeek', 'HY4'], fontsize=6.6, linespacing=1.05); a.xaxis.tick_top(); a.tick_params(axis='both', pad=2)
        a.set_xlabel(TASK[t], fontsize=8.6, color=INK, fontweight='bold', labelpad=5)
        for (s0, s1, _) in FAM_BREAKS[1:]: a.axhline(s0 - 0.5, color='white', lw=3.0, zorder=5)
    ax[0].set_yticks(range(len(PROMPTS))); ax[0].set_yticklabels(PROMPTS, fontsize=6.6)
    for (s0, s1, lab) in FAM_BREAKS:
        ax[2].annotate(lab, xy=(1, (s0 + s1 - 1) / 2), xycoords=('axes fraction', 'data'), xytext=(7, 0), textcoords='offset points', rotation=270, va='center', ha='left', fontsize=7.4, color=SUB, fontweight='bold', annotation_clip=False)
    finish(fig, 'f-landscape', OUT, card=False)

# ---------------------------------------------------------------- 行为分类结果：结果状态与失败类型
rps = rd('reports/baseline/reasoning_prompt_summary.csv'); rps['m'] = rps.model_id.map(mk); rps['t'] = rps.benchmark.map(tk)
if want('f-result-state'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.95), gridspec_kw=dict(wspace=0.5, width_ratios=[1.25, 1]))
    a = ax[0]; bw = 0.19
    for i, m in enumerate(M):
        vals = []
        for t in TASKS:
            s = rps[(rps.m == m) & (rps.t == t)]; vals.append((s.truncation_rate * s.responses).sum() / s.responses.sum() * 100)
        a.barh(np.arange(3) + (i - 1.5) * bw, vals, height=bw * 0.86, color=MC[m], label=ML[m])
        for yy, v in zip(np.arange(3) + (i - 1.5) * bw, vals): a.text(v + 0.25, yy, f'{v:.1f}', va='center', fontsize=6.4, color=SUB)
    a.set_yticks(range(3)); a.set_yticklabels([TASK[t] for t in TASKS]); a.invert_yaxis(); a.grid(axis='y', visible=False); a.set_xlim(0, 17.5)
    a.set_xlabel('截断率（%，31 种提示合计，每格 6,200 条）'); ptitle(a, 'a', '推理与选择：长度截断')
    a.legend(handles=[Patch(color=MC[m], label=ML[m]) for m in M], loc='upper center', bbox_to_anchor=(0.45, -0.27), ncol=2, fontsize=6.9, handlelength=1.0, columnspacing=0.9)
    a = ax[1]
    groups = [('通过', None, ACC), ('断言失败', ['assertion_failure'], BLK), ('代码提取失败', ['extraction_error'], G1), ('语法错误', ['syntax_error'], G2)]
    left = np.zeros(3)
    tot = {m: er[er.m == m].evaluated_records.iloc[0] for m in CM3}; fail = {m: er[er.m == m].failed_records.iloc[0] for m in CM3}
    vals = {}
    vals['通过'] = [(tot[m] - fail[m]) / tot[m] * 100 for m in CM3]
    for lab, cats, c in groups[1:]: vals[lab] = [er[(er.m == m) & er.error_category.isin(cats)].error_count.sum() / tot[m] * 100 for m in CM3]
    vals['其他运行期错误'] = [100 - sum(vals[g[0]][i] for g in groups) for i in range(3)]
    for lab, c in [(g[0], g[2]) for g in groups] + [('其他运行期错误', G4)]:
        bars = a.barh(range(3), vals[lab], left=left, color=c, height=0.6, label=lab, edgecolor='white', lw=0.4)
        for b in bars: b._zw_round = 'all'; b._zw_r = 1.8
        for i in range(3):
            if vals[lab][i] >= 7: a.text(left[i] + vals[lab][i] / 2, i, f'{vals[lab][i]:.0f}', ha='center', va='center', fontsize=6.4, color='white' if c in (BLK, G1) else BLK)
        left += np.array(vals[lab])
    a.set_yticks(range(3)); a.set_yticklabels([ML[m] for m in CM3]); a.invert_yaxis(); a.set_xlim(0, 100); a.grid(False); a.set_ylim(2.6, -0.6)
    a.set_xlabel('占可评回答的比例（%）'); ptitle(a, 'b', '代码生成：按最先出错的阶段归类')
    a.legend(loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=3, fontsize=6.9, handlelength=1.0, columnspacing=0.9)
    finish(fig, 'f-result-state', OUT)

# ---------------------------------------------------------------- 题目层面的相关性与设计效应
if want('f-icc'):
    ar = pd.read_csv(os.path.join(D, 'data/processed/all_records.csv.gz'), usecols=['experiment_id', 'model_id', 'benchmark', 'question_key', 'prompt_id', 'metric_value'])
    ar = ar[ar.experiment_id == 'reasoning'].copy(); ar['t'] = ar.benchmark.map(tk); ar['m'] = ar.model_id.map(mk)
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.7), gridspec_kw=dict(wspace=0.36, width_ratios=[1.45, 1]))
    a = ax[0]; stats = {}
    bins = np.arange(0, 125, 12.4)
    for j, (t, c) in enumerate(zip(TASKS, [BLK, ACC, G2])):
        s = ar[ar.t == t]
        g = s.groupby('question_key').metric_value.agg(['sum', 'count'])
        k = int(g['count'].iloc[0]); Q = len(g); p = g['sum'].sum() / g['count'].sum()
        qm = g['sum'] / g['count']
        msb = k * ((qm - p) ** 2).sum() / (Q - 1)
        msw = (g['sum'] * (1 - qm) ** 2 + (g['count'] - g['sum']) * qm ** 2).sum() / (Q * (k - 1))
        icc = (msb - msw) / (msb + (k - 1) * msw)
        deff = k * qm.var(ddof=1) / (p * (1 - p))
        # 每个模型单独合并 31 种提示时的设计效应
        dm = []
        for m in M:
            gm = s[s.m == m].groupby('question_key').metric_value.mean(); pm = gm.mean()
            dm.append(31 * gm.var(ddof=1) / (pm * (1 - pm)))
        stats[t] = (k, Q, p, icc, deff, dm)
        h, _ = np.histogram(g['sum'], bins=bins)
        a.bar(np.arange(10) + (j - 1) * 0.28, h / Q * 100, width=0.25, color=c, label=f'{TASK[t]}（ICC = {icc:.2f}）')
        print(f'ICC {t}: k={k} Q={Q} p={p:.4f} icc={icc:.3f} deff124={deff:.1f} deff31_by_model={[round(x, 1) for x in dm]}')
    a.set_xticks(np.arange(11) - 0.5); a.set_xticklabels([f'{int(round(b))}' for b in bins], fontsize=6.8); a.set_xlim(-0.6, 9.6)
    a.set_xlabel('同一道题在 124 个（模型，提示）条件中答对的条件数'); a.set_ylabel('题目占比（%）'); ptitle(a, 'a', '题目难度决定了大部分成败'); a.grid(axis='x', visible=False)
    a.legend(loc='upper left', fontsize=7.0, handlelength=1.0)
    a = ax[1]
    for j, (t, c) in enumerate(zip(TASKS, [BLK, ACC, G2])):
        k, Q, p, icc, deff, dm = stats[t]
        a.bar(j - 0.2, np.mean(dm), width=0.36, color=tint(c, 0.45)); a.bar(j + 0.2, deff, width=0.36, color=c)
        a.text(j - 0.2, np.mean(dm) + 1.2, f'{np.mean(dm):.1f}', ha='center', fontsize=7, color=INK); a.text(j + 0.2, deff + 1.2, f'{deff:.1f}', ha='center', fontsize=7, color=INK, fontweight='bold')
    zero_line(a, 'y', 1, color=G1, lw=0.8, ls='--')
    a.set_xticks(range(3)); a.set_xticklabels([TASK[t] for t in TASKS]); a.set_ylabel('设计效应（聚类方差 / 独立方差）'); a.grid(axis='x', visible=False); a.set_ylim(0, None)
    ptitle(a, 'b', '把回答当作独立样本会低估方差')
    a.legend(handles=[Patch(color=G2, label='单个模型合并 31 种提示（每题 31 条）'), Patch(color=G1, label='四个模型合并（每题 124 条）')], loc='upper center', bbox_to_anchor=(0.5, -0.2), fontsize=6.8, handlelength=1.0)
    finish(fig, 'f-icc', OUT)

# ---------------------------------------------------------------- 预实验
if want('f-pilot'):
    pcv = rd('reports/code_repair/full/curves.csv'); psm = rd('reports/code_repair/full/summary.csv')
    PA = ['resample', 'self_review', 'pass_fail', 'counterexample']
    PALB = {'resample': '独立重采样', 'self_review': '自行检查', 'pass_fail': '仅通过状态', 'counterexample': '具体失败反例'}
    models = sorted(pcv.model.unique())
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.6), gridspec_kw=dict(wspace=0.46, width_ratios=[1, 1, 1.2]))
    for j, mm in enumerate(models):
        a = ax[j]
        for arm in PA:
            s = pcv[(pcv.model == mm) & (pcv.arm == arm)].sort_values('round')
            a.plot(s['round'], s.rate * 100, color=AC[arm], ls=ALS[arm], marker=AMK[arm], markersize=3.8, lw=1.9 if arm == 'counterexample' else 1.5, label=PALB[arm])
        a.set_xticks(range(5)); a.set_xlabel('修改轮次'); a.set_ylim(74, 88); ptitle(a, 'ab'[j], mm)
        if j == 0: a.set_ylabel('通过率（%，164 题）')
    a = ax[2]; bw = 0.2; xs = np.arange(len(PA))
    for i, mm in enumerate(models):
        s = psm[psm.model == mm].set_index('arm').reindex(PA); c = MC[mk(mm)]
        a.bar(xs + (i - 0.5) * 2 * bw - bw / 2, s.mean_all_five_tokens, width=bw * 0.9, color=tint(c, 0.6))
        a.bar(xs + (i - 0.5) * 2 * bw + bw / 2, s.stop_policy_mean_tokens, width=bw * 0.9, color=c)
    a.set_xticks(xs); a.set_xticklabels(['重采样', '自行\n检查', '通过\n状态', '失败\n反例'], fontsize=6.8, linespacing=1.05); ptitle(a, 'c', '提前停止的开销（每题累计 Token）'); a.grid(axis='x', visible=False); a.set_ylim(0, 7800)
    a.legend(handles=[Patch(color=G3, label='固定修改四轮（浅色）'), Patch(color=G1, label='首次通过即停止（深色）')], loc='upper left', fontsize=6.4, handlelength=1.0)
    hs = [Line2D([], [], color=AC[x], ls=ALS[x], marker=AMK[x], label=PALB[x]) for x in PA] + [Patch(color=MC[mk(mm)], label=f'{mm}（图 c）') for mm in models]
    legend_bottom(fig, hs, ncol=6, columnspacing=0.9, fontsize=7.0, handlelength=1.6)
    finish(fig, 'f-pilot', OUT)


# ---------------------------------------------------------------- 发现一补充：四个模型在 MATH500 上的预算散点
def budget_panel(a, m, t, small=False):
    s = prof[(prof.m == m) & (prof.t == t)]
    wlm = s.prompt.str.startswith('WordLimit')
    a.scatter(s[~wlm].mean_tokens, s[~wlm].score_pct, s=20 if not small else 13, color=tint(MC[m], 0.55), edgecolor='white', lw=0.5, zorder=2)
    a.scatter(s[wlm].mean_tokens, s[wlm].score_pct, s=26 if not small else 17, color=MC[m], edgecolor='white', lw=0.6, zorder=3)
    for p, mm in [('DefaultCoT', 'D'), ('BeConcise', 'X')]:
        r = s[s.prompt == p].iloc[0]; a.scatter(r.mean_tokens, r.score_pct, s=38 if not small else 26, marker=mm, color=INK, edgecolor='white', lw=0.4, zorder=4)
    f = fit[(fit.m == m) & (fit.t == t) & (fit.scope == 'all31')].iloc[0]
    xs = np.geomspace(max(s.mean_tokens.min(), 1), s.mean_tokens.max(), 40)
    a.plot(xs, f.intercept + f.log_token_slope * np.log(xs), color=MC[m], lw=0.9, ls='--', zorder=1, marker='')
    a.set_xscale('log'); a.set_xticks([1, 10, 100]); a.set_xticklabels(['1', '10', '100']); a.minorticks_off(); a.set_ylim(0, 105); a.set_xlim(0.7, 900)
    return f


if want('f-budget-models'):
    fig, ax = plt.subplots(1, 4, figsize=(W, 2.2), sharey=True, gridspec_kw=dict(wspace=0.1))
    for j, m in enumerate(M):
        f = budget_panel(ax[j], m, 'math500')
        ptitle(ax[j], 'abcd'[j], ML[m], color=MC[m], fs=8.4)
        ax[j].text(0.95, 0.06, f'$\\beta_1={f.log_token_slope:+.1f}$\n$R^2={f.in_sample_r2:.2f}$', transform=ax[j].transAxes, ha='right', va='bottom', fontsize=6.6, color=BLK)
    ax[0].set_ylabel('准确率（%）'); fig.supxlabel('MATH500 上的平均输出 Token（对数刻度）', fontsize=8.4, color=SUB, y=-0.06)
    hs = [Line2D([], [], marker='o', color=G1, ls='', label='词数上限（7 种）'), Line2D([], [], marker='o', color=G3, ls='', label='其余提示'), Line2D([], [], marker='D', color=INK, ls='', label='DefaultCoT'),
          Line2D([], [], marker='X', color=INK, ls='', label='BeConcise'), Line2D([], [], color=G1, lw=0.9, ls='--', label='全部 31 种提示的对数拟合')]
    legend_bottom(fig, hs, gap=22, columnspacing=1.0)
    finish(fig, 'f-budget-models', OUT)

# ---------------------------------------------------------------- 挽回—丢失分解（发现一、二共用的画法）
rec = rd('reports/prompt_variants/math-completion-recovery.csv'); rec['m'] = rec.model.map(mk)


def rescue_panel(a, first, label_models=True):
    s = rec[rec['first'] == first].set_index('m').loc[M]
    for i, m in enumerate(M):
        r = s.loc[m]
        a.barh(i, r.rescued_questions, color=ACC3, height=0.6); a.barh(i, r.rescues_baseline_truncated, color=ACC, height=0.6)
        a.barh(i, -r.lost_questions, color=G3, height=0.6); a.barh(i, -r.losses_first_truncated, color=G1, height=0.6)
        a.text(r.rescued_questions + 0.8, i, f'{int(r.rescues_baseline_truncated)}/{int(r.rescued_questions)}', va='center', fontsize=6.8, color=BLK)
        a.text(-r.lost_questions - 0.8, i, f'{int(r.lost_questions)}', va='center', ha='right', fontsize=6.8, color=SUB)
    zero_line(a, 'x', color=BLK, lw=0.7)
    a.set_yticks(range(4)); a.set_yticklabels([ML[m] for m in M] if label_models else []); a.invert_yaxis(); a.grid(axis='y', visible=False); a.set_xlim(-19, 38)
    a.set_xticks([-10, 0, 10, 20, 30]); a.set_xticklabels(['10', '0', '10', '20', '30'])
    a.set_xlabel('← 丢失的题数          挽回的题数 →')


if want('f-concise-mech'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.6), gridspec_kw=dict(wspace=0.36, width_ratios=[1.15, 1]))
    rescue_panel(ax[0], 'BeConcise'); ptitle(ax[0], 'a', 'BeConcise 在 MATH500 上的挽回与丢失')
    ax[0].legend(handles=[Patch(color=ACC, label='挽回，原回答被截断'), Patch(color=ACC3, label='挽回，原回答未截断'), Patch(color=G1, label='丢失，新回答被截断'), Patch(color=G3, label='丢失，新回答未截断')], loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=2, fontsize=6.7, handlelength=1.0, columnspacing=0.8)
    a = ax[1]; xs_lab = ['NoCoT', '1 步', '2 步', '5 步', 'Default\nCoT']; pr = ['NoCoT', 'StepLimit(1)', 'StepLimit(2)', 'StepLimit(5)', 'DefaultCoT']
    for m in M:
        s = prof[(prof.m == m) & (prof.t == 'gsm8k')].set_index('prompt').loc[pr]
        a.plot(range(5), s.score_pct, **MS(m), label=ML[m])
    a.set_xticks(range(5)); a.set_xticklabels(xs_lab, fontsize=7.2, linespacing=1.0); a.set_ylim(0, 104); a.set_ylabel('GSM8K 准确率（%）'); ptitle(a, 'b', '只允许少数几步也能恢复大部分准确率')
    a.set_xlabel('允许的推理步骤数'); a.legend(handles=model_handles(line=True), loc='upper center', bbox_to_anchor=(0.5, -0.27), fontsize=6.9, ncol=2, columnspacing=0.9)
    finish(fig, 'f-concise-mech', OUT)

if want('f-chinese-mech'):
    ch = rd('reports/story/chinese-template-comparison.csv'); ch['m'] = ch['model'].map(mk); ch['t'] = ch['task'].map(tk)
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.75), gridspec_kw=dict(wspace=0.4, width_ratios=[1.12, 1]))
    rescue_panel(ax[0], 'ChineseCoT'); ptitle(ax[0], 'a', 'MATH500：改用中文后的挽回与丢失')
    ax[0].legend(handles=[Patch(color=ACC, label='挽回，英文作答时被截断'), Patch(color=ACC3, label='挽回，英文作答时未截断'), Patch(color=G1, label='丢失，中文作答时被截断'), Patch(color=G3, label='丢失，中文作答时未截断')], loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=2, fontsize=6.5, handlelength=1.0, columnspacing=0.6)
    a = ax[1]
    ch['dtr'] = ch.chinese_truncation_pct - ch.default_truncation_pct
    tm = {'gsm8k': 'o', 'math500': 's', 'mmlu': '^'}
    zero_line(a, 'y'); zero_line(a, 'x')
    xx, yy = ch.dtr.values, ch.score_difference_pp.values
    b1, b0 = np.polyfit(xx, yy, 1); rr = np.corrcoef(xx, yy)[0, 1]
    from scipy import stats as _st
    rs_, _ = _st.spearmanr(xx, yy)
    print(f'chinese mech: n={len(xx)} pearson r={rr:.3f} spearman={rs_:.3f} slope={b1:.3f} intercept={b0:.3f}')
    xl = np.array([-21, 2.5]); a.plot(xl, b0 + b1 * xl, color=G2, lw=0.9, ls='--', marker='', zorder=1)
    for _, r in ch.iterrows():
        a.scatter(r.dtr, r.score_difference_pp, s=29, marker=tm[r.t], color=MC[r.m], edgecolor='white', lw=0.4, zorder=3)
    a.set_xlabel('截断率变化（中文 − 英文，百分点）'); a.set_ylabel('准确率变化（百分点）'); ptitle(a, 'b', '截断减少得越多，准确率提高越多')
    a.text(0.05, 0.08, f'12 组，$r={rr:.2f}$', transform=a.transAxes, ha='left', fontsize=7.2, color=BLK)
    a.set_xlim(-22, 3.5); a.set_ylim(-6.5, 14)
    hs = model_patches() + [Line2D([], [], color=SUB, marker=v, ls='', markersize=5, label=TASK[k]) for k, v in tm.items()]
    a.legend(handles=hs, loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=4, fontsize=6.6, columnspacing=0.6, handletextpad=0.05)
    finish(fig, 'f-chinese-mech', OUT)

# ---------------------------------------------------------------- 发现三补充：反弹的代价与 Token 上限超限比例
if want('f-limit-conseq'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw=dict(wspace=0.42, width_ratios=[1, 1.18]))
    a = ax[0]; tm = {'gsm8k': 'o', 'math500': 's', 'mmlu': '^'}
    a.axvspan(1, 12, color=G4, alpha=0.5, lw=0, zorder=0)
    zero_line(a, 'y'); zero_line(a, 'x', 1, color=BLK, lw=0.8, ls='--')
    for m in M:
        for t in TASKS:
            s = prof[(prof.m == m) & (prof.t == t)].set_index('prompt')
            k = s.loc['CharLimit(10)', 'mean_tokens'] / s.loc['CharLimit(100)', 'mean_tokens']; d = s.loc['CharLimit(10)', 'score_pct'] - s.loc['CharLimit(100)', 'score_pct']
            a.scatter(k, d, s=28, marker=tm[t], color=MC[m], edgecolor='white', lw=0.4, zorder=3)
    a.set_xscale('log'); a.set_xticks([0.1, 0.3, 1, 3, 10]); a.set_xticklabels(['0.1', '0.3', '1', '3', '10']); a.minorticks_off(); a.set_xlim(0.07, 12)
    a.set_xlabel('反弹倍数 $\\kappa$（对数刻度）'); a.set_ylabel('准确率变化（百分点）'); ptitle(a, 'a', '字母上限 100 → 10 的代价')
    a.set_ylim(-49, 13)
    a.text(0.97, 0.94, '输出变长', transform=a.transAxes, ha='right', fontsize=7, color=BLK); a.text(0.03, 0.94, '输出变短', transform=a.transAxes, ha='left', fontsize=7, color=BLK)
    hs = model_patches() + [Line2D([], [], color=SUB, marker=v, ls='', markersize=5, label=TASK[k]) for k, v in tm.items()]
    a.legend(handles=hs, loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=4, fontsize=6.6, columnspacing=0.6, handletextpad=0.05)
    a = ax[1]; LS = [10, 50, 100, 500]
    mat = np.full((4, 14), np.nan)
    for j, t in enumerate(TASKS):
        for i, m in enumerate(M):
            for l, L in enumerate(LS):
                mat[i, j * 5 + l] = tc[(tc.m == m) & (tc.t == t) & (tc.requested_tokens == L)].exceeds_requested_rate.iloc[0] * 100
    tiles(a, mat, SEQ, 0, 100, fmt='{:.0f}', fs=5.9)
    a.set_yticks(range(4)); a.set_yticklabels([ML[m] for m in M], fontsize=7.0); a.set_xticks([c for c in range(14) if c % 5 != 4]); a.set_xticklabels([str(L) for _ in TASKS for L in LS], fontsize=6.0); a.tick_params(axis='x', pad=2); a.tick_params(axis='y', pad=5)
    for j, t in enumerate(TASKS): a.text(j * 5 + 1.5, -0.95, TASK[t], ha='center', va='bottom', fontsize=7.2, color=INK, fontweight='bold')
    a.set_xlabel('提示中要求的 Token 上限 $L$'); ptitle(a, 'b', '超过上限的回答比例 $O(L)$（%）', dy=30)
    a.set_aspect('auto')
    finish(fig, 'f-limit-conseq', OUT, skip=(ax[1],))

# ---------------------------------------------------------------- 31 种提示 × 3 个模型：提取失败率与 Pass@1
if want('f-extract-heat'):
    pe = rd('data/raw/code_generation/source_scores/prompt_error_rates.csv'); pe['m'] = pe.model.map(mk)
    psu = rd('data/raw/code_generation/source_scores/prompt_summary.csv'); psu['m'] = psu.model.map(mk)
    ex = pe[pe.error_category == 'extraction_error'].groupby(['m', 'prompt_id']).agg(e=('error_count', 'sum')).reset_index()
    ev = pe[~pe.excluded_from_model_metrics.astype(bool)].groupby(['m', 'prompt_id']).agg(n=('error_count', 'sum')).reset_index()
    den = pe.groupby(['m', 'prompt_id']).evaluated_count.first().reset_index()
    # 每个（模型，提示）有 5 次采样：分母 = 可评记录数之和
    den2 = pe.drop_duplicates(['m', 'prompt_id', 'turn_id']).groupby(['m', 'prompt_id']).evaluated_count.sum().reset_index()
    exr = ex.merge(den2, on=['m', 'prompt_id'], how='right').fillna({'e': 0}); exr['rate'] = exr.e / exr.evaluated_count * 100
    fig, ax = plt.subplots(1, 2, figsize=(W * 0.82, 6.0), sharey=True, gridspec_kw=dict(wspace=0.08))
    m1 = np.array([[exr[(exr.m == m) & (exr.prompt_id == p)].rate.iloc[0] for m in CM3] for p in PROMPTS])
    m2 = np.array([[psu[(psu.m == m) & (psu.prompt_id == p)].pass_at_1.iloc[0] * 100 for m in CM3] for p in PROMPTS])
    ROSEQ, GRNQ = GREYSEQ, SEQ
    tiles(ax[0], m1, ROSEQ, 0, 100, fmt='{:.0f}', fs=6.3, size=0.9, thresh=0.55, r=2.0)
    tiles(ax[1], m2, GRNQ, 0, 40, fmt='{:.0f}', fs=6.3, size=0.9, thresh=0.6, r=2.0)
    for a, lab in zip(ax, ['代码提取失败率（%）', 'Pass@1（%）']):
        a.set_xticks(range(3)); a.set_xticklabels(['DeepSeek\nFlash', 'Qwen\n2.5-7B', 'Qwen3\n-8B'], fontsize=6.8, linespacing=1.05); a.xaxis.tick_top(); a.tick_params(axis='both', pad=2)
        a.set_xlabel(lab, fontsize=8.4, color=INK, fontweight='bold', labelpad=5)
        for (s0, s1, _) in FAM_BREAKS[1:]: a.axhline(s0 - 0.5, color='white', lw=3.0, zorder=5)
    ax[0].set_yticks(range(len(PROMPTS))); ax[0].set_yticklabels(PROMPTS, fontsize=6.6)
    for (s0, s1, lab) in FAM_BREAKS:
        ax[1].annotate(lab, xy=(1, (s0 + s1 - 1) / 2), xycoords=('axes fraction', 'data'), xytext=(7, 0), textcoords='offset points', rotation=270, va='center', ha='left', fontsize=7.4, color=SUB, fontweight='bold', annotation_clip=False)
    print('extract check: qwen NoProperGrammar', m1[PROMPTS.index('NoProperGrammar'), 1].round(1), 'qwen3 OnlyNumbers', m1[PROMPTS.index('OnlyNumbers'), 2].round(1), 'qwen3 NoCoT', m1[PROMPTS.index('NoCoT'), 2].round(1), 'qwen NoSpaces pass1', m2[PROMPTS.index('NoSpaces'), 1].round(1))
    finish(fig, 'f-extract-heat', OUT, card=False)


# ---------------------------------------------------------------- 发现四补充：提示 × 位置热力图
if want('f-position-heat'):
    ar = pd.read_csv(os.path.join(D, 'data/processed/all_records.csv.gz'), usecols=['experiment_id', 'model_id', 'prompt_id', 'document_count', 'evidence_position', 'metric_value'])
    dqa = ar[(ar.experiment_id == 'document_qa') & ar.evidence_position.notna()].copy(); dqa['m'] = dqa.model_id.map(mk)
    dq = rd('reports/baseline/document_qa_prompt_summary.csv'); dq['m'] = dq.model_id.map(mk)
    main19 = list(dq[(dq.m == 'qwen') & (dq.strategy_scope == 'main_comparison')].prompt_id)
    order19 = [p for p in PROMPTS if p in main19]
    fig, ax = plt.subplots(1, 4, figsize=(W, 4.45), sharey=True, gridspec_kw=dict(wspace=0.07))
    for k, (m, n) in enumerate([('qwen', 10), ('qwen', 20), ('qwen3', 10), ('qwen3', 20)]):
        s = dqa[(dqa.m == m) & (dqa.document_count == n)]
        pos = sorted(s.evidence_position.unique())
        mat = np.array([[s[(s.prompt_id == p) & (s.evidence_position == q)].metric_value.mean() * 100 for q in pos] for p in order19])
        a = ax[k]; cmap = SEQ
        tiles(a, mat, cmap, 38, 82, fmt='{:.0f}', fs=6.6, size=0.9, thresh=0.6, r=2.0)
        a.set_xticks(range(3)); a.set_xticklabels(['首部', '中部', '尾部'], fontsize=7); a.xaxis.tick_top(); a.tick_params(axis='both', pad=2)
        a.set_xlabel(f'{ML[m]} · {n} 篇', fontsize=8.2, color=INK, fontweight='bold', labelpad=5)
        # 标出中部最低的行
        for i in range(mat.shape[0]):
            if mat[i, 1] < mat[i, 0] and mat[i, 1] < mat[i, 2]:
                a.scatter(1.36, i - 0.28, s=5, color=BLK, zorder=6, marker='o')
    ax[0].set_yticks(range(len(order19))); ax[0].set_yticklabels(order19, fontsize=6.8)
    finish(fig, 'f-position-heat', OUT, card=False)

# ---------------------------------------------------------------- 发现四补充：稳健性（逐提示的首尾增益差；文档数由 10 增至 20）
if want('f-pos-robust'):
    g = rd('reports/prompt_variants/document_qa-model-gain-per-prompt.csv'); g = g[g.metric == 'final_contains'].sort_values('front_minus_back_gain_pp')
    e = rd('reports/prompt_variants/document_qa-document-expansion.csv'); e = e[(e.scope == 'main19') & (e.metric == 'final_contains')].copy(); e['m'] = e.model.map(mk)
    fig, ax = plt.subplots(1, 2, figsize=(W, 3.8), gridspec_kw=dict(wspace=0.62, width_ratios=[1.1, 1]))
    a = ax[0]
    for i, (_, r) in enumerate(g.iterrows()):
        c = ACC if r.front_minus_back_gain_pp > 0 else G2
        a.barh(i, r.front_minus_back_gain_pp, color=c, height=0.6)
    zero_line(a, 'x', color=BLK, lw=0.7)
    a.set_yticks(range(len(g))); a.set_yticklabels(g.prompt, fontsize=6.8); a.grid(axis='y', visible=False); a.set_xlim(-2.5, 13.5); a.set_ylim(-0.7, len(g) - 0.3)
    a.set_xlabel('首部差距 − 尾部差距（百分点）'); ptitle(a, 'a', f'{int((g.front_minus_back_gain_pp > 0).sum())}/{len(g)} 种提示下前段优势更大')
    a = ax[1]; PL = ['front', 'middle', 'back']
    for mm, off in [('qwen', -0.13), ('qwen3', 0.13)]:
        s = e[e.m == mm].set_index('position').loc[PL]
        errbar(a, s.difference_20_minus_10_pp, np.arange(3) + off, s.ci_low_pp, s.ci_high_pp, MC[mm], horizontal=True, lw=0.7)
        a.scatter(s.difference_20_minus_10_pp, np.arange(3) + off, s=25, color=MC[mm], marker=MK[mm], edgecolor='white', lw=0.4, zorder=3)
        for yy, v in zip(np.arange(3) + off, s.difference_20_minus_10_pp): a.text(1.4, yy, f'{v:+.1f}', fontsize=6.6, color=BLK, va='center')
    zero_line(a, 'x', color=INK, lw=0.9)
    a.set_yticks(range(3)); a.set_yticklabels(['首部', '中部', '尾部']); a.invert_yaxis(); a.grid(axis='y', visible=False); a.set_xlim(-9, 3.2)
    a.set_xlabel('命中率变化（20 篇 − 10 篇，百分点）'); ptitle(a, 'b', '文档由 10 篇增至 20 篇')
    a.legend(handles=model_handles(['qwen', 'qwen3']), loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=7.2)
    finish(fig, 'f-pos-robust', OUT)

# ---------------------------------------------------------------- 发现四补充：均值背后的逐题变化
if want('f-pos-pattern'):
    qp = rd('reports/document_positions/question-pattern-summary.csv'); qp = qp[qp.metric == 'final_contains'].copy(); qp['m'] = qp.model.map(mk)
    pt = rd('reports/document_positions/paired-score-transitions.csv'); pt['m'] = pt.model.map(mk)
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.6), gridspec_kw=dict(wspace=0.36, width_ratios=[1.25, 1]))
    a = ax[0]
    for i, mm in enumerate(['qwen', 'qwen3']):
        s = qp[qp.m == mm].sort_values('correct_positions')
        a.bar(s.correct_positions + (i - 0.5) * 0.38, s.questions, width=0.34, color=MC[mm], label=ML[mm])
        mid = s[(s.correct_positions > 0) & (s.correct_positions < 9)].questions.sum()
        a.text(4.5, 78 - i * 9, f'{ML[mm]}：{mid} 题（{mid / 2:.0f}%）随位置变化', ha='center', fontsize=7, color=BLK)
    a.set_xticks(range(10)); a.set_xlabel('9 个位置中答对的位置数'); a.set_ylabel('题目数（共 200 题）'); a.grid(axis='x', visible=False); ptitle(a, 'a', '同一道题在 9 个位置上的表现')
    a = ax[1]
    labs = []; k = 0
    for mm in ['qwen', 'qwen3']:
        r = pt[(pt.m == mm) & (pt.first_position == 1) & (pt.second_position == 10)].iloc[0]
        seg = [('两处都答对', r.both_hit, ACC3), ('只在第 1 位答对', r.first_only_hit, ACC), ('只在第 10 位答对', r.second_only_hit, BLK), ('两处都答错', r.both_miss, G4)]
        left = 0
        for lab, v, c in seg:
            a.barh(k, v, left=left, color=c, height=0.56, edgecolor='white', lw=0.4)
            if v >= 12: a.text(left + v / 2, k, f'{int(v)}', ha='center', va='center', fontsize=6.8, color='white' if c == BLK else BLK)
            left += v
        a.text(204, k, f'净差 {int(r.first_only_hit - r.second_only_hit):+d}', va='center', fontsize=6.8, color=BLK)
        labs.append(ML[mm]); k += 1
    a.set_yticks(range(2)); a.set_yticklabels(labs); a.invert_yaxis(); a.set_xlim(0, 245); a.set_ylim(1.7, -0.7); a.grid(False); a.set_xticks([0, 50, 100, 150, 200])
    a.set_xlabel('题目数'); ptitle(a, 'b', '第 1 位与第 10 位的配对结果')
    a.legend(handles=[Patch(color=ACC3, label='两处都答对'), Patch(color=ACC, label='只在第 1 位答对'), Patch(color=BLK, label='只在第 10 位答对'), Patch(color=G4, label='两处都答错')], loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=2, fontsize=6.7, handlelength=1.0, columnspacing=0.8)
    ax[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=2, fontsize=7.0, handlelength=1.0)
    finish(fig, 'f-pos-pattern', OUT)

# ---------------------------------------------------------------- 发现五补充：重复采样为什么收益有限
if want('f-persist'):
    ff = rd('reports/code_diagnostics/first-failure-recovery.csv'); ff = ff[ff.scope == 'DefaultCoT'].set_index('model')
    rc = rd('reports/prompt_variants/code-error-recurrence.csv'); rc = rc[rc.scope == 'DefaultCoT'].set_index('model')
    fb = rd('reports/code_diagnostics/function-body-repetition.csv'); fb = fb[fb.scope == 'DefaultCoT']
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.5), gridspec_kw=dict(wspace=0.5))
    a = ax[0]
    for i, m in enumerate(CM3):
        r = ff.loc[m]
        a.bar(i, r.conditional_recovery_pct, color=MC[m], width=0.58)
        errbar(a, [i], [r.conditional_recovery_pct], [r.ci_low_pct], [r.ci_high_pct], G1, lw=0.6, zorder=4)
        a.text(i, r.ci_high_pct + 0.8, f'{int(r.recovered_in_next_four)}/{int(r.first_failure_conditions)}', ha='center', fontsize=6.8, color=INK)
    a.set_ylim(0, 20); a.set_ylabel('后 4 次中至少通过一次（%）'); ptitle(a, 'a', '首次失败后的挽回')
    a = ax[1]
    for i, m in enumerate(CM3):
        r = rc.loc[m]
        a.bar(i, r.same_error_pct, color=MC[m], width=0.58); a.text(i, r.same_error_pct + 2, f'{int(r.all_five_same_error)}/{int(r.all_five_fail_conditions)}', ha='center', fontsize=6.8, color=INK)
    a.set_ylim(0, 80); a.set_ylabel('5 次错误类型完全相同（%）'); ptitle(a, 'b', '5 次全失败的题目')
    a = ax[2]; oc = [('all_five_pass', '5 次全通过'), ('all_five_fail', '5 次全失败')]; bw = 0.26
    for i, m in enumerate(CM3):
        v = [fb[(fb.model == m) & (fb.outcome == o)].identical_pct_parsed_conditions.iloc[0] for o, _ in oc]
        a.bar(np.arange(2) + (i - 1) * bw, v, width=bw * 0.88, color=MC[m])
    a.set_xticks(range(2)); a.set_xticklabels([l for _, l in oc], fontsize=7.2); a.set_ylabel('5 份函数体逐字相同（%）'); a.set_ylim(0, 45); ptitle(a, 'c', '代码是否逐字重复')
    for a in ax[:2]: a.set_xticks(range(3)); a.set_xticklabels(['Deep\nSeek', 'Qwen\n2.5', 'Qwen\n3'], fontsize=6.8, linespacing=1.0)
    for a in ax: a.grid(axis='x', visible=False)
    legend_bottom(fig, [Patch(color=MC[m], label=ML[m]) for m in CM3], handlelength=1.0)
    finish(fig, 'f-persist', OUT)

# ---------------------------------------------------------------- 发现五补充：两两配对比较（森林图）
if want('f-repair-forest'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True, gridspec_kw=dict(wspace=0.1))
    comp = [(arm, 'self_review') for arm in ARMS[2:]] + [(arm, 'resample') for arm in ARMS[1:]]
    for j, mm in enumerate(RM):
        a = ax[j]
        a.axhspan(3.5, len(comp) - 0.4, color='#F5F5F5', lw=0, zorder=0)
        for i, (arm, base) in enumerate(comp):
            r = ct_[(ct_.model == mm) & (ct_.arm == arm) & (ct_.baseline == base)].iloc[0]
            sig = (r.ci_low_pp > 0) or (r.ci_high_pp < 0)
            c = AC[arm]
            c = BLK if sig else G2
            errbar(a, [r.delta_pp], [i], [r.ci_low_pp], [r.ci_high_pp], c, horizontal=True, lw=0.8)
            a.scatter(r.delta_pp, i, s=20, marker='s', color=ACC if sig else 'white', edgecolor=c, lw=0.9, zorder=3)
            a.text(15.3, i, f'{r.delta_pp:+.2f}', va='center', ha='right', fontsize=6.7, color=INK if sig else SUB, fontweight='bold' if sig else 'normal')
        zero_line(a, 'x', color=INK, lw=0.9)
        a.set_xlim(-5.5, 15.6); a.set_ylim(len(comp) - 0.4, -0.6); a.grid(axis='y', visible=False)
        a.set_xlabel('终稿强保留通过率之差（百分点）'); ptitle(a, 'ab'[j], ML[mk(mm)])
    ax[0].set_yticks(range(len(comp))); ax[0].set_yticklabels([AL[x] for x, _ in comp], fontsize=7.2)
    ax[0].annotate('相对\n自行检查', xy=(0, 1.5), xycoords=('axes fraction', 'data'), xytext=(-78, 0), textcoords='offset points', rotation=0, va='center', ha='center', fontsize=7, color=SUB, fontweight='bold', annotation_clip=False)
    ax[0].annotate('相对\n独立重采样', xy=(0, 6), xycoords=('axes fraction', 'data'), xytext=(-78, 0), textcoords='offset points', rotation=0, va='center', ha='center', fontsize=7, color=SUB, fontweight='bold', annotation_clip=False)
    hs = [Line2D([], [], marker='s', mfc=ACC, mec=BLK, ls='', markersize=5, label='95% 区间不含 0'), Line2D([], [], marker='s', mfc='white', mec=G2, ls='', markersize=5, label='95% 区间跨 0')]
    legend_bottom(fig, hs)
    finish(fig, 'f-repair-forest', OUT)

# ---------------------------------------------------------------- 发现五补充：首轮按错误类型的修复概率
if want('f-repair-trans'):
    EK = ['load', 'runtime', 'output_mismatch']; EKL = {'load': '加载失败', 'runtime': '运行异常', 'output_mismatch': '输出不匹配'}
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.55), sharey=True, gridspec_kw=dict(wspace=0.08))
    for j, mm in enumerate(RM):
        t1 = tr[(tr.model == mm) & (tr['round'] == 1)]
        mat = np.full((len(ARMS), len(EK)), np.nan); lab = {}
        for i, arm in enumerate(ARMS):
            for k, e in enumerate(EK):
                s = t1[(t1.arm == arm) & (t1['from'] == e)]; n = s['count'].sum(); p_ = s[s['to'] == 'pass']['count'].sum()
                if n > 0: mat[i, k] = p_ / n * 100; lab[(i, k)] = f'{int(p_)}/{int(n)}'
        a = ax[j]; cmap = SEQ
        tiles(a, mat, cmap, 0, 70, fmt=lambda v: '', fs=7, size=0.92, thresh=0.62, r=2.4, text=False)
        for (i, k), s in lab.items(): a.text(k, i, s, ha='center', va='center', fontsize=7.0, color=BLK)
        a.set_xticks(range(len(EK))); a.set_xticklabels([EKL[e] for e in EK], fontsize=7.2); a.xaxis.tick_top(); a.tick_params(axis='both', pad=2)
        a.set_xlabel(ML[mk(mm)], fontsize=8.4, color=INK, fontweight='bold', labelpad=5)
    ax[0].set_yticks(range(len(ARMS))); ax[0].set_yticklabels([AL[x] for x in ARMS], fontsize=7.2)
    finish(fig, 'f-repair-trans', OUT, card=False)

# ---------------------------------------------------------------- 发现五补充：逐轮增益、逐轮开销与公开—保留差距
if want('f-repair-rounds'):
    u = pd.read_csv(os.path.join(D, RDIR, 'unified-format/unified-records.csv.gz'), usecols=['model_id', 'revision_round', 'feedback_type', 'input_tokens', 'output_tokens'])
    fig, ax = plt.subplots(1, 3, figsize=(W, 2.65), gridspec_kw=dict(wspace=0.46))
    a = ax[0]; bw = 0.36
    for i, mm in enumerate(RM):
        s = sc_[(sc_.model == mm) & (sc_.arm == 'counterexample')].sort_values('round'); h = np.diff(s.passed_programs.values)
        a.bar(np.arange(1, 5) + (i - 0.5) * bw, h, width=bw * 0.88, color=MC[mk(mm)])
        for x, v in zip(np.arange(1, 5) + (i - 0.5) * bw, h): a.text(x, v + 0.6, f'{int(v)}', ha='center', fontsize=6.8, color=INK)
        print('h_r', mm, h.tolist())
    a.set_xticks(range(1, 5)); a.set_xlabel('修改轮次 $r$'); a.set_ylabel('新增通过的程序数 $h_r$'); a.set_ylim(0, 25); a.grid(axis='x', visible=False); ptitle(a, 'a', '逐轮增益（单个反例）')
    a = ax[1]
    for mm in RM:
        d = u[(u.model_id == mk(mm)) & (u.feedback_type == 'counterexample')]
        per = d.groupby('revision_round')[['input_tokens', 'output_tokens']].mean()
        a.plot(per.index, per.input_tokens + per.output_tokens, **MS(mk(mm)))
        a.plot(per.index, per.output_tokens, color=MC[mk(mm)], marker=MK[mk(mm)], ls=':', lw=1.1, markersize=3.4)
        print('tokens per round', mm, (per.input_tokens + per.output_tokens).round(0).tolist(), per.output_tokens.round(0).tolist())
    a.set_xticks(range(1, 5)); a.set_xlabel('修改轮次 $r$'); a.set_ylabel('该轮每份程序的平均 Token'); a.set_ylim(0, 2200); ptitle(a, 'b', '逐轮开销（单个反例）')
    a.text(0.05, 0.93, '实线：输入 + 输出', transform=a.transAxes, fontsize=6.6, color=SUB, va='top'); a.text(0.05, 0.84, '点线：仅输出', transform=a.transAxes, fontsize=6.6, color=SUB, va='top')
    a = ax[2]
    for mm, ls_ in zip(RM, ['-', '-']):
        for arm in ['self_review', 'counterexample', 'multi_counterexample']:
            p_ = pc_[(pc_.model == mm) & (pc_.arm == arm)].sort_values('round'); s_ = sc_[(sc_.model == mm) & (sc_.arm == arm)].sort_values('round')
            gap = (p_.rate.values - s_.rate.values) * 100
            a.plot(range(5), gap, color=AC[arm], marker=MK[mk(mm)], ls=ALS[arm], lw=1.5, markersize=3.8)
            if arm != 'self_review' or True: print('gap', mm, arm, gap.round(1).tolist())
    a.set_xticks(range(5)); a.set_xlabel('修改轮次 $r$'); a.set_ylabel('公开 − 保留通过率 $\\Gamma_r$（百分点）'); a.set_ylim(3.5, 8.5); ptitle(a, 'c', '公开测试高估的幅度')
    hs = [Patch(color=MC[mk(mm)], label=ML[mk(mm)]) for mm in RM] + [Line2D([], [], color=AC[x], ls=ALS[x], marker=AMK[x], label=AL[x]) for x in ['self_review', 'counterexample', 'multi_counterexample']] + \
         [Line2D([], [], color=SUB, marker='o', ls='', label='Qwen2.5-7B（图 c）'), Line2D([], [], color=SUB, marker='s', ls='', label='Qwen3-8B（图 c）')]
    legend_bottom(fig, hs, ncol=4, fontsize=6.9, columnspacing=1.0, handlelength=1.6)
    finish(fig, 'f-repair-rounds', OUT)

# ---------------------------------------------------------------- 发现五补充：公开测试通过即停止
if want('f-repair-stop'):
    fig, ax = plt.subplots(1, 2, figsize=(W, 2.75), sharey=True, gridspec_kw=dict(wspace=0.08))
    for j, mm in enumerate(RM):
        a = ax[j]; s = sm_[sm_.model == mm].set_index('arm').loc[ARMS]; c = MC[mk(mm)]
        for i, arm in enumerate(ARMS):
            r = s.loc[arm]
            a.plot([r.first_public_pass_mean_tokens, r.mean_chain_total_tokens], [i, i], color=G3, lw=1.6, marker='', zorder=1)
            a.scatter(r.mean_chain_total_tokens, i, s=20, color='white', edgecolor=c, lw=1.0, zorder=3)
            a.scatter(r.first_public_pass_mean_tokens, i, s=20, color=c, zorder=4)
            sv = 1 - r.first_public_pass_mean_tokens / r.mean_chain_total_tokens
            a.text(r.mean_chain_total_tokens + 220, i, f'−{sv * 100:.0f}%   通过率 {r.stopping_strong_rate * 100:.1f} / {r.final_rate * 100:.1f}', va='center', fontsize=6.5, color=INK)
        a.set_xlim(0, 12800); a.set_xticks([0, 2000, 4000, 6000]); a.set_ylim(5.6, -0.6); a.grid(axis='y', visible=False)
        a.set_xlabel('每份程序的累计 Token（输入 + 输出）'); ptitle(a, 'ab'[j], ML[mk(mm)])
        print('stop', mm, [(arm, round(s.loc[arm].first_public_pass_mean_tokens, 1), round(s.loc[arm].mean_chain_total_tokens, 1), round(s.loc[arm].stopping_strong_rate * 100, 2), round(s.loc[arm].final_rate * 100, 2)) for arm in ARMS])
    ax[0].set_yticks(range(6)); ax[0].set_yticklabels([AL[x] for x in ARMS])
    hs = [Line2D([], [], marker='o', color=G1, ls='', markersize=4.5, label='首次通过公开测试即停止'), Line2D([], [], marker='o', mfc='white', mec=G1, ls='', markersize=4.5, label='固定修改四轮'),
          Line2D([], [], color='none', label='右侧数字：节省比例，以及两种做法的强保留通过率（停止 / 四轮，%）')]
    legend_bottom(fig, hs, ncol=3, fontsize=6.9, columnspacing=0.9, handletextpad=0.2)
    finish(fig, 'f-repair-stop', OUT)

# ---------------------------------------------------------------- 第三章：源码规模
if want('f-loc'):
    loc = [('app/src（前端 JS）', 10811, ACC), ('experiments/（评测与修复协议）', 10386, BLK), ('scripts/（清洗、统计、构建）', 7080, BLK), ('app/（样式 CSS）', 5012, ACC), ('tests/（单元与浏览器回归）', 3587, G2), ('app/（HTML 与启动脚本）', 658, ACC)]
    fig, a = plt.subplots(figsize=(W * 0.74, 2.15))
    for i, (n, v, c) in enumerate(loc):
        a.barh(i, v, color=c, height=0.6); a.text(v + 180, i, f'{v:,}', va='center', fontsize=7, color=G1)
    a.set_yticks(range(len(loc))); a.set_yticklabels([n for n, _, _ in loc]); a.invert_yaxis(); a.set_xlim(0, 12800); a.grid(axis='y', visible=False)
    a.set_xlabel('代码行数（158 个文件，共 37,534 行）')
    a.legend(handles=[Patch(color=ACC, label='前端'), Patch(color=BLK, label='实验与分析'), Patch(color=G2, label='测试')], loc='lower right', handlelength=1.0)
    finish(fig, 'f-loc', OUT)
print('ALL DONE')
