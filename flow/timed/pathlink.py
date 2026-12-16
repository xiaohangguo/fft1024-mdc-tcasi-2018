# Link per-pin SDF path delays using native Icarus VVP .modpath records.
import sys,re,json
from pathlib import Path
v=sys.argv[1]
net={}
tag=re.compile(r'(\S+) \.net "(a(?:in|pin|out)\w+)", 0 0, (\S+);')
for line in open(v+'.raw'):
 if m:=tag.match(line):net[m[2]]=(m[1],m[3])
 if '.scope module, "dut"' in line:scope=line.split()[0]
out={b:k for k,(a,b) in net.items() if k.startswith('aout')}
print('paths',len(out),'labels',len(net),flush=True)
f=open(v+'.paths.vvp','w')
for line in open(v+'.raw'):
 if ' .delay 1 ' in line and line.split()[0] in out:
  assert line.rstrip().endswith(line.split()[0]+'/d;')
  out.pop(line.split()[0])
 else:f.write(line)
assert not out
# VVP expects its source file table last. Buffer only the short trailer.
f.close()
with open(v+'.paths.vvp','rb+') as h:
 h.seek(max(0,h.seek(0,2)-4096)); pos=h.tell(); data=h.read(); off=data.index(b':file_names '); trailer=data[off:].decode(); h.truncate(pos+off)
f=open(v+'.paths.vvp','a')
f.write(' .scope '+scope+';\n')
idx=total=0
def gate(op,args):
 global idx
 idx+=1
 key='GC%d'%idx
 default='C4<1>' if op=='AND' else 'C4<0>'
 f.write(key+' .functor '+op+' 1, '+', '.join(args+[default]*(4-len(args)))+';\n')
 return key
def condexpr(c):
 if not c:return ''
 args=[]
 for text in c.split(' && '):
  a,b=text.split(" == 1'b")
  t=net[pre+a][1]
  if b=='0':
   if a not in inv:inv[a]=gate('NOT',[t])
   t=inv[a]
  else:assert b=='1'
  args.append(t)
 while len(args)>1:args=[gate('AND',args[:4])]+args[4:]
 return ' ? '+args[0]
for row in Path(v+'.arcs').read_text().replace('\\n','\n').splitlines():
 seq,arcs=json.loads(row)
 pre='apin'+str(seq);inv={}
 dest,label=net['aout'+str(seq)]
 parts=[]
 for a,b,c,pair in arcs:
  inp,driver=net[pre+a]
  r,s=[int(i*1000+0.5) for i in pair];m=min(r,s);x=max(r,s)
  # VVP twelve transition order 01 10 0z z1 1z z0 0x x1 1x x0 xz zx.
  times=','.join(map(str,[r,s,r,r,s,s,r,r,s,s,x,m]))
  parts.append('   '+driver+' ('+times+condexpr(c)+') '+inp)
  total+=1
 f.write(label+' .modpath 1 '+label+'/d '+dest+',\n'+',\n'.join(parts)+';\n')
f.write(trailer)
print('arcs',total,'logic',idx)
