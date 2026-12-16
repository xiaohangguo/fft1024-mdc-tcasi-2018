"""Cross-check timing endpoints and electrical limits against per-corner OpenSTA files."""
from pathlib import Path
import sys,re,json,collections
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
names='tt_1p0_25c tt_1p0_85c ss_0p9_m40c ss_0p9_85c ss_0p9_125c ff_1p1_m40c ff_1p1_85c ff_1p1_125c'.split()
def number(rx,text):
    matches=re.findall(rx,text,re.M)
    if len(matches)!=1:raise ValueError((rx,matches[:2]))
    return float(matches[0])
def measure(k,freq):
    base=root/('pvt' if freq==600 else 'low'+str(freq))
    log=(base/(k+'.log')).read_text()
    if str(freq)+' MHz '+k not in log or '[ERROR' in log:raise ValueError(k)
    if 'Found 2835 unannotated drivers.' not in log or 'Found 0 partially unannotated drivers.' not in log:raise ValueError('annotation count')
    proc,v,t=k.split('_')
    row=dict(MHz=freq,process=proc.upper(),V=float(v.replace('p','.')),degC=int(t[:-1].replace('m','-')))
    for sense,tag in [('max','setup_ps'),('min','hold_ps')]:
        w=number('^worst slack '+sense+r' ([-0-9.]+)',log)
        rpt=(base/(k+'.'+sense)).read_text()
        first=float(re.search(r'([-0-9.]+) +slack \((MET|VIOLATED)\)',rpt)[1])
        if abs(first-w)>1.1e-6:raise ValueError((k,sense,first,w))
        row[tag]=round(w*1000,3)
    row['setup_tns_ns']=number(r'^tns max ([-0-9.]+)',log)
    if (base/(k+'.coverage')).read_text().strip():raise ValueError('check_setup warnings '+k)
    lines=(base/(k+'.viol')).read_text().splitlines()
    counts=collections.Counter()
    section=None
    for s in lines:
        if s.strip() in ('max slew','max capacitance','max fanout'):section=s.strip()
        if '(VIOLATED)' in s:
            if section is None:raise ValueError(s)
            counts[section]+=1
    row['slew_violations']=counts['max slew']
    row['cap_violations']=counts['max capacitance']
    row['fanout_violations']=counts['max fanout']
    row['timing_met']=min(row['setup_ps'],row['hold_ps'])>=0 and row['setup_tns_ns']==0
    row['checks_clear']='No paths found.' in lines and row['timing_met'] and not counts
    return row
if __name__=='__main__':
    rows=[measure(k,600) for k in names]
    rows.extend(measure(k,250) for k in names if k.startswith('ss_'))
    rows.append(measure('ss_0p9_m40c',225))
    print(json.dumps(dict(interconnect='nominal dr5 custom RC',corners=rows),indent=2))
