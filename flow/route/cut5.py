# Match state and I/O by names, compare all output and next-state functions.
from pathlib import Path
def varint(x):
 assert x>=0
 while x>127:
  yield 128|(x&127)
  x>>=7
 yield x
def convert(v):
 names={}
 for l in open(v+'.map'):
  kind,n,j,x=l.split()[:4]
  if kind=='latch' and not x.endswith('.Q'): continue
  if kind not in ('input','output','latch'):continue
  k=kind,int(n)
  tag=(kind,x,int(j))
  assert k not in names or tag==names[k],(k,names[k],tag)
  names[k]=tag
 f=open(v+'.aag')
 M,I,L,O,A=map(int,next(f).split()[1:])
 assert M==I+L+A and len(names)==I+L+O
 ins=[names['input',i] for i in range(I)]+[names['latch',i] for i in range(L)]
 assert len(set(ins))==len(ins)
 out={}
 for i in range(I):assert int(next(f))==2*i+2
 for i in range(L):
  q,d,*reset=map(int,next(f).split())
  assert q==2*(I+i+1)
  out[names['latch',i]]=d
 for i in range(O):out[names['output',i]]=int(next(f))
 assert len(out)==O+L
 code={x:2*i+2 for i,x in enumerate(sorted(ins))}
 remap=[0]+[code[x] for x in ins]
 def lit(x):return (remap[x>>1]^(x&1)) if (x>>1)<len(remap) else x
 with open(v+'.cut.aig','wb') as g:
  g.write(f'aig {M} {I+L} 0 {O+L} {A}\n'.encode())
  for name in sorted(out):g.write(f'{lit(out[name])}\n'.encode())
  buf=bytearray()
  for i in range(A):
   c,a,b=map(int,next(f).split())
   assert c==2*(I+L+i+1)
   hi,lo=sorted((lit(a),lit(b)),reverse=True)
   buf.extend(varint(c-hi));buf.extend(varint(hi-lo))
  g.write(buf)
 print(v,'PI',I,'state',L,'PO',O,'AND',A)
 return sorted(ins),sorted(out)
assert convert('aheadgM')==convert('dr5')
assert Path('dr5.buf.v').read_bytes()==Path('gr5.buf.v').read_bytes()
print('Matching state and I/O labels. Global and detailed netlists identical.')
