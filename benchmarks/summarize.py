#!/usr/bin/env python3
"""O5: summarise benchmark runs (mean, std over successful runs) and plot.
Input : results_*.csv from run_bench.sh (all files in this folder are merged)
Output: summary.csv, fig_time_vs_size.png, fig_spark_cores.png
Usage : python3 summarize.py
"""
import glob
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.concat(pd.read_csv(f) for f in sorted(glob.glob("results_*.csv")))
bad = df[df["status"] != "ok"]
if len(bad):
    print("WARNING: failed runs excluded:\n", bad.to_string(index=False))
df = df[df["status"] == "ok"]

s = (df.groupby(["engine", "size_mb"])
       .agg(runs=("seconds", "size"), mean_s=("seconds", "mean"),
            std_s=("seconds", "std"), output_rows=("output_rows", "max"))
       .round(1).reset_index())
s.to_csv("summary.csv", index=False)
print(s.to_string(index=False))

fig, ax = plt.subplots(figsize=(6, 4))
for e, g in s.groupby("engine"):
    ax.errorbar(g["size_mb"], g["mean_s"], yerr=g["std_s"], marker="o",
                capsize=3, label=e)
ax.set(xlabel="Replicated dataset size (MB)", ylabel="Time (s)",
       title="Daily aggregation time vs data size")
ax.legend(); ax.grid(alpha=.3); fig.tight_layout()
fig.savefig("fig_time_vs_size.png", dpi=200)

sp = s[s["engine"].isin(["spark_local1", "spark_local2"])]
if sp["engine"].nunique() == 2:
    p = sp.pivot(index="size_mb", columns="engine", values="mean_s")
    p["speedup"] = (p["spark_local1"] / p["spark_local2"]).round(2)
    print("\nSpark local[1] -> local[2] speedup:\n", p)
    fig, ax = plt.subplots(figsize=(5, 4))
    p[["spark_local1", "spark_local2"]].plot.bar(ax=ax)
    ax.set(xlabel="Replicated dataset size (MB)", ylabel="Time (s)",
           title="Spark: 1 core vs 2 cores")
    fig.tight_layout(); fig.savefig("fig_spark_cores.png", dpi=200)
