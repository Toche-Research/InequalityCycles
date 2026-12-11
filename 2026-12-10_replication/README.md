# Inequality Cycles

Code and source files of the note "Inequality Cycles" by Patrick Toche (draft of 10 December 2026). The note dates recessions of the median real income per adult in the United States, quarterly from 1976Q2 to 2026Q3, under three fixed rules (the two-quarter rule, the depth rule and the double-dip rule), and compares them with the recessions dated by the NBER Business Cycle Dating Committee.

## Contents

| path | content |
|---|---|
| `note/tex/inequality_cycles_note.pdf`, `.tex` | the note and its LaTeX source |
| `note/tex/generated/` | every number and table of the note, written by `code/ic_note_tables.py` |
| `note/tex/figures/` | the figures of the note, copied from `code/output/figures/` |
| `code/icdc_dating.py` | the three dating rules, applied to every series; writes the files of `code/output/` |
| `code/bottom_decile.py` | the 10th percentile of income, tabulated from the 606 monthly micro-files of Realtime Inequality; writes `code/output/bottom_decile_monthly.csv` |
| `code/party_control.py` | the party of the President and the majorities of the House and of the Senate since 1945 (read by `ic_figures.py` for figures that are not in the note) |
| `code/ic_figures.py`, `code/figstyle.py` | the figures |
| `code/ic_note_tables.py` | the numbers and tables of the note; the script asserts each fact that the text states in words |
| `code/output/` | the saved outputs of the scripts |
| `code/data/` | the data that are redistributed here, and the place of the data that are not (see below) |

## Data

| data | source | in this repository |
|---|---|---|
| Full database of Realtime Inequality (`Full Database - Income Inequality.xlsx`) | https://realtimeinequality.org, downloaded on 8 December 2026 | no: save it as `code/data/realtimeinequality/realtimeinequality_full_database_20261208.xlsx` |
| Monthly micro-files of Realtime Inequality (`microfiles.zip`, update 2026-05-mouillet, 86 GB) | Dropbox folder linked from https://realtimeinequality.org/methodology/, downloaded on 9 December 2026 | no: set the environment variable `IC_MICROFILES` to the path of the archive. Only `bottom_decile.py` reads it, and its saved output is in `code/output/bottom_decile_monthly.csv` |
| Real GDP (`GDPC1`) and real GDP per capita (`A939RX0Q048SBEA`), quarterly | FRED, Federal Reserve Bank of St. Louis, downloaded on 9 December 2026 | yes: `code/data/fred/` |
| NBER peaks and troughs since 1945 | NBER Business Cycle Dating Committee (see `code/data/nber/README.md`) | yes: `code/data/nber/` |
| Presidents and majorities of Congress | see `code/data/politics/README.md` | yes: `code/data/politics/` |

## Running the code

Python 3.10 or later with pandas, numpy, matplotlib and openpyxl; the figures are typeset by LaTeX (pdflatex). From `code/`, in this order:

    python -I bottom_decile.py 0 606   # optional: needs the micro-files; months already tabulated are skipped
    python -I icdc_dating.py
    python -I party_control.py
    python -I ic_figures.py
    python -I ic_note_tables.py

`ic_figures.py` writes the figures to `code/output/figures/`; the three figures of the note (`fig_dating.pdf`, `fig_timeline.pdf`, `fig_p10.pdf`) are then copied to `note/tex/figures/`. The note is compiled with pdflatex from `note/tex/`.

## Licence

The code is released under the BSD 3-Clause licence (file `LICENSE`).

## Contact

Patrick Toche, contact@patricktoche.com
