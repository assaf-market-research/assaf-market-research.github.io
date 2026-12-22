#!/bin/bash
# OECD page → site repo: consolidate, house frame, picker, tools, site layer
set -e
# the live page has a newer layout than these scripts produce (see README.md)
[ "$OECD_OLD_LAYOUT" = 1 ] || { echo "refusing: would overwrite the 2026.12.22f layout of oecd.html"; exit 1; }
cd /home/claude/oecd-waves
python3 srclist.py >/dev/null
python3 consolidate.py >/dev/null
python3 site_oecd.py fresh/oecd-full.html /home/claude/rel
cd /home/claude/rel
python3 scripts/picker_oecd.py
python3 scripts/picker_tools.py
python3 scripts/build_uni.py /home/claude/rel/oecd.html >/dev/null
