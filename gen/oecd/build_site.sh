#!/bin/bash
# OECD page → site repo: consolidate, house frame, picker, tools, site layer
set -e
cd /home/claude/oecd-waves
python3 srclist.py >/dev/null
python3 consolidate.py >/dev/null
python3 site_oecd.py fresh/oecd-full.html /home/claude/rel
cd /home/claude/rel
python3 scripts/picker_oecd.py
python3 scripts/picker_tools.py
python3 scripts/build_uni.py /home/claude/rel/oecd.html >/dev/null
