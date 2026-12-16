# Compile SDF interconnect and per-output path delays to Icarus.
# Upper envelope of conditional typical arcs. Setup/hold independently by STA.
import sys,re,collections
from pathlib import Path
v=sys.argv[1]
links={}; arcs={}; count=0; cond=0
def parse(s):
 a=re.findall(r'\(([0-9.\-:]+|)\)',s)
 assert 1<=len(a)<=2,s
 t=[float(x.split(':')[1]) if x else 0 for x in a]
 return tuple(t if len(t)==2 else t+t)
for raw in open(v+'.sdf'):
 l=raw.strip()
 if l.startswith('(TIMESCALE'): assert l=='(TIMESCALE 1ns)'
 if l.startswith('(INSTANCE '):name=l.split()[1][:-1]
 if l.startswith('(INTERCONNECT'):
  _,src,dst,delay=l.split(maxsplit=3)
  assert dst not in links
  links[dst]=parse(delay)
 if l.startswith('(COND '):cond+=1
 if l.startswith('(IOPATH'):
  _,a,b,delay=l.split(maxsplit=3)
  pair=parse(delay)
  d=arcs.setdefault(name,{})
  d[a,b]=tuple(map(max,d.get((a,b),(0,0)),pair))
  count+=1
print('links',len(links),'cell paths',len(arcs),'arcs',count,'conditions',cond,flush=True)
s=Path(v+'.buf.v').read_text()
models={m[1]:m[0] for m in re.finditer(r'module (\w+)\(.*?endmodule',Path('models.v').read_text(),re.S)}
f=open(v+'.timed.v','w')
def emit(x):print(x,file=f)
emit('\x60timescale 1ns/1ps')
i=0
def wire(k,n):
 global i
 a,b=links.pop(k)
 if max(a,b)<0.0005:return n
 i+=1
 emit(' wire #(%s,%s) zdt%d = %s ;'%(a,b,i,n))
 return 'zdt'+str(i)
rx=re.compile(r'^ +(\w+_9T[SL]VT) (\S+) \(([^;]+)\);',re.M)
emit(s[:rx.search(s).start()])
seq=0
for m in rx.finditer(s):
 c,n,p=m[1],m[2],dict(re.findall(r'\.(\w+)\(([^)]+)\)',m[3]))
 d=arcs.pop(n,{})
 for a in p:
  if n+'/'+a in links:p[a]=wire(n+'/'+a,p[a])
 def pin(x):return ' '+p[x]+' '
 if c.startswith('TIE'):
  emit("assign %s=1'b%d;"%(pin('Y'),'HI' in c));continue
 if not d:
  assert 'Y' not in p,(c,n,p)
  continue
 seq+=1
 def delay(a,b):
  ar=[v for (i,o),v in d.items() if o==b and (a==i or a is None)]
  assert ar,(c,n,p,d)
  return '#(%s,%s)'%tuple(map(max,zip(*ar)))
 if c.startswith('DFFQ'):
  emit('reg zq%d; always @(posedge %s) zq%d <= %s; assign %s %s = zq%d;'%(seq,pin('CK'),seq,pin('D'),delay('CK','Q'),pin('Q'),seq))
 elif c.startswith('CKGT'):
  emit('reg zg%d; always @* if (!%s) zg%d <= %s | %s; assign %s %s = zg%d & %s;'%(seq,pin('CK'),seq,pin('E'),pin('TE'),delay('CK','Q'),pin('Q'),seq,pin('CK')))
 else:
  body=models[c]
  expr=dict(re.findall(r'assign (\w+) = ([^;]+);',body))
  def flatten(x):
   if x in p:return pin(x)
   if x not in expr:return x
   return '('+re.sub(r'\b\w+\b',lambda t:flatten(t[0]),expr[x])+')'
  for y in re.findall(r'output (\w+);',body):
   if y not in p:continue
   value=re.sub(r'\b\w+\b',lambda t:flatten(t[0]),expr[y])
   emit('assign %s %s = %s;'%(delay(None,y),pin(y),value))
for y,src in re.findall(r'^ assign (\S+) = ([^;]+);',s,re.M):
 emit('assign %s = %s ;'%(y,wire(y,src)))
emit('endmodule')
print('timed cells',seq,'wire delays >=0.5ps',i,'residual links',len(links),'unused cells',len(arcs))
assert not links and not arcs,(list(links)[:3],list(arcs)[:3])
