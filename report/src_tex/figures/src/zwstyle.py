"""“知微”报告统计图的统一样式。

版式沿用第六轮：直角条形、细坐标轴、浅灰网格，不使用圆角、底板与徽标。
配色以紫色 #4A39B8（与系统界面主色一致）为唯一强调色，浅紫由它与白色混合得到，
其余只用黑、白与中性灰 #666666 / #999999 / #CCCCCC / #DDDDDD。
四个模型同时用颜色、线型与标记区分，转为灰度后仍可辨认。
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Patch, Rectangle
from matplotlib.lines import Line2D

# ------------------------------------------------------------------ 配色
ACC = '#4A39B8'          # 主色：紫（系统界面主色）
ACCL = '#6E60C6'         # 中紫（= ACC 与白色按 8:2 混合）
BLK = '#1A1A1A'          # 正文黑
G1, G2, G3, G4 = '#666666', '#999999', '#CCCCCC', '#DDDDDD'
WHITE = '#FFFFFF'
INK, SUB, MUTE = BLK, '#4D4D4D', G2
GRID = '#E6E6E6'


def tint(c, t=0.5):
    """与白色混合：t=0 为原色，t=1 为白色。"""
    r, g, b = to_rgb(c)
    return (r + (1 - r) * t, g + (1 - g) * t, b + (1 - b) * t)


ACC2, ACC3, ACC4 = tint(ACC, 0.45), tint(ACC, 0.7), tint(ACC, 0.88)
# 兼容第七轮脚本中的颜色名：全部映射到当前配色
PUR, ORA, MAG, VIO = ACC, BLK, G2, BLK
SKY, SUN, ROSE = ACC2, G3, G1
CARD = WHITE

M = ['qwen', 'qwen3', 'deepseek', 'hy4']
ML = {'qwen': 'Qwen2.5-7B', 'qwen3': 'Qwen3-8B', 'deepseek': 'DeepSeek Flash', 'hy4': 'HY4 preview'}
MC = {'qwen': BLK, 'qwen3': ACC, 'deepseek': G1, 'hy4': G2}
MK = {'qwen': 'o', 'qwen3': 's', 'deepseek': '^', 'hy4': 'D'}
MLS = {'qwen': '-', 'qwen3': '-', 'deepseek': '--', 'hy4': ':'}
TASK = {'gsm8k': 'GSM8K', 'math500': 'MATH500', 'mmlu': 'MMLU-Pro'}
TASKS = ['gsm8k', 'math500', 'mmlu']

ARMS = ['resample', 'self_review', 'pass_fail', 'diagnostic', 'counterexample', 'multi_counterexample']
AL = {'resample': '独立重采样', 'self_review': '自行检查', 'pass_fail': '仅通过状态', 'diagnostic': '错误定位诊断',
      'counterexample': '单个失败反例', 'multi_counterexample': '多个失败反例'}
# 无执行信号：灰；有执行信号：由浅到深的紫，最后一档为黑
AC = {'resample': G3, 'self_review': G2, 'pass_fail': ACC3, 'diagnostic': ACCL, 'counterexample': ACC, 'multi_counterexample': BLK}
ALS = {'resample': ':', 'self_review': '--', 'pass_fail': '-', 'diagnostic': '-', 'counterexample': '-', 'multi_counterexample': '-.'}
AMK = {'resample': 'o', 'self_review': 'o', 'pass_fail': '^', 'diagnostic': 'v', 'counterexample': 's', 'multi_counterexample': 'D'}

W = 6.22  # 版心宽度（英寸）

SEQ = LinearSegmentedColormap.from_list('zw_seq', ['#FFFFFF', ACC4, ACC3, ACC2, ACC])
GREYSEQ = LinearSegmentedColormap.from_list('zw_grey', ['#FFFFFF', G4, G3, G2, G1])


def setup():
    names = {f.name for f in fm.fontManager.ttflist}
    fam = next((n for n in ['Noto Sans CJK SC', 'Source Han Sans SC', 'Noto Sans CJK JP', 'SimHei', 'Microsoft YaHei'] if n in names), 'DejaVu Sans')
    plt.rcParams.update({
        'font.family': [fam, 'DejaVu Sans'], 'font.size': 8.2, 'axes.titlesize': 8.6, 'axes.labelsize': 8.2,
        'xtick.labelsize': 7.6, 'ytick.labelsize': 7.6, 'legend.fontsize': 7.6, 'axes.linewidth': 0.6,
        'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
        'xtick.minor.size': 0, 'ytick.minor.size': 0,
        'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#333333',
        'axes.labelcolor': '#222222', 'xtick.color': '#333333', 'ytick.color': '#333333', 'text.color': '#1A1A1A',
        'legend.frameon': False, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.5,
        'axes.axisbelow': True, 'pdf.fonttype': 3, 'axes.unicode_minus': False, 'mathtext.fontset': 'dejavusans',
        'savefig.bbox': 'tight', 'savefig.pad_inches': 0.03, 'lines.linewidth': 1.25, 'lines.markersize': 3.8,
        'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlepad': 5, 'axes.titlecolor': '#1A1A1A',
        'patch.linewidth': 0, 'figure.facecolor': 'white', 'axes.facecolor': 'white'})
    return fam


def MS(m):
    """模型的线条样式：颜色、标记与线型。"""
    return dict(color=MC[m], marker=MK[m], ls=MLS[m])


# ------------------------------------------------------------------ 图例自动摆放
def _place_legends(fig):
    todo = getattr(fig, '_zw_legends', [])
    if not todo:
        return
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    boxes = [ax.get_tightbbox(r) for ax in fig.axes]
    ys = [inv.transform((0, b.y0))[1] for b in boxes if b is not None] + [inv.transform((0, b.y1))[1] for b in boxes if b is not None]
    lo, hi = min(ys), max(ys)
    fh = fig.get_size_inches()[1]
    for where, handles, kw in todo:
        gap = kw.pop('gap', 4.0) / 72.0 / fh
        if where == 'bottom':
            fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(kw.pop('x', 0.5), lo - gap), **kw)
        else:
            fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(kw.pop('x', 0.5), hi + gap), **kw)
    fig._zw_legends = []


def legend_top(fig, handles, ncol=None, **kw):
    kw.setdefault('ncol', ncol or len(handles))
    fig._zw_legends = getattr(fig, '_zw_legends', []) + [('top', handles, kw)]


def legend_bottom(fig, handles, ncol=None, **kw):
    kw.setdefault('ncol', ncol or len(handles))
    fig._zw_legends = getattr(fig, '_zw_legends', []) + [('bottom', handles, kw)]


def finish(fig, name, out, **_ignored):
    _place_legends(fig)
    fig.savefig(os.path.join(out, name + '.pdf'))
    fig.savefig(os.path.join(out, name + '.png'), dpi=130)
    plt.close(fig)
    print('saved', name)


# ------------------------------------------------------------------ 常用部件
def ptitle(ax, letter, text, fs=8.6, **_ignored):
    ax.set_title(f'({letter}) {text}' if letter else text, loc='left', fontsize=fs, fontweight='bold')


def pill(ax, x, y, text, color=BLK, fs=7.2, ha='center', va='center', transform=None, tc=None, **kw):
    """普通文字标注（不加框）。"""
    for k in ('fc', 'pad'):
        kw.pop(k, None)
    return ax.text(x, y, text, ha=ha, va=va, fontsize=fs, color=tc or color, transform=transform or ax.transData, zorder=kw.pop('zorder', 9), **kw)


def zero_line(ax, axis='y', v=0, color=G1, lw=0.7, **kw):
    (ax.axhline if axis == 'y' else ax.axvline)(v, color=color, lw=lw, zorder=kw.pop('zorder', 1.5), **kw)


def model_handles(ms=M, line=False, **kw):
    if line:
        return [Line2D([], [], label=ML[m], **MS(m), **kw) for m in ms]
    return [Line2D([], [], color=MC[m], marker=MK[m], ls='', markersize=5, label=ML[m], **kw) for m in ms]


def model_patches(ms=M):
    return [Patch(color=MC[m], label=ML[m]) for m in ms]


def errbar(ax, x, y, lo, hi, color, horizontal=False, lw=0.7, alpha=1.0, zorder=2):
    """带端帽的误差线（lo、hi 为区间端点）。"""
    x, y, lo, hi = map(lambda v: np.atleast_1d(np.asarray(v, dtype=float)), (x, y, lo, hi))
    if horizontal:
        ax.errorbar(x, y, xerr=[x - lo, hi - x], fmt='none', ecolor=color, elinewidth=lw, capsize=1.8, capthick=lw, alpha=alpha, zorder=zorder)
    else:
        ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt='none', ecolor=color, elinewidth=lw, capsize=1.8, capthick=lw, alpha=alpha, zorder=zorder)


def tiles(a, mat, cmap, vmin, vmax, fmt='{:.2f}', fs=7.4, thresh=0.62, text=True, skip_zero=False, **_ignored):
    """矩形热力图：格内标注数值；缺失格为白色。"""
    m = np.ma.masked_invalid(np.asarray(mat, dtype=float))
    cm = cmap.copy() if hasattr(cmap, 'copy') else cmap
    cm.set_bad('white')
    a.imshow(m, cmap=cm, vmin=vmin, vmax=vmax, aspect='auto', interpolation='nearest')
    nr, nc = m.shape
    if text:
        for i in range(nr):
            for j in range(nc):
                v = mat[i, j]
                if np.isnan(v) or (skip_zero and v == 0):
                    continue
                t = (v - vmin) / (vmax - vmin) if vmax > vmin else 0
                a.text(j, i, fmt(v) if callable(fmt) else fmt.format(v), ha='center', va='center', fontsize=fs, color='white' if (t > thresh and cmap is GREYSEQ) else BLK)
    a.grid(False)
    for sp in a.spines.values():
        sp.set_visible(False)
    a.tick_params(length=0)


def mk(x):
    x = str(x).lower()
    if 'qwen3' in x: return 'qwen3'
    if 'qwen' in x: return 'qwen'
    if 'deepseek' in x: return 'deepseek'
    if 'hy4' in x or 'hunyuan' in x: return 'hy4'
    return x


def tk(x):
    x = str(x).lower()
    return 'mmlu' if 'mmlu' in x else x
