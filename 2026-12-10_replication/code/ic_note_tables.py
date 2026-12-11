"""Numbers and tables of the note Inequality Cycles (note/tex/generated/).

Every number printed in the note comes from this script. It reads the outputs of icdc_dating.py and bottom_decile.py
(output/) and the published database of Realtime Inequality (data/realtimeinequality/).

Writes, in note/tex/generated/:
  numbers.tex        LaTeX macros, one per number of the text
  tab_icdc.tex       the inequality recessions (median pre-tax income per adult)
  tab_nber.tex       each NBER recession since 1947 and the recession of each chronology that overlaps it

Usage (from InequalityCycles/code/, after the scripts listed in README.md): python -I ic_note_tables.py
"""
import re
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "output"
GEN = ROOT / "note" / "tex" / "generated"
sys.path.insert(0, str(HERE))
import icdc_dating as I   # noqa: E402

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
M = {}


def mac(name, value):
    assert re.fullmatch(r"[A-Za-z]+", name), name
    assert name not in M, name
    M[name] = str(value)


def n0(x):
    return f"{x:,.0f}"


def p2(x):
    return f"{x:.2f}"


def up(x, d=2):                           # round up, for "at most"
    return f"{np.ceil(x * 10 ** d) / 10 ** d:.{d}f}"


def span(a, b):
    return f"{a}--{b}"


def month_name(tag):                      # "2005m12" -> "December 2005"
    y, m = tag.split("m")
    return f"{MONTHS[int(m) - 1]} {y}"


def signed(x, d=2):
    if round(x, d) == 0:
        return f"{0:.{d}f}"
    return f"$+{x:.{d}f}$" if x >= 0 else f"$-{abs(x):.{d}f}$"


# ---------------------------------------------------------------- data
db_all = pd.read_excel(I.RTI, sheet_name="income_wealth")
db = db_all[db_all.unit == "adult_equal_split"]
ym = db[["year", "month"]].drop_duplicates().sort_values(["year", "month"])
mac("RTIfirst", f"{MONTHS[ym.month.iloc[0] - 1]} {ym.year.iloc[0]}")
mac("RTIlast", f"{MONTHS[ym.month.iloc[-1] - 1]} {ym.year.iloc[-1]}")
last = db[(db.year == ym.year.iloc[-1]) & (db.month == ym.month.iloc[-1])]
mac("DeflLast", f"{last.deflator.iloc[0]:.3f}")
med = pd.read_csv(OUT / "median_real_income_per_adult_quarterly.csv", index_col="q")
med.index = pd.PeriodIndex(med.index, freq="Q")
b50 = pd.read_csv(OUT / "bottom50_real_income_per_adult_quarterly.csv", index_col="q")
b50.index = pd.PeriodIndex(b50.index, freq="Q")
mac("Qfirst", med.index[0])
mac("Qlast", med.index[-1])
gdp = I.fred_quarterly("GDPC1")
gpc = I.fred_quarterly("A939RX0Q048SBEA")
mac("GDPfirst", gdp.index[0])
mac("GDPlast", gdp.index[-1])
assert gpc.index[0] == gdp.index[0] and gpc.index[-1] == gdp.index[-1]

# ---------------------------------------------------------------- chronologies (three rules)
icdc = pd.read_csv(OUT / "icdc_recessions.csv")
grec = pd.read_csv(OUT / "gdp_recessions.csv")
comp = pd.read_csv(OUT / "nber_comparison.csv")
nber = pd.read_csv(I.NBER).rename(columns={"peak_quarter": "peak", "trough_quarter": "trough"})
nber47 = nber[pd.PeriodIndex(nber.trough, freq="Q") >= pd.Period("1947Q1", "Q")]
assert len(comp) == len(nber47)
p10q = pd.read_csv(OUT / "p10_real_income_per_adult_quarterly.csv", index_col="q")
p10q.index = pd.PeriodIndex(p10q.index, freq="Q")
WORD = {1: "One", 3: "Dip"}          # the two-quarter rule and the double-dip rule; the depth rule (2) below


def rec(series, k):
    r = grec if series in ("gdp", "gdp_per_capita") else icdc
    out = r[(r.series == series) & (r.definition == k)].reset_index(drop=True)
    assert not out.ongoing_at_end_of_data.any(), series
    return out


def qset(r):
    out = set()
    for a, b in zip(r.peak, r.trough):
        out |= set(pd.period_range(pd.Period(a, "Q") + 1, pd.Period(b, "Q"), freq="Q"))
    return out


def overlaps(a, b):
    """Recessions of chronology a that share a quarter with some recession of chronology b."""
    qb = qset(b)
    return [r for r in a.itertuples() if qset(pd.DataFrame([r._asdict()])) & qb]


def lst(items):
    items = list(items)
    return ", ".join(items[:-1]) + (" and " if len(items) > 1 else "") + items[-1] if items else "none"


nber_since = nber[pd.PeriodIndex(nber.trough, freq="Q") >= med.index[0]]
mac("NNberSince", len(nber_since))
mac("NNberAll", len(nber47))
first, last = med.index[1], med.index[-1]
mac("SpanFirst", first)
mac("NQSpan", len(pd.period_range(first, last, freq="Q")))
mac("NQNber", len([q for q in qset(nber) if first <= q <= last]))
ch = 100 * med.pretax_median.pct_change()
mac("MedFallQTwo", p2(-ch.loc["2020Q2"]))
mac("MedChangeQThree", p2(ch.loc["2020Q3"]))
assert ch.loc["2020Q1"] >= 0 and ch.loc["2020Q3"] >= 0
chp = 100 * med.posttax_median.pct_change()
mac("PostFallQTwo", p2(-chp.loc["2020Q2"]))
assert chp.loc["2020Q1"] >= 0 and chp.loc["2020Q3"] >= 0

for k in (1, 3):
    w = WORD[k]
    pm = rec("pretax_median", k)
    mac(f"NIcdc{w}", len(pm))
    hit = overlaps(nber_since, pm)
    mac(f"NNberOverlap{w}", len(hit))
    missed = [span(r.peak, r.trough) for r in nber_since.itertuples() if r not in hit]
    mac(f"NberMissed{w}", lst(missed))
    mac(f"NIcdcNoNber{w}", len(pm) - len(overlaps(pm, nber)))
    mac(f"NQIcdc{w}", len([q for q in qset(pm) if first <= q <= last]))
    mac(f"NIcdcShallow{w}", int((pm.fall_pct > -1).sum()))
    pt = rec("posttax_median", k)
    mac(f"NPost{w}", len(pt))
    mac(f"NPostNoPre{w}", len(pt) - len(overlaps(pt, pm)))
    mac(f"NPreNoPost{w}", len(pm) - len(overlaps(pm, pt)))
    mac(f"NPostNoNber{w}", len(pt) - len(overlaps(pt, nber)))
    for series, tag in [("gdp", "Gdp"), ("gdp_per_capita", "Gpc")]:
        r = rec(series, k)
        mac(f"N{tag}{w}", len(r))
        hit = overlaps(nber47, r)
        mac(f"N{tag}Overlap{w}", len(hit))
        mac(f"{tag}Missed{w}", lst(span(x.peak, x.trough) for x in nber47.itertuples() if x not in hit))
        extra = [span(x.peak, x.trough) for x in r.itertuples() if not qset(pd.DataFrame([x._asdict()])) & qset(nber)]
        mac(f"N{tag}Extra{w}", len(extra))
        mac(f"{tag}Extra{w}", lst(extra))
    p10 = rec("pretax_p10", k)
    mac(f"NTen{w}", len(p10))
    mac(f"NTenNoMed{w}", len(p10) - len(overlaps(p10, pm)))
    mac(f"NMedNoTen{w}", len(pm) - len(overlaps(pm, p10)))
    mac(f"NTenOverlapNber{w}", len(overlaps(nber_since[pd.PeriodIndex(nber_since.trough, freq="Q") >= p10q.index[0]],
                                             p10)))

for series, tag in [("gdp", "Gdp"), ("gdp_per_capita", "Gpc")]:     # recessions since 1976, two-quarter rule
    r = rec(series, 1)
    mac(f"N{tag}SinceOne", int((pd.PeriodIndex(r.trough, freq="Q") >= med.index[0]).sum()))

for k in (1, 3):                               # no recession of the median post-tax income in 2020
    assert not any(q.year == 2020 for q in qset(rec("posttax_median", k)))

# statements of the text that hold for the two-quarter rule and the double-dip rule
for stem in ["NIcdc", "NNberOverlap", "NberMissed", "NIcdcNoNber", "NIcdcShallow", "NPost", "NPostNoPre", "NPreNoPost",
             "NPostNoNber", "NGdp", "NGdpOverlap", "GdpMissed", "NGpcOverlap", "GpcMissed", "NTenOverlapNber"]:
    assert M[stem + "One"] == M[stem + "Dip"], stem
pm1, pm2 = rec("pretax_median", 1), rec("pretax_median", 3)      # pm2: the double-dip rule
assert qset(pm2) <= qset(pm1)
deep = pm1.nsmallest(3, "fall_pct")
for k, (_, r) in zip(["One", "Two", "Three"], deep.iterrows()):
    mac(f"Deep{k}", span(r.peak, r.trough))
    mac(f"Deep{k}Fall", p2(-r.fall_pct))
longest = pm1.loc[pm1.quarters.idxmax()]
mac("LongestIcdc", span(longest.peak, longest.trough))
mac("LongestIcdcQ", int(longest.quarters))
diff = [(a, b) for a, b in zip(pm1.peak, pm1.trough) if (a, b) not in set(zip(pm2.peak, pm2.trough))]
mac("NDiffDef", len(diff))
d2 = dict(zip(pm2.peak, pm2.trough))
assert all(a_ in d2 and d2[a_] < b_ for a_, b_ in diff)        # same peak, earlier end under the double-dip rule
mac("DiffDefOne", lst(span(a, b) for a, b in diff))
mac("DiffDefDip", lst(span(a, b) for a, b in zip(pm2.peak, pm2.trough) if (a, b) not in set(zip(pm1.peak, pm1.trough))))
g1, g2 = rec("gdp", 1), rec("gdp", 3)
assert list(zip(g1.peak, g1.trough)) == list(zip(g2.peak, g2.trough))      # the two-quarter rule and the double-dip rule agree on real GDP
gq = gdp.pct_change()
for _, r in comp[comp.gdp_def1 == "none"].iterrows():
    w_ = gq.loc[pd.Period(r.nber_peak, "Q"):pd.Period(r.nber_trough, "Q")] < 0
    assert not (w_ & w_.shift(1, fill_value=False)).any(), (r.nber_peak, list(w_))
gp = 100 * gpc.pct_change()
mac("GdpTwentyTwoQOne", signed(100 * gq.loc["2022Q1"]))
mac("GdpTwentyTwoQTwo", signed(100 * gq.loc["2022Q2"]))
mac("GpcTwentyTwoQOne", signed(gp.loc["2022Q1"]))
mac("GpcTwentyTwoQTwo", signed(gp.loc["2022Q2"]))
t1 = rec("pretax_p10", 1)
d10 = t1.nsmallest(2, "fall_pct")
mac("TenDeepOne", span(d10.peak.iloc[0], d10.trough.iloc[0]))
mac("TenDeepOneFall", p2(-d10.fall_pct.iloc[0]))
mac("TenDeepTwo", span(d10.peak.iloc[1], d10.trough.iloc[1]))
mac("TenDeepTwoFall", p2(-d10.fall_pct.iloc[1]))
ch10 = 100 * p10q.pretax_p10.pct_change()
mac("TenFallQTwo", p2(-ch10.loc["2020Q2"]))
mac("TenLast", p10q.index[-1])

# ---------------------------------------------------------------- the depth rule (rule 2)
def depth_extra(series):
    """Recessions of the depth rule that are not recessions of the two-quarter rule (single deep quarters)."""
    a1 = set(zip(rec(series, 1).peak, rec(series, 1).trough))
    d = rec(series, 2)
    x = d[[(a, b) not in a1 for a, b in zip(d.peak, d.trough)]]
    assert len(d) == len(a1) + len(x) and (x.quarters == 1).all()
    return x


mac("DepthSd", n0(I.DEPTH_SD) if float(I.DEPTH_SD).is_integer() else p2(I.DEPTH_SD))
assert I.DEPTH_SD == 2
sd_med = ch.std()
mac("DepthSdMed", p2(sd_med))
mac("DepthLimitMed", p2(I.DEPTH_SD * sd_med))
mac("DepthSdMedNoTwenty", p2(ch[[q.year != 2020 for q in ch.index]].std()))
deepq = ch[ch < -I.DEPTH_SD * sd_med]
mac("NDeepQuartersMed", len(deepq))
mac("DeepQuartersMed", lst(f"{q} ({p2(-v)} per cent)" for q, v in deepq.items()))
pmd = rec("pretax_median", 2)
xm = depth_extra("pretax_median")
assert len(xm) == 1
mac("NIcdcDepth", len(pmd))
mac("DepthExtraMed", span(xm.peak.iloc[0], xm.trough.iloc[0]))
mac("NNberOverlapDepth", len(overlaps(nber_since, pmd)))
assert len(overlaps(nber_since, pmd)) == len(nber_since)                    # every NBER recession since 1976
mac("NIcdcNoNberDepth", len(pmd) - len(overlaps(pmd, nber)))
mac("NQIcdcDepth", len([q for q in qset(pmd) if first <= q <= last]))
ptd, xp = rec("posttax_median", 2), depth_extra("posttax_median")
mac("NPostDepth", len(ptd))
mac("NPostDepthExtra", len(xp))
mac("PostDepthExtra", lst(f"{span(a, b)} ({p2(-f)} per cent)" for a, b, f in zip(xp.peak, xp.trough, xp.fall_pct)))
mac("DepthLimitPost", p2(I.DEPTH_SD * chp.std()))
for series in ("gdp", "gdp_per_capita"):                                    # the depth rule adds no recession of output
    assert len(depth_extra(series)) == 0, series
mac("DepthLimitGdp", p2(I.DEPTH_SD * (100 * gdp.pct_change()).std()))
mac("DepthLimitGpc", p2(I.DEPTH_SD * gp.std()))
xt = depth_extra("pretax_p10")
mac("NTenDepth", len(rec("pretax_p10", 2)))
mac("NTenDepthExtra", len(xt))
mac("TenDepthExtra", lst(span(a, b) for a, b in zip(xt.peak, xt.trough)))
mac("DepthLimitTen", p2(I.DEPTH_SD * ch10.std()))

# Table: inequality recessions under the depth rule, with the two-quarter rule and the double-dip rule
rows, regain = [], []
in1 = set(zip(pm1.peak, pm1.trough))
for r in pmd.itertuples():
    two = (r.peak, r.trough) in in1
    inside = [x for x in pm2.itertuples() if qset(pd.DataFrame([x._asdict()])) <= qset(pd.DataFrame([r._asdict()]))]
    d2 = "no" if not two else "same" if [(x.peak, x.trough) for x in inside] == [(r.peak, r.trough)] else \
        ", ".join(span(x.peak, x.trough) for x in inside)
    hitn = [span(x.peak, x.trough) for x in nber.itertuples()
            if qset(pd.DataFrame([x._asdict()])) & qset(pd.DataFrame([r._asdict()]))]
    x0 = med.pretax_median.to_numpy(); k0 = list(med.index.astype(str)).index(r.peak)
    later = np.where(x0[k0 + 1:] >= x0[k0])[0]        # quarters from the peak until the median is back at the peak
    regain.append(int(later[0]) + 1 if len(later) else None)
    rows.append(f"{r.peak} & {r.trough} & {r.quarters} & {p2(-r.fall_pct)} & {regain[-1] if regain[-1] else '--'} & "
                f"{'yes' if two else 'no'} & {d2} & {', '.join(hitn)} \\\\")
GEN.mkdir(parents=True, exist_ok=True)
(GEN / "tab_icdc.tex").write_text("\n".join(rows) + "\n")
known = [(g, r.peak) for g, r in zip(regain, pmd.itertuples()) if g]
mac("RegainLong", max(known)[0])
mac("RegainLongPeak", max(known)[1])
mac("NNotRegained", sum(g is None for g in regain))


def cell(x):
    return {"none": "none", "before the data": "before 1976"}.get(x, x.replace("-", "--").replace("; ", ", "))


rows = [f"{span(r.nber_peak, r.nber_trough)} & {cell(r.gdp_def1)} & {cell(r.gdp_per_capita_def1)} & "
        f"{cell(r.gdp_per_capita_def3)} & {cell(r.pretax_median_def1)} \\\\" for _, r in comp.iterrows()]
(GEN / "tab_nber.tex").write_text("\n".join(rows) + "\n")

# the median of the micro-files against the median of the database (Appendix A)
bdm = pd.read_csv(OUT / "bottom_decile_monthly.csv").sort_values(["year", "month_of_year"])
mac("MicroFirst", month_name(bdm.month.iloc[0]))
mac("MicroLast", month_name(bdm.month.iloc[-1]))
mac("NMicro", bdm.month.nunique())
dbm = db[db.group == "Middle 40%"][["year", "month", "deflator", "pretax_income_threshold"]]
pre50 = bdm[bdm.concept == "pretax"]
vv = pre50.merge(dbm, left_on=["year", "month_of_year"], right_on=["year", "month"])
assert len(vv) == len(pre50) == bdm.month.nunique()
vv["dev"] = 100 * (vv.p50 / vv.deflator / vv.pretax_income_threshold - 1)
mac("VintageEarlyMax", up(vv[vv.year < 2020].dev.abs().max(), 2))                  # "to within"
mac("VintageLateMax", p2(vv[vv.year >= 2020].dev.abs().max()))                     # "as much as"


# ---------------------------------------------------------------- peaks: the depth rule against the NBER
def peak_leads(series):
    """For each NBER recession since 1976, the quarters from the peak of the first overlapping recession of the series
    under the depth rule to the NBER peak (positive when the peak of the series comes first)."""
    d = icdc[(icdc.series == series) & (icdc.definition == 2)]
    out = []
    for npk, ntr in zip(nber.peak, nber.trough):
        npk, ntr = pd.Period(npk, "Q"), pd.Period(ntr, "Q")
        if npk < pd.Period("1976Q1", "Q"):
            continue
        ov = [pd.Period(a, "Q") for a, b in zip(d.peak, d.trough)
              if pd.Period(a, "Q") + 1 <= ntr and pd.Period(b, "Q") >= npk + 1]
        assert ov, (series, npk)                              # every NBER recession overlaps one under the depth rule
        out.append((npk - min(ov)).n)
    return out


for name, series in [("Med", "pretax_median"), ("Ten", "pretax_p10")]:
    leads = peak_leads(series)
    assert len(leads) == int(M["NNberSince"])
    before = [k for k in leads if k > 0]
    mac(f"{name}PeakBefore", len(before))
    mac(f"{name}PeakSame", sum(k == 0 for k in leads))
    mac(f"{name}PeakAfter", sum(k < 0 for k in leads))
    mac(f"{name}LeadMin", min(before))
    mac(f"{name}LeadMax", max(before))
    mac(f"{name}LagMax", -min(leads) if min(leads) < 0 else 0)
    if name == "Med":                                         # "in 2001" and "in 2020" in the Remarks
        since = [p_ for p_ in nber.peak if pd.Period(p_, "Q") >= pd.Period("1976Q1", "Q")]
        assert [p_ for p_, k in zip(since, leads) if k == 0] == ["2001Q1"]
        assert [p_ for p_, k in zip(since, leads) if k < 0] == ["2019Q4"]

# ---------------------------------------------------------------- timing: the states of two chronologies
def state(peaks, troughs, index):
    """1 in the quarters of recession (from the quarter after the peak to the trough), 0 in the other quarters."""
    out = pd.Series(0.0, index=index)
    for a_, b_ in zip(peaks, troughs):
        for q in pd.period_range(pd.Period(a_, "Q") + 1, pd.Period(b_, "Q"), freq="Q"):
            if q in out.index:
                out[q] = 1.0
    return out


def slope_t(y, x, lags=4):
    """t statistic of the slope in the regression of y on a constant and x, with a variance that allows for
    heteroskedasticity and for autocorrelation up to `lags` quarters (Bartlett weights)."""
    X = np.column_stack([np.ones(len(x)), x])
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    Xu = X * (y - X @ b)[:, None]
    S = Xu.T @ Xu
    for k in range(1, lags + 1):
        G = Xu[k:].T @ Xu[:-k]
        S += (1 - k / (lags + 1)) * (G + G.T)
    return b[1] / np.sqrt((XtXi @ S @ XtXi)[1, 1])


def timing(series, last):
    """Concordance, correlation and t statistic between the NBER state and the state of the series k quarters
    earlier (k > 0) or later (k < 0), under the depth rule."""
    index = pd.period_range(M["SpanFirst"], last, freq="Q")
    d = icdc[(icdc.series == series) & (icdc.definition == 2)]
    s_, n_ = state(d.peak, d.trough, index), state(nber.peak, nber.trough, index)
    out = {}
    for k in LEADS:
        x = s_.shift(k).dropna()
        y = n_[x.index].to_numpy()
        x = x.to_numpy()
        out[k] = (100 * (x == y).mean(), np.corrcoef(x, y)[0, 1], slope_t(y, x))
    independent = 100 * (s_.mean() * n_.mean() + (1 - s_.mean()) * (1 - n_.mean()))
    return out, independent


LEADS = [-4, -2, -1, 0, 1, 2, 4]
assert int(M["NNberSince"]) == 6                            # "a sample of six NBER recessions" in the Remarks
tm, tm_ind = timing("pretax_median", M["Qlast"])
tt, tt_ind = timing("pretax_p10", M["TenLast"])
(GEN / "tab_timing.tex").write_text("\n".join(
    f"{signed(k, 0) if k else '0'} & {tm[k][0]:.1f} & {tm[k][1]:.2f} & {tm[k][2]:.2f} & "
    f"{tt[k][0]:.1f} & {tt[k][1]:.2f} & {tt[k][2]:.2f} \\\\" for k in LEADS) + "\n")
mac("ConcZero", f"{tm[0][0]:.0f}")
mac("ConcIndependent", f"{tm_ind:.0f}")
mac("TenConcIndependent", f"{tt_ind:.0f}")
mac("RhoZero", p2(tm[0][1]))
mac("RhoLeadTwo", p2(tm[2][1]))
mac("RhoLagTwo", p2(tm[-2][1]))
# statements of the text: the correlation is highest at k = 0; for the median it is higher at a lead of k than at a
# lag of k, and for the 10th percentile the order is reversed
assert all(tm[0][1] >= tm[k][1] for k in LEADS) and all(tt[0][1] >= tt[k][1] for k in LEADS)
assert all(tm[k][1] > tm[-k][1] for k in (1, 2, 4)) and all(tt[k][1] < tt[-k][1] for k in (1, 2, 4))

# ---------------------------------------------------------------- write
head = (f"% Generated by code/ic_note_tables.py on {date.today().isoformat()}. Do not edit by hand.\n")
(GEN / "numbers.tex").write_text(head + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
print(f"{len(M)} macros written to {GEN / 'numbers.tex'}")
for k, v in M.items():
    print(f"  {k} = {v}")
