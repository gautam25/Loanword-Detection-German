import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(18, 6.4))
ax.set_xlim(0, 18)
ax.set_ylim(0, 7)
ax.axis('off')

edge = '#2f2a55'
fill = '#f8f7fb'
accent = '#eae7f3'


def box(x, y, w, h, text, fc=fill, fontsize=15):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle='round,pad=0.025,rounding_size=0.16',
        linewidth=1.6, edgecolor=edge, facecolor=fc
    )
    ax.add_patch(patch)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=fontsize)
    return patch


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=16,
        linewidth=1.5, color=edge, shrinkA=1, shrinkB=1
    ))

box(0.2, 2.55, 2.5, 1.55, 'DeuPARL\n1860s-2020s', fc=accent)
box(3.2, 2.55, 2.7, 1.55, 'Length-stratified sample\nshort / medium / long')

box(6.7, 4.75, 3.2, 1.35, 'Sentence-level LLM\nbatch or one sentence')
box(6.7, 2.62, 3.2, 1.70, 'Lemma-frequency pipeline\nspaCy + unique lemmas\nNOUN / VERB / ADJ; filter NER', fc=accent, fontsize=13.2)
box(6.7, 0.85, 3.2, 1.35, 'Kaikki baseline\nexact surface lookup')

box(10.8, 4.75, 2.75, 1.35, 'Human benchmark\n68 sentences')
box(10.8, 1.50, 2.75, 1.35, 'Decade frequencies\nfull token denominator')
box(14.4, 2.70, 3.0, 1.55, 'Evaluation +\ndiachronic trends', fc=accent)

arrow(2.7, 3.325, 3.2, 3.325)
arrow(5.9, 3.325, 6.7, 5.42)
arrow(5.9, 3.325, 6.7, 3.47)
arrow(5.9, 3.325, 6.7, 1.52)

arrow(9.9, 5.42, 10.8, 5.42)
arrow(9.9, 1.52, 10.8, 2.18)
arrow(9.9, 1.85, 10.8, 5.10)
arrow(9.9, 3.47, 10.8, 2.18)
arrow(9.9, 5.05, 10.8, 2.55)

arrow(13.55, 5.42, 14.4, 3.85)
arrow(13.55, 2.18, 14.4, 3.05)

plt.tight_layout(pad=0.3)
fig.savefig('/mnt/data/_paper_update_v2/figures/pipeline.png', dpi=220, bbox_inches='tight')
