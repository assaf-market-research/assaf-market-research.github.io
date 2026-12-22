"""Unique sources of one or more dashboards, by the census rules (gen/sources_census.py), so an edition's entry page
shows the same number as the home page (22.12.2026: the car entry showed 33 while the home page showed 70).
Usage: python3 gen/count_sources.py cars.html [more.html]"""
import asyncio, os, sys
files = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources_census as C
raw = asyncio.run(C.harvest(files))
print(len({u for f in files for t in raw[f] if C.classify(t) != 'int' for u in C.units(t)}))
