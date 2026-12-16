"""Audit the original dr5 KLayout 0.30.0 digital LVS cross-reference, including warnings."""
from pathlib import Path
from collections import Counter
import hashlib,json,re
def require(ok,reason):
    if not ok:raise ValueError(reason)
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
log=Path('lvs.log').read_text().strip()
require(log=='Congratulations! Netlists match.','no clean match statement')
records=Counter()
warnings=[]
circuits=set()
with open('fft.lvsdb') as f:
    require(next(f).strip()=='#%lvsdb-klayout','format')
    for line in f:
        if line.strip()=='Z(':break
    else:raise ValueError('missing cross-reference')
    for line in f:
        if line.startswith(' X('):
            a,b,code=line[3:].split()
            require(a.upper()==b.upper() and code=='1' and a not in circuits,line)
            circuits.add(a)
        elif line.startswith('   M('):
            require(line.startswith('   M(W ') and 'ambiguous group of nets' in line,line)
            warnings.append(re.search(r'vs\. (TIE_NET_\d+) ',line)[1].lower())
        elif line.startswith('   ') and line[3] in 'NXDP' and line[4]=='(':
            records[line[3]+line.split()[-1].rstrip(')')]+=1
require('fft' in circuits and len(circuits)==339,'hierarchy')
require(set(records)=={'X1','P1','D1','N1','NW'},records)
require(records['X1']==194774 and records['D1']==3006 and records['NW']==len(warnings)==len(set(warnings)),records)
single=set()
with open('check.def') as f:
    for line in f:
        m=re.fullmatch(r'    - (tie_net_\d+) \( tconst\d+ Y \) \+ USE SIGNAL ;\n',line)
        if m:single.add(m[1])
v=Path('check.v').read_text()
declared=set(re.findall(r'wire (tie_net_\d+);',v))
uses=Counter(re.findall(r'\btie_net_\d+\b',v))
outputs=set(re.findall(r'\.Y\((tie_net_\d+)\)',v))
candidate=single & declared & outputs
verified={n for n in warnings if n in candidate and uses[n]==2}
require(verified==set(warnings),('unresolved warnings',len(set(warnings)-verified)))
with open('fft.extracted.cir') as f:
    sub=set()
    inst=mos=0
    for line in f:
        if line.startswith('.SUBCKT '):sub.add(line.split()[1])
        if line.startswith('X'):inst+=1
        if line.startswith('M'):mos+=1
require(sub==circuits and inst==records['X1'] and mos==records['D1'],'extracted hierarchy')
files=['fft.gds','fft.cdl','ics55.lvs','fft.lvsdb','fft.extracted.cir','lvs.log']
print(json.dumps(dict(top='fft',log=log,matched_circuits=len(circuits),logic_instances=inst,
    hierarchical_mos_records=mos,xref=dict(records),ambiguous_nets=len(warnings),
    confirmed_single_terminal_ties=len(verified),sha256={p:digest(p) for p in files}),indent=2))
