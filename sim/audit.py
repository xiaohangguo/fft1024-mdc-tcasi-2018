"""Recompute advertised frame boundaries and quantitative results from public evidence."""
import json, math, re
from pathlib import Path
r=Path(__file__).resolve().parents[1]/'results'
def check(ok, detail):
    if not ok: raise ValueError(detail)
for name in ('uni','var','ahead','p1538','stress625'):
    log=(r/(name+'.log')).read_text()
    lat=529 if name in ('uni','var') else 577
    expected=[(i,lat+i*512) for i in range(22)]
    found=[tuple(map(int,x)) for x in re.findall(r'frame\s+(\d+) first\s+(\d+)',log)]
    check(found==expected and re.search(r'PASS pairs=\s*11264\b',log), name)
    live=r.parent/'build'/(name+'.log')
    if name in ('uni','var','ahead') and live.exists():
        check([ln.split() for ln in live.read_text().splitlines() if ln.startswith(('frame ', 'PASS pairs='))]==[ln.split() for ln in log.splitlines() if ln.startswith(('frame ', 'PASS pairs='))],name+' new run')
t=json.loads((r/'timing.json').read_text())
for name,p in t.items():
    check((min(p['setup_ns'],p['hold_ns'])>=0 and p['tns_ns']==0)==p['timing_pass'],name)
    if 'steady_mW' in p:
        check(math.isclose(p['steady_mW']*512/p['MHz'],p['steady_nJ_per_FFT'],rel_tol=1e-6),name)
        check(math.isclose(p['batch_mW']*(11264+577)/22/p['MHz'],p['batch_nJ_per_FFT'],rel_tol=1e-6),name)
check(sum(map(sum,json.loads((r/'density.json').read_text())))==216114,'placement count')
print('PASS | 3 RTL logs + 2 delay logs | 22 frames each | 7 STA points | energy and layout totals')
for name in ('uni','var'):
    log=(r/(name+'.mapped.log')).read_text()
    check('PASS '+name+' pairs 11264 ' in log,name+' mapped replay')
    check(len(re.findall('^Total ',log,re.M))==2,name+' power windows')
    for mode in ('max','min'):
        check(float(re.search('worst slack '+mode+r' +([-0-9.]+)',log)[1])>=0,name+' slack')
print('PASS | mapped replay and timing evidence for uni and var')
