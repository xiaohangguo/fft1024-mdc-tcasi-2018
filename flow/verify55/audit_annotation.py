"""Classify every missing driver in the detailed-route SPEF annotation report."""
from pathlib import Path
import re,collections,json,sys
v=Path(sys.argv[1]).read_text()
ann=Path(sys.argv[2]).read_text().splitlines()
assert ann[0]=='Found 2835 unannotated drivers.' and ann[-1]=='Found 0 partially unannotated drivers.'
missing={s.strip() for s in ann[1:-1]}
assert len(missing)==2835
ties=set();loads=set();sinks=collections.Counter();groups=collections.Counter()
for c,name,terms in re.findall(r'^ (\w+_9T[SL]VT) (\S+) \(([^;]+)\);',v,re.M):
    connections=dict(re.findall(r'\.(\w+)\(([^)]*)\)',terms))
    if name+'/Y' in missing:
        if name.startswith('tconst'):
            assert c.startswith(('TIEHI','TIELO')) and set(connections)=={'Y'} and connections['Y'] not in ties
            ties.add(connections['Y'])
        elif name.startswith('clkload'):
            assert not connections.get('Y'),(name,connections)
            loads.add(name)
        else:raise ValueError(name)
    for pin,net in connections.items():
        if net.startswith('tie_net_') and pin!='Y':
            groups[re.sub(r"X[0-9].*","",c)+"."+pin]+=1
            sinks[net]+=1
assert len(ties)+len(loads)==len(missing)
assert not ties.intersection(sinks)
terms=collections.Counter(re.findall(r'\btie_net_[0-9]+\b',v))
assert all(terms[name]==2 for name in ties) and ties.issubset(set(re.findall(r'wire (tie_net_[0-9]+);',v)))
def_only=set()
with open(sys.argv[3]) as f:
    for line in f:
        m=re.fullmatch(r'    - (tie_net_\d+) \( (tconst\d+) Y \) \+ USE SIGNAL ;\n',line)
        if m and m[2]+'/Y' in missing:def_only.add(m[1])
assert def_only==ties
print(json.dumps(dict(unannotated=len(missing),unused_clock_load_outputs=len(loads),single_terminal_tie_nets=len(ties),tie_nets_with_receivers=len(set(sinks)&ties),partially_unannotated=0),indent=2))
