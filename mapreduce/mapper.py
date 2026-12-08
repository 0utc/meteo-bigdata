#!/usr/bin/env python3
"""O3 mapper (Hadoop Streaming).
Input : CSV lines from /meteo/clean/weather (hourly rows, with header).
Output: "city|period<TAB>n,sum,min,max (temperature), same (humidity), same (precipitation)"
Env   : PERIOD = day | month | year
Needs : header.csv (first line of the input CSV) in the working directory.
"""
import os
import sys

LENGTH = {"day": 10, "month": 7, "year": 4}[os.environ.get("PERIOD", "day")]
VARIABLES = ["temperature_2m", "relative_humidity_2m", "precipitation"]

with open("header.csv", encoding="utf-8-sig") as f:
    header = [c.strip() for c in f.readline().split(",")]


def column(name):
    """Index of a column, accepting a unit suffix such as 'name (°C)'."""
    for i, c in enumerate(header):
        if c == name or c.startswith(name + " ("):
            return i
    sys.exit(f"Column '{name}' not found in header: {header}")


i_time, i_city = column("time"), column("city")
i_vars = [column(v) for v in VARIABLES]

for line in sys.stdin:
    row = line.strip().lstrip("\ufeff").split(",")
    if row[i_time:i_time + 1] == [header[i_time]]:
        continue  # header line
    if len(row) != len(header) or row[i_time][4:5] != "-":
        sys.stderr.write("reporter:counter:Meteo,BadRows,1\n")
        continue
    out = []
    for i in i_vars:
        try:
            x = float(row[i])
            out += ["1", repr(x), repr(x), repr(x)]
        except ValueError:  # missing value
            out += ["0", "0", "", ""]
    print(f"{row[i_city]}|{row[i_time][:LENGTH]}\t{','.join(out)}")
