import json
I='https://data.bis.org/topics/'
S={
'orl':dict(s='data.gov.il API · ORL',w='משרד האנרגיה: מחירים תיאורטיים של מוצרי דלק בשער בית הזיקוק',p='01.2020–12.2026',d='עודכן 02.12.2026',u='https://data.gov.il/dataset/orl',c='משרד האנרגיה, מחירים תיאורטיים של מוצרי דלק'),
'exc':dict(s='data.gov.il API · EXCISE',w='משרד האנרגיה: מיסי הדלק (בלו)',p='01.2015–12.2026',d='עודכן 02.12.2026',u='https://data.gov.il/dataset/excise',c='משרד האנרגיה, מיסי הדלק (בלו)'),
'rel':dict(s='data.gov.il API · RELEASESPEED',w='רשות המסים: מהירות השחרור מהמכס',p='01.2023–11.2026',d='עודכן 01.12.2026',u='https://data.gov.il/dataset/releasespeed',c='רשות המסים, דו"ח מהירות השחרור'),
'cx':dict(s='Eurostat API · COMEXT',w='סחר בסחורות בין 27 מדינות האיחוד לישראל (מאגר 045409)',p='2015–10.2026',d='עודכן 16.12.2026',u='https://ec.europa.eu/eurostat/web/international-trade-in-goods/database',c='Eurostat Comext, מאגר DS-045409'),
'fx':dict(s='בנק ישראל API · EXR',w='שערי דולר ואירו יציגים, ממוצע חודשי',p='2015–12.2026',d='נמשך 22.12.2026',u='https://www.boi.org.il/roles/markets/exchangerates/',c='בנק ישראל, שערים יציגים'),
'spp':dict(s='BIS API · WS_SPP',w='מחירי דיור ריאליים, רבעוני',p='Q1 2008–Q2 2026',d='נמשך 22.12.2026',u=I+'RPP',c='BIS, מחירי דיור'),
'tc':dict(s='BIS API · WS_TC',w='אשראי למשקי בית, לעסקים ולממשלה, יחס לתמ"ג',p='Q1 2008–Q2 2026',d='נמשך 22.12.2026',u=I+'TOTAL_CREDIT',c='BIS, אשראי למגזר הלא פיננסי'),
'gap':dict(s='BIS API · WS_CREDIT_GAP',w='פער האשראי מהמגמה',p='Q1 2008–Q2 2026',d='נמשך 22.12.2026',u=I+'CREDIT_GAPS',c='BIS, פער האשראי לתמ"ג'),
'eer':dict(s='BIS API · WS_EER',w='שער חליפין אפקטיבי ריאלי, 64 כלכלות',p='01.2015–11.2026',d='נמשך 22.12.2026',u=I+'EER',c='BIS, שער חליפין אפקטיבי'),
'pol':dict(s='BIS API · WS_CBPOL',w='ריביות בנקים מרכזיים, סוף חודש',p='01.2015–11.2026',d='נמשך 22.12.2026',u=I+'CBPOL',c='BIS, ריביות בנקים מרכזיים'),
'reg':dict(s='',w='',p='',d='נמשך 22.12.2026',u='https://data.gov.il/dataset/private-and-commercial-vehicles',c='משרד התחבורה, מאגר מספרי רישוי'),
'bcbs':dict(s='BIS, ועדת באזל, הנחיה לכרית הון נגד-מחזורית',w='ספי פער האשראי: 2 ו-10 נקודות',p='2010',d='16.12.2010',u='https://www.bis.org/publ/bcbs187.pdf',c='ועדת באזל, הנחיה לכרית הון נגד-מחזורית'),
'gl':dict(s='גלובס, יצוא השבבים לאירלנד מאחורי הצניחה ביצוא לאיחוד',w='היצוא לאירלנד לפי הלמ"ס, ינואר–אוגוסט 2025',p='2024–2025',d='28.09.2025',u='https://en.globes.co.il/en/article-1001522789',c='גלובס, על נתוני הלמ"ס'),
'pop':dict(s='הלמ"ס, ישראל במספרים ערב ראש השנה תשפ"ז',w='אוכלוסייה בסוף 2025: 10.2 מיליון',p='2025',d='09.09.2026',u='https://www.cbs.gov.il/he/mediarelease/DocLib/2026/282/11_26_282b.pdf',c='הלמ"ס, ישראל במספרים'),
}
json.dump(S,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','sources.json'),'w'),ensure_ascii=False,indent=1)
