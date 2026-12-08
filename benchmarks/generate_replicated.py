#!/usr/bin/env python3
"""O5: build a REPLICATED dataset (scalability tests only, not real data).
Input : a clean CSV whose first column is city.
Output: stdout, one header then whole copies of the data until the target size
        is reached. Copy k has city "<city>_r<k>", so each copy forms its own
        groups and can be checked against the original.
Usage : python3 generate_replicated.py INPUT.csv TARGET_MB | hdfs dfs -put - PATH
"""
import sys

path, target = sys.argv[1], int(sys.argv[2]) * 1024 * 1024
with open(path, "rb") as f:
    header = f.readline()
    rows = [line.rstrip(b"\r\n").split(b",", 1) for line in f if line.strip()]

out = sys.stdout.buffer
out.write(header)
size, copy = len(header), 0
while size < target:
    copy += 1
    suffix = b"_r%04d," % copy
    block = b"".join(city + suffix + rest + b"\n" for city, rest in rows)
    out.write(block)
    size += len(block)
print(f"copies={copy} rows={copy * len(rows)} bytes={size}", file=sys.stderr)
