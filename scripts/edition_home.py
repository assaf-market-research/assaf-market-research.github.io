"""Way home inside a client edition (car/, nadlan/) — Assaf, 23.12.2026.
The logo and "דף הבית" at the top of every page, and the floating button once the head scrolls away, lead to the
entry page of the same folder (index.html). Never to the full site: a client edition does not show the other markets."""
import re
from market_head import STYLE, HOME, JS


def is_home(cls, href):
    return href == 'index.html' and cls in ('hb-home', 'hb-brand')


def add_home(s):
    for c in ('hb-home', 'hb-brand'):
        assert len(re.findall(rf'<a class="{c}" href="index\.html"', s)) == 1, f'{c} link missing'
    k = s.rfind('</body>'); assert k > 0
    return s[:k] + '<!--amr-head-->' + STYLE + HOME + JS + '<!--/amr-head-->' + s[k:]
