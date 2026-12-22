"""Static source registry of the OECD dashboard (ol.src): one entry per OECD database, read by the site's source census."""
import json,re,html
M=json.load(open('markets.json'))
NAME={'DSD_AGR_POLIND':'מדדי מדיניות חקלאית: תמיכה ביצרנים (PSE)','DSD_AN_HOUSE_PRICES':'מחירי דיור','DSD_BB_DATABASE':'פס רחב וטלקום',
'DSD_EAG_LSO_EA':'Education at a Glance: השכלה ותעסוקה','DSD_EAG_UOE_FIN':'Education at a Glance: הוצאה על חינוך','DSD_EAG_UOE_NON_FIN_PERS':'Education at a Glance: כיתות וצוות',
'DSD_EAG_UOE_NON_FIN_STUD':'Education at a Glance: שיעורי רישום','DSD_FIN_DASH':'לוח המחוונים הפיננסי: נכסים וחוב של משקי הבית','DSD_FP':'סטטיסטיקה של קרנות פנסיה',
'DSD_GOV':'Government at a Glance: כספים ציבוריים ורכש','DSD_HEALTH_EMP_REAC':'בריאות: רופאים','DSD_HEALTH_REAC_EMP':'בריאות: אחיות ובוגרים','DSD_HEALTH_REAC_HOSP':'בריאות: מיטות אשפוז',
'DSD_INDICATORS':'ITF: מדדי תחבורה','DSD_INS':'סטטיסטיקת ביטוח','DSD_MSTI':'מדדי מדע, טכנולוגיה ומו״פ (MSTI)','DSD_NAMAIN10':'חשבונאות לאומית: אוכלוסייה והוצאה לצריכה',
'DSD_NASEC10':'חשבונאות לאומית: הוצאות הממשלה לפי תפקיד (COFOG)','DSD_PRICES':'מחירים לצרכן','DSD_REV_COMP_OECD':'Revenue Statistics: הכנסות ממסים','DSD_SHA':'חשבונות בריאות (SHA)',
'DSD_TAX_PIT':'Tax Database: מס הכנסה אישי','DSD_TAX_SSC':'Tax Database: דמי ביטוח לאומי','DSD_TOURISM_KEY':'מדדי תיירות','DSD_TRENDS':'ITF: מגמות בתחבורת נוסעים',
'DSD_WATER_ABSTRACT':'מים: שאיבה','DSD_WATER_TREAT':'מים: טיהור שפכים','DSD_WATER_USE':'מים: שימושים'}
TITLE={k:m['title'] for k,m in M.items()}
D={}
for k,m in M.items():
    t=html.unescape(re.sub('<[^>]+>','',m['src']))
    for dsd,df in re.findall(r'(DSD_[A-Z0-9_]+)@(DF_[A-Z0-9_]+)',t):
        D.setdefault(dsd,{'df':set(),'m':[]});D[dsd]['df'].add(df)
        if k not in D[dsd]['m']: D[dsd]['m'].append(k)
assert set(D)<=set(NAME),set(D)-set(NAME)
li=[]
for d in sorted(D,key=lambda x:NAME[x]):
    v=D[d];dfs=sorted(v['df']);first=f'{d}@{dfs[0]}'
    url=f'https://sdmx.oecd.org/public/rest/dataflow/all/{first}/latest'
    li.append(f'<li><a href="{url}" target="_blank" rel="noopener">OECD: {html.escape(NAME[d])}</a> · <code>{d}</code> ({", ".join(dfs)}) · שווקים: {html.escape(", ".join(TITLE[x] for x in v["m"]))} · sdmx.oecd.org · נמשך 20.12.2026</li>')
li.append('<li><a href="https://www.oecd.org/en/publications/consumption-tax-trends-2026_1597a636-en/full-report.html" target="_blank" rel="noopener">OECD: Consumption Tax Trends 2026</a>, טבלה 2.A.1, שיעורי המע״מ נכון ל-1.1.2026 · שווקים: הכנסות המדינה · פורסם 12.2026</li>')
for code,name,mk in (('WS_SPP','מחירי דיור ריאליים, רבעוני','נדל״ן'),('WS_TC','אשראי למשקי בית ולעסקים, יחס לתמ״ג','בנקאות')):
    li.append(f'<li><a href="https://data.bis.org/topics/{"RPP" if code=="WS_SPP" else "TOTAL_CREDIT"}" target="_blank" rel="noopener">BIS API · {code}</a> · {name} · שווקים: {mk} · נמשך 22.12.2026</li>')
out=f'<section class="srcall" id="s-srcall"><h2>כל המקורות של הדשבורד</h2><p class="sub">{len(D)} מאגרים של ה-OECD ופרסום אחד שלו, ושני מאגרים של BIS. הסדרות של ה-OECD נמשכו ב-20.12.2026 ושל BIS ב-22.12.2026.</p><ol class="src">{"".join(li)}</ol></section>'
open('srcall.html','w',encoding='utf8').write(out);print(len(D),len(li))
