from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "normalized_trends.csv"
OUTPUT_PATH = ROOT / "figures" / "method_trends_percentage_change.png"

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

# -------------------------------------------------------------------
# Reconstruct the absolute loanword counts.
#
# rate_per_1000_tokens = count / tokens * 1000
# Therefore:
# count = rate_per_1000_tokens * tokens / 1000
#
# The final presentation calculated percentage change from these
# absolute counts, rather than from the normalized rates.
# -------------------------------------------------------------------
df["loanword_count"] = (
    df["rate_per_1000_tokens"] * df["tokens"] / 1000
).round().astype(int)

# Ensure chronological ordering before calculating percentage change.
df = df.sort_values(
    ["method", "category", "year"]
).reset_index(drop=True)

# Calculate change relative to the immediately preceding decade.
#
# The result remains a proportion:
#     -0.20 = -20%
#      1.25 = +125%
#      7.33 = +733%
df["percentage_change"] = (
    df.groupby(["method", "category"])["loanword_count"]
    .pct_change(fill_method=None)
)

# Changes following a zero count are mathematically undefined.
# The presentation displayed these cases as zero, so we reproduce
# that convention here.
df["percentage_change"] = (
    df["percentage_change"]
    .replace([np.inf, -np.inf], np.nan)
    .fillna(0.0)
)

method_labels = {
    "dictionary_exact": "Kaikki lookup",
    "gpt_5_5_batch_50": "GPT-5.5, 50 sentences",
    "gpt_5_5_lemma_frequency": "GPT-5.5, lemmatised frequency",
}

# Keep method colours fixed across every panel.
method_colors = {
    "dictionary_exact": "tab:blue",
    "gpt_5_5_batch_50": "tab:orange",
    "gpt_5_5_lemma_frequency": "tab:green",
}

category_labels = {
    "anglicism": "Anglicisms",
    "gallicism": "Gallicisms",
    "latinism": "Latinisms",
    "arabic": "Arabic-origin",
}

fig, axes = plt.subplots(
    2,
    2,
    figsize=(8.0, 3.75),
    sharex=True,
)

for ax, (category, category_title) in zip(
    axes.flat,
    category_labels.items(),
):
    subset = df[df["category"] == category]

    for method, method_label in method_labels.items():
        method_data = subset[
            subset["method"] == method
        ].sort_values("year")

        if method_data.empty:
            continue

        ax.plot(
            method_data["year"],
            method_data["percentage_change"],
            marker="o",
            markersize=2.8,
            linewidth=1.35,
            color=method_colors[method],
            label=method_label,
        )

    # Draw this once per panel, not once per method.
    ax.axhline(
        0,
        color="black",
        linewidth=0.7,
        alpha=0.7,
    )

    ax.set_title(
        category_title,
        fontsize=9,
        fontweight="bold",
    )

    ax.grid(
        axis="y",
        alpha=0.25,
        linewidth=0.55,
    )

    ax.tick_params(
        axis="x",
        rotation=35,
        labelsize=6.5,
    )
    ax.tick_params(
        axis="y",
        labelsize=6.5,
    )

    # Display proportions as percentages:
    # 0.50 becomes 50%, 3.50 becomes 350%.
    ax.yaxis.set_major_formatter(
        PercentFormatter(xmax=1.0, decimals=0)
    )

    ax.set_xticks([
        1860,
        1900,
        1940,
        1980,
        2020,
    ])

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

for ax in axes[:, 0]:
    ax.set_ylabel(
        "Change from previous decade",
        fontsize=7,
    )

for ax in axes[1, :]:
    ax.set_xlabel(
        "Decade",
        fontsize=7,
    )

handles, labels = axes[0, 0].get_legend_handles_labels()

fig.legend(
    handles,
    labels,
    loc="upper center",
    ncol=3,
    frameon=False,
    bbox_to_anchor=(0.5, 1.01),
    fontsize=7,
)

fig.tight_layout(rect=[0, 0, 1, 0.94])

fig.savefig(
    OUTPUT_PATH,
    dpi=300,
    bbox_inches="tight",
)

fig.savefig(
    OUTPUT_PATH,
    dpi=300,
    bbox_inches="tight",
)

print(f"Saved new graph to: {OUTPUT_PATH.resolve()}")


plt.close(fig)