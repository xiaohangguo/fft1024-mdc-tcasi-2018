"""Compare all named signal pins of the flat simulation netlist to OpenROAD CDL."""
import re, json
from pathlib import Path
def norm(s):return s.replace('\\','').replace(' ','')
def read(name):return Path(name).read_text().replace('\n+',' ')
lib=dict()
for k in ('L','S'):
    for m in re.finditer(r'^\.SUBCKT (\w+) (.+)',read(k+'.cdl'),re.M):
        assert m[1] not in lib
        lib[m[1]]=m[2].split()
v=read('check.v')
aliases={norm(a):norm(b) for a,b in re.findall(r'^ assign (.*?) = (.*?);',v,re.M)}
assert set(aliases)=={'dout[%d]'%i for i in range(144)}|{'out_valid'}
def root(a):return aliases.get(norm(a),norm(a))
net={}
for l in read('top.cdl').splitlines():
    if not l.startswith('X'):continue
    name,*values,cell=l[1:].split()
    assert len(values)==len(lib[cell]) and name not in net,(name,cell)
    net[name]=(cell,values)
assert len(net)==216114
rails={'VDD':'VDD','VSS':'VSS','VNW':'VDD','VPW':'VSS'}
unused=set()
pins=0;cells=0;opens=0;power=0
for m in re.finditer(r'^ (\w+_9T[SL]VT) (\S+) \(([^;]+)\);',v,re.M):
    c,n,s=m.groups()
    t,vals=net.pop(n)
    assert c==t
    d=dict(re.findall(r'\.(\w+)\(([^)]*)\)',s))
    assert len(d)==s.count('(')
    for pin,value in zip(lib[c],vals):
        if pin in rails:
            assert value==rails[pin],(n,pin,value)
            power+=1
        elif pin in d and d[pin].strip():
            assert root(value)==root(d[pin]),(n,pin,value,d[pin])
            pins+=1
        else:
            assert re.fullmatch(r'_unconnected_\d+',value) and value not in unused,(n,pin,value)
            unused.add(value)
            opens+=1
    assert not set(d)-set(lib[c])
    cells+=1
assert unused=={'_unconnected_'+str(i) for i in range(1132)}
assert len(net)==21340 and all(c=='TAPX1_9TSVT' and a==['VDD','VSS','VDD','VSS'] for c,a in net.values())
assert cells==len(re.findall(r'^ \w+_9T[SL]VT ',v,re.M))==194774
print(json.dumps(dict(logic_cells=cells,signal_pins=pins,rail_pins=power,taps=len(net),unconnected=opens,output_aliases=len(aliases))))
