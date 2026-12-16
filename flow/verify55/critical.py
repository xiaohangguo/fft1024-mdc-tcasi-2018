"""Join the first OpenSTA max timing path to placed DEF component origins."""
from pathlib import Path
import sys,re,json
r=Path(sys.argv[1]).read_text().split('slack (')[0]
req=float(re.search(r'([.0-9]+) +data required time',r)[1])
trace=r.split('data arrival time')[0]
points=re.findall(r'^\s*([.0-9]+)\s+([.0-9]+) [\^v] (\S+)/(\w+) \((\w+)\)',trace,re.M)
index=next(i for i,p in enumerate(points) if p[3]=='CK')
pins=points[index:]
wanted={p[2] for p in pins}
locations={}
with open(sys.argv[2]) as f:
    for l in f:
        if l.startswith('END COMPONENTS'):break
        if not l.startswith('    - '):continue
        name=l.split()[1]
        if name not in wanted:continue
        m=re.search(r'PLACED \( (\d+) (\d+) \)',l)
        locations[name]=[int(v)/1000 for v in m.groups()]
assert wanted==locations.keys()
path=[]
for dt,t,name,pin,kind in pins:
    family=re.sub(r'X\d.*$','',kind)
    path.append(dict(cell=family,pin=pin,origin_um=locations[name],increment_ps=round(float(dt)*1000,3),arrival_ps=round(float(t)*1000,3)))
assert path[-1]['pin']=='D' and path[1]['pin']=='Q'
assert abs(sum(p['increment_ps'] for p in path[1:])-(path[-1]['arrival_ps']-path[0]['arrival_ps']))<.01
print(json.dumps(dict(required_ps=round(req*1000,3),stages=path),indent=2))
