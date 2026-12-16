import re,json,sys,collections
from pathlib import Path
v=sys.argv[1]
s=Path(v+'.buf.v').read_text()
clk={};q={};buf={};loads=collections.Counter()
for m in re.finditer(r'^ +(\w+_9T[SL]VT) (\S+) \(([^;]+)\);',s,re.M):
 c,n,p=m[1],m[2],dict(re.findall(r'\.(\w+)\(([^)]+)\)',m[3]))
 if c.startswith(('BUFX','CLKBUFX','DEL')) and 'Y' in p:buf[p['Y']]=p['A']
 if c.startswith('CKGT'):clk[p['Q']]=(n,p['E'])
 if c.startswith('DFFQ'):
  q[p['Q']]=n
  loads[p['CK']]+=1
def root(a):
 for i in range(100):
  if a not in buf:return a
  a=buf[a]
 raise AssertionError(a)
sink=collections.Counter()
for net,num in loads.items():sink[root(net)]+=num
assert set(sink)==set(clk)|{'clk'}
res={}
for mode in ('steady','batch'):
 a=Path(v+'.'+mode+'.tcl').read_text()
 b=Path('aheadgM.'+mode+'.tcl').read_text()
 assert sorted(a.splitlines())==sorted(b.splitlines())
 duty={n:float(x) for n,x in re.findall(r'[{](\S+)/Q[}].*?-duty (\S+)',a)}
 assert len(duty)==len(q)
 misses=collections.Counter()
 weighted=0; total=0
 for net,(name,ena) in clk.items():
  if root(ena) not in q:
   misses[root(ena)]+=sink[net]; continue
  k=q[root(ena)]
  weighted+=sink[net]*duty[k]
  total+=sink[net]
 res[mode]=dict(total_ff=len(q),non_gated=sink['clk'],icg=len(clk),gated_ff_with_registered_enable=total,unresolved_gated_ff=sum(misses.values()),mean_active_gated_ff=weighted,mean_clock_edges_per_cycle_upper_bound=weighted+sink['clk']+sum(misses.values()))
 print(res[mode],misses.most_common(3))
Path(v+'.gating.json').write_text(json.dumps(res,indent=2)+'\n')
