from pathlib import Path
import re,sys,collections
v=sys.argv[1]
s=Path(v+'.buf.v').read_text()
rx=re.compile(r'^ +(\w+_9T[SL]VT) (\S+) \(([^;]+)\);',re.M)
buf={}; en={}; low={'1\'b0','1\'h0'}; used=collections.Counter()
def unpack(m):
 return m[1],m[2],dict(re.findall(r'\.(\w+)\(([^)]+)\)',m[3]))
def root(a):
 for i in range(100):
  if a not in buf:return a
  a=buf[a]
 raise ValueError(a)
for m in rx.finditer(s):
 c,n,p=unpack(m)
 if c.startswith(('CLKBUFX','BUFX','DEL')) and 'Y' in p and 'A' in p:buf[p['Y']]=p['A']
 if c.startswith('TIELO'):low.add(p['Y'])
for m in rx.finditer(s):
 c,n,p=unpack(m)
 if c.startswith('CKGT'):
  assert root(p['CK'])=='clk' and root(p['TE']) in low,(n,p)
  en[p['Q']]=p['E']
def rewrite(m):
 c,n,p=unpack(m)
 if c.startswith('CKGT'):return ''
 if 'CK' not in p:return m[0]
 a=root(p['CK'])
 if a=='clk':return m[0].replace('.CK('+p['CK']+')','.CK(clk)')
 assert c.startswith('DFFQ') and a in en,(c,n,p,a)
 used[a]+=1
 return ' EDFFQX1_9TSVT '+n+' (.CK(clk),.E('+en[a]+'),.D('+p['D']+'),.Q('+p['Q']+'));'
s=rx.sub(rewrite,s)
print('ICG',len(en),'used',len(used),'sinks',sum(used.values()),'max',max(used.values()))
assert len(en)==len(used) and 'CKGT' not in s and sum(used.values())==int(sys.argv[2])
Path(v+'.sync.v').write_text(s)
