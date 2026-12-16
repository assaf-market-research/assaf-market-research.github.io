#!/bin/bash
# Release gate for Assaf Market Research. Run from the repo root on the built site folder (default: repo root).
set -e
SITE=${1:-/home/claude/site}  # build_uni.py and gate_all.py work on /home/claude/site
python3 scripts/build_uni.py
python3 scripts/fetch/car_segments.py --page cars.html   # importer-room group columns cover every segment label
python3 scripts/build_car_standalone.py   # car/index.html is derived from cars.html, never edited by hand
missing=$(grep -L "data-goatcounter" *.html car/*.html); if [ -n "$missing" ]; then echo "visit counter missing in: $missing"; exit 1; fi
python3 gen/sources_census.py "$SITE"
python3 gen/conclusions_digest.py "$SITE"
python3 scripts/gate_light.py "$SITE"
python3 scripts/gate_consistency.py "$SITE"
node scripts/fetch/test_core.cjs
python3 scripts/lessons_check.py "$SITE"
python3 scripts/test_colour_fixer.py "$SITE"
for f in "$SITE"/*.html; do n=$(basename "$f" .html); case "$n" in index|enter|_frame_*) continue;; esac; python3 scripts/gate_all.py "$n"; done
python3 scripts/gate_ir_cut.py "$SITE"   # importer room: a filter that drops "me" moves "me" into the cut
python3 scripts/gate_ir_filters.py "$SITE"   # every filter, both tabs: all sections count the same, "you" in the cut, reset restores
echo RELEASE GATES PASSED
