# External data sections (Eurostat Comext, BIS, fuel, customs) · 22.12.2026

- `blocks.json`: 31 approved blocks (titles, charts, tables, texts). `sources.json`: the source rows. `inject.py SRC OUT`: puts 54 sections on 24 pages and proves the rest of each page is unchanged. It inserts only; to refresh, take the old sections (`s-x_e_*`, `amrz-css`, `amrz-js`, source rows) out first.
- `pull.json`: what is pulled. `build/base.json.gz`: the exact data behind the live sections (all sources, 22.12.2026). `build/run.py --self-test`: the sections rebuild from it identically.

Monthly refresh (automatic up to the approval):
1. `.github/workflows/monthly-fetch.yml` runs in the night before the 17th: `run.cjs` + `compare.py` (light check, statuses new / current / revised), then `ext_pull.cjs` (full pull) and `ext_check.py` (new periods per source, and every displayed figure that a revision moved). The report is on the branch `fetch-report`: `git clone --depth 1 -b fetch-report <repo> report`. The cloud shell cannot reach Eurostat or BIS, and cannot download build artifacts.
2. Report the findings and wait for approval. Nothing below runs before it.
3. Revisions only: `python3 gen/ext/build/run.py PULL OUT`, copy `blocks.json` and `bis_rank.json`. A new period: first move the period ends in `build/build.py`, `mk_blocks.py`, `src.py` and `load.py` (they are written out, e.g. 2026-10, Q2 2026), rewrite the titles and reading texts whose numbers are typed by hand, and re-check them against the tables.
4. OECD page: `gen/oecd/bis_rank.json`, then `add_bis.py`. Take the old sections (`s-x_e_*`, `amrz-css`, `amrz-js`, source rows) out and run `inject.py`; then the release gates.
5. After the release, the pull becomes the new `base.json.gz`, and `site_last` / `site_values` in `gen/api_series.json` move to the new period.

Source notes:
- data.gov.il: excise changes in mid-month; the monthly average is weighted by days.
- Eurostat: flow 1 = imports from Israel, 2 = exports to Israel. No CORS: in a browser, run from a tab on ec.europa.eu.
- Cite BIS.

Reading rules: government credit is at market value (nominal value is lower); Eurostat and CBS disagree on chip exports to Ireland in 2025; Comext reporter is not always the country of production.
