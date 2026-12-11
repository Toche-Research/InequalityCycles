"""Dating of recessions for the note Inequality Cycles, United States.

Rules. A quarter of decline is a quarter in which the value of the series is below
the value of the quarter before; any other quarter is a quarter of growth. Three rules, numbered as in the note:

- Rule 1, the two-quarter rule (duration-based). A recession starts with two or more consecutive quarters of decline.
  It ends when the series grows for two consecutive quarters, whether or not the series has regained its peak. A
  single quarter of growth between quarters of decline is part of the recession.
- Rule 2, the depth rule (amplitude-based). The recessions of the two-quarter rule, and in addition every single
  quarter of decline outside them in which the series falls by more than DEPTH_SD standard deviations of its quarterly
  changes (in per cent, over the whole sample of the series). Such a quarter is a recession of one quarter.
- Rule 3, the double-dip rule (amplitude-based, on the rebound). As the two-quarter rule, except that a single quarter
  of growth between quarters of decline ends the recession when it brings the series back to its level before the two
  quarters that precede it (the value of the quarter is at least the value three quarters earlier). The quarters of
  decline that follow then start a new recession only if there are two or more in a row.

The peak is the quarter before the first quarter of decline; the trough is the last quarter of decline before the
end of the recession. The recession covers the quarters from the quarter after the peak to the trough. The fall is
the change from the peak to the lowest quarter of the recession, in per cent. The same rules date every series:

- inequality recessions, on the median real pre-tax income per adult (the headline), with the median of post-tax
  and of disposable income dated alongside, the mean income of the bottom 50 per cent for comparison, and the 10th
  percentile of pre-tax income (from the monthly micro-files, bottom_decile.py);
- recessions of real GDP and of real GDP per capita.

The series of Realtime Inequality are used as published.

Data.
- Realtime Inequality, full database downloaded on 8 December 2026,
  data/realtimeinequality/realtimeinequality_full_database_20261208.xlsx, sheet income_wealth: monthly from January
  1976, unit "adult_equal_split", constant dollars (the column "deflator" converts to current dollars). Quarterly
  values are the means of the three monthly values, for complete quarters only. The threshold of "Middle 40%" (the
  50th to the 90th percentile) is the median.
- output/bottom_decile_monthly.csv (bottom_decile.py): the 10th percentile and the mean of the bottom 10 per cent,
  in current dollars, divided here by the deflator of the database.
- FRED: GDPC1 (real GDP) and A939RX0Q048SBEA (real GDP per capita), quarterly from 1947Q1.
- NBER peaks and troughs since 1945: data/nber/nber_cycles_1945_2020.csv.

Writes (output/): median_real_income_per_adult_quarterly.csv, bottom50_real_income_per_adult_quarterly.csv,
p10_real_income_per_adult_quarterly.csv, icdc_recessions.csv, gdp_recessions.csv, nber_comparison.csv,
summary.txt.

Usage (from InequalityCycles/code/): python -I icdc_dating.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RTI = HERE / "data" / "realtimeinequality" / "realtimeinequality_full_database_20261208.xlsx"
NBER = HERE / "data" / "nber" / "nber_cycles_1945_2020.csv"
FRED = HERE / "data" / "fred"
OUT = HERE / "output"

BOTTOM50 = {"pretax": "pretax_income_per_unit", "disposable": "disposable_income_per_unit",
            "factor": "factor_income_per_unit", "posttax": "posttax_income_per_unit"}
MEDIAN = {"pretax": "pretax_income_threshold", "posttax": "posttax_income_threshold",
          "disposable": "disposable_income_threshold"}
DEFINITIONS = (1, 2, 3)
DEPTH_SD = 2.0


def rti_quarterly(d, group, columns):
    d = d[(d["group"] == group) & (d["unit"] == "adult_equal_split")].copy()
    d["q"] = pd.PeriodIndex([f"{y}Q{k}" for y, k in zip(d["year"], d["quarter"])], freq="Q")
    n = d.groupby("q").size()
    q = d.groupby("q")[list(columns.values())].mean()
    q = q[n == 3]                     # complete quarters only
    q.columns = list(columns.keys())
    return q


def fred_quarterly(code):
    f = FRED / f"{code}.csv"
    if not f.exists():
        return None
    g = pd.read_csv(f)
    return pd.Series(g[code].to_numpy(), index=pd.PeriodIndex(pd.to_datetime(g["observation_date"]), freq="Q"))


def date_recessions(s, definition):
    """Recessions of the series s (quarterly, on a PeriodIndex) by rule 1, 2 or 3 of the module docstring."""
    x = s.to_numpy(dtype=float)
    q = s.index
    n = len(x)
    down = np.r_[False, x[1:] < x[:-1]]
    rows = []
    t = 1
    while t < n:
        if not (down[t] and t + 1 < n and down[t + 1]):
            t += 1
            continue
        peak, last_down, u, ended = t - 1, t + 1, t + 2, False
        while u < n:
            if down[u]:
                last_down = u
                u += 1
                continue
            if u + 1 >= n:                      # one quarter of growth at the end of the data
                break
            if not down[u + 1]:                 # two consecutive quarters of growth end the recession
                ended = True
                break
            if definition == 3 and x[u] >= x[u - 3]:
                ended = True                    # a strong single quarter of growth ends the recession
                break
            u += 1                              # a weak single quarter of growth is part of the recession
        trough = last_down
        span = x[peak + 1:trough + 1]
        low = peak + 1 + int(np.argmin(span))
        rows.append({"peak": str(q[peak]), "trough": str(q[trough]), "quarters": trough - peak,
                     "quarters_of_decline": int(down[peak + 1:trough + 1].sum()),
                     "lowest": str(q[low]), "fall_pct": 100 * (x[low] / x[peak] - 1),
                     "fall_peak_to_trough_pct": 100 * (x[trough] / x[peak] - 1),
                     "ongoing_at_end_of_data": not ended})
        t = trough + 1
    if definition == 2:                         # the depth rule: deep single quarters of decline outside the recessions
        ch = 100 * (x[1:] / x[:-1] - 1)
        limit = -DEPTH_SD * ch.std(ddof=1)
        inside = set()
        for r in rows:
            a, b = list(q.astype(str)).index(r["peak"]), list(q.astype(str)).index(r["trough"])
            inside |= set(range(a + 1, b + 1))
        for t in range(1, n):
            if t not in inside and ch[t - 1] < limit:
                rows.append({"peak": str(q[t - 1]), "trough": str(q[t]), "quarters": 1, "quarters_of_decline": 1,
                             "lowest": str(q[t]), "fall_pct": ch[t - 1], "fall_peak_to_trough_pct": ch[t - 1],
                             "ongoing_at_end_of_data": False})
        rows.sort(key=lambda r: pd.Period(r["peak"], "Q"))
    return pd.DataFrame(rows, columns=["peak", "trough", "quarters", "quarters_of_decline", "lowest", "fall_pct",
                                       "fall_peak_to_trough_pct", "ongoing_at_end_of_data"])


def overlapping(rec, first, last):
    """Recessions in rec whose declining quarters (peak+1 to trough) meet the quarters first to last."""
    hit = [f"{a}-{b}" for a, b in zip(rec["peak"], rec["trough"])
           if pd.Period(a, "Q") + 1 <= last and pd.Period(b, "Q") >= first]
    return "; ".join(hit) or "none"


def chronology(series):
    out = []
    for name, ser in series.items():
        for k in DEFINITIONS:
            r = date_recessions(ser.dropna(), k)
            r.insert(0, "definition", k)
            r.insert(0, "series", name)
            out.append(r)
    return pd.concat(out, ignore_index=True)


def p10_quarterly(db, b=None):
    """The 10th percentile and the bottom-10 mean of output/bottom_decile_monthly.csv (or of the frame b, in the same
    layout), constant dollars, quarterly."""
    b = pd.read_csv(OUT / "bottom_decile_monthly.csv") if b is None else b.copy()
    defl = db[db["unit"] == "adult_equal_split"].groupby(["year", "month"])["deflator"].first()
    b = b.join(defl, on=["year", "month_of_year"])
    assert b["deflator"].notna().all()
    b["q"] = pd.PeriodIndex([f"{y}Q{(m - 1) // 3 + 1}" for y, m in zip(b["year"], b["month_of_year"])], freq="Q")
    rows = {}
    for c in ["pretax", "posttax", "disposable"]:
        x = b[b["concept"] == c]
        n = x.groupby("q").size()
        for v in ["p10", "bottom10_mean"]:
            m = (x[v] / x["deflator"]).groupby(x["q"]).mean()
            rows[f"{c}_{v}"] = m[n == 3]
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    published = pd.read_excel(RTI, sheet_name="income_wealth")
    med = rti_quarterly(published, "Middle 40%", MEDIAN)
    b50 = rti_quarterly(published, "Bottom 50%", BOTTOM50)
    p10 = p10_quarterly(published)
    for frame, name in [(med.rename(columns=lambda c: c + "_median"), "median"), (b50, "bottom50"), (p10, "p10")]:
        frame.set_axis(frame.index.astype(str)).rename_axis("q").to_csv(
            OUT / f"{name}_real_income_per_adult_quarterly.csv")
    series = {**{f"{c}_median": med[c] for c in MEDIAN}, **{f"{c}_bottom50": b50[c] for c in BOTTOM50},
              "pretax_p10": p10["pretax_p10"], "posttax_p10": p10["posttax_p10"]}
    icdc = chronology(series)
    icdc.to_csv(OUT / "icdc_recessions.csv", index=False)

    gdp = {"gdp": fred_quarterly("GDPC1"), "gdp_per_capita": fred_quarterly("A939RX0Q048SBEA")}
    grec = chronology(gdp)
    grec.to_csv(OUT / "gdp_recessions.csv", index=False)

    nber = pd.read_csv(NBER)
    nber = nber[pd.PeriodIndex(nber["trough_quarter"], freq="Q") >= pd.Period("1947Q1", "Q")]
    rows = []
    for _, n in nber.iterrows():
        first, last = pd.Period(n["peak_quarter"], "Q") + 1, pd.Period(n["trough_quarter"], "Q")
        row = {"nber_peak": n["peak_quarter"], "nber_trough": n["trough_quarter"]}
        for name, rec in [("gdp", grec), ("gdp_per_capita", grec), ("pretax_median", icdc)]:
            for k in DEFINITIONS:
                r = rec[(rec["series"] == name) & (rec["definition"] == k)]
                start = series[name].index[0] if name in series else gdp[name].index[0]
                row[f"{name}_def{k}"] = overlapping(r, first, last) if last >= start else "before the data"
        rows.append(row)
    comp = pd.DataFrame(rows)
    comp.to_csv(OUT / "nber_comparison.csv", index=False)
    summary(icdc, grec, comp, {**series, **gdp})


def summary(icdc, grec, comp, series):
    """output/summary.txt: counts and deepest recessions of each chronology and definition, the comparison with the
    NBER, and the single quarters of decline larger than 5 per cent outside the recessions."""
    lines = []
    for rec in [icdc, grec]:
        for (name, k), r in rec.groupby(["series", "definition"], sort=False):
            deep = r.nsmallest(3, "fall_pct")
            lines.append(f"{name}, definition {k}: {len(r)} recessions; deepest: " + "; ".join(
                f"{a}-{b} ({c:.2f} per cent)" for a, b, c in deep[["peak", "trough", "fall_pct"]]
                .itertuples(index=False)))
    for col in [c for c in comp.columns if c not in ("nber_peak", "nber_trough")]:
        x = comp[comp[col] != "before the data"]
        missed = x[x[col] == "none"]
        lines.append(f"NBER recessions overlapped by {col}: {(x[col] != 'none').sum()} of {len(x)}; missed: "
                     + (", ".join(f"{a}-{b}" for a, b in zip(missed["nber_peak"], missed["nber_trough"])) or "none"))
    nber = pd.read_csv(NBER).rename(columns={"peak_quarter": "peak", "trough_quarter": "trough"})
    for rec in [icdc, grec]:
        for (name, k), r in rec.groupby(["series", "definition"], sort=False):
            extra = [f"{a}-{b}" for a, b in zip(r["peak"], r["trough"])
                     if overlapping(nber, pd.Period(a, "Q") + 1, pd.Period(b, "Q")) == "none"]
            lines.append(f"{name}, definition {k}: recessions with no NBER recession: {len(extra)}")
    for name, s in series.items():
        ch = 100 * s.pct_change()
        rec = icdc if name in set(icdc["series"]) else grec
        dated = rec[(rec["series"] == name) & (rec["definition"] == 1)]
        inside = set()
        for a, b in zip(dated["peak"], dated["trough"]):
            inside |= set(pd.period_range(pd.Period(a, "Q") + 1, pd.Period(b, "Q"), freq="Q"))
        big = ch[(ch < -5) & ~ch.index.isin(list(inside))]
        lines.append(f"{name}: single quarters of decline larger than 5 per cent outside the recessions of "
                     "definition 1: " + (", ".join(f"{q} ({v:.2f} per cent)" for q, v in big.items()) or "none"))
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    sys.exit(main())
