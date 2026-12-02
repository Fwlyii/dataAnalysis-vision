"""重绘报告附录中的统计图（与正文共用 zwstyle 样式）。

用法：python3 make_appendix_charts.py <数据包根目录> <输出目录>
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zwstyle import *

D = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'charts'
os.makedirs(OUT, exist_ok=True)
setup()


def rd(p, **kw):
    return pd.read_csv(os.path.join(D, p), **kw)


PROMPTS = ['NoCoT', 'DefaultCoT', 'BeConcise', 'StepLimit(1)', 'StepLimit(2)', 'StepLimit(5)', 'ChineseCoT', 'ChineseCoT(10)', 'ChineseCoT(50)', 'ChineseCoT(100)', 'ChineseCoT(500)',
           'WordLimit(1)', 'WordLimit(5)', 'WordLimit(10)', 'WordLimit(15)', 'WordLimit(25)', 'WordLimit(50)', 'WordLimit(100)', 'CharLimit(10)', 'CharLimit(50)', 'CharLimit(100)', 'CharLimit(500)',
           'TokenLimit(10)', 'TokenLimit(50)', 'TokenLimit(100)', 'TokenLimit(500)', 'BulletPoints', 'AbbreviateWords', 'NoProperGrammar', 'NoSpaces', 'OnlyNumbers']
CM3 = ['deepseek', 'qwen', 'qwen3']
prof = rd('reports/prompt_variants/reasoning-all-prompt-profiles.csv'); prof['m'] = prof.model.map(mk); prof['t'] = prof.task.map(tk)
fit = rd('reports/story/log-fit-diagnostics.csv'); fit['m'] = fit.model.map(mk); fit['t'] = fit.task.map(tk)

# ---------------------------------------------------------------- A 首行匹配口径下的位置概览
gp = rd('reports/prompt_variants/document_qa-model-gain-by-position.csv'); gp = gp[(gp.scope == 'main19') & (gp.metric == 'paper_firstline')]
fig, ax = plt.subplots(1, 2, figsize=(W * 0.86, 2.45), sharey=True, gridspec_kw=dict(wspace=0.14))
for a, (m, pre) in zip(ax, [('qwen', 'qwen'), ('qwen3', 'qwen3')]):
    for n, sty in [(10, dict(color=tint(MC[m], 0.5), ls=(0, (3, 2)), marker='o')), (20, dict(color=MC[m], ls='-', marker=MK[m]))]:
        r = gp[gp.documents.astype(str) == str(n)].iloc[0]
        ys = [r[f'{pre}_front_pct'], r[f'{pre}_middle_pct'], r[f'{pre}_back_pct']]
        a.plot([0, 1, 2], ys, label=f'{n} 篇文档', **sty)
        if n == 20:
            for x, y in zip([0, 1, 2], ys): a.annotate(f'{y:.1f}', (x, y), xytext=(0, 7), textcoords='offset points', ha='center', fontsize=7, color=MC[m], fontweight='bold')
    a.set_xticks([0, 1, 2]); a.set_xticklabels(['首部', '中部', '尾部']); a.set_xlim(-0.35, 2.35); ptitle(a, 'ab'[m == 'qwen3'], ML[m]); a.legend(loc='lower left', fontsize=7.2)
ax[0].set_ylabel('首行匹配率（%）'); ax[0].set_ylim(48, 72)
finish(fig, 'a-docpos-firstline', OUT)

# ---------------------------------------------------------------- B1 31 种提示在代码生成与问答上的表现
ps = rd('data/raw/code_generation/source_scores/prompt_summary.csv'); ps['m'] = ps.model.map(mk)
dq = rd('reports/baseline/document_qa_prompt_summary.csv'); dq['m'] = dq.model_id.map(mk)
fig, ax = plt.subplots(1, 2, figsize=(W, 5.9), sharey=True, gridspec_kw=dict(wspace=0.08))
y = np.arange(len(PROMPTS))
for a, df, col, ms, ttl, xl in [(ax[0], ps, 'pass_at_1', CM3, '代码生成 Pass@1', 'Pass@1（%）'), (ax[1], dq, 'final_contains', ['qwen', 'qwen3'], '多文档问答末段包含率', '末段包含率（%）')]:
    for b in [5.5, 10.5, 25.5]: a.axhline(b, color=G3, lw=0.5, zorder=1)
    vals = np.array([df[df.m == m].set_index('prompt_id').reindex(PROMPTS)[col].values * 100 for m in ms])
    for i in range(len(PROMPTS)): a.plot([vals[:, i].min(), vals[:, i].max()], [i, i], color=G4, lw=1.2, zorder=2, marker='')
    for k, m in enumerate(ms):
        a.scatter(vals[k], y, marker=MK[m], color=MC[m], s=30, label=ML[m], edgecolor='white', lw=0.4, zorder=3)
    ptitle(a, 'ab'[a is ax[1]], ttl); a.set_xlabel(xl); a.legend(loc='upper center', bbox_to_anchor=(0.5, -0.075), ncol=3, fontsize=7.0, handletextpad=0.1, columnspacing=0.8)
    a.grid(axis='y', visible=False)
ax[0].set_yticks(y); ax[0].set_yticklabels(PROMPTS, fontsize=6.9); ax[0].set_ylim(len(PROMPTS) - 0.4, -0.6)
finish(fig, 'b-prompt-overview', OUT)

# ---------------------------------------------------------------- B2 两种模型比较方式
d = prof[prof.prompt == 'DefaultCoT']
fig, ax = plt.subplots(1, 2, figsize=(W, 2.65), gridspec_kw=dict(wspace=0.32, width_ratios=[0.8, 1.2]))
a = ax[0]; tm = {'gsm8k': ('o', BLK), 'math500': ('s', ACC), 'mmlu': ('^', G2)}
for t, (mk_, c) in tm.items():
    ys = [d[(d.m == m) & (d.t == t)].score_pct.iloc[0] for m in ['qwen', 'qwen3']]
    a.plot([7.61, 8.2], ys, color=c, marker=mk_, label=TASK[t])
a.set_xticks([7.61, 8.2]); a.set_xticklabels(['Qwen2.5-7B\n7.61B', 'Qwen3-8B\n8.2B'], fontsize=7.2); a.set_xlim(7.45, 8.36); a.set_ylim(50, 100)
a.set_ylabel('准确率（%）'); ptitle(a, 'a', '两个稠密模型'); a.legend(loc='lower left', fontsize=7)
a = ax[1]
for m in M:
    for t, (mk_, _) in tm.items():
        r = d[(d.m == m) & (d.t == t)].iloc[0]
        a.scatter(r.mean_tokens, r.score_pct, marker=mk_, color=MC[m], s=26, edgecolor='white', lw=0.4, zorder=3)
a.set_xlabel('平均输出 Token（DefaultCoT）'); a.set_ylabel('准确率（%）'); ptitle(a, 'b', '四个模型以输出长度为横轴'); a.set_ylim(50, 100)
a.legend(handles=[Patch(color=MC[m], label=ML[m]) for m in M] + [Line2D([], [], marker=v[0], color=SUB, ls='', label=TASK[k]) for k, v in tm.items()], loc='lower left', fontsize=6.8, ncol=2, handlelength=1.0)
finish(fig, 'b-model-compare', OUT)

# ---------------------------------------------------------------- D1 带编号的 17 组简洁分步散点
cc = rd('reports/story/concise-cross-task-points.csv'); cc['m'] = cc.model.map(mk)
TL = {'gsm8k': 'GSM8K', 'math500': 'MATH500', 'mmlu': 'MMLU-Pro', 'document_qa': '文档问答', 'code': '代码'}
fig, a = plt.subplots(figsize=(W * 0.56, 3.2))
a.axhspan(0, 14, color=ACC4, zorder=0, lw=0)
zero_line(a)
shp = {'Reasoning / MCQA': 'o', 'Document QA': 's', 'Code': '^'}
cc = cc.sort_values('delta', ascending=False).reset_index(drop=True); lines = []
for k, r in cc.iterrows():
    a.scatter(r.saving, r.delta, marker=shp.get(r.direction, 'o'), s=22, color=MC[r.m], edgecolor='white', lw=0.4, zorder=3)
    a.annotate(str(k + 1), (r.saving, r.delta), xytext=(3, 1.5), textcoords='offset points', fontsize=6, color=G1)
    lines.append(f"{k + 1:>2}  {ML[r.m]} · {TL.get(str(r.task).lower(), r.task)}（{r.saving:.0f}%，{r.delta:+.1f}）")
a.text(1.06, 1.0, '\n'.join(lines), transform=a.transAxes, va='top', fontsize=6.6, color=INK, linespacing=1.5)
a.set_xlabel('Token 节省率 $\\hat\\rho$（%）'); a.set_ylabel('配对差值 $\\hat\\Delta$（百分点）'); a.set_xlim(5, 66); a.set_ylim(-3, 14)
a.legend(handles=model_handles(), loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=7.0)
finish(fig, 'd-concise-labeled', OUT)

# ---------------------------------------------------------------- D2 问答各提示：长度—命中率，截断率
fig, ax = plt.subplots(1, 2, figsize=(W, 4.9), gridspec_kw=dict(wspace=0.5))
a = ax[0]
for m in ['qwen', 'qwen3']:
    s = dq[dq.m == m]
    a.scatter(s.mean_output_tokens, s.final_contains * 100, marker=MK[m], color=MC[m], s=22, label=ML[m], edgecolor='white', lw=0.4)
a.set_xscale('log'); a.set_xticks([3, 10, 30, 100, 300]); a.set_xticklabels(['3', '10', '30', '100', '300']); a.minorticks_off()
a.set_xlabel('平均输出 Token（对数刻度）'); a.set_ylabel('末段包含率（%）'); ptitle(a, 'a', '输出长度与命中率'); a.legend(loc='lower left', fontsize=7.2)
a = ax[1]
for m, off in [('qwen', -0.18), ('qwen3', 0.18)]:
    s = dq[dq.m == m].set_index('prompt_id').reindex(PROMPTS)
    a.barh(y + off, s.truncation_rate * 100, height=0.34, color=MC[m], label=ML[m])
a.set_yticks(y); a.set_yticklabels(PROMPTS, fontsize=6.7); a.set_ylim(len(PROMPTS) - 0.4, -0.6); a.grid(axis='y', visible=False)
a.set_xlabel('截断率（%）'); ptitle(a, 'b', '各提示的截断率'); a.legend(loc='center right', fontsize=7.2, handlelength=1.0)
finish(fig, 'd-docqa-prompts', OUT)

# ---------------------------------------------------------------- D4 代码生成：各提示与依赖层级
dl = rd('reports/prompt_variants/code-dependency-levels.csv'); dl = dl[dl.scope == 'all31'].copy(); dl['m'] = dl.model.map(mk)
LV = ['self_contained', 'slib_runnable', 'plib_runnable', 'class_runnable', 'file_runnable', 'project_runnable']
LVL = {'self_contained': '独立函数', 'slib_runnable': '标准库', 'plib_runnable': '第三方包', 'class_runnable': '类内依赖', 'file_runnable': '文件内依赖', 'project_runnable': '跨文件工程'}
LV = [l for l in LV if l in set(dl.level)]
fig, ax = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw=dict(wspace=0.32))
a = ax[0]
for m in CM3:
    s = ps[ps.m == m]
    a.scatter(s.mean_total_tokens, s.pass_at_1 * 100, marker=MK[m], color=MC[m], s=34, label=ML[m], edgecolor='white', lw=0.4)
a.set_xlabel('平均 Token（每次调用）'); a.set_ylabel('Pass@1（%）'); ptitle(a, 'a', '31 种提示的开销与通过率')
a = ax[1]; bw = 0.26
for i, m in enumerate(CM3):
    s = dl[dl.m == m].set_index('level').reindex(LV)
    a.bar(np.arange(len(LV)) + (i - 1) * bw, s.pass1_pct, width=bw * 0.88, color=MC[m])
    errbar(a, np.arange(len(LV)) + (i - 1) * bw, s.pass1_pct, s.pass1_ci_low_pct, s.pass1_ci_high_pct, INK, lw=1.0, alpha=0.55, zorder=4)
a.set_xticks(range(len(LV))); a.set_xticklabels([LVL[l] for l in LV], fontsize=6.9, rotation=22, ha='right'); a.set_ylabel('Pass@1（%）'); ptitle(a, 'b', '按依赖层级'); a.grid(axis='x', visible=False); a.set_ylim(0, None)
legend_bottom(fig, model_handles(CM3))
finish(fig, 'd-code-prompts', OUT)

# ---------------------------------------------------------------- D5 至少解出一次的题目
co = rd('reports/prompt_variants/code-coverage-overlap.csv'); co = co[co.scope == 'all31']
LC = {'__all': '全部 193 题', 'self_contained': '独立函数（30 题）', 'project_runnable': '跨文件工程（21 题）'}
fig, a = plt.subplots(figsize=(W * 0.78, 2.45))
cols = [('deepseek_covered', 'DeepSeek Flash', G1), ('qwen_covered', 'Qwen2.5-7B', BLK), ('qwen3_covered', 'Qwen3-8B', ACC), ('union', '任一模型解出', ACC3), ('intersection', '三个模型都解出', G3)]
bw = 0.15
for i, (c, lab, col) in enumerate(cols):
    v = [r[c] / r.questions * 100 for _, r in co.iterrows()]
    a.bar(np.arange(len(co)) + (i - 2) * bw, v, width=bw * 0.88, color=col, label=lab)
    for x, vv in zip(np.arange(len(co)) + (i - 2) * bw, v): a.text(x, vv + 1.5, f'{vv:.0f}', ha='center', fontsize=6.2, color=SUB)
a.set_xticks(range(len(co))); a.set_xticklabels([LC.get(l, l) for l in co.level]); a.set_ylabel('至少解出一次的题目（%）'); a.grid(axis='x', visible=False); a.set_ylim(0, 108)
legend_top(fig, [Patch(color=col, label=lab) for _, lab, col in cols], handlelength=1.0, fontsize=7.0, columnspacing=0.9)
finish(fig, 'd-code-coverage', OUT)

# ---------------------------------------------------------------- D6 / D7 代码修复：初稿与终稿区间；初稿错误分布
RDIR = 'reports/code_repair_extension/code-repair-extension-free-full-20261105-3rep-v2'
R = json.load(open(os.path.join(D, RDIR, 'results.json')))
sm = pd.DataFrame(R['summary'])
fig, ax = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, mm in zip(ax, ['Qwen/Qwen2.5-7B-Instruct', 'Qwen/Qwen3-8B']):
    s = sm[sm.model == mm].set_index('arm').reindex(ARMS); c = MC[mk(mm)]
    for i, arm in enumerate(ARMS):
        r = s.loc[arm]
        a.plot([r.final_ci[0] * 100, r.final_ci[1] * 100], [i, i], color=tint(c, 0.6), lw=2.4, solid_capstyle='butt', zorder=1, marker='')
        a.scatter(r.initial_rate * 100, i, facecolor='white', edgecolor=G1, s=20, zorder=2, lw=1.0)
        a.scatter(r.final_rate * 100, i, color=c, s=26, zorder=3, edgecolor='white', lw=0.4)
        a.text(96.4, i, f'{int(r.final_success)}/492', va='center', ha='right', fontsize=6.8, color=INK)
    a.set_xlim(68, 97); a.set_ylim(5.6, -0.6); a.grid(axis='y', visible=False)
    a.set_xlabel('强保留测试通过率（%）'); ptitle(a, 'ab'[mm.endswith('8B')], ML[mk(mm)])
ax[0].set_yticks(range(6)); ax[0].set_yticklabels([AL[x] for x in ARMS])
legend_bottom(fig, [Line2D([], [], marker='o', mfc='white', mec=G1, mew=1.4, ls='', label='第 0 轮（初稿）'), Line2D([], [], marker='o', color=G1, ls='', label='第 4 轮（终稿）'), Line2D([], [], color=G3, lw=2.4, label='第 4 轮的 95% 区间')])
finish(fig, 'd-repair-endpoints', OUT)

ie = rd(RDIR + '/initial-error-support.csv', encoding='utf-8-sig')
EK = ['syntax', 'load', 'runtime', 'timeout', 'output_mismatch']; EKL = {'syntax': '语法错误', 'load': '加载失败', 'runtime': '运行异常', 'timeout': '超时', 'output_mismatch': '输出不匹配'}
fig, a = plt.subplots(figsize=(W * 0.68, 2.2)); bw = 0.36
for i, mm in enumerate(['Qwen/Qwen2.5-7B-Instruct', 'Qwen/Qwen3-8B']):
    s = ie[ie.model == mm].set_index('error_kind').reindex(EK).initial_programs.fillna(0)
    a.barh(np.arange(len(EK)) + (i - 0.5) * bw, s, height=bw * 0.88, color=MC[mk(mm)], label=ML[mk(mm)])
    for j, v in enumerate(s): a.text(v + 1.2, j + (i - 0.5) * bw, f'{int(v)}', va='center', fontsize=6.8, color=INK)
a.set_yticks(range(len(EK))); a.set_yticklabels([EKL[e] for e in EK]); a.invert_yaxis(); a.grid(axis='y', visible=False); a.set_xlim(0, 92)
a.set_xlabel('初稿数（每个模型共 492 份）'); a.legend(loc='center right', fontsize=7.2, handlelength=1.0)
finish(fig, 'd-repair-initial', OUT)

# ---------------------------------------------------------------- J1 四个模型 × 三个题库的完整预算散点
fig, ax = plt.subplots(4, 3, figsize=(W, 7.6), sharey=True, sharex=True, gridspec_kw=dict(hspace=0.3, wspace=0.08))
for i, m in enumerate(M):
    for j, t in enumerate(TASKS):
        a = ax[i, j]; s = prof[(prof.m == m) & (prof.t == t)]
        wlm = s.prompt.str.startswith('WordLimit')
        a.scatter(s[~wlm].mean_tokens, s[~wlm].score_pct, s=17, color=tint(MC[m], 0.55), edgecolor='white', lw=0.5, zorder=2)
        a.scatter(s[wlm].mean_tokens, s[wlm].score_pct, s=22, color=MC[m], edgecolor='white', lw=0.6, zorder=3)
        for p, mm in [('DefaultCoT', 'D'), ('BeConcise', 'X')]:
            r = s[s.prompt == p].iloc[0]; a.scatter(r.mean_tokens, r.score_pct, s=32, marker=mm, color=INK, edgecolor='white', lw=0.4, zorder=4)
        f = fit[(fit.m == m) & (fit.t == t) & (fit.scope == 'all31')].iloc[0]
        xs = np.geomspace(max(s.mean_tokens.min(), 1), s.mean_tokens.max(), 40)
        a.plot(xs, f.intercept + f.log_token_slope * np.log(xs), color=MC[m], lw=0.9, ls='--', zorder=1, marker='')
        a.text(0.95, 0.08, f'$R^2={f.in_sample_r2:.2f}$', transform=a.transAxes, ha='right', fontsize=6.8, color=BLK)
        a.set_xscale('log'); a.set_xticks([1, 10, 100]); a.set_xticklabels(['1', '10', '100']); a.minorticks_off(); a.set_ylim(0, 105); a.set_xlim(0.7, 900)
        if i == 0: ptitle(a, '', TASK[t])
        if j == 0: a.set_ylabel(f'{ML[m]}\n准确率（%）', fontsize=7.6)
        if i == 3: a.set_xlabel('平均输出 Token（对数）', fontsize=7.6)
hs = [Line2D([], [], marker='o', color=G1, ls='', label='词数上限（7 种）'), Line2D([], [], marker='o', color=G3, ls='', label='其余提示'), Line2D([], [], marker='D', color=INK, ls='', label='DefaultCoT'),
      Line2D([], [], marker='X', color=INK, ls='', label='BeConcise'), Line2D([], [], color=G1, lw=0.9, ls='--', label='全部 31 种提示的对数拟合')]
legend_bottom(fig, hs, columnspacing=1.0)
finish(fig, 'j-budget-all', OUT)

# ---------------------------------------------------------------- J2 预实验的修复率与回退率
psm = rd('reports/code_repair/full/summary.csv')
PA = ['resample', 'self_review', 'pass_fail', 'counterexample']; PAL = ['独立重采样', '自行检查', '仅通过状态', '具体失败反例']
models = sorted(psm.model.unique())
fig, ax = plt.subplots(1, 2, figsize=(W * 0.86, 2.3), gridspec_kw=dict(wspace=0.2)); bw = 0.36; yy = np.arange(len(PA))
for k, (num, den, ttl, xl) in enumerate([('repaired', 'initial_failures', '修复率', '修好的错误初稿（%）'), ('regressed', 'initial_success', '回退率', '改坏的正确初稿（%）')]):
    a = ax[k]
    for i, mm in enumerate(models):
        s = psm[psm.model == mm].set_index('arm').reindex(PA); v = s[num] / s[den] * 100
        a.barh(yy + (i - 0.5) * bw, v, height=bw * 0.88, color=MC[mk(mm)], label=mm)
        for y_, vv, nn, dd in zip(yy + (i - 0.5) * bw, v, s[num], s[den]): a.text(vv + (1.0 if k == 0 else 0.15), y_, f'{int(nn)}/{int(dd)}', va='center', fontsize=6.2, color=SUB)
    a.set_yticks(yy); a.set_yticklabels(PAL if k == 0 else []); a.invert_yaxis(); a.grid(axis='y', visible=False); a.set_xlabel(xl); ptitle(a, 'ab'[k], ttl)
    a.set_xlim(0, a.get_xlim()[1] * 1.25)
legend_bottom(fig, [Patch(color=MC[mk(mm)], label=mm) for mm in models], handlelength=1.0)
finish(fig, 'j-pilot-rates', OUT)
print('ALL DONE')
