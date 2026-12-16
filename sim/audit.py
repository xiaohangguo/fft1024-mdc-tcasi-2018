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

corners=json.loads((r/'corners.json').read_text())['corners']
paths=(r/'corner-paths.txt').read_text().split('### ')[1:]
check(len(paths)==len(corners)==12,'corner count')
for row in corners:
    key='{} MHz {}_{}_{}c'.format(row['MHz'],row['process'].lower(),str(row['V']).replace('.','p'),str(row['degC']).replace('-','m'))
    block,=[s for s in paths if key in s.splitlines()]
    for sense,field in [('max','setup_ps'),('min','hold_ps')]:
        ns=float(re.search('worst slack '+sense+' ([-0-9.]+)',block)[1])
        check(round(ns*1000,3)==row[field],key+' '+sense)
    check(float(re.search('tns max ([-0-9.]+)',block)[1])==row['setup_tns_ns'],key+' TNS')
    met=min(row['setup_ps'],row['hold_ps'])>=0 and row['setup_tns_ns']==0
    check(met==row['timing_met'],key+' timing')
    clear=met and not any(row[k+'_violations'] for k in ('slew','cap','fanout'))
    check(clear==row['checks_clear'],key+' limits')
check(sum(c['checks_clear'] for c in corners if c['MHz']==600)==5,'600 MHz corners')
a=json.loads((r/'annotation.json').read_text())
check(a['unused_clock_load_outputs']+a['single_terminal_tie_nets']==a['unannotated']==2835 and not a['tie_nets_with_receivers'] and not a['partially_unannotated'],'annotation')
print('PASS | 12 STA records consistent | 5/8 clear at 600 MHz | 2835 drivers classified')

import csv
with (r/'cell-lvs.csv').open() as f:
    masters=list(csv.DictReader(f))
check(len(masters)==len({m['cell'] for m in masters})==339,'distinct master names')
tap,=[m for m in masters if m['status']=='TAP_UNCHECKED']
check(tap['cell']=='TAPX1_9TSVT' and int(tap['placed'])==21340,'tap exclusion')
logic=[m for m in masters if m['status']=='MATCH']
for suffix,n,total in [('SVT',163,152436),('LVT',175,42338)]:
    group=[m for m in logic if m['cell'].endswith(suffix)]
    check(len(group)==n and sum(int(m['placed']) for m in group)==total,suffix)
check(all(int(m['reference_mos'])==int(m['extracted_mos'])>0 for m in logic),'MOS counts')
check(sum(int(m['reference_mos']) for m in logic)==3006,'MOS total')
print('PASS | cell-level LVS summary consistent | 338 masters | independent master tests')

import hashlib
lvs=json.loads((r/'digital-lvs.json').read_text())
log=(r/'lvs.log').read_bytes()
check(hashlib.sha256(log).hexdigest()==lvs['sha256']['lvs.log'],'LVS log hash')
check(log.decode().strip()==lvs['log']=='Congratulations! Netlists match.','LVS message')
check(lvs['top']=='fft' and lvs['matched_circuits']==339,'LVS hierarchy')
check(lvs['logic_instances']==lvs['xref']['X1']==194774 and lvs['hierarchical_mos_records']==lvs['xref']['D1']==3006,'LVS counts')
check(lvs['ambiguous_nets']==lvs['xref']['NW']==lvs['confirmed_single_terminal_ties']==1632,'net warnings')
print('PASS | full-core digital LVS log and summary consistent | 1632 single-terminal tie warnings')
