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

enc=json.loads((r/'enclosure.json').read_text())
check(enc['top']=='fft' and enc['gds_sha256']==lvs['sha256']['fft.gds'],'enclosure GDS provenance')
check(enc['deck_sha256']=='5dc7eb4289902f5f111471c857f526de87aa8cd4e71d49a16084001c394f0004','DRC deck')
seen=set()
for group in enc['groups']:
    log=(r/('enc_'+group['group']+'.progress')).read_bytes()
    check(hashlib.sha256(log).hexdigest()==group['log_sha256'],'enclosure log digest')
    rules=re.findall(r'^SVRF rule (\w+): [0-9.]+s$',log.decode(),re.M)
    check(sorted(rules)==group['rules'] and not seen.intersection(rules),'enclosure groups')
    check(('SVRF: %d rules executed, 0 failed'%len(rules)) in log.decode().splitlines(),'enclosure completion')
    check(group['markers']==group['execution_errors']==0 and not group['by_category'],'enclosure summary')
    seen.update(rules)
check(len(seen)==enc['selected_rules']==12 and not enc['markers'],'selected checks')
check(seen==set('CT_EN_1 CT_EN_2a CT_EN_2b CT_EN_3a_3b_3c CT_EN_4a_4b_4c CT_EN_4d V4_EN_2a_2b_2c V4_EN_5a_5b T4V2_EN_2_EN_3 T4V2_EN_5_EN_6 RV_EN_1_2 RV_EN_3_4'.split()),'enclosure names')
print('PASS | 12 enclosure rule logs and summaries consistent | separate from full DRC')

import xml.etree.ElementTree as ET
density=json.loads((r/'density-drc.json').read_text())
root=ET.parse(r/'density-drc.lyrdb').getroot()
dlog=(r/'density-drc.progress').read_text()
names=[e.text for e in root.findall('./categories/category/name')]
items=root.findall('./items/item')
counts={}
for item in items:
    category=item.findtext('category')
    counts[category]=counts.get(category,0)+1
check(root.findtext('top-cell')=='fft' and len(names)==len(set(names))==37,'density rules')
check(len(re.findall(r'^SVRF rule \w+: [0-9.]+s$',dlog,re.M))==37 and 'SVRF: 37 rules executed, 0 failed' in dlog,'density execution')
check(len(items)==density['markers']==43 and counts==density['by_category'],'density markers')
check(density['execution_errors']==0 and not density['coverage_complete'],'partial deck')
print('PASS | 37 density/boundary rules | 43 recorded markers | full DRC separate')
