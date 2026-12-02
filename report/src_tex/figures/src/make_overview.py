"""共通规律图（f-common）与报告开篇总览图（teaser）。数据来自统计快照与正文已有的统计表。"""
import json, os, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image
import sys
sys.path.insert(0, os.path.dirname(__file__))
from zwstyle import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'figures', 'charts')
SNAP = os.environ.get('ZW_SNAPSHOT', '/home/claude/zw_data.json')
EXTRA = os.environ.get('ZW_EXTRA', '/home/claude/ext/explore_data.json')
setup()
d = json.load(open(SNAP)); X = json.load(open(EXTRA))
C = {}
for c in d['summary']['cells']:
    if c['dataset'] == 'reasoning':
        C[(c['model'], c['task'], c['prompt'])] = dict(acc=c['scores'][0] / c['n'] * 100, tok=c['tokens'] / c['token_n'], tr=c['truncated'] / c['n'] * 100)
P = sorted({k[2] for k in C})
COT = ['DefaultCoT', 'BeConcise', 'StepLimit(1)', 'StepLimit(2)', 'StepLimit(5)']
WL = [1, 5, 10, 15, 25, 50, 100]
SN = {'qwen': 'Qwen2.5', 'qwen3': 'Qwen3', 'deepseek': 'DeepSeek', 'hy4': 'HY4'}

# ---------------------------------------------------------------- 共通规律
def panel_cot(ax, small=False):
    rows = [(m, t) for m in M for t in TASKS]
    for i, (m, t) in enumerate(rows):
        y = len(rows) - 1 - i
        a0 = C[(m, t, 'NoCoT')]['acc']; a1 = max(C[(m, t, p)]['acc'] for p in COT)
        ax.plot([a0, a1], [y, y], color=G3, lw=1.6 if not small else 1.1, zorder=1)
        ax.scatter([a0], [y], s=16 if not small else 7, facecolor='white', edgecolor=G1, lw=0.8, zorder=2)
        ax.scatter([a1], [y], s=18 if not small else 8, color=MC[m], marker=MK[m], zorder=3)
        if not small:
            ax.text(101, y, f'+{a1 - a0:.1f}', va='center', fontsize=6.6, color=SUB)
    if not small:
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([f'{SN[m]} · {TASK[t]}' for m, t in rows][::-1], fontsize=6.6)
        ax.set_xlabel('准确率（%）')
        ax.scatter([], [], s=16, facecolor='white', edgecolor=G1, label='只给答案')
        ax.scatter([], [], s=16, color=BLK, label='分步类提示中最好的一种')
        ax.legend(loc='upper center', bbox_to_anchor=(0.45, -0.24), ncol=2, fontsize=6.4, handletextpad=0.3, columnspacing=1.2)
    else:
        ax.set_yticks([])
    ax.set_xlim(0, 110 if not small else 102); ax.grid(axis='y', visible=False)

def panel_budget(ax, small=False):
    for m in M:
        ys = [np.mean([C[(m, t, f'WordLimit({w})')]['acc'] for t in TASKS]) for w in WL]
        ax.plot(WL, ys, color=MC[m], ls=MLS[m], marker=MK[m], ms=3.2 if not small else 2, lw=1.2 if not small else 0.9, label=ML[m])
    ax.set_xscale('log'); ax.set_xticks(WL if not small else [1, 10, 100]); ax.set_xticklabels([str(w) for w in (WL if not small else [1, 10, 100])])
    ax.set_ylim(20, 100)
    ax.axvspan(0.8, 7.5, color=G4, alpha=0.45, lw=0, zorder=0)
    if not small:
        ax.text(2.4, 96, '极端上限\n见发现三', ha='center', va='top', fontsize=5.8, color=SUB)
        ax.set_xlabel('提示中的词数上限（对数刻度）'); ax.set_ylabel('三个题库的平均准确率（%）')
        ax.legend(loc='upper center', bbox_to_anchor=(0.45, -0.24), fontsize=6.2, ncol=2, columnspacing=0.8, handlelength=1.6)

def panel_strength(ax, small=False):
    off = {'qwen': -0.27, 'qwen3': -0.09, 'deepseek': 0.09, 'hy4': 0.27}
    for j, t in enumerate(TASKS):
        for m in M:
            vals = [C[(m, t, p)]['acc'] for p in P]
            x = j + off[m]
            ax.plot([x, x], [min(vals), max(vals)], color=tint(MC[m], 0.45) if MC[m] != BLK else G2, lw=1.0 if not small else 0.7)
            ax.scatter([x], [np.mean(vals)], color=MC[m], marker=MK[m], s=16 if not small else 6, zorder=3)
    ax.set_xticks(range(3)); ax.set_xticklabels([TASK[t] for t in TASKS], fontsize=6.8 if not small else 5.2)
    ax.set_ylim(10, 102); ax.grid(axis='x', visible=False)
    if not small:
        ax.set_ylabel('31 种提示的平均准确率（%）')
        ax.text(0.01, 0.03, '点为均值，竖线为 31 种提示的最低与最高', transform=ax.transAxes, fontsize=6.2, color=SUB)

def panel_trunc(ax, small=False):
    off = {'qwen': -0.3, 'qwen3': -0.1, 'deepseek': 0.1, 'hy4': 0.3}
    for j, t in enumerate(TASKS):
        for m in M:
            v = np.mean([C[(m, t, p)]['tr'] for p in P])
            ax.bar(j + off[m], v, width=0.19, color=MC[m] if m != 'hy4' else G3, edgecolor='none')
    ax.set_xticks(range(3)); ax.set_xticklabels([TASK[t] for t in TASKS], fontsize=6.8 if not small else 5.2)
    ax.grid(axis='x', visible=False)
    if not small:
        ax.set_ylabel('平均截断率（%）')
        ax.set_xticklabels([f"{TASK[t]}\n{np.mean([C[(m, t, p)]['tok'] for m in M for p in P]):.0f} Token" for t in TASKS], fontsize=6.4)
        ax.set_ylim(0, 16)

fig, axs = plt.subplots(2, 2, figsize=(W, 5.0), gridspec_kw=dict(width_ratios=[1.12, 1], hspace=0.62, wspace=0.42))
panel_cot(axs[0, 0]); axs[0, 0].set_title('(a) 分步思考：12 组全部高于只给答案', fontsize=8)
panel_budget(axs[0, 1]); axs[0, 1].set_title('(b) 词数上限越宽，准确率越高', fontsize=8)
panel_strength(axs[1, 0]); axs[1, 0].set_title('(c) 越强的模型平均分越高，波动越小', fontsize=8)
panel_trunc(axs[1, 1]); axs[1, 1].set_title('(d) 题越难，写得越长、截断越多', fontsize=8)
fig.savefig(os.path.join(OUT, 'f-common.pdf')); plt.close(fig)

# ---------------------------------------------------------------- 总览图
FW, FH = W, 4.95
fig = plt.figure(figsize=(FW, FH))
def box(x, y, w, h, no, title, sub=None):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.004,rounding_size=0.012', transform=fig.transFigure,
                                      facecolor='#FBFBFE', edgecolor=ACC, lw=0.8, linestyle=(0, (3, 2)), zorder=-10))
    fig.text(x + 0.012, y + h - 0.026, no, fontsize=7.2, color='white', fontweight='bold', va='center', ha='center',
             bbox=dict(boxstyle='circle,pad=0.18', fc=ACC, ec='none'))
    fig.text(x + 0.028, y + h - 0.026, title, fontsize=7.6, fontweight='bold', va='center', color=BLK)
    if sub: fig.text(x + w - 0.01, y + h - 0.026, sub, fontsize=5.8, va='center', ha='right', color=SUB)
def arrow(p0, p1):
    fig.patches.append(FancyArrowPatch(p0, p1, transform=fig.transFigure, arrowstyle='-|>', mutation_scale=7, lw=0.9, color=ACC))
def mini(rect):
    ax = fig.add_axes(rect)
    ax.tick_params(labelsize=4.8, length=1.5, pad=1); [s.set_linewidth(0.45) for s in ax.spines.values()]
    ax.grid(lw=0.35)
    return ax

# ① 数据采集
box(0.0, 0.535, 0.262, 0.465, '1', '数据采集', '五项组内对照实验')
fig.text(0.015, 0.905, '267,610', fontsize=14, fontweight='bold', color=ACC)
fig.text(0.168, 0.912, '条模型响应', fontsize=6.4, color=SUB)
for k, (a, b) in enumerate([('4', '个模型'), ('6', '个题库'), ('31', '种提示'), ('6', '种反馈')]):
    xx = 0.016 + (k % 2) * 0.122; yy = 0.858 - (k // 2) * 0.04
    fig.text(xx, yy, a, fontsize=9, fontweight='bold', color=BLK); fig.text(xx + 0.03 + 0.008 * (len(a) - 1), yy + 0.004, b, fontsize=6.2, color=SUB)
ax = mini([0.085, 0.585, 0.158, 0.185])
exps = [('推理与选择', 74400), ('多文档问答', 74800), ('位置扫描', 3600), ('代码生成', 90210), ('代码修复', 24600)]
ax.barh(range(5)[::-1], [v / 1000 for _, v in exps], color=[ACC, ACC2, ACC3, BLK, G2], height=0.62)
ax.set_yticks(range(5)[::-1]); ax.set_yticklabels([n for n, _ in exps], fontsize=5.2); ax.set_xticks([0, 50, 100]); ax.set_xlim(0, 118)
for i, (_, v) in enumerate(exps): ax.text(v / 1000 + 2, 4 - i, f'{v:,}', va='center', fontsize=4.6, color=SUB)
ax.grid(axis='y', visible=False)

# ② 清洗与评分
box(0.0, 0.0, 0.262, 0.515, '2', '清洗与异常排除')
items = [('21', '个统一字段，原始与派生分列'), ('3', '类缺失原因，不用 0 填补'), ('3', '处评分口径校正'),
         ('3,309', '条截断回答单独标记'), ('465', '条坏题回答移出分母')]
for k, (a, b) in enumerate(items):
    yy = 0.415 - k * 0.058
    fig.text(0.016, yy, a, fontsize=8.6, fontweight='bold', color=ACC if k in (3, 4) else BLK)
    fig.text(0.075, yy + 0.003, b, fontsize=6.0, color=SUB)
fig.patches.append(FancyBboxPatch((0.014, 0.03), 0.234, 0.072, boxstyle='round,pad=0.004,rounding_size=0.01', transform=fig.transFigure, fc=ACC4, ec='none', zorder=-5))
fig.text(0.022, 0.06, '248,586', fontsize=12, fontweight='bold', color=ACC, va='center')
fig.text(0.148, 0.06, '条统一记录\n以题为单位配对比较', fontsize=5.8, color=SUB, va='center', linespacing=1.3)

# ③ 共通规律
box(0.282, 0.3, 0.3, 0.7, '3', '共通规律', '四个模型都成立')
mini_specs = [(panel_cot, '分步思考全部提分'), (panel_budget, '上限越宽，分越高'),
              (panel_strength, '越强的模型越高越稳'), (panel_trunc, '题越难，截断越多')]
for k, (fn, cap) in enumerate(mini_specs):
    cx = 0.306 + (k % 2) * 0.143; cy = 0.655 - (k // 2) * 0.315
    ax = mini([cx, cy, 0.118, 0.225]); fn(ax, small=True)
    if fn in (panel_strength, panel_trunc): ax.set_xticklabels(['GSM', 'MATH', 'MMLU'], fontsize=4.6)
    fig.text(cx + 0.055, cy + 0.248, cap, fontsize=5.9, fontweight='bold', color=BLK, ha='center')

# ⑤ 系统
box(0.282, 0.0, 0.3, 0.28, '5', '可视分析系统“知微”')
for k, fn in enumerate(['s4-a.jpg', 'ex-scatter-low.jpg']):
    im = Image.open(os.path.join(ROOT, 'figures', 'screenshots', fn))
    ax = fig.add_axes([0.292 + k * 0.143, 0.022, 0.135, 0.2]); ax.imshow(im); ax.axis('off')
    fig.text(0.292 + k * 0.143 + 0.0675, 0.012, ['主站：七幅核心图版', '探索台：框选联动'][k], fontsize=5.2, ha='center', color=SUB)

# ④ 五项发现
box(0.602, 0.0, 0.398, 1.0, '4', '五项发现', '结论先行，数据可下钻')
rows = [('发现一', '多写有用，但越写越不值', '+14.9', 'pp / 输出每翻一倍（Qwen2.5-7B，GSM8K）'),
        ('发现二', '用中文作答，更短也更准', '+11.5', 'pp（Qwen3-8B，MATH500）'),
        ('发现三', '“只用一个词”反而写得更长', '5.1×', '输出反弹（DeepSeek，MATH500）'),
        ('发现四', '新模型的优势全在前面', '16.5→2.5', 'pp（证据第 1 位→第 20 位）'),
        ('发现五', '“再检查一遍”几乎没用', '76→85%', '终稿通过率（Qwen3-8B，自查→失败反例）')]
rh = 0.186
for k, (no, head, big, unit) in enumerate(rows):
    y0 = 0.905 - (k + 1) * rh + 0.005
    ax = mini([0.618, y0 + 0.03, 0.12, rh - 0.058])
    if k == 0:
        xs = [C[('qwen', 'gsm8k', f'WordLimit({w})')]['tok'] for w in WL] + [C[('qwen', 'gsm8k', 'DefaultCoT')]['tok']]
        ys = [C[('qwen', 'gsm8k', f'WordLimit({w})')]['acc'] for w in WL] + [C[('qwen', 'gsm8k', 'DefaultCoT')]['acc']]
        b1, b0 = np.polyfit(np.log(xs), ys, 1); xx = np.linspace(min(xs), max(xs), 50)
        ax.plot(xx, b0 + b1 * np.log(xx), color=ACC, lw=0.9); ax.scatter(xs, ys, s=4, color=BLK, zorder=3); ax.set_xscale('log'); ax.set_ylim(0, 100)
    elif k == 1:
        for j, m in enumerate(M):
            a0, a1 = C[(m, 'math500', 'DefaultCoT')]['acc'], C[(m, 'math500', 'ChineseCoT')]['acc']
            ax.plot([j, j], [a0, a1], color=G3, lw=1.2); ax.scatter([j], [a0], s=6, fc='white', ec=G1, lw=0.6, zorder=3); ax.scatter([j], [a1], s=7, color=MC[m], marker=MK[m], zorder=3)
        ax.set_xticks(range(4)); ax.set_xticklabels(['Q2.5', 'Q3', 'DS', 'HY4'], fontsize=4.4); ax.set_ylim(50, 80)
    elif k == 2:
        lims = [10, 50, 100, 500]; ys = [C[('deepseek', 'math500', f'CharLimit({l})')]['tok'] for l in lims]
        ax.plot(lims, ys, color=G1, marker='^', ms=2.5, lw=0.9); ax.set_xscale('log'); ax.set_xticks(lims); ax.set_xticklabels([str(l) for l in lims])
        ax.annotate('', xy=(10, ys[0]), xytext=(100, ys[2]), arrowprops=dict(arrowstyle='->', color=ACC, lw=0.7))
    elif k == 3:
        pos = [p['pos'] for p in X['pos9']]
        ax.plot(pos, [p['qwen'] for p in X['pos9']], color=BLK, marker='o', ms=2, lw=0.8)
        ax.plot(pos, [p['qwen3'] for p in X['pos9']], color=ACC, marker='s', ms=2, lw=0.8)
        ax.fill_between(pos, [p['qwen'] for p in X['pos9']], [p['qwen3'] for p in X['pos9']], color=ACC4, lw=0)
        ax.set_xticks([1, 10, 20])
    else:
        sc = d['feedback']['evidence']['strong_curves']
        for arm, col, ls in [('self_review', G2, '--'), ('counterexample', ACC, '-')]:
            pts = sorted([(r['round'], r['rate'] * 100) for r in sc if r['arm'] == arm and 'Qwen3' in r['model']])
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, ls=ls, lw=0.9, marker='o', ms=1.8)
        ax.set_xticks([0, 2, 4])
    fig.text(0.752, y0 + rh - 0.045, f'{no}　{head}', fontsize=6.4, fontweight='bold', color=BLK)
    fig.text(0.752, y0 + 0.062, big, fontsize=13, fontweight='bold', color=ACC)
    fig.text(0.752, y0 + 0.035, unit, fontsize=5.6, color=SUB)
    if k < 4:
        fig.lines.append(matplotlib.lines.Line2D([0.616, 0.99], [y0 - 0.003, y0 - 0.003], transform=fig.transFigure, color=G4, lw=0.5))

arrow((0.131, 0.537), (0.131, 0.515))
arrow((0.263, 0.40), (0.281, 0.40))
arrow((0.583, 0.65), (0.601, 0.65))
arrow((0.583, 0.14), (0.601, 0.14))
fig.savefig(os.path.join(OUT, 'teaser.pdf'), bbox_inches=None, pad_inches=0)
print('ok')
