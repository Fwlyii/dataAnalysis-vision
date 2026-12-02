"""报告开篇总览图（图 1-1）。图标来自 Font Awesome Free 5（SIL OFL 1.1 授权），字体文件位于 fonts/。"""
import json, os, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw
import sys
sys.path.insert(0, os.path.dirname(__file__))
from zwstyle import ACC, ACCL, ACC2, ACC3, ACC4, BLK, G1, G2, G3, G4, MC, MK, M, TASKS, setup, tint

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SNAP = os.environ.get('ZW_SNAPSHOT', '/home/claude/zw_data.json')
EXTRA = os.environ.get('ZW_EXTRA', '/home/claude/ext/explore_data.json')
setup()
FA = FontProperties(fname=os.path.join(os.path.dirname(__file__), 'fonts', 'fa-solid-900.ttf'))
I = dict(robot='\uf544', database='\uf1c0', comments='\uf086', sync='\uf2f1', server='\uf233', filecode='\uf1c9', table='\uf0ce',
         filter='\uf0b0', check='\uf560', cut='\uf0c4', ban='\uf05e', chart='\uf201', bulb='\uf0eb', ruler='\uf545', lang='\uf1ab',
         warn='\uf071', pin='\uf3c5', tools='\uf7d9', desktop='\uf390', layers='\uf5fd', brain='\uf5dc', signal='\uf012', search='\uf002',
         eye='\uf06e', star='\uf005', flask='\uf0c3', diagram='\uf542', tasks='\uf0ae')
INK, SUBC, PANEL, CARD, LINE = '#1E1B2E', '#5E5A73', '#F6F5FC', '#FFFFFF', '#DDD9F2'

d = json.load(open(SNAP)); X = json.load(open(EXTRA))
C = {}
for c in d['summary']['cells']:
    if c['dataset'] == 'reasoning':
        C[(c['model'], c['task'], c['prompt'])] = dict(acc=c['scores'][0] / c['n'] * 100, tok=c['tokens'] / c['token_n'], tr=c['truncated'] / c['n'] * 100)
P = sorted({k[2] for k in C})

FW, FH = 6.3, 4.45
fig = plt.figure(figsize=(FW, FH))
ASP = FW / FH

def rbox(x, y, w, h, fc, ec='none', lw=0.6, r=0.012, ls='-', z=-5):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', mutation_aspect=ASP, transform=fig.transFigure,
                       fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
    fig.patches.append(p); return p
def icon(x, y, key, size=7, color='white', bg=ACC, r=None, ha='center'):
    if bg:
        rr = r or size / 72 / FW * 0.95
        fig.patches.append(Circle((x, y), rr, transform=fig.transFigure, fc=bg, ec='none', zorder=2))
        # 圆在 x 方向按宽度归一化；纵向按纵横比修正
        fig.patches[-1].set_transform(matplotlib.transforms.Affine2D().scale(1, ASP) + matplotlib.transforms.Affine2D().translate(0, y - y * ASP) + fig.transFigure)
    fig.text(x, y, I[key], fontproperties=FA, fontsize=size, color=color, ha=ha, va='center', zorder=3)
def txt(x, y, s, size=6.2, color=INK, weight='normal', ha='left', va='center', **k):
    return fig.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, zorder=3, **k)
def panel(x, y, w, h, no, key, title, tag):
    rbox(x, y, w, h, PANEL, ACC, 0.7, 0.014, (0, (3, 2)), -10)
    bw = 0.036 + 0.0158 * len(title) + 0.006
    rbox(x + 0.008, y + h - 0.052, bw, 0.038, ACC, r=0.012, z=-4)
    txt(x + 0.02, y + h - 0.033, I[key], 6.6, 'white', fontproperties=FA, ha='center')
    txt(x + 0.032, y + h - 0.033, f'{title}', 7.0, 'white', 'bold')
    txt(x + w - 0.01, y + h - 0.033, tag, 5.2, ACC2, 'bold', ha='right')
def mini(rect):
    ax = fig.add_axes(rect)
    ax.patch.set_alpha(0)
    for s in ['top', 'right']: ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']: ax.spines[s].set_linewidth(0.4); ax.spines[s].set_color('#888')
    ax.tick_params(labelsize=4.3, length=1.2, pad=0.8, width=0.4, colors='#555')
    ax.grid(False)
    return ax
def arrow(p0, p1, rad=0):
    fig.patches.append(FancyArrowPatch(p0, p1, transform=fig.transFigure, arrowstyle='simple,head_length=4,head_width=5,tail_width=1.6',
                                       color=ACC3, lw=0, connectionstyle=f'arc3,rad={rad}', zorder=-3))

# ================================================================ ① 数据采集
x0, y0, w0, h0 = 0.0, 0.505, 0.255, 0.495
panel(x0, y0, w0, h0, 1, 'flask', '数据采集', 'DATA')
tiles = [('robot', '4', '受测模型'), ('database', '6', '基准题库'), ('comments', '31', '提示策略'), ('sync', '6', '反馈条件')]
for k, (ic, num, lab) in enumerate(tiles):
    tx = x0 + 0.01 + (k % 2) * 0.12; ty = y0 + h0 - 0.155 - (k // 2) * 0.1
    rbox(tx, ty, 0.112, 0.088, CARD, LINE, 0.5, 0.01)
    icon(tx + 0.021, ty + 0.044, ic, 6.6, r=0.0145)
    txt(tx + 0.042, ty + 0.055, num, 11, INK, 'bold')
    txt(tx + 0.042, ty + 0.024, lab, 5.4, SUBC)
ty = y0 + 0.012
rbox(x0 + 0.01, ty, 0.232, 0.205, CARD, LINE, 0.5, 0.01)
icon(x0 + 0.031, ty + 0.165, 'server', 6.6, r=0.0145)
txt(x0 + 0.052, ty + 0.166, '267,610', 12, ACC, 'bold')
txt(x0 + 0.168, ty + 0.163, '条模型响应', 5.6, SUBC)
txt(x0 + 0.02, ty + 0.122, '五项组内对照实验的响应构成', 4.9, SUBC)
exps = [('推理', 74400, ACC), ('问答', 74800, ACC2), ('位置', 3600, ACC3), ('生成', 90210, BLK), ('修复', 24600, G2)]
tot = sum(v for _, v, _ in exps); cx = x0 + 0.02; bwid = 0.212
for nm, v, col in exps:
    ww = bwid * v / tot
    fig.patches.append(matplotlib.patches.Rectangle((cx, ty + 0.085), ww, 0.024, transform=fig.transFigure, fc=col, ec='white', lw=0.4, zorder=2))
    cx += ww
for k, (nm, v, col) in enumerate(exps):
    lx = x0 + 0.02 + (k % 3) * 0.075; ly = ty + 0.056 - (k // 3) * 0.028
    fig.patches.append(matplotlib.patches.Rectangle((lx, ly - 0.005), 0.009, 0.011, transform=fig.transFigure, fc=col, ec='none', zorder=2))
    txt(lx + 0.013, ly, f'{nm} {v/1000:.1f}k', 4.9, SUBC)

# ================================================================ ② 清洗与异常排除
x1, y1, w1, h1 = 0.0, 0.0, 0.255, 0.49
panel(x1, y1, w1, h1, 2, 'filter', '清洗与异常排除', 'CLEAN')
steps = [('filecode', '四类原始日志', 'CSV · 46 列宽表 · JSONL · 修复轨迹'),
         ('table', '统一为 21 个字段', '原始字段与派生字段分列'),
         ('ban', '异常排除', None),
         ('check', '评分口径校正 3 处', '代码提取 · 问答评分 · 答案解析')]
sy = y1 + h1 - 0.118
for k, (ic, a, b) in enumerate(steps):
    yy = sy - k * 0.082
    rbox(x1 + 0.01, yy, 0.232, 0.066, CARD, LINE, 0.5, 0.01)
    icon(x1 + 0.03, yy + 0.033, ic, 6, r=0.013)
    if b:
        txt(x1 + 0.05, yy + 0.044, a, 6.3, INK, 'bold'); txt(x1 + 0.05, yy + 0.02, b, 4.8, SUBC)
    else:
        txt(x1 + 0.05, yy + 0.044, a, 6.3, INK, 'bold')
        for j, (ic2, s2) in enumerate([('cut', '截断 3,309 条'), ('ban', '坏题 465 条')]):
            px = x1 + 0.05 + j * 0.092
            rbox(px, yy + 0.008, 0.087, 0.022, ACC4, r=0.008)
            txt(px + 0.01, yy + 0.019, I[ic2], 4.8, ACC, fontproperties=FA, ha='center')
            txt(px + 0.02, yy + 0.019, s2, 4.8, ACC, 'bold')
    if k < 3:
        txt(x1 + 0.126, yy - 0.008, '▼', 4, ACC3, ha='center')
rbox(x1 + 0.01, y1 + 0.012, 0.232, 0.06, ACC, r=0.01)
txt(x1 + 0.03, y1 + 0.042, I['database'], 7, 'white', fontproperties=FA, ha='center')
txt(x1 + 0.05, y1 + 0.043, '248,586', 10.5, 'white', 'bold')
txt(x1 + 0.155, y1 + 0.043, '条统一记录', 5.6, ACC4)

# ================================================================ ③ 共通规律
x2, y2, w2, h2 = 0.27, 0.32, 0.315, 0.68
panel(x2, y2, w2, h2, 3, 'layers', '共通规律', 'COMMON')
cards = [('brain', '分步思考全部提分', '12 组 +3.0～70.0 pp'), ('ruler', '上限越宽分越高', '10→100 词，12 组全升'),
         ('signal', '越强越高越稳', '三个题库排序一致'), ('cut', '题越难截断越多', 'MATH500 最长最易截断')]
for k, (ic, t1, t2) in enumerate(cards):
    cx = x2 + 0.01 + (k % 2) * 0.152; cy = y2 + h2 - 0.355 - (k // 2) * 0.295
    rbox(cx, cy, 0.144, 0.285, CARD, LINE, 0.5, 0.01)
    icon(cx + 0.016, cy + 0.258, ic, 5.4, r=0.011)
    txt(cx + 0.031, cy + 0.262, t1, 5.9, INK, 'bold')
    txt(cx + 0.031, cy + 0.236, t2, 4.6, SUBC)
    ax = mini([cx + 0.022, cy + 0.03, 0.112, 0.18])
    if k == 0:
        rows = [(m, t) for m in M for t in TASKS]
        for i, (m, t) in enumerate(rows):
            yv = len(rows) - 1 - i; a0 = C[(m, t, 'NoCoT')]['acc']
            a1 = max(C[(m, t, p)]['acc'] for p in ['DefaultCoT', 'BeConcise', 'StepLimit(1)', 'StepLimit(2)', 'StepLimit(5)'])
            ax.plot([a0, a1], [yv, yv], color=ACC3, lw=1.1, solid_capstyle='round')
            ax.scatter([a0], [yv], s=4, fc='white', ec=G1, lw=0.4, zorder=3); ax.scatter([a1], [yv], s=5, color=ACC, zorder=3)
        ax.set_yticks([]); ax.set_xlim(0, 100); ax.set_xticks([0, 50, 100])
    elif k == 1:
        WL = [1, 5, 10, 15, 25, 50, 100]
        for m in M:
            ys = [np.mean([C[(m, t, f'WordLimit({w})')]['acc'] for t in TASKS]) for w in WL]
            ax.plot(WL, ys, color=MC[m], marker=MK[m], ms=1.6, lw=0.8)
        ax.axvspan(0.8, 7.5, color=G4, alpha=0.5, lw=0); ax.set_xscale('log'); ax.set_xticks([1, 10, 100]); ax.set_xticklabels(['1', '10', '100']); ax.set_ylim(20, 100)
    elif k == 2:
        for m in M:
            ys = [np.mean([C[(m, t, p)]['acc'] for p in P]) for t in TASKS]
            ax.plot(range(3), ys, color=MC[m], marker=MK[m], ms=1.8, lw=0.8)
        ax.set_xticks(range(3)); ax.set_xticklabels(['GSM', 'MATH', 'MMLU']); ax.set_ylim(40, 100)
    else:
        off = {'qwen': -0.3, 'qwen3': -0.1, 'deepseek': 0.1, 'hy4': 0.3}
        for j, t in enumerate(TASKS):
            for m in M:
                ax.bar(j + off[m], np.mean([C[(m, t, p)]['tr'] for p in P]), width=0.18, color=MC[m] if m != 'hy4' else G3)
        ax.set_xticks(range(3)); ax.set_xticklabels(['GSM', 'MATH', 'MMLU'])
# 模型图例
for k, m in enumerate(M):
    lx = x2 + 0.016 + k * 0.074; ly = y2 + 0.022
    fig.lines.append(matplotlib.lines.Line2D([lx, lx + 0.014], [ly, ly], transform=fig.transFigure, color=MC[m], lw=0.9))
    txt(lx + 0.017, ly, {'qwen': 'Qwen2.5', 'qwen3': 'Qwen3', 'deepseek': 'DeepSeek', 'hy4': 'HY4'}[m], 4.6, SUBC)

# ================================================================ ⑤ 系统
x3, y3, w3, h3 = 0.27, 0.0, 0.315, 0.305
panel(x3, y3, w3, h3, 5, 'desktop', '可视分析系统“知微”', 'SYSTEM')
def rounded(im, rad=18):
    im = im.convert('RGB'); mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], rad, fill=255)
    out = Image.new('RGBA', im.size); out.paste(im, (0, 0), mask); return out
for k, (fn, cap) in enumerate([('s4-a.jpg', '主站：七幅核心图版'), ('ex-scatter-low.jpg', '探索台：框选联动')]):
    im = rounded(Image.open(os.path.join(ROOT, 'figures', 'screenshots', fn)))
    ax = fig.add_axes([x3 + 0.012 + k * 0.152, y3 + 0.07, 0.142, 0.16]); ax.imshow(im); ax.axis('off')
    txt(x3 + 0.083 + k * 0.152, y3 + 0.05, cap, 4.9, SUBC, ha='center')
for k, (ic, s) in enumerate([('eye', '13 类视图'), ('diagram', '5 条联动'), ('chart', '45 幅统计图')]):
    px = x3 + 0.012 + k * 0.1
    rbox(px, y3 + 0.01, 0.094, 0.026, ACC4, r=0.008)
    txt(px + 0.012, y3 + 0.023, I[ic], 5, ACC, fontproperties=FA, ha='center'); txt(px + 0.024, y3 + 0.023, s, 5, ACC, 'bold')

# ================================================================ ④ 五项发现
x4, y4, w4, h4 = 0.6, 0.0, 0.4, 1.0
panel(x4, y4, w4, h4, 4, 'bulb', '五项发现', 'FINDINGS')
F = [('ruler', '发现一', '多写有用，但越写越不值', '+14.9', 'pp / 输出翻倍'),
     ('lang', '发现二', '用中文作答，更短也更准', '+11.5', 'pp · Qwen3 · MATH500'),
     ('warn', '发现三', '“只用一个词”反而写得更长', '5.1×', '输出反弹 · DeepSeek'),
     ('pin', '发现四', '新模型的优势全在前面', '16.5→2.5', 'pp · 第 1 位→第 20 位'),
     ('tools', '发现五', '“再检查一遍”几乎没用', '76→85%', '终稿通过率 · Qwen3')]
rh = 0.181
for k, (ic, tag, head, big, unit) in enumerate(F):
    yy = y4 + h4 - 0.075 - (k + 1) * rh + 0.012
    rbox(x4 + 0.01, yy, 0.38, rh - 0.014, CARD, LINE, 0.5, 0.01)
    icon(x4 + 0.033, yy + (rh - 0.014) / 2 + 0.012, ic, 8, r=0.019)
    rbox(x4 + 0.017, yy + 0.014, 0.032, 0.022, ACC4, r=0.006)
    txt(x4 + 0.033, yy + 0.025, tag, 4.6, ACC, 'bold', ha='center')
    txt(x4 + 0.062, yy + rh - 0.04, head, 6.4, INK, 'bold')
    txt(x4 + 0.062, yy + 0.06, big, 12.5, ACC, 'bold')
    txt(x4 + 0.062, yy + 0.026, unit, 4.9, SUBC)
    ax = mini([x4 + 0.265, yy + 0.03, 0.112, rh - 0.075])
    if k == 0:
        WL = [1, 5, 10, 15, 25, 50, 100]
        xs = [C[('qwen', 'gsm8k', f'WordLimit({w})')]['tok'] for w in WL] + [C[('qwen', 'gsm8k', 'DefaultCoT')]['tok']]
        ys = [C[('qwen', 'gsm8k', f'WordLimit({w})')]['acc'] for w in WL] + [C[('qwen', 'gsm8k', 'DefaultCoT')]['acc']]
        b1, b0 = np.polyfit(np.log(xs), ys, 1); xx = np.linspace(min(xs), max(xs), 60)
        ax.plot(xx, b0 + b1 * np.log(xx), color=ACC, lw=1.0); ax.scatter(xs, ys, s=3, color=BLK, zorder=3)
        ax.set_xscale('log'); ax.set_ylim(0, 100); ax.set_yticks([0, 50, 100]); ax.set_xticks([10, 100]); ax.set_xticklabels(['10', '100'])
    elif k == 1:
        for j, m in enumerate(M):
            a0, a1 = C[(m, 'math500', 'DefaultCoT')]['acc'], C[(m, 'math500', 'ChineseCoT')]['acc']
            ax.annotate('', xy=(j, a1), xytext=(j, a0), arrowprops=dict(arrowstyle='-|>', color=MC[m] if m != 'hy4' else G2, lw=0.8, mutation_scale=4))
            ax.scatter([j], [a0], s=4, fc='white', ec=G1, lw=0.4, zorder=3)
        ax.set_xticks(range(4)); ax.set_xticklabels(['Q2.5', 'Q3', 'DS', 'HY4']); ax.set_ylim(52, 80)
    elif k == 2:
        lims = [10, 50, 100, 500]; ys = [C[('deepseek', 'math500', f'CharLimit({l})')]['tok'] for l in lims]
        ax.plot(lims, ys, color=G1, marker='^', ms=2, lw=0.8); ax.fill_between(lims[:3], ys[:3], 0, color=ACC4, lw=0)
        ax.set_xscale('log'); ax.set_xticks(lims); ax.set_xticklabels(['10', '50', '100', '500']); ax.set_ylim(0, 560)
    elif k == 3:
        pos = [p['pos'] for p in X['pos9']]
        ax.fill_between(pos, [p['qwen'] for p in X['pos9']], [p['qwen3'] for p in X['pos9']], color=ACC4, lw=0)
        ax.plot(pos, [p['qwen'] for p in X['pos9']], color=BLK, lw=0.8, marker='o', ms=1.3)
        ax.plot(pos, [p['qwen3'] for p in X['pos9']], color=ACC, lw=0.8, marker='s', ms=1.3)
        ax.set_xticks([1, 10, 20])
    else:
        sc = d['feedback']['evidence']['strong_curves']
        for arm, col, ls in [('self_review', G2, '--'), ('counterexample', ACC, '-')]:
            pts = sorted([(r['round'], r['rate'] * 100) for r in sc if r['arm'] == arm and 'Qwen3' in r['model']])
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, ls=ls, lw=0.9, marker='o', ms=1.3)
        ax.set_xticks([0, 2, 4]); ax.set_ylim(72, 88)

# ================================================================ 箭头
arrow((0.127, 0.506), (0.127, 0.49))
arrow((0.256, 0.40), (0.27, 0.40))
arrow((0.586, 0.66), (0.6, 0.66))
arrow((0.586, 0.15), (0.6, 0.15))
fig.savefig(os.path.join(ROOT, 'figures', 'charts', 'teaser.pdf'), bbox_inches=None, pad_inches=0)
print('ok')
