import matplotlib.pyplot as plt
import numpy as np

methods = [
    'GPT-5.5\n50 sentences',
    'Kaikki\nlookup',
    'GPT-5.4 mini\n1 sentence',
    'GPT-5.5\n1 sentence',
    'GPT-5.5\nlemma-frequency',
]
correct = np.array([57, 11, 15, 84, 60])
wrong = np.array([11, 0, 10, 7, 7])
missed = np.array([32, 89, 75, 9, 33])

fig, ax = plt.subplots(figsize=(8.4, 3.8))
x = np.arange(len(methods))
ax.bar(x, correct, label='Correct donor category')
ax.bar(x, wrong, bottom=correct, label='Detected, wrong category')
ax.bar(x, missed, bottom=correct+wrong, label='Missed')
ax.set_ylim(0, 100)
ax.set_ylabel('Share of human-annotated loanwords (%)')
ax.set_xticks(x)
ax.set_xticklabels(methods)
ax.grid(axis='y', alpha=0.25)
ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, 1.18), frameon=False)
for i, (c, w, m) in enumerate(zip(correct, wrong, missed)):
    if c >= 7:
        ax.text(i, c/2, f'{c}%', ha='center', va='center', fontsize=8)
    if w >= 7:
        ax.text(i, c+w/2, f'{w}%', ha='center', va='center', fontsize=8)
    if m >= 7:
        ax.text(i, c+w+m/2, f'{m}%', ha='center', va='center', fontsize=8)
fig.tight_layout()
fig.savefig('/mnt/data/loanword_paper_final_revision/figures/final_gold_outcomes.png', dpi=220, bbox_inches='tight')
plt.close(fig)
