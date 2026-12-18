"""Plan B: put the approved page enhancements made in the preview into the live engine pages.
business-services: up/down colours on both vacancy tables, vacancy change bars by industry.
energy: household index chart (consumption vs number of households, 2015 = 100).
Each snippet goes in just before </body>; removing it gives the live file back byte for byte.
Usage: inject_snippets.py SRC_DIR OUT_DIR"""
import os, sys
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__))
R = lambda f: open(os.path.join(D, f), encoding='utf8').read()
ud = R('vac_ud_snippet.html')
ud2 = ud.replace('x_w1_bs_vacancies_by_industry', 'x_w1_bs_vacancies_by_occupation').replace('vac-ud-css', 'vac-ud-css-occ').replace('vac-ud-js', 'vac-ud-js-occ')
PLAN = {'business-services.html': [R('vxc_ind_snippet.html'), ud, ud2], 'energy.html': [R('hh_chart_snippet.html')]}
NEED = {'business-services.html': ['id="tb-x_w1_bs_vacancies_by_industry"', 'id="tb-x_w1_bs_vacancies_by_occupation"'], 'energy.html': ['id="tb-x_w2_energy_per_household"']}
for page, parts in PLAN.items():
    live = open(os.path.join(SRC, page), encoding='utf8').read()
    for n in NEED[page]: assert live.count(n) == 1, page + ' ' + n
    assert live.count('</body>') == 1
    ins = '\n' + '\n'.join(parts) + '\n'
    h = live.replace('</body>', ins + '</body>', 1)
    assert h.replace(ins, '', 1) == live
    open(os.path.join(OUT, page), 'w', encoding='utf8').write(h)
    print(page, '+', len(parts), 'snippets; rest byte-identical to live')
