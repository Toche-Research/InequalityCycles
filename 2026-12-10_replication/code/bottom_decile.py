"""The 10th percentile and the mean of the bottom 10 per cent of income per adult, from the monthly micro-files of
Realtime Inequality.

The online database of Realtime Inequality has no group below the bottom 50 per cent, so the bottom decile is
tabulated here from the monthly micro-files (the archive microfiles.zip, update 2026-05-mouillet, linked from
https://realtimeinequality.org/methodology/), as in
programs/03-tabulate-income.do of the replication package: adults, the income of a tax unit split equally between
its members, ranked by the income concept, rank = 100,000 x (cumulated weight - weight/2) / total weight. The 10th
percentile is the lowest income at rank 10,000 or above, the mean of the bottom 10 per cent is the weighted mean
below rank 10,000. The median (rank 50,000) is tabulated as well, to check the tabulation against the database.
Every month is tabulated from the published file.

Concepts: pre-tax income (peinc), post-tax income (poinc), disposable income (dispo). Values in current dollars at
an annual rate, as in the files; icdc_dating.py converts them with the deflator of the database.

The archive is read from ../useful/microfiles.zip, or from the path in the environment variable IC_MICROFILES.

Usage (from code/): python -I bottom_decile.py <first> <last>
(indices in the sorted list of the 606 monthly files; rows are appended to output/bottom_decile_monthly.csv, and
months already in the file are skipped)
"""
import io
import os
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ZIP = Path(os.environ.get("IC_MICROFILES", HERE.parent / "useful" / "microfiles.zip"))
OUT = HERE / "output" / "bottom_decile_monthly.csv"

CONCEPTS = {"peinc": "pretax", "poinc": "posttax", "dispo": "disposable"}


def tabulate(d):
    rows = []
    e = d[["id", "weight"] + list(CONCEPTS)].copy()
    for v in CONCEPTS:
        e[v] = e.groupby("id")[v].transform("mean").astype("float64")
    for v, name in CONCEPTS.items():
        s = e.sort_values(v, kind="mergesort")
        w = s["weight"].to_numpy(dtype="float64")
        x = s[v].to_numpy(dtype="float64")
        cw = np.cumsum(w)
        rank = 1e5 * (cw - w / 2) / cw[-1]
        b = rank < 10000
        rows.append({"concept": name, "p10": float(x[rank >= 10000].min()),
                     "bottom10_mean": float(np.sum(x[b] * w[b]) / np.sum(w[b])),
                     "p50": float(x[rank >= 50000].min())})
    return rows


def main():
    first, last = int(sys.argv[1]), int(sys.argv[2])
    z = zipfile.ZipFile(ZIP)
    names = sorted([n for n in z.namelist() if n.startswith("dina-monthly-")],
                   key=lambda n: (int(n[13:17]), int(n[18:-4])))
    done = set(pd.read_csv(OUT)["month"]) if OUT.exists() else set()
    out = []
    for n in names[first:last]:
        tag = n[13:-4]
        if tag in done:
            continue
        d = pd.read_stata(io.BytesIO(z.read(n)), columns=["id", "weight"] + list(CONCEPTS))
        for r in tabulate(d):
            out.append({"month": tag, "year": int(tag[:4]), "month_of_year": int(tag[5:]), **r})
    if out:
        pd.DataFrame(out).to_csv(OUT, mode="a", header=not OUT.exists(), index=False)
    print(f"{len(out) // len(CONCEPTS)} months tabulated ({first} to {last}); {len(names)} files in the archive")


if __name__ == "__main__":
    main()
