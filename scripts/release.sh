#!/bin/bash
# Release gate for Assaf Market Research. Run from the repo root on the built site folder (default: repo root).
set -e
SITE=${1:-/home/claude/site}  # build_uni.py and gate_all.py work on /home/claude/site
python3 scripts/picker_oecd.py --check   # OECD comparison dashboard in every market picker
python3 scripts/build_ties.py
python3 scripts/build_uni.py
python3 scripts/stamp_release.py ${STAMP_PAGES:+--pages "$STAMP_PAGES"}   # L16: version, "עודכן", "עדכון הבא", README, and as-of lines of the pages whose data changed (STAMP_PAGES=page.html:dd.mm.yyyy,...)
python3 scripts/fetch/car_segments.py --page cars.html   # importer-room group columns cover every segment label
python3 scripts/entry_tap.py   # L38: one source for the entry button of every entry page
python3 scripts/build_car_standalone.py   # car/index.html is derived from cars.html, never edited by hand
python3 scripts/build_nadlan_standalone.py   # nadlan/ (נדל״ן ובנייה only) is derived from realestate, construction and plans-map, never edited by hand
python3 scripts/home_gate.py   # the home page is the entry: market pages without an approval go to index.html, enter.html is gone, 404.html takes old links home
python3 scripts/share_tags.py   # L37: title, text and light logo of link previews, on every page and edition
missing=$(grep -L "data-goatcounter" *.html car/*.html nadlan/*.html); if [ -n "$missing" ]; then echo "visit counter missing in: $missing"; exit 1; fi
python3 gen/sources_census.py "$SITE"
python3 gen/conclusions_digest.py "$SITE"
python3 scripts/market_head.py "$SITE"   # market pages: no picker, large logo and home link, details, floating home button (22.12.2026)
python3 scripts/build_home.py "$SITE"    # index.html is built from gen/home/source.html, the census and LINKS, never edited by hand
python3 scripts/share_tags.py   # again: the home page was just rebuilt
python3 scripts/donut_sel.py *.html   # a click on a pie slice or its legend mark isolates it, in every page
python3 scripts/logo_palette.py "$SITE"   # L39: the logo graphics, last of the builders: colours, frozen section links, centred tabs, legends, tables
python3 scripts/logo_palette.py "$SITE" --check
python3 scripts/gate_light.py "$SITE"
python3 scripts/gate_consistency.py "$SITE"
python3 scripts/gate_semantic.py "$SITE"   # L32: semantic layer — every figure has a visible unit and period, new figures are registered, no meaning errors (21.12.2026)
python3 scripts/test_home.py "$SITE"   # home page: fits every screen, sums, links, terms, offline
python3 scripts/test_edition_home.py "$SITE"   # car/ and nadlan/: logo, "דף הבית" and the floating button lead to the home page with all categories, not to an entry page, by click and by touch (23.12.2026)
python3 scripts/gate_stamps.py   # L16: one version everywhere, dates not stale
node scripts/fetch/test_core.cjs
python3 scripts/lessons_check.py "$SITE"
python3 scripts/gate_totals.py "$SITE" --shots "$SITE/_shots"  # L18: what total rows say; screenshots of added sections to look at before release
python3 scripts/test_colour_fixer.py "$SITE"
python3 scripts/test_frame.py "$SITE"
python3 scripts/test_entry_tap.py   # L38: on a phone every tap on the entry button gets an answer, and one tap after approval opens the site
python3 scripts/test_wordbreak.py "$SITE"  # L29: no word broken mid-way, no cell overflow, network labels against their lines     # L28: house frame on every dashboard
for f in *.html; do case $f in 404.html|_*) ;; *) python3 scripts/gate_controls.py "$SITE" "$f";; esac; done   # L40: every control of every tab is really operated
python3 scripts/test_home_links.py "$SITE"   # every way home leads to index.html, no entry page (24.12.2026)
python3 scripts/gate_colours.py "$SITE"   # L41: columns in full colour, treemaps pastel with one colour per tile, no crimson data, legal line clear at the page end (23.12.2026)
python3 scripts/gate_graphics.py "$SITE"   # L39: every page and tab at 1280 and 390: no black slices, red negatives, tabs centred, links frozen, matrix rows aligned, card labels
python3 scripts/test_polarity.py "$SITE"   # L26/L27: colour by meaning, trend per layer
for f in "$SITE"/*.html; do n=$(basename "$f" .html); case "$n" in index|404|_frame_*) continue;; esac; python3 scripts/gate_all.py "$n" || { echo "retry $n (one retry for timing flakes)"; python3 scripts/gate_all.py "$n"; }; done   # L17: a page that fails twice stops the release
python3 scripts/test_oecd_avg.py "$SITE"   # L44: averages equal their countries, or the average OECD publishes (24.12.2026)
python3 scripts/gate_ir_cut.py "$SITE"   # importer room: a filter that drops "me" moves "me" into the cut
python3 scripts/test_ir_multi.py "$SITE"   # L45: several picks in every filter, the whole list always in sight (24.12.2026)
python3 scripts/test_ir_links.py "$SITE"   # L43: importer, brand and model filters cut the data and stay open (24.12.2026)
python3 scripts/gate_ir_filters.py "$SITE"   # every filter, both tabs: all sections count the same, "you" in the cut, reset restores
echo RELEASE GATES PASSED
