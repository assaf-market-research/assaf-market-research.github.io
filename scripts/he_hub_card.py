"""Health release edits outside health.html (10.12.2026): index tile and the connected-hub SECTORS entry.
Usage: python3 scripts/he_hub_card.py SITE_DIR   Idempotent; fails loudly if the anchors moved."""
import re, sys
D = sys.argv[1]
ix = open(f'{D}/index.html', encoding='utf8').read()
i = ix.index('<a class="tile" href="health.html"'); j = ix.index('</a>', i) + 4; t = ix[i:j]
t = re.sub(r'<b class="n"><bdi dir="ltr">[^<]*</bdi><small> מיליארד</small></b><span>גודל השוק:[^<]*</span>', '<b class="n"><bdi dir="ltr">₪157.2</bdi><small> מיליארד</small></b><span>גודל השוק: הוצאה לאומית לבריאות, 2025 🟡</span>', t, count=1)
t = t.replace('<b class="n"><bdi dir="ltr">+29%</bdi></b><span>ביטוח בריאות במדד מ-2015 🟢</span>', '<b class="n">34.8%</b><span>מימון פרטי מההוצאה, 2025 🟡</span>')
P = 'מי משלם על הבריאות, השוק הפרטי הסמוי, קופות החולים, בתי החולים והמיטות, רופאים, אחיות ושכר, מחירים וחברות הסיעוד. מסקנות, תחזית ותוכנית עבודה.'
t = re.sub(r'(data-q=")בריאות ופארמה ', r'\1בריאות ', t)
t = re.sub(r'<h3>[^<]*</h3>', '<h3>בריאות</h3>', t, count=1)
t = re.sub(r'(<p class="t-p">)[^<]*(</p>)', lambda m: m.group(1) + P + m.group(2), t, count=1)
t = re.sub(r'(data-q="בריאות )[^"]*?(?= בנק ישראל)', lambda m: m.group(1) + P, t, count=1)
assert '₪157.2' in t and '<h3>בריאות</h3>' in t and P in t
ix = ix[:i] + t + ix[j:]
open(f'{D}/index.html', 'w', encoding='utf8').write(ix)
hub = open(f'{D}/connected.html', encoding='utf8').read()
hub, n = re.subn(r"\{id:'he',n:'[^']*',href:'health\.html',c:'(#[0-9A-Fa-f]+)',size:[0-9.]+,sizeT:'[^']*',def:'[^']*',conf:'[^']*'",
                 lambda m: "{id:'he',n:'בריאות',href:'health.html',c:'" + m.group(1) + "',size:157.2,sizeT:'₪157.2 מיליארד',def:'הוצאה לאומית לבריאות 2025 (הלמ\"ס, אומדן ראשון)',conf:'🟡'", hub)
assert n == 1, n
open(f'{D}/connected.html', 'w', encoding='utf8').write(hub)
print('hub card ok')
