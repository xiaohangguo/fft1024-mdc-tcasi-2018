# Per-net distributed RC from detailed route centerlines and nominal tech LEF.
# No coupling, via fringe, pin shape capacitance, process corner scaling or field solver.
from pathlib import Path
import sys,re,collections
v=sys.argv[1]
dbu=1000
tech=Path('tech.lef').read_text()
layers=['MET1','MET2','MET3','MET4','MET5','T4M2']
rc={}
for k in layers:
 s=tech.split('\nLAYER '+k+'\n')[1].split('\nEND '+k)[0]
 w,c,e,r=[float(re.search(x+r' ([0-9.]+)',s)[1]) for x in ('WIDTH','CAPACITANCE CPERSQDIST','EDGECAPACITANCE','RESISTANCE RPERSQ')]
 rc[k]=w,c,e,r/w
rv={n:float(r) for n,r in re.findall(r'\nVIA (\w+) [^\n]*\n\s*RESISTANCE ([.0-9]+)',tech)}
rv['T4V2_FR']=2.5
print(rc,len(rv))
pins={}
for fn in ['svt.lef','lvt/lvt.lef']:
 for m in re.finditer(r'^MACRO (\w+)\n(.*?)^END \1$',Path(fn).read_text(),re.M|re.S):
  cell,body=m.groups()
  for p in re.finditer(r'^  PIN (\w+)\n(.*?)^  END \1$',body,re.M|re.S):
   name,block=p.groups()
   if 'USE SIGNAL' not in block and 'USE CLOCK' not in block:continue
   rects=[]
   for layer,shape in re.findall(r'LAYER (\w+) ;(.*?)(?=LAYER |\Z)',block,re.S):
    for line in re.findall(r'RECT (.*?) ;',shape):
     rects.append((layer,*(round(float(a)*dbu) for a in line.split())))
   pins[cell,name]=rects
df=Path(v+'.def').read_text()
assert 'UNITS DISTANCE MICRONS 1000' in df
inst={}
for a,b,x,y,ori in re.findall(r'^    - (\S+) (\w+) .*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \) (\w+)',df,re.M):
 inst[a]=b,int(x),int(y),ori
ports={}
for t in df.split('\nPINS ')[1].split('END PINS')[0].split('\n    - ')[1:]:
 n=t.split()[0]
 if '+ USE POWER' in t or '+ USE GROUND' in t:continue
 l,x,y=re.search(r'LAYER (\w+).*?\+ PLACED \( (\d+) (\d+) \)',t,re.S).groups()
 ports[n]=l,int(x),int(y)
print(len(inst),len(pins),len(ports),flush=True)
# Reuse only the pin directions, names and terminal list from the same logical netlist.
hdr,rest=Path('g640.spef').read_text().split('*D_NET ',1)
nets={n.split()[0]:n.split('*CONN\n')[1].split('*CAP\n')[0] for n in rest.split('*D_NET ')}
del rest
f=open(v+'.wire.spef','w')
f.write(hdr.replace('The OpenROAD Project','Local LEF-centerline estimator').replace('PROGRAM "OpenROAD"','PROGRAM "wire55"'))
stat=collections.Counter();miss=collections.Counter()
wire=re.compile(r'(?:NEW|ROUTED) (\w+) (?:TAPER )?\( (\d+) (\d+)(?: \d+)? \) (?:\( ([*\d]+) ([*\d]+)(?: \d+)? \)|(\w+))')
def process(t):
 n=t.split()[0]
 if n not in nets:
  assert 'ROUTED' not in t,n
  return
 cn=nets.pop(n)
 actual=set(re.findall(r'\( (\S+) (\S+) \)',t.split('+ USE')[0]))
 expected={('PIN',line.split()[1]) if line.startswith('*P') else tuple(line.split()[1].split(':')) for line in cn.splitlines()}
 assert actual==expected,(n,actual,expected)
 cn=re.sub(r'(\*I (\S+):\S+ [IO] \*D )\w+',lambda m:m[1]+inst[m[2]][0],cn)
 nd={};edges=[];caps=collections.Counter();names={}
 def node(pt):
  if pt not in nd:nd[pt]=len(nd)+1
  return nd[pt]
 seg=[]
 for line in t.splitlines():
  if 'NEW ' not in line and 'ROUTED' not in line:continue
  m=wire.search(line)
  assert m,(n,line)
  l,x,y,a,b,k=m.groups()
  x=int(x);y=int(y)
  if k=='RECT':
   x1,y1,x2,y2=map(int,re.search(r'RECT \( ([-\d]+) ([-\d]+) ([-\d]+) ([-\d]+) \)',line).groups())
   w,c,e,r=rc[l]
   length=max(x2-x1,y2-y1)/dbu
   caps[node((l,x,y))]+=c*(x2-x1)*(y2-y1)/dbu**2+2*length*e
   stat['patches']+=1
  elif k:
   h=layers[layers.index(l)+1]
   edges.append((node((l,x,y)),node((h,x,y)),rv[k]))
   stat['vias']+=1
  else:
   a=x if a=='*' else int(a);b=y if b=='*' else int(b)
   assert a==x or b==y
   node((l,x,y)); node((l,a,b))
   seg.append((l,x,y,a,b))
 for l,x,y,a,b in seg:
  w,c,e,r=rc[l]
  pts=sorted((abs(i-x)+abs(j-y),z) for (h,i,j),z in nd.items() if h==l and min(x,a)<=i<=max(x,a) and min(y,b)<=j<=max(y,b))
  for (d,u),(dd,vv) in zip(pts,pts[1:]):
   length=(dd-d)/dbu
   cap=length*(c*w+2*e)
   caps[u]+=cap/2;caps[vv]+=cap/2
   edges.append((u,vv,r*length))
   stat['length_dbu']+=dd-d
 bridge=[]
 for line in cn.splitlines():
  term=line.split()[1]
  if line.startswith('*P'):
   l,x,y=ports[term]
   ds=[(abs(i-x)+abs(j-y),z) for (h,i,j),z in nd.items() if h==l]
  else:
   name,pin=term.split(':')
   cell,x,y,o=inst[name]
   assert o in ('N','FS'),(name,o)
   ds=[]
   for l,x1,y1,x2,y2 in pins[cell,pin]:
    if o=='FS':y1,y2=1800-y2,1800-y1
    ds.extend((max(0,x1+x-i,i-x-x2)+max(0,y1+y-j,j-y-y2),z) for (h,i,j),z in nd.items() if h==l)
  assert ds,(n,term,nd)
  dist,z=min(ds)
  for other in {zz for dd,zz in ds if dd==0 and zz!=z}:bridge.append((z,other))
  if dist>0:assert line.startswith('*P') and dist<=260
  if dist>0:stat['offset_terms']+=1;stat['max_offset_dbu']=max(stat['max_offset_dbu'],dist)
  if z in names:edges.append((z,term,0))
  else:names[z]=term
 parent=list(range(len(nd)+1))
 def root(k):
  while parent[k]!=k:k=parent[k]
  return k
 for i,j,r in edges:
  if isinstance(j,int):parent[root(j)]=root(i)
 for i,j in bridge:
  if root(i)!=root(j):
   parent[root(j)]=root(i);edges.append((i,j,0));stat['pin_bridges']+=1
 if len({root(i) for i in range(1,len(parent))})!=1:
  miss['disconnected']+=1
  if miss['disconnected']<=5:print('disconnected',n,len(nd),[(pt,root(z)) for pt,z in nd.items()][:28],flush=True)
 label={i:names.get(i,n+':'+str(i)) for i in range(1,len(parent))}
 cap=sum(caps.values())
 f.write('*D_NET %s %.10g\n*CONN\n%s*CAP\n'%(n,cap,cn))
 for ix,(a,c) in enumerate(caps.items(),1):f.write('%d %s %.10g\n'%(ix,label[a],c))
 f.write('*RES\n')
 for ix,(a,b,r) in enumerate(edges,1):f.write('%d %s %s %.10g\n'%(ix,label[a],label.get(b,b),r/1000))
 f.write('*END\n\n')
 stat['total_pF']+=cap
 stat['nets']+=1
for t in df.split('\nNETS ')[1].split('\nEND NETS')[0].split('\n    - ')[1:]:
 process(t)
print(stat,miss,'remaining',len(nets))
assert not nets and not miss

