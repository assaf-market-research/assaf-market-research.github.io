"""Plan B phase 3: download the Bank of Israel SDMX flows the site uses (CSV, last 120 observations per series).
Usage: python3 scripts/planb/fetch_boi_flows.py OUTDIR"""
import sys, os, urllib.request, time
FLOWS = ['PS', 'NA', 'DEBT_AGG', 'PRI', 'LBM', 'INSINV', 'EXR', 'MF', 'BR', 'BOP', 'ZAHAV', 'MASAV', 'CHEQUES', 'CARDS', 'ATM', 'BKN', 'BIR_MRTG_99', 'BFR_99', 'ECON_IND']
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for f in FLOWS:
    url = f'https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/{f}/1.0?lastNObservations=120&format=csv'
    for i in range(3):
        try: open(os.path.join(out, f + '.csv'), 'wb').write(urllib.request.urlopen(url, timeout=300).read()); print(f, 'ok'); break
        except Exception as e: print(f, 'retry', e); time.sleep(5)
