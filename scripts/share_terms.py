"""Market-share wording for a generated dashboard (first used on general-retail, 08.12.2026).
Every split of a whole (treemap chips, bar lists, donut tooltips, % under values, share columns) is labelled נתח שוק.
Usage: python3 scripts/share_terms.py page.html [...]      Idempotent. build_gen.py calls apply() when cfg has shareL."""
import sys

PAIRS = [
    ('· % מהסך</div>', '· נתח שוק</div>'),                                   # treemap table header line
    ("' · '+pc(", "' · נתח '+pc("),                                            # treemap chips, legend, bar lists, donut titles
    ('"l": "מהקמעונאות"', '"l": "נתח שוק"'),                                   # family cards
    ('% בידי הגדולות', 'נתח השוק של הגדולות, %'),                              # who-sells table
    ('חלק המזון %', 'נתח המזון %'),                                            # district table and map metric
    ('בצפון ובירושלים חלק המזון גבוה', 'בצפון ובירושלים נתח המזון גבוה'),
    ('ה-% מתחת לכל ערך הוא חלקו מהסך באותה תקופה', 'ה-% מתחת לכל ערך הוא נתח השוק שלו באותה תקופה'),
    ('{"h": "₪ מיליארד בשנה", "k": "v", "num": true, "dec": 2, "pct": true}', '{"h": "₪ מיליארד בשנה · נתח שוק", "k": "v", "num": true, "dec": 2, "pct": true}'),
    ('{"h": "₪ מיליארד בשנה", "k": "v", "num": true, "dec": 1, "pct": true}', '{"h": "₪ מיליארד בשנה · נתח שוק", "k": "v", "num": true, "dec": 1, "pct": true}'),
]

def apply(s):
    n = 0
    for a, b in PAIRS:
        n += s.count(a); s = s.replace(a, b)
    return s, n

if __name__ == '__main__':
    for p in sys.argv[1:]:
        s = open(p, encoding='utf8').read(); s, n = apply(s)
        open(p, 'w', encoding='utf8').write(s); print(p, n, 'replacements')
