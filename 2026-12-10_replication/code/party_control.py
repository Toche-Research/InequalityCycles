"""Party control of the US federal government since 1945: the party of the President and the majority party of the
House and of the Senate, as dated spells and as a quarterly series. For the appendix figures of the note Inequality
Cycles (red and blue bars below the dates: President on top, House in the middle, Senate at the bottom).

Reads  data/politics/presidents.csv        (dates in office: National Archives; party: Encyclopaedia Britannica)
       data/politics/congress_control.csv  (majority party by Congress: senate.gov and history.house.gov; the
                                            Senate changed hands within the 107th and the 117th Congress)
Writes output/party_control_spells.csv     (branch, party, start, end: one row per spell, adjacent spells of the
                                            same party merged)
       output/party_control_quarterly.csv  (for each quarter from 1947Q1 to 2026Q4, the party in control for most of
                                            the days of the quarter that the data cover, and the share of the covered days)

A President's term and a Congress begin on the stated day: 20 January and 3 January since 1937 and 1935. The data begin
on 12 April 1945 for the President and on 3 January 1947 (80th Congress) for Congress, so 1947Q1 counts only the days
from 3 January. The current President's term is open; it is cut at the end of the 119th Congress, 3 January 2027.

Usage (from InequalityCycles/code/): python -I party_control.py
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "politics"
END = pd.Timestamp("2027-01-03")


def _check_contiguous(d, what):
    d = d.sort_values("start").reset_index(drop=True)
    gaps = d[d["start"].shift(-1) != d["end"]].index[:-1]
    assert len(gaps) == 0, f"{what}: spells not contiguous at rows {list(gaps)}"
    assert (d["end"] > d["start"]).all(), f"{what}: empty spell"
    return d


def spells():
    """Spells by branch (President, House, Senate), contiguous, adjacent spells of one party merged."""
    p = pd.read_csv(DATA / "presidents.csv", parse_dates=["start", "end"])
    p["end"] = p["end"].fillna(END)
    p = _check_contiguous(p, "President")
    c = pd.read_csv(DATA / "congress_control.csv", parse_dates=["start", "end"])
    # A majority smaller than or equal to the minority needs a note saying how the majority was formed.
    odd = c[(c["seats_majority"] <= c["seats_minority"]) & c["note"].isna()]
    assert odd.empty, f"majority not larger than minority without a note: {odd.to_dict('records')}"
    rows = [p.assign(branch="President")[["branch", "party", "start", "end"]]]
    for ch in ["House", "Senate"]:
        d = _check_contiguous(c[c["chamber"] == ch], ch)
        assert d["start"].iloc[0] == pd.Timestamp("1947-01-03") and d["end"].iloc[-1] == END, ch
        rows.append(d.assign(branch=ch)[["branch", "party", "start", "end"]])
    s = pd.concat(rows, ignore_index=True)
    assert set(s["party"]) <= {"D", "R"}
    merged = []
    for b, d in s.groupby("branch", sort=False):
        cur = None
        for r in d.itertuples(index=False):
            if cur is not None and r.party == cur["party"]:
                cur["end"] = r.end
            else:
                if cur is not None:
                    merged.append(cur)
                cur = r._asdict()
        merged.append(cur)
    return pd.DataFrame(merged)


def quarterly(s, first="1947Q1", last="2026Q4"):
    q = pd.period_range(first, last, freq="Q")
    out = pd.DataFrame(index=q.astype(str))
    for b, d in s.groupby("branch", sort=False):
        party, share = [], []
        for per in q:
            a, z = per.start_time.normalize(), (per.end_time + pd.Timedelta(1, "ns")).normalize()
            days = {}
            for r in d.itertuples(index=False):
                n = (min(z, r.end) - max(a, r.start)).days
                if n > 0:
                    days[r.party] = days.get(r.party, 0) + n
            top = max(days, key=days.get)
            party.append(top)
            share.append(days[top] / sum(days.values()))
        out[b.lower()] = party
        out[b.lower() + "_share"] = share
    out.index.name = "q"
    return out


def main():
    s = spells()
    out = HERE / "output"
    s.assign(start=s["start"].dt.date, end=s["end"].dt.date).to_csv(out / "party_control_spells.csv", index=False)
    q = quarterly(s)
    q.to_csv(out / "party_control_quarterly.csv", float_format="%.4f")
    for b in ["president", "house", "senate"]:
        split = q[q[b + "_share"] < 1]
        print(f"{b}: {(q[b] == 'D').sum()} Democratic and {(q[b] == 'R').sum()} Republican quarters; "
              f"quarters split between parties: {', '.join(split.index)}")


if __name__ == "__main__":
    sys.exit(main())
