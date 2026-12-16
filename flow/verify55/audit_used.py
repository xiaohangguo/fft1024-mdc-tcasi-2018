"""Verify per-master LVS evidence for the 0.30.0 compact database format."""
from pathlib import Path
import csv, re
root=Path('cell_lvs')
def require(value, reason):
    if not value: raise ValueError(reason)
counts={}
for line in (root/'counts').read_text().splitlines():
    n,cell=line.split()
    require(cell not in counts,cell)
    counts[cell]=int(n)
require(len(counts)==339 and sum(counts.values())==216114,'placement totals')
rows=list(csv.DictReader((root/'results.csv').open()))
require(len(rows)==len(counts),'row count')
mos=0
for row in rows:
    cell=row['cell']
    n=int(row['placed'])
    require(counts.pop(cell)==n,cell)
    if cell=='TAPX1_9TSVT':
        require(n==21340 and row['status']=='TAP_UNCHECKED',cell)
        continue
    require(row['status']=='MATCH',cell)
    log=(root/(cell+'.log')).read_text().splitlines()
    require('Congratulations! Netlists match.' in log and not any('ERROR' in s for s in log),cell)
    db=(root/(cell+'.lvsdb')).read_text().splitlines()
    require(db[0]=='#%lvsdb-klayout' and ' W('+cell+')' in db and ' X('+cell+' '+cell+' 1' in db,cell)
    for ext,key in [('cdl','reference_mos'),('cir','extracted_mos')]:
        data=(root/(cell+'.'+ext)).read_text()
        require(re.search(r'^\.SUBCKT '+re.escape(cell)+r'(?:\s|$)',data,re.M),cell)
        num=len(re.findall('^M',data,re.M))
        require(num==int(row[key]) and num>0,cell)
    require(row['reference_mos']==row['extracted_mos'],cell)
    mos+=num
require(not counts and mos==3006,'incomplete sweep')
print('338 matching master pairs, 3006 MOS records per side, TAP excluded')
