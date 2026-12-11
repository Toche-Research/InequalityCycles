# InequalityCycles

"Inequality Cycles" (working title), a note. Created on 8 December 2026 at the author's request. Not in
`Brainstorm/papers_status` for now (author).

## The idea (the author's words, 8 December 2026)

The creation of an "Inequality Cycles Dating Committee" (ICDC). Get data on inequality for the United States and
other countries, and keep track of the quartiles of real income. An inequality recession is a period of two quarters
or more (or at least one year with annual data) during which the real income of the bottom 50 percent of the
distribution declines.

Figures planned:
1. Real GDP of the United States with the NBER recessions shaded.
2. The same figure with the ICDC recessions shaded.
3. In the appendix, colored bars (Republican red, Democrat blue) below the dates on the x-axis: top line the party of
   the President, middle line the House majority, bottom line the Senate majority.

## Layout

| folder | what it holds |
|---|---|
| `note/tex/` | the note: `inequality_cycles_note.tex` (draft of 9 December 2026, compiled with pdflatex); `generated/` holds the numbers and tables written by `code/ic_note_tables.py`, `figures/` copies of the PDF figures of `code/output/figures/` |
| `code/` | scripts of the note; `code/data/` the data the scripts use, copied from `useful/`. The note dates the published series of Realtime Inequality |
| `../RTI/` | the report on the monthly micro-files of Realtime Inequality, with its code, moved out of this folder on 10 December 2026 |
| `_versions/` | dated copies of the note as sent out (10 December 2026: the version emailed to Gabriel Zucman) |
| `_replication_<date>/` | the replication package of the note, built by `make_replication.py` from `replication_README.md`, `replication_LICENSE.txt` and the files it selects |
| `useful/` | the author's downloads, kept as downloaded |
| `biblio/` | the articles read for the note |
| `audit/`, `_archive/` | as in the other papers |

## Decisions (author)

- IC1 (8 December 2026): both income concepts are dated. The headline measure is pre-tax national income per adult
  of the bottom half; disposable income after taxes and transfers is dated alongside. The two concepts can move in
  opposite directions: in the pandemic the pre-tax income of the bottom half fell while transfers raised its disposable
  income well above its pre-Covid level (Blanchet, Saez and Zucman, Real-Time Inequality).

- IC2 (9 December 2026): the rule. A recession is two or more consecutive quarters of decline with quarterly data,
  or one year or more of decline with annual data; the same rule is applied to every series, GDP per capita included.
- IC4 (9 December 2026). The author: "The idea of inequality recessions is to date on the median of real GDP, as
  opposed to real GDP." GDP itself has no distribution and so no median; the series that carries the idea is the
  median of the distribution of national income per adult in Realtime Inequality. Inequality recessions are
  therefore dated on the median real income per adult (pre-tax as the headline, disposable alongside); the mean
  income of the bottom 50 per cent of 8 December is kept for comparison.
- GDP per capita alongside every figure, with an analogous recession indicator (two quarters of decline in real GDP
  per capita). Where the rule applied to total real GDP departs from the NBER chronology, an in-house chart of the
  recessions of total real GDP is drawn as an alternative to the NBER (the rule departs: `code/README.md`).

## Data (8 December 2026)

- From the author: the series of realtimeinequality.org (monthly, by group, pre-tax and disposable); the annual
  distributional national accounts of Piketty, Saez and Zucman (gabriel-zucman.eu/usdina); real GDP and the NBER
  recession indicator from FRED (GDPC1, USRECQ); World Inequality Database series for other countries.
- By Claude: the NBER chronology of peaks and troughs (nber.org), and the party of the President and the majorities of
  the House and the Senate by Congress (House history office, Senate Historical Office, checked against a second
  source), with the changes of Senate majority within a Congress (2001, 2021) and the majorities of 1953 to 1956 that
  depended on one independent senator.
- The code of Real-Time Inequality is public on GitHub (thomasblanchet/real-time-inequality); its repository holds the
  programs, not the series.
- In `code/data/` (8 December 2026): `dina/`, the main data and appendix tables of Piketty, Saez and Zucman; and
  `realtimeinequality/`, the full database of realtimeinequality.org (monthly, January 1976 to September 2026).
- The distribution of personal income of the BEA, in `code/data/bea/`: the national summary file (annual 2000 to
  2024, shares by decile and quintile of households ranked by equivalized income) and the income-stratified PCE price
  index (ISPCEPX, annual 2000 to 2024, by decile and quintile), with their read-me files.
