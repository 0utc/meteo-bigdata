#!/usr/bin/env python3
"""O3 combiner and reducer (Hadoop Streaming).
Input : sorted "city|period<TAB>partial stats" lines from mapper.py.
Usage : reducer.py combine  -> merged partial stats (same format as input)
        reducer.py final    -> TSV: city, period, hours, temp avg/min/max,
                               humidity avg/min/max, precip total/max hourly
Missing results are written as \\N (NULL in Hive).
"""
import sys
from itertools import groupby

MODE = sys.argv[1]


def pick(func, a, b):
    values = [v for v in (a, b) if v is not None]
    return func(values) if values else None


def parse(text):
    p = text.split(",")
    return [[int(p[i]), float(p[i + 1]),
             float(p[i + 2]) if p[i + 2] else None,
             float(p[i + 3]) if p[i + 3] else None] for i in (0, 4, 8)]


def fmt(x):
    return "\\N" if x is None else f"{x:.4f}"


pairs = (line.rstrip("\n").split("\t", 1) for line in sys.stdin)
for key, group in groupby(pairs, key=lambda kv: kv[0]):
    total = [[0, 0.0, None, None] for _ in range(3)]
    rows = 0
    for _, value in group:
        for acc, (n, s, lo, hi) in zip(total, parse(value)):
            acc[0] += n
            acc[1] += s
            acc[2] = pick(min, acc[2], lo)
            acc[3] = pick(max, acc[3], hi)
        rows += 1
    if MODE == "combine":
        out = []
        for n, s, lo, hi in total:
            out += [str(n), repr(s), "" if lo is None else repr(lo),
                    "" if hi is None else repr(hi)]
        print(f"{key}\t{','.join(out)}")
    else:
        t, h, p = total
        city, period = key.split("|")
        # hours = number of valid temperature readings
        out = [city, period, str(t[0])]
        for n, s, lo, hi in (t, h):
            out += [fmt(s / n if n else None), fmt(lo), fmt(hi)]
        out += [fmt(p[1] if p[0] else None), fmt(p[3])]
        print("\t".join(out))
