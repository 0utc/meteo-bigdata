#!/usr/bin/env python3
"""O3 verification: compare MapReduce outputs with pandas on the same data.
Inputs: /tmp/o3/input.csv and /tmp/o3/{day,month,year}.tsv
Usage : python3 verify.py
"""
import numpy as np
import pandas as pd

df = pd.read_csv("/tmp/o3/input.csv", encoding="utf-8-sig")
df.columns = [c.split(" (")[0].strip() for c in df.columns]
df = df[df["time"] != "time"]
names = ["hours", "t_avg", "t_min", "t_max", "h_avg", "h_min", "h_max",
         "p_total", "p_max"]
for v in ["temperature_2m", "relative_humidity_2m", "precipitation"]:
    df[v] = pd.to_numeric(df[v], errors="coerce")

failed = False
for period, length in [("day", 10), ("month", 7), ("year", 4)]:
    g = df.assign(period=df["time"].str[:length]).groupby(["city", "period"])
    t, h = g["temperature_2m"], g["relative_humidity_2m"]
    p = g["precipitation"]
    exp = pd.concat([t.count(), t.mean(), t.min(), t.max(), h.mean(), h.min(),
                     h.max(), p.sum(min_count=1), p.max()], axis=1)
    exp.columns = names
    got = pd.read_csv(f"/tmp/o3/{period}.tsv", sep="\t", header=None,
                      names=["city", "period"] + names, na_values="\\N",
                      dtype={"period": str}).set_index(["city", "period"])
    got = got.sort_index()
    exp = exp.sort_index()
    ok = got.index.equals(exp.index) and np.allclose(
        got.values.astype(float), exp.values.astype(float),
        atol=1e-3, rtol=0, equal_nan=True)
    failed |= not ok
    print(f"{period:5s}: MR rows={len(got)}, pandas rows={len(exp)} ->",
          "OK" if ok else "MISMATCH")
raise SystemExit(1 if failed else 0)
