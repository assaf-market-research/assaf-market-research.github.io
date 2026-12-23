"""Way home inside an edition (car/, nadlan/) — Assaf, 23.12.2026.
"דף הבית" always means the home page with all the categories (index.html of the full site), never the entry page of the
edition. The logo, "דף הבית" and the floating button all lead there. Consent uses one key, so a visitor who approved the
terms at the edition's entry is not asked again. In a standalone copy (the claude.ai artifact of one edition) there is no
folder above, so the same links open the public site in a new tab."""
import re
from market_head import STYLE, HOME, JS

UP = '../index.html'
ALONE = ("<script>/* a standalone copy has no home page above it: open the public site */if(!/\\/(car|nadlan)\\/[^/]*$/.test(location.pathname))"
         "document.querySelectorAll('.hb-home,.hb-brand,.hfab,.fhome').forEach(function(a){a.href='https://assaf-market-research.github.io/index.html';a.target='_blank';a.rel='noopener'})</script>")


def is_home(cls, href):
    return href == 'index.html' and cls in ('hb-home', 'hb-brand', 'fhome')


def home_link(tag):
    return tag.replace('href="index.html"', f'href="{UP}"', 1)


def add_home(s):
    for c in ('hb-home', 'hb-brand'):
        assert len(re.findall(rf'<a class="{c}" href="\.\./index\.html"', s)) == 1, f'{c} link missing'
    assert 'href="index.html"' in HOME
    k = s.rfind('</body>'); assert k > 0
    return s[:k] + '<!--amr-head-->' + STYLE + home_link(HOME) + ALONE + JS + '<!--/amr-head-->' + s[k:]
