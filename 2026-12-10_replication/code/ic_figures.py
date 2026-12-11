"""Figures of the note Inequality Cycles, drawn in the style of figstyle.py (labels typeset by LaTeX through the pgf backend,
legends below the axes).

Recessions other than the NBER ones are dated by icdc_dating.py under three rules: the two-quarter rule (1), the depth
rule (2) and the double-dip rule (3). Each rule has one mark and one band of the panel: the two-quarter rule is shaded dark in the top third, the depth rule
is hatched in the middle third, and the double-dip rule is shaded light in the bottom third, so that the three
chronologies can be compared quarter by quarter. NBER recessions are shaded grey over the whole height of the panel.

Figure 1   fig_dating             (a) median real pre-tax income per adult with the inequality recessions;
                                  (b) median real post-tax income per adult with the recessions of the series;
                                  (c) real GDP per capita with the recessions of real GDP per capita dated by the
                                  same rules; (d) real GDP with the NBER recessions
Figure 2   fig_timeline           the recessions of the median and of the 10th percentile of pre-tax income under the
                                  depth rule, above the NBER recessions, without the series
Figure A   fig_p10                (a) pre-tax and (b) post-tax income per adult: the 10th percentile, which dates
                                  the recessions shaded
Saved, not in the note: fig_median_nber, fig_median_percapita and fig_pretax_posttax (pairs of the panels of
Figure 1), and fig_median_nber_party (panels (a) and (c) of Figure 1 with three bars below the dates, blue for
Democratic and red for Republican: the President, the House majority and the Senate majority, from
party_control.py).

Reads  data/fred/GDPC1.csv, data/fred/A939RX0Q048SBEA.csv, data/nber/nber_cycles_1945_2020.csv, and the outputs of
       icdc_dating.py and party_control.py.
Writes output/figures/<name>.pdf for the note and output/figures/<name>.png as a draft.

A recession is shaded from the start of the quarter after the peak to the end of the trough quarter, the convention
of the FRED indicator USRECQ. Quarterly values are plotted at the middle of their quarter, because the income series
are quarterly means.

Usage (from InequalityCycles/code/): python -I ic_figures.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import figstyle as S  # selects the pgf backend; must precede pyplot

import matplotlib.dates as mdates          # noqa: E402
import matplotlib.pyplot as plt            # noqa: E402
import matplotlib.ticker as mticker        # noqa: E402
import pandas as pd                        # noqa: E402
from matplotlib.lines import Line2D        # noqa: E402
from matplotlib.patches import Patch       # noqa: E402

import party_control                       # noqa: E402

OUT = HERE / "output" / "figures"
WIDTH = 6.5                                # inches: the text width of the note
PANEL = 2.45                               # inches: the height of one panel
COLOUR = {"nber": S.GRID, "rule": S.PERCAP}
# one mark and one band (bottom and top, as shares of the height of the panel) for each rule
RULES = [(1, "two-quarter rule", dict(color=S.PERCAP, alpha=0.60, lw=0), (2 / 3, 1.0)),
         (2, "depth rule", dict(facecolor="none", edgecolor=S.PERCAP, hatch="/" * 12, lw=0), (1 / 3, 2 / 3)),
         (3, "double-dip rule", dict(color=S.PERCAP, alpha=0.27, lw=0), (0.0, 1 / 3))]
NAME = {"nber": "NBER recession", "icdc": "inequality recession", "panel": "recession of the series",
        "median": "recession of the median income", "gdp_per_capita": "recession of real GDP per capita"}
LEGEND = dict(loc="upper center", handlelength=2.6, borderaxespad=0.0)


def mid(index):
    p = pd.PeriodIndex(index, freq="Q")
    return p.start_time + (p.end_time - p.start_time) / 2


def fred(code, start):
    f = HERE / "data" / "fred" / f"{code}.csv"
    if not f.exists():
        return None
    g = pd.read_csv(f)
    s = pd.Series(g[code].to_numpy(), index=pd.PeriodIndex(pd.to_datetime(g["observation_date"]), freq="Q"))
    return s[s.index >= pd.Period(start, "Q")]


def thousands_ticks(ax, s, scale):
    """Log axis with ticks at 1, 2, 5, 10, ... when that gives three or more, else at a finer set."""
    lo, hi = s.min() / scale, s.max() / scale
    m = (hi / lo) ** 0.05             # the default margin of 5 per cent of the log range
    ticks = []
    for candidates in [(1, 2, 5, 10, 20, 50, 100), (1, 1.5, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60, 70, 100)]:
        ticks = [t for t in candidates if lo / m <= t <= hi * m]
        if len(ticks) >= 3:
            break
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(mticker.FixedLocator([t * scale for t in ticks]))
    ax.yaxis.set_minor_locator(mticker.NullLocator())
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x / scale:g}"))


def quarters(rec):
    out = set()
    for p, t in zip(rec["peak"], rec["trough"]):
        out |= set(pd.period_range(pd.Period(p, "Q") + 1, pd.Period(t, "Q"), freq="Q"))
    return out


def blocks(qs):
    """Runs of consecutive quarters, as (first, last)."""
    qs = sorted(qs)
    runs = []
    for q in qs:
        if runs and q == runs[-1][1] + 1:
            runs[-1][1] = q
        else:
            runs.append([q, q])
    return runs


def layers_of(rec, key, start):
    """The marks of a chronology, as (quarters, style, label, band). NBER: one shade over the whole height. Other
    chronologies: one mark and one band for each of the three rules (RULES)."""
    first = pd.Period(start, "Q")
    if key == "nber":
        out = [(quarters(rec), dict(color=COLOUR["nber"], alpha=1.0, lw=0), NAME["nber"], (0.0, 1.0))]
    else:
        out = [(quarters(rec[rec["definition"] == d]), style, label, band) for d, label, style, band in RULES]
        assert out[2][0] <= out[0][0] <= out[1][0], "the rules are not nested"
    return [(set(q for q in qs if q >= first), style, label, band) for qs, style, label, band in out]


def shade(ax, rec, key, start):
    for qs, style, _, (lo, hi) in layers_of(rec, key, start):
        for a, b in blocks(qs):
            ax.axvspan(a.start_time, (b + 1).start_time, ymin=lo, ymax=hi, zorder=0, **style)


def patches(rec, key, start):
    return [Patch(label=label, **style) for _, style, label, _ in layers_of(rec, key, start)]


def decades(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator(10))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.xaxis.set_minor_locator(mdates.YearLocator(1))


class Inputs:
    def __init__(self):
        o = HERE / "output"
        self.gdp_rec = pd.read_csv(o / "gdp_recessions.csv")
        self.icdc = pd.read_csv(o / "icdc_recessions.csv")
        n = pd.read_csv(HERE / "data" / "nber" / "nber_cycles_1945_2020.csv")
        self.nber = n.rename(columns={"peak_quarter": "peak", "trough_quarter": "trough"})
        self.med = self.quarterly(o / "median_real_income_per_adult_quarterly.csv")
        self.p10 = self.quarterly(o / "p10_real_income_per_adult_quarterly.csv")
        self.spells = party_control.spells()

    @staticmethod
    def quarterly(path):
        d = pd.read_csv(path, index_col="q")
        d.index = pd.PeriodIndex(d.index, freq="Q")
        return d

    def rec(self, series):
        if series == "nber":
            return self.nber
        r = self.gdp_rec if series in ("gdp", "gdp_per_capita") else self.icdc
        return r[r["series"] == series]


def median_panel(I, concept, key, title):
    return dict(lines=[(I.med[f"{concept}_median"], S.INK, None)], scale=1000, rec=I.rec(f"{concept}_median"),
                key=key, ylabel="thousands of constant\ndollars, log scale", title=title)


def output_panel(I, code, start, rec, key, title):
    return dict(lines=[(fred(code, start), S.INK, None)], scale=1000, rec=rec, key=key,
                ylabel=("trillions" if code == "GDPC1" else "thousands") + " of chained\n2017 dollars, log scale",
                title=title)


def figure(panels, start, party=None, panel_h=PANEL, ncol=1):
    """Panels stacked on one time axis, a legend below them (in ncol columns), and the party bars below the legend
    when asked. panel_h is the height of one panel, in inches."""
    n = len(panels)
    bars = 3 if party is not None else 0
    top_h = panel_h * n + 0.3 * (n - 1)
    bar_h = 0.48 + 3 * 0.12 if bars else 0
    fig = plt.figure(figsize=(WIDTH, top_h + bar_h + 0.15))
    if bars:
        outer = fig.add_gridspec(2, 1, height_ratios=[top_h, bar_h], hspace=0.0)
        gp = outer[0].subgridspec(n, 1, hspace=0.3)
        gb = outer[1].subgridspec(4, 1, height_ratios=[0.48, 0.12, 0.12, 0.12], hspace=0.15)
    else:
        gp = fig.add_gridspec(n, 1, hspace=0.3)
    axs = []
    for i, p in enumerate(panels):
        ax = fig.add_subplot(gp[i], sharex=axs[0] if axs else None)
        shade(ax, p["rec"], p["key"], start)
        for s, colour, _ in p["lines"]:
            ax.plot(mid(s.index), s.to_numpy(), color=colour, lw=1.2)
        allv = pd.concat([s for s, _, _ in p["lines"]])
        thousands_ticks(ax, allv, p["scale"])
        ax.set_ylabel(p["ylabel"])
        if n > 1:
            ax.set_title("(%s) %s" % ("abcdef"[i], p["title"]), loc="left")
        if i < n - 1:
            ax.tick_params(axis="x", which="both", labelbottom=False)
        axs.append(ax)
    first = min(s.index[0] for p in panels for s, _, _ in p["lines"])
    last = max(s.index[-1] for p in panels for s, _, _ in p["lines"])
    a, z = mid([first])[0], mid([last])[0]
    pad = (z - a) * 0.01
    axs[0].set_xlim(a - pad, z + pad)
    decades(axs[-1])
    fig.align_ylabels(axs)
    handles = []
    for p in panels:
        for s, colour, label in p["lines"]:
            if label and label not in [h.get_label() for h in handles]:
                handles.append(Line2D([], [], color=colour, lw=1.2, label=label))
    for key in dict.fromkeys(p["key"] for p in panels):
        found = {}
        for p in panels:
            if p["key"] == key:
                for h in patches(p["rec"], key, start):
                    found.setdefault(h.get_label(), h)
        handles += [h for h in found.values() if h.get_label() not in [g.get_label() for g in handles]]
    order = [label for _, label, _, _ in RULES] + [NAME["nber"]]
    handles.sort(key=lambda h: order.index(h.get_label()) if h.get_label() in order else -1)
    if bars:
        colour = {"D": S.DEM, "R": S.REP}
        for k, branch in enumerate(["President", "House", "Senate"]):
            b = fig.add_subplot(gb[1 + k], sharex=axs[0])
            for r in party[party["branch"] == branch].itertuples(index=False):
                b.axvspan(r.start, r.end, color=colour[r.party], lw=0)
            b.set_yticks([])
            b.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
            for side in b.spines.values():
                side.set_visible(False)
            b.text(-0.01, 0.5, branch, transform=b.transAxes, ha="right", va="center", fontsize=S.TICK)
        axs[0].set_xlim(a - pad, z + pad)
        handles += [Patch(facecolor=S.DEM, edgecolor="none", label="Democratic"),
                    Patch(facecolor=S.REP, edgecolor="none", label="Republican")]
        b.legend(handles=handles, ncol=1, bbox_to_anchor=(0.5, -0.9), **LEGEND)
    else:
        axs[-1].legend(handles=handles, ncol=ncol, bbox_to_anchor=(0.5, -0.13 * PANEL / axs[-1].get_position().height
                                                                       / fig.get_figheight()), **LEGEND)
    return fig


def timeline(I, start):
    """Recessions without the series: the recessions of the median and of the 10th percentile of pre-tax income under
    the depth rule, one band each, above the NBER recessions. The NBER recessions are also shaded lightly over the
    whole height, so that the order of the peaks can be seen."""
    first = pd.Period(start, "Q")
    depth = next(style for d, _, style, _ in RULES if d == 2)
    rows = [("median", I.rec("pretax_median"), depth, (2 / 3, 1.0)),
            ("10th percentile", I.rec("pretax_p10"), depth, (1 / 3, 2 / 3)),
            ("NBER", I.nber, dict(color=COLOUR["nber"], alpha=1.0, lw=0), (0.0, 1 / 3))]
    fig, ax = plt.subplots(figsize=(WIDTH, 1.5))
    for a, b in blocks(set(q for q in quarters(I.nber) if q >= first)):
        ax.axvspan(a.start_time, (b + 1).start_time, color=COLOUR["nber"], alpha=0.35, lw=0, zorder=0)
    for label, rec, style, (lo, hi) in rows:
        r = rec[rec["definition"] == 2] if "definition" in rec else rec
        for a, b in blocks(set(q for q in quarters(r) if q >= first)):
            ax.axvspan(a.start_time, (b + 1).start_time, ymin=lo + 0.04, ymax=hi - 0.04, zorder=1, **style)
    ax.set_ylim(0, 1)
    ax.set_yticks([(lo + hi) / 2 for _, _, _, (lo, hi) in rows])
    ax.set_yticklabels([label for label, _, _, _ in rows])
    ax.tick_params(axis="y", length=0)
    last = I.med.index[-1]
    a, z = mid([first])[0], mid([last])[0]
    pad = (z - a) * 0.01
    ax.set_xlim(a - pad, z + pad)
    decades(ax)
    return fig


def p10_panels(I):
    panels = []
    for c, title in [("pretax", "Pre-tax income per adult"), ("posttax", "Post-tax income per adult")]:
        panels.append(dict(lines=[(I.p10[f"{c}_p10"], S.INK, "10th percentile, which dates the recessions shaded")],
                           scale=1000, rec=I.rec(f"{c}_p10"), key="panel",
                           ylabel="thousands of constant\ndollars, log scale", title=title))
    return panels


def main():
    S.setup()
    plt.rcParams["hatch.linewidth"] = 0.8                   # the hatching of the band of the depth rule
    I = Inputs()
    start = "1976Q1"
    med = median_panel(I, "pretax", "icdc", "Median real pre-tax income per adult")
    dating = [median_panel(I, "pretax", "median", "Median real pre-tax income per adult"),
              median_panel(I, "posttax", "median", "Median real post-tax income per adult"),
              output_panel(I, "A939RX0Q048SBEA", start, I.rec("gdp_per_capita"), "gdp_per_capita",
                           "Real GDP per capita"),
              output_panel(I, "GDPC1", start, I.rec("nber"), "nber", "Real GDP")]
    S.save(figure(dating, start, panel_h=1.6), "fig_dating", OUT, png=True)
    S.save(timeline(I, start), "fig_timeline", OUT, png=True)
    jobs = [("fig_median_nber", [med, output_panel(I, "GDPC1", start, I.rec("nber"), "nber", "Real GDP")], None),
            ("fig_median_percapita", [med, output_panel(I, "A939RX0Q048SBEA", start, I.rec("gdp_per_capita"),
                                                        "gdp_per_capita", "Real GDP per capita")], None),
            ("fig_pretax_posttax", [median_panel(I, "pretax", "panel", "Median real pre-tax income per adult"),
                                    median_panel(I, "posttax", "panel", "Median real post-tax income per adult")],
             None),
            ("fig_p10", p10_panels(I), None),
            ("fig_median_nber_party", [med, output_panel(I, "GDPC1", start, I.rec("nber"), "nber", "Real GDP")],
             I.spells)]
    for name, panels, party in jobs:
        S.save(figure(panels, start, party), name, OUT, png=True)


if __name__ == "__main__":
    main()
