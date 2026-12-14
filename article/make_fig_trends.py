#!/usr/bin/env python3
"""Yearly mean temperature heatmap for the article (light background, readable).
Input : year.tsv = getmerge of /meteo/output/mr/year (default ~/dashboard_data/year.tsv)
Output: article/figures/fig_trends_heatmap.png
Usage : python3 article/make_fig_trends.py [/tmp/year.tsv]   (from the repo root)
"""
import os
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/dashboard_data/year.tsv")
cols = ["city", "year", "hours", "t_avg", "t_min", "t_max",
        "h_avg", "h_min", "h_max", "p_total", "p_max"]
y = pd.read_csv(path, sep="\t", header=None, names=cols, na_values="\\N")
heat = y.pivot(index="city", columns="year", values="t_avg")

fig, ax = plt.subplots(figsize=(3.4, 4.8))
im = ax.imshow(heat.values, aspect="auto", cmap="YlOrRd")
ax.set_yticks(range(len(heat)))
ax.set_yticklabels(heat.index, fontsize=5.5)
ax.set_xticks(range(0, heat.shape[1], 2))
ax.set_xticklabels(heat.columns[::2], fontsize=5.5, rotation=90)
cb = fig.colorbar(im, ax=ax, pad=0.02)
cb.set_label("Mean temperature (°C)", fontsize=6)
cb.ax.tick_params(labelsize=5.5)
fig.tight_layout()
os.makedirs("article/figures", exist_ok=True)
fig.savefig("article/figures/fig_trends_heatmap.png", dpi=300)
print("saved", heat.shape)
