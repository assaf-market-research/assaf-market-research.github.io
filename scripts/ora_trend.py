#!/usr/bin/env python3
"""Ora wave 2 (20.12.2026, approved in the preview): trend lines in every stacked chart.
The shared lineChart in each page drew one thin dashed trend for the stacked total. This replaces it with:
  - the total trend: thick black dashed line with a white halo, so it reads over every layer;
  - one dashed trend per visible layer, in the layer's colour, fitted on the layer's cumulative top edge.
Writes no extra '<' (plan B splits the engine shell into tokens at '<'), so the per-layer loop reads n>i. Idempotent: pages already patched (marker 'cum=[]') are left alone. Pages without the shared lineChart are skipped.
Usage: python3 scripts/ora_trend.py [file.html ...]   (default: every *.html in the repo root)"""
import glob, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OLD = ("if(cfg.stacked&&cfg.trend){var tot=[];for(var i=0;i<n;i++){var s0=null;cfg.series.forEach(function(s,si){if(vis[si]&&s.v[i]!=null)s0=(s0||0)+s.v[i];});tot.push(s0);}"
       "var fit=trendFit(tot);if(fit){var tl=document.createElementNS(ns,'line');tl.setAttribute('x1',X(0));tl.setAttribute('x2',X(n-1));tl.setAttribute('y1',Y(fit.a));tl.setAttribute('y2',Y(fit.a+fit.b*(n-1)));"
       "tl.setAttribute('stroke','#201F1D');tl.setAttribute('stroke-dasharray','6 5');tl.setAttribute('stroke-width','1.3');gp.appendChild(tl);}}")
NEW = ("if(cfg.stacked&&cfg.trend){var tot=[],cum=[];for(var i=0;i<n;i++){cum.push(0);var s0=null;cfg.series.forEach(function(s,si){if(vis[si]&&s.v[i]!=null)s0=(s0||0)+s.v[i];});tot.push(s0);}"
       "cfg.series.forEach(function(s,si){if(!vis[si])return;var cv=[];for(var i=0;n>i;i++){if(s.v[i]==null){cv.push(null);continue;}cum[i]+=s.v[i];cv.push(cum[i]);}var f=trendFit(cv);if(!f)return;"
       "var l=document.createElementNS(ns,'line');l.setAttribute('class','otr-l');l.setAttribute('x1',X(0));l.setAttribute('x2',X(n-1));l.setAttribute('y1',Y(f.a));l.setAttribute('y2',Y(f.a+f.b*(n-1)));"
       "l.setAttribute('stroke',s.c);l.setAttribute('stroke-dasharray','5 4');l.setAttribute('stroke-width','1.4');gp.appendChild(l);});"
       "var fit=trendFit(tot);if(fit){['#fff','#111110'].forEach(function(c,k){var tl=document.createElementNS(ns,'line');tl.setAttribute('class','otr-t');tl.setAttribute('x1',X(0));tl.setAttribute('x2',X(n-1));"
       "tl.setAttribute('y1',Y(fit.a));tl.setAttribute('y2',Y(fit.a+fit.b*(n-1)));tl.setAttribute('stroke',c);if(k)tl.setAttribute('stroke-dasharray','9 5');tl.setAttribute('stroke-width',k?'2.4':'4.8');"
       "tl.setAttribute('stroke-linecap','round');if(!k)tl.setAttribute('stroke-opacity','.85');gp.appendChild(tl);});}}")
NEW_V1 = NEW.replace('for(var i=0;n>i;i++){if(s.v[i]==null)', 'for(var i=0;i<n;i++){if(s.v[i]==null)')  # first form of 20.12.2026: its extra '<' shifted plan-B patch tokens
files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, '*.html')))
done = same = skip = 0
for f in files:
    s = open(f, encoding='utf8').read()
    if OLD in s or NEW_V1 in s:
        open(f, 'w', encoding='utf8').write(s.replace(OLD, NEW).replace(NEW_V1, NEW)); done += 1
    elif NEW in s: same += 1
    else: skip += 1
print(f'ora_trend: patched {done}, already patched {same}, no shared lineChart {skip}')
