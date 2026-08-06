from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)

# ---------------- Pipeline diagram ----------------
fig, ax = plt.subplots(figsize=(10.5, 2.8))
ax.set_xlim(0, 10.5)
ax.set_ylim(0, 3)
ax.axis('off')

boxes = [
    (0.2, 1.05, 1.7, 0.9, 'DeuPARL\n1860s-2020s'),
    (2.3, 1.05, 1.8, 0.9, 'Stratified sample\nshort / medium / long'),
    (4.55, 1.55, 2.0, 0.9, 'LLM classification\nbatch or single sentence'),
    (4.55, 0.35, 2.0, 0.9, 'Kaikki baseline\nexact surface lookup'),
    (7.0, 1.05, 1.55, 0.9, 'Human benchmark\n68 sentences'),
    (8.95, 1.05, 1.35, 0.9, 'Evaluation +\ndiachronic trends'),
]
for x, y, w, h, text in boxes:
    patch = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.04,rounding_size=0.07',
                           linewidth=1.1, edgecolor='black', facecolor='white')
    ax.add_patch(patch)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=9)

arrows = [
    ((1.9,1.5),(2.3,1.5)),
    ((4.1,1.5),(4.55,2.0)),
    ((4.1,1.5),(4.55,0.8)),
    ((6.55,2.0),(7.0,1.65)),
    ((6.55,0.8),(7.0,1.35)),
    ((8.55,1.5),(8.95,1.5)),
]
for start, end in arrows:
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>', mutation_scale=12,
                                 linewidth=1.0, color='black'))

fig.tight_layout(pad=0.2)
fig.savefig(OUT / 'pipeline.png', dpi=300, bbox_inches='tight')
plt.close(fig)

# ---------------- Trend figure ----------------
trends = pd.read_csv(DATA / 'normalized_trends.csv')
label_map = {'dictionary_exact': 'Kaikki exact lookup', 'gpt_5_5_batch_50': 'Stronger LLM, 50-sentence batch'}
category_titles = [('anglicism','Anglicisms'), ('gallicism','Gallicisms'), ('latinism','Latinisms')]

fig, axes = plt.subplots(3, 1, figsize=(7.4, 8.3), sharex=True)
for ax, (cat, title) in zip(axes, category_titles):
    subset = trends[trends['category'] == cat]
    for method in ['dictionary_exact','gpt_5_5_batch_50']:
        part = subset[subset['method'] == method].sort_values('year')
        ax.plot(part['year'], part['rate_per_1000_tokens'], marker='o', linewidth=1.6,
                markersize=3.8, label=label_map[method])
    ax.set_title(title, loc='left', fontsize=10, fontweight='bold')
    ax.set_ylabel('per 1,000 tokens')
    ax.grid(True, linewidth=0.4, alpha=0.45)
axes[-1].set_xlabel('Decade')
axes[0].legend(frameon=False, fontsize=8, loc='upper left')
fig.tight_layout(h_pad=1.0)
fig.savefig(OUT / 'method_trends.png', dpi=300, bbox_inches='tight')
plt.close(fig)

# ---------------- Benchmark F1 figure ----------------
metrics = pd.read_csv(DATA / 'benchmark_metrics.csv')
method_order = ['gpt_5_5_batch_50','dictionary_exact','gpt_5_4_mini_single','gpt_5_5_single']
method_labels = ['Stronger LLM\n50 sentences','Kaikki\nexact lookup','gpt-5.4 mini\n1 sentence','Stronger LLM\n1 sentence']
wide = metrics.pivot(index='method', columns='task', values='f1').loc[method_order]

fig, ax = plt.subplots(figsize=(7.6, 3.7))
x = range(len(method_order))
width = 0.36
ax.bar([i-width/2 for i in x], wide['detection'], width=width, label='Detection F1')
ax.bar([i+width/2 for i in x], wide['strict_category'], width=width, label='Strict-category F1')
ax.set_xticks(list(x), method_labels)
ax.set_ylim(0, 1.0)
ax.set_ylabel('F1')
ax.grid(axis='y', linewidth=0.4, alpha=0.45)
ax.legend(frameon=False, fontsize=8, loc='upper left')
for i, row in enumerate(wide.itertuples()):
    ax.text(i-width/2, row.detection+0.025, f'{row.detection:.2f}', ha='center', fontsize=8)
    ax.text(i+width/2, row.strict_category+0.025, f'{row.strict_category:.2f}', ha='center', fontsize=8)
fig.tight_layout()
fig.savefig(OUT / 'benchmark_f1.png', dpi=300, bbox_inches='tight')
plt.close(fig)
