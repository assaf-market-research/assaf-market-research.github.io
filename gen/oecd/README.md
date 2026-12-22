# OECD dashboard build sources (oecd.html)

**From release 2026.12.22f the layout of oecd.html is edited in the page itself** (Assaf's edits from inside the artifact, merged by three-way merge).
The scripts below still build the data (markets.json, hubstats.json) but consolidate.py/site_oecd.py produce the OLD layout: never overwrite oecd.html with their output.
A data refresh replaces only `const MK=`, the counts and the sources list in the live page. build_site.sh stops unless OECD_OLD_LAYOUT=1.

Until 2026.12.22e: oecd.html was generated, never edited by hand. Built 20.12.2026 in a workspace at /home/claude/oecd-waves; these are the same files.

Order: data (wave1.json, wave2.json, pulled from the OECD SDMX API) → market pages → extract.py → markets.json,
add_bis.py (four BIS indicators, bis_rank.json) → hs.py → hubstats.json (stats.py when the market pages exist), hub.py + hub.tpl.html → entry block, consolidate.py → oecd-full.html (one page, all markets),
srclist.py → source list, site_oecd.py → oecd.html in the house frame, then scripts/picker_oecd.py, scripts/picker_tools.py
and scripts/build_uni.py oecd.html. build_site.sh runs the last steps.

Paths in the scripts point to /home/claude/oecd-waves (fresh/ holds the market pages; base-telecom.html here = fresh/telecom.html).
Monthly cycle: the 30 sources are in gen/registry.json (dashboards ["oecd.html"]) with the fetch recipe.
Rules: latest year with Israel and at least 28 members, same year for all; no data whose latest year is 2022 or earlier;
OECD average where published, otherwise a simple average marked "חישוב שלנו". API limit: 60 downloads an hour.
