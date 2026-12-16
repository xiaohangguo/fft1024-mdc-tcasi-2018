import math,cmath,random,hashlib,json
N=1024
def rev(i): return int(f'{i:010b}'[::-1],2)
W=[cmath.exp(-2j*math.pi*k/N) for k in range(N)]
C=[(round(z.real*32768),round(z.imag*32768)) for z in W]
rng=random.Random(3291)
def tone(i):
 z=8192*(W[17*i%N]+W[257*i%N]).conjugate()
 return (round(z.real),round(z.imag))
frames=[[(8192*(i==j),0) for i in range(N)] for j in (0,1)]
t=list(map(tone,range(N)))
frames += [t,[(a,-b) for a,b in t]]
for j in range(16):
 frames.append([(rng.randrange(-32768,32768),rng.randrange(-32768,32768)) for _ in range(N)])
 if j==4:frames.append([(0,0)]*N)
 if j==10:frames.append([(32767 if i%2==0 else -32768,)*2 for i in range(N)])
def fft(x):
 if len(x)==1:return x
 a=fft(x[::2]);b=fft(x[1::2])
 return [a[k%len(a)]+W[k*N//len(x)]*b[k%len(b)] for k in range(len(x))]
def fixed(x,fs,ws):
 a=x.copy()
 for s in range(1,11):
  d=N>>s
  shift=fs[s-1]-fs[s]
  for base in range(0,N,2*d):
   for j in range(d):
    i=base+j
    r,h=a[i];u,v=a[i+d]
    if s%2==0 and base//(2*d)%2:u,v=v,-u
    for k,(p,q) in enumerate(((r+u,h+v),(r-u,h-v))):
     if s%2==0:
      e=(base//(2*d)%2+2*k)*j*N//(4*d)
      c,b=C[e]
      p,q=(p*c-q*b)>>(15+shift),(p*b+q*c)>>(15+shift)
     else:p,q=p>>shift,q>>shift
     assert all(-(1<<(ws[s]-1))<=z<(1<<(ws[s]-1)) for z in (p,q)),(s,p,q)
     a[i+k*d]=(p,q)
 return a
def hx(x,w):return format(x%2**w,'0%dx'%((w+3)//4))
with open('build/in.hex','w') as f:
 for frame in frames:
  for i in range(512):print(''.join(hx(z,16) for z in frame[i]+frame[i+512]),file=f)
print('input',hashlib.sha256(open('build/in.hex','rb').read()).hexdigest())
for name,fs,ws in [('var',[15,15,25,25,34,29,26,24,21,21,21],[16,17,29,30,40,36,34,33,32,33,34]),('uni',[15,14,12,11,10,9,8,7,6,5,4],[16]*11)]:
 sig=noise=0
 with open('build/'+name+'.hex','w') as f:
  for idx,x in enumerate(frames):
   y=fixed(x,fs,ws)
   for i in range(0,N,2):print(''.join(hx(z,36) for z in y[i]+y[i+1]),file=f)
   ref=fft([complex(*p) for p in x])
   out=[complex(*y[rev(k)])*2**(15-fs[-1]) for k in range(N)]
   err=[abs(u-v) for u,v in zip(ref,out)]
   if idx in (2,3):
    order=sorted(range(N),key=lambda k:-abs(out[k]))
    print(name,idx,order[:2],20*math.log10(abs(out[order[2]])/abs(out[order[0]])),max(err))
   if idx>=4 and idx not in (9,16):
    sig+=sum(abs(z)**2 for z in ref);noise+=sum(z*z for z in err)
 print(name,10*math.log10(sig/noise))

