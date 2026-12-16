"""Check placed GDS against the routed DEF, top labels and reference CDL."""
import collections as co,json,re
from pathlib import Path
import klayout.db as db
ly=db.Layout()
ly.read('fft.gds')
top=ly.top_cell()
assert top.name=='fft' and ly.dbu==0.001
assert top.bbox()==db.Box(0,0,1415790,1415790)
inst=co.Counter()
for i in top.each_inst():
    if '_9T' not in i.cell.name:continue
    assert i.is_regular_array()==False and not i.cell.is_empty()
    x,y=i.trans.disp.x,i.trans.disp.y
    assert i.trans.angle==0
    if i.trans.is_mirror():y-=1800
    inst[(i.cell.name,x,y,'FS' if i.trans.is_mirror() else 'N')]+=1
definst=co.Counter()
with open('/inputs/dr5.def') as f:
    for l in f:
        if l.startswith('COMPONENTS '):break
    for l in f:
        if l.startswith('END COMPONENTS'):break
        m=re.search(r'^ +\- \S+ (\w+) .*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \) (\w+)',l)
        assert m,l
        cell,x,y,o=m.groups()
        definst[cell,int(x),int(y),o]+=1
    ports=set()
    for l in f:
        if l.startswith('PINS '):break
    for l in f:
        if l.startswith('END PINS'):break
        if l.strip().startswith('- '):ports.add(l.split()[1])
print('DEF only',list((definst-inst).items())[:2],'GDS only',list((inst-definst).items())[:2])
assert inst==definst and sum(inst.values())==216114
labels=co.Counter(s.text.string for i in ly.layer_indexes() for s in top.shapes(i).each() if s.is_text())
print('ports',len(ports),'labels',len(labels),'delta',sorted(ports^set(labels))[:5])
assert len(ports)==214 and set(labels)==ports
s=Path('top.cdl').read_text().replace('\n+',' ')
pins=re.search(r'^\.SUBCKT fft (.+)',s,re.M)[1].split()
assert len(pins)==214 and set(pins)==ports
ref=co.Counter(l.split()[-1] for l in s.splitlines() if l.startswith('X'))
assert ref==co.Counter(n[0] for n in inst.elements())
print(json.dumps(dict(ports=len(ports),instances=sum(inst.values()),types=len(ref),bbox=str(top.bbox()),labels=sum(labels.values()))))
