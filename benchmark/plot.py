#!/usr/bin/env python3
"""Plot error reduction against the reference system from score.py's results.csv.

  python3 benchmark/plot.py results/results.csv results/error_reduction.png
"""
import csv, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SRC, DST = sys.argv[1], sys.argv[2]
SETS = [('lit_test', 'Literary text (16,248 sentences)'), ('c4_test', 'Web text (5,020 sentences)'),
        ('news_test', 'News (18,200 sentences)')]
LABEL = {
    'rows': '96 rows (published list)',
    'rowsN+2+96': '205 rows (draft list)',
    'dyn-lit+c4': 'Warm-start: literary + web text',
    'dyn-news': 'Warm-start: news text',
    'combo2-lit+c4': '187 rows + literary/web warm-start',
    'combo3-news': '205 rows + news warm-start',
    'dyn-errw-uni': 'Warm-start: known error words only',
}
ORDER = ['rows', 'rowsN+2+96', 'dyn-lit+c4', 'dyn-news', 'combo2-lit+c4', 'combo3-news', 'dyn-errw-uni']
INK, INK2, GRID, POS, NEG = '#191919', '#666666', '#e5e5e5', '#257de0', '#9c9c9c'

rows = {(r['set'], r['system']): r for r in csv.DictReader(open(SRC))}
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang TC', 'Noto Sans CJK TC', 'DejaVu Sans']
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
for ax, (ts, title) in zip(axes, SETS):
    ys = range(len(ORDER))[::-1]
    for y, s in zip(ys, ORDER):
        r = rows[(ts, s)]
        be = int(rows[(ts, 'base')]['fair_errors']); v = 100 * (be - int(r['fair_errors'])) / be
        ax.barh(y, v, height=0.55, color=POS if v >= 0 else NEG, zorder=2)
        txt = f"{v:+.1f}%   fixed {r['fixed']} · broke {r['broken']}"
        ax.text(max(v, 0) + 0.3, y, txt, va='center', fontsize=8.5, color=INK)
    ax.axvline(0, color=INK2, lw=0.8, zorder=3)
    ax.set_xlim(-5, 29)
    ax.set_title(title, fontsize=10.5, color=INK, loc='left')
    ax.grid(axis='x', color=GRID, lw=0.6, zorder=0)
    ax.tick_params(colors=INK2, labelsize=8.5, length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_xlabel('Fewer sentences with an avoidable error (%)', fontsize=8.5, color=INK2)
axes[0].set_yticks(list(range(len(ORDER))[::-1]))
axes[0].set_yticklabels([LABEL[s] for s in ORDER], fontsize=9, color=INK)
fig.suptitle('Starter methods on Apple Zhuyin: error reduction vs. a fresh user (fair score, benchmark v1.2)',
             fontsize=11.5, color=INK, x=0.01, ha='left')
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(DST, dpi=160, facecolor='white')
print('wrote', DST)
