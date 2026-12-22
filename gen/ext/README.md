# External data sections (Eurostat Comext, BIS, fuel, customs) · 22.12.2026

- `blocks.json`: 31 approved blocks (titles, charts, tables, texts). `sources.json`: the source rows. `inject.py SRC OUT`: puts 54 sections on 24 pages and proves the rest of each page is unchanged. It inserts only; to refresh, take the old sections (`s-x_e_*`, `amrz-css`, `amrz-js`, source rows) out first.
- `build/`: how the blocks were computed (paths point to the 22.12.2026 workspace) and the pulled series.

Monthly refresh:
- data.gov.il (`orl` 157689c0-69fb-4923-8b27-c780ed64199d, `excise` bdce45e7-9fe9-473e-bd51-cef1d787a951, `releasespeed` 761c11e2-4047-4956-89a7-c3b3131aff2b): datastore_search. Excise changes in mid-month: monthly average is weighted by days.
- Eurostat: `https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/{freq}.{reporters}.IL.{products}.{flow}.{indicators}?startPeriod=…&format=SDMX-CSV`. Flow 1 = imports from Israel, 2 = exports to Israel. No CORS: run the fetch from a tab on ec.europa.eu.
- BIS: `https://stats.bis.org/api/v2/data/dataflow/BIS/{flow}/{version}/{key}?format=csv` (WS_SPP 1.0, WS_TC 2.0, WS_CREDIT_GAP 1.0, WS_EER 1.0, WS_CBPOL 1.0). Cite BIS.
- OECD page: `gen/oecd/bis_rank.json`, then `add_bis.py`.

Reading rules: government credit is at market value (nominal value is lower); Eurostat and CBS disagree on chip exports to Ireland in 2025; Comext reporter is not always the country of production.
