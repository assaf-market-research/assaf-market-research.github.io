import json,html
S=json.load(open('hubstats.json'))
NM={'education':'חינוך','health':'בריאות','government':'ממשלה והכנסת','state-revenue':'הכנסות המדינה','realestate':'נדל״ן','insurance':'ביטוח ופיננסים','banks':'בנקאות','capital-markets':'שוק ההון','telecom':'תקשורת וסלולר','hitech':'הייטק ויצוא','defense':'תעשייה ביטחונית','police':'משטרה','food-producers':'יצרני מזון','food':'מזון','tourism':'תיירות ותעופה','cars':'תחבורה','water':'מים וסביבה','entertainment':'בידור ותרבות','logistics-imports':'לוגיסטיקה ויבוא'}
CAT=[('01','מדינה וחברה',['health','state-revenue','education','government','police'],[]),
('02','נדל״ן ובנייה',['realestate'],[]),
('03','פיננסים',['banks','insurance','capital-markets'],[]),
('04','צרכנות ומסחר',['food','tourism','entertainment'],[]),
('05','תחבורה, אנרגיה ומים',['cars','water','logistics-imports'],[]),
('06','תעשייה וייצור',['hitech','defense','food-producers'],[]),
('07','תקשורת ושירותים עסקיים',['telecom'],[])]
e=html.escape
REJ={'02':['בנייה ותשתיות'],'03':['אשראי חוץ-בנקאי','תשלומים'],'05':['אנרגיה'],'06':['תעשייה וייצור']}
def fv(v,u):
    s=f'{v:,.1f}'.rstrip('0').rstrip('.') if abs(v)<1000 else f'{v:,.0f}'
    return s+('%' if u.startswith('%') or u.startswith('% ') else '')
allr=[]
for k,s in S.items():
    for r in s['ind']: allr.append(dict(r,m=k))
U={(r['t'],r['y'],r['isr']):r for r in allr};uq=list(U.values());N=len(uq);UP=sum(r['isr']>r['oecd'] for r in uq);DN=sum(r['isr']<r['oecd'] for r in uq);EQ=N-UP-DN
best=sorted(allr,key=lambda r:(r['rk']-1)/(r['n']-1))[:6]
worst=sorted(allr,key=lambda r:-(r['rk']-1)/(r['n']-1))[:6]
top5=sum(r['rk']<=5 for r in uq);bot5=sum(r['rk']>r['n']-5 for r in uq)
def li(r):
    return f'<li><a href="{r["m"]}.html"><span class="ln">{e(r["t"])}</span><span class="lm">{e(NM[r["m"]])} · {e(r["y"])}</span><b class="rk">מקום {r["rk"]}/{r["n"]}</b></a></li>'
rows=''.join(f'<tr><td><a href="{k}.html">{e(NM[k])}</a></td><td class="n">{len(S[k]["ind"])}</td><td class="n up">{sum(r["isr"]>r["oecd"] for r in S[k]["ind"])}</td><td class="n dn">{sum(r["isr"]<r["oecd"] for r in S[k]["ind"])}</td></tr>' for c in CAT for k in c[2])
def seg(n,N,w):
    return f'<span>{n} {w}</span>' if n and n/N>=0.3 else ''
def vv(r):
    u=r['u'];tail='' if u.startswith('%') else f' {e(u)}'
    return f'<span class="xv">ישראל <b>{fv(r["isr"],u)}</b> · ממוצע {fv(r["oecd"],u)}{tail}</span>'
def xb(I):
    rel=lambda r:(r['rk']-1)/max(1,r['n']-1)
    b=min(I,key=rel);w=max(I,key=rel)
    L=f'<div class="xb"><div class="xh"><span class="xa">▲</span><span class="xt"><small>{'המקום של ישראל' if len(I)==1 else 'המקום הכי גבוה של ישראל'}</small>{e(b["t"])} · {e(b["y"])}{vv(b)}</span><b class="xr {'up' if b['isr']>b['oecd'] else 'dn'}">מקום {b["rk"]}/{b["n"]}</b></div>'
    if w is not b and w['rk']>b['rk']:
        L+=f'<div class="xh lo"><span class="xa">▼</span><span class="xt"><small>המקום הכי נמוך של ישראל</small>{e(w["t"])} · {e(w["y"])}{vv(w)}</span><b class="xr {'up' if w['isr']>w['oecd'] else 'dn'}">מקום {w["rk"]}/{w["n"]}</b></div>'
    return L+'</div>'
cats=''
allrj=[]
for code,name,ks,pend in CAT:
    cards=''
    for k in ks:
        I=S[k]['ind'];u=sum(r['isr']>r['oecd'] for r in I);d=sum(r['isr']<r['oecd'] for r in I);b=min(I,key=lambda r:(r['rk']-1)/(r['n']-1))
        ex=f' · ועוד {S[k]["extra"]} השוואות לממוצע' if S[k]['extra'] else ''
        cards+=f'''<a class="mk" href="{k}.html"><span class="ck"><span class="k">{code}</span>{e(name)}</span><div class="mh"><b>{e(NM[k])}</b><span class="go" aria-hidden="true">←</span></div><p>{e(S[k]["h1"])}</p><div class="bar" role="img" aria-label="{u} מעל הממוצע, {d} מתחתיו"><i class="u" style="--w:{u/len(I)*100:.1f}%">{seg(u,len(I),'מעל')}</i><i class="d" style="--w:{d/len(I)*100:.1f}%">{seg(d,len(I),'מתחת')}</i></div><div class="mf"><span><b class="cnt" data-n="{len(I)}">{len(I)}</b> מדדים{ex}</span>{f'<span class="up">▲ {u} מעל הממוצע ({round(u/len(I)*100)}%)</span>' if u else ''}{f'<span class="dn">▼ {d} מתחת לממוצע ({round(d/len(I)*100)}%)</span>' if d else ''}</div>{xb(I)}</a>'''
    pc=''.join(f'<span class="pd">{e(p)}</span>' for p in pend)
    rj=''.join(f'<span class="pd rj">{e(p)}</span>' for p in REJ.get(code,[]))
    if not ks and not pend and not rj: continue
    cats+=cards
    allrj.extend(REJ.get(code,[]))
rjt=''.join(f'<li>{e(x)}</li>' for x in allrj)
cats=f'<div class="mgrid">{cats}<div class="mk rjt"><span class="ck">נבדקו ולא נכנסו</span><div class="mh"><b>תחומים בלי מדד</b></div><p>בתחומים האלה לא נמצא מדד שעובר את כל 9 הבדיקות, ולכן אין להם השוואה.</p><ul>{rjt}</ul></div></div>'
CRIT=[('מקור אחד','המספרים נמשכו ישירות מה-API הציבורי של ה-OECD. ליד כל מדד מופיעים שם הסדרה ותאריך המשיכה. יש שני חריגים: שיעורי המע״מ, שלקוחים מפרסום של ה-OECD, וארבעה מדדי דיור ואשראי מה-API הציבורי של הבנק להסדרי סליקה בין-לאומיים (BIS), לאותן מדינות.'),
('נתון עדכני','נכנס רק מדד שהנתון האחרון של ישראל בו הוא מ-2023 ואילך.'),
('אותה שנה לכולם','כל המדינות מושוות באותה שנה או באותו רבעון. נבחרה השנה האחרונה שיש בה נתון לישראל ול-28 מדינות לפחות. כשאין שנה כזו, מספר המדינות כתוב ליד המדד.'),
('אותה הגדרה','מדד שהמדינות מודדות בשיטות שונות נפסל. דוגמה: בתי חולים, שבקולומביה יש מהם 207 למיליון תושבים.'),
('מספר חד-משמעי','שום מספר לא נקרא מגרף ואין "בערך". נתון שסותר את עצמו נפסל. אפס שלא ברור אם הוא באמת אפס הוצא, וזה מצוין.'),
('ממוצע','כשה-OECD מפרסם ממוצע רשמי, מוצג הממוצע הזה. אחרת מוצג ממוצע פשוט של המדינות שדיווחו, עם הכיתוב "חישוב שלנו".'),
('דירוג','מקום 1 הוא הערך הגבוה ביותר, ומדינות בתיקו מקבלות אותו מקום. ערך גבוה לא תמיד טוב: לכל מדד מוסבר מה המשמעות שלו.'),
('עובדה ופרשנות','כל הסבר לפער מסומן "פרשנות". כל השאר הם מספרים מהמקור.'),
('מה לא נכנס','בכל שוק יש רשימה של המדדים שנבדקו ונפסלו, ולצד כל אחד הסיבה.')]
crit=''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a,b in CRIT)
T=open('hub.tpl.html',encoding='utf-8').read()
out=(T.replace('__N__',str(N)).replace('__UP__',str(UP)).replace('__DN__',str(DN)).replace('__EQ__',str(EQ)).replace('__M__',str(len(S)))
 .replace('__TOP5__',str(top5)).replace('__BOT5__',str(bot5)).replace('__BEST__',''.join(li(r) for r in best)).replace('__WORST__',''.join(li(r) for r in worst))
 .replace('__ROWS__',rows).replace('__DUPN__',(f'<br><span style="font-weight:400;font-size:12.5px;color:var(--mut)">מדד שמופיע בשני שווקים נספר פעם אחת ({len(allr)-N})</span>' if len(allr)>N else '')).replace('__DUPC__',f' (כאן {len(allr)-N})' if len(allr)>N else '').replace('__CATS__',cats).replace('__CRIT__',crit))
open('fresh/oecd.html','w',encoding='utf-8').write(out)
json.dump(dict(n=N,up=UP,dn=DN),open('hubn.json','w'))
print(N,UP,DN,EQ,top5,bot5)
for r in best: print('B',r['m'],r['t'],r['rk'],r['n'])
for r in worst: print('W',r['m'],r['t'],r['rk'],r['n'])
