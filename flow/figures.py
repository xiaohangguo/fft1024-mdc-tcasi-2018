"""Generate publication diagrams from checked-in results. Python 3, no graphics stack."""
from pathlib import Path
import json, math
root=Path(__file__).resolve().parents[1]
out=root/'figures'
out.mkdir(exist_ok=True)
def data(name):return json.loads((root/'results'/(name+'.json')).read_text())
ink='#112641';muted='#506983';blue='#245ade';green='#007e73';red='#c84623';line='#cfdeea';light='#eff5fa';white='#ffffff'
def start(h,bg=white):
 global g
 g=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}" font-family="DejaVu Sans,Arial,sans-serif"><rect width="1200" height="{h}" fill="{bg}" rx="18"/>']
def text(x,y,t,s=18,c=ink,w=400,a='start'):
 g.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{s}" font-weight="{w}" text-anchor="{a}">{t}</text>')
def box(x,y,w,h,c=light,r=8):
 g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def path(d,c,width=2):
 g.append(f'<path d="{d}" stroke="{c}" fill="none" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
def end(name):
 (out/(name+'.svg')).write_text('\n'.join(g+['</svg>'])+'\n')
def header(id,title,sub):
 text(42,43,id,16,blue,700);text(42,89,title,34,ink,700);text(42,122,sub,18,muted)
start(315,'#0a2039')
for j in range(19):
 d=' '.join(('M' if i==0 else 'L')+f'{650+i*6} {round(157+(47+j*2)*math.sin(i/13+j/7)+3.6*(j-9),1)}' for i in range(93))
 path(d,['#245ade','#2e84ec','#46d9bc'][j//7],1.6)
text(46,55,'TCAS-I   /   2018     •     3291',18,'#62e4ca',700)
text(42,145,'FFT 1024',83,white,700)
text(46,192,'Dual-lane radix-2² streaming processor',25,'#d2e6fe',500)
text(46,267,'SYSTEMVERILOG     /     FIXED POINT     /     MDC',17,'#8bbdfc',700)
end('cover')
start(580)
header('01    /    MICROARCHITECTURE','Five radix-2² groups, two samples per cycle','Optimized datapath   •   10 butterfly stages   /   9 commutators   /   4 twiddle ROMs')
for i in range(5):
 x=42+i*225
 box(x,155,210,204,light,12)
 text(x+14,186,f'GROUP  0{i+1}',16,muted,700)
 for j,label in enumerate(['BF I','MDC','BF II']):
  xx=x+12+64*j
  box(xx,211,57,63,green if j==1 else blue,6)
  text(xx+28,248,label,15,white,700,'middle')
  if j!=2:
   for off in [233,252]:path(f'M{xx+57} {off}h7',ink,2)
 text(x+13,305,f'S{2*i+1}    /    S{2*i+2}',17,ink,700)
 text(x+13,335,('ROM   '+str(512//(4**i))+' × 72 b') if i<4 else 'Final add / sub',17,muted)
 if i<4:
  for y in (233,252):path(f'M{x+197} {y}h40m-5 -4l5 4 -5 4',ink,1.8)
  box(x+207,215,20,54,green,4)
text(43,401,'Pair distance  /  complex samples',17,ink,700)
for i in range(10):
 x=42+i*112
 box(x,423,101,62,'#e4edff' if i%2==0 else '#d9f4ef')
 text(x+50,462,1024>>(i+1),23,blue if not i%2 else green,700,'middle')
text(42,538,'Input   (t, t + 512)',19,ink,700)
text(392,538,'First output   +577 cycles',19,ink,700)
text(787,538,'Output   rev₁₀(2t), rev₁₀(2t + 1)',18,ink,700)
end('architecture')
t=data('timing')
start(555)
header('02    /    EXTRACTED TIMING','Setup margin at the edge of the sweep','Detailed route   •   55 nm typical   /   1.0 V   /   25 °C   /   custom wire RC')
zero=372
for v in [-50,0,50,100,150]:
 y=zero-v*1.35
 path(f'M100 {y}H1150',ink if v==0 else line,1.5)
 text(85,y+5,str(v),16,muted,400,'end')
text(43,153,'ps',15,muted)
for i,k in enumerate(['p600','p650','p1538','p660','p600stress','stress625','p650stress']):
 x=177+150*i;row=t[k];s=row['setup_ns']*1000
 c=red if s<0 else blue if i<4 else green
 y=zero-s*1.35
 box(x-39,min(y,zero),78,abs(y-zero),c,3)
 text(x,y+(-11 if s>0 else 22),f'{s:+.2f}',17,c,700,'middle')
 text(x,494,f"{row['MHz']:.3f}".rstrip('0').rstrip('.')+' MHz',16,ink,700,'middle')
path('M700 155V508',line,1.5)
text(396,534,'NOMINAL RC',16,blue,700,'middle')
text(922,534,'WIRE R AND C  × 1.15',16,green,700,'middle')
end('timing')
start(657)
header('03    /    PHYSICAL DESIGN','Where the instances landed','Detailed route   •   component origins per bin   /   64 × 64   /   1,415.79 µm per side')
grid=data('density')
colors=['#0b2241','#143f74','#185c9e','#1684b2','#19a7ac','#67d5b0','#bbefb5','#ffe27e']
paths=['']*8
for i,row in enumerate(grid):
 for j,n in enumerate(row):
  paths[min(n//15,7)]+=f'M{48+7*j} {161+7*i}h7v7h-7Z'
for c,d in zip(colors,paths):g.append(f'<path d="{d}" fill="{c}"/>')
for i,c in enumerate(colors):box(560+i*65,193,65,18,c,0)
text(560,178,'COMPONENTS PER BIN',16,muted,700)
for i in range(8):text(560+i*65,235,str(i*15)+('+' if i==7 else ''),15,muted)
for i,(label,val) in enumerate([('Placed + fixed components',f'{sum(map(sum,grid)):,}'),('Block boundary','2.0045 mm²'),('Core area','1.9443 mm²'),('Instance area','0.9835 mm²'),('Clock-gating cells','4,327')]):
 y=302+i*57
 text(560,y,label,19,muted);text(1124,y,val,22,ink,700,'end');path(f'M560 {y+17}h565',line,1)
text(560,602,'Counts include taps. Color encodes count, not cell area.',16,muted)
end('density')
start(422)
header('04    /    STREAMING SCHEDULE','Latency and frame interval are different','Optimized RTL   •   consecutive 512-cycle frames   /   first two of 22 frames')
for i,label in enumerate(['Input','Output']):
 y=180+103*i
 text(41,y+34,label,19,ink,700)
 for j in range(2):
  a=577*i+512*j;x=175+a*.59
  box(x,y,512*.59-2,58,blue if j==0 else green,6)
  text(x+150,y+36,f'Frame {j}    /    {a}–{a+511}',18,white,700,'middle')
path('M175 251v14h340.43v-14',muted,1.8)
text(345,292,'577 cycles',17,muted,700,'middle')
text(42,390,'Last input   11,263',18,muted,600)
text(435,390,'Last output   11,840',18,muted,600)
text(853,390,'Batch   11,841 cycles',18,muted,600)
end('schedule')

start(493)
header('05    /    NUMERICAL DESIGN','Precision costs silicon','Same 22-frame input   /   SQNR on 16 random frames   /   Nangate45 at 100 MHz')
b=data('baseline')['Nangate45']
for i,(key,scale,unit,title) in enumerate([('sqnr_dB',100,'dB','Signal quality'),('area_um2',600000,'mm²','Mapped area'),('steady_mW',80,'mW','Estimated power')]):
 x=44+375*i
 text(x,190,title,22,ink,700)
 for j,k in enumerate(['uni','var']):
  n=b[k][key];c=[blue,green][j];y=238+98*j
  text(x,y,['Fixed 16-bit','Variable width'][j],17,muted)
  text(x+323,y,f'{n/1e6:.3f} {unit}' if i==1 else f'{n:.2f} {unit}',17,c,700,'end')
  box(x,y+16,325,21,light,4);box(x,y+16,325*n/scale,21,c,4)
text(44,449,'Same input rate   /   +42.04 dB SQNR   /   +55.7% area   /   +58.4% estimated power',20,ink,700)
end('precision')
cp=data('critical')
st=cp['stages']
assert len(st)==15 and st[0]['pin']=='CK' and st[-1]['pin']=='D'
start(760)
header('06    /    CRITICAL PATH','A short endpoint span hides a long detour','Worst setup path   /   1.538 ns period   /   nominal wire RC   /   55 nm typical')
seq=st[1:]
def xy(stage):
 x,y=stage['origin_um']
 return (round(92+(x-455)*3.43,2),round(337-(y-163)*5.75,2))
def dot(x,y,r,c):
 g.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="#ffffff" stroke-width="2"/>')
box(42,155,1116,217,light,12)
for j in range(6):
 x=92+(460+56*j-455)*3.43
 path(f'M{x} 184V337',line,1)
 text(x,358,460+56*j,14,muted,400,'middle')
text(1111,358,'µm',14,muted)
for a,b in zip(seq,seq[1:]):
 x,y=xy(a);u,v=xy(b)
 path(f'M{x} {y}L{u} {v}',blue if u>x else green,3)
for s in seq:
 x,y=xy(s);dot(x,y,5,ink)
for j,t in [(0,'Q'),(13,'D')]:
 x,y=xy(seq[j]);dot(x,y,7,red);text(x-4,y-15,t,18,red,700,'middle')
text(604,243,'279.2 µm east   →',17,blue,700,'middle')
text(603,185,'←   201.4 µm west',17,green,700,'middle')
text(45,407,'DEF origins joined in logic order. Horizontal scale in µm. Vertical scale exaggerated.',17,muted)
text(45,462,'Incremental delay by timing point  /  ps',21,ink,700)
for j,s in enumerate(seq):
 x=83+79.5*j
 h=s['increment_ps']*.65
 box(x-24,651-h,48,h,red if s['increment_ps']>200 else blue if s['cell']!='BUF' else green,3)
 text(x,641-h,f"{s['increment_ps']:.1f}" if h>1 else '<0.1'.replace('<','&lt;'),15,ink,600,'middle')
 text(x,677,s['cell'] if j not in (0,13) else s['pin'],14,muted,600,'middle')
path('M42 651H1158',line,1)
text(45,727,'Arrival   2,295.954 ps',19,ink,700)
text(446,727,'Required   2,311.228 ps',19,ink,700)
text(881,727,'Slack   +15.274 ps',19,green,700)
end('critical')
rows=[r for r in data('corners')['corners'] if r['MHz']==600]
assert len(rows)==8
start(702)
header('07    /    CELL LIBRARY SWEEP','600 MHz passes five of eight tested corners','Same routed design and nominal wire RC   /   time in ps   /   all points use propagated clocks')
for x,caption in [(43,'CELL CORNER'),(337,'SETUP SLACK'),(851,'HOLD'),(977,'SLEW'),(1083,'CAP')]:text(x,180,caption,16,muted,700)
for j,a in enumerate(rows):
 y=226+j*54
 if j%2==0:box(33,y-30,1132,49,light,5)
 text(44,y,f"{a['process']}    {a['V']:.1f} V    {a['degC']:>3} °C",18,ink,600)
 s=a['setup_ps']
 x=650+.129*s
 c=green if s>=0 else red
 box(min(650,x),y-17,abs(650-x),18,c,3)
 text(x+(9 if s>=0 else -9),y,f'{s:+.1f}',16,c,700,'start' if s>=0 else 'end')
 text(923,y,f"{a['hold_ps']:+.1f}",18,ink,600,'end')
 for endx,tag in [(1034,'slew_violations'),(1125,'cap_violations')]:
  count=a[tag]
  text(endx,y,count,18,red if count else muted,600,'end')
path('M650 193V625',ink,1)
text(43,666,'Slew and capacitance columns count reported violations. SS = slow, TT = typical, FF = fast.',18,muted)
end('corners')

w=data('window')
sta=max(data('critical')['stages'],key=lambda p:p['increment_ps'])
assert w['gds_sha256']==data('digital-lvs')['sha256']['fft.gds']
assert [round(1000*t) for t in sta['origin_um']]==w['center_nm']
assert w['width_nm']==24000
start(805)
header('08    /    ROUTED GEOMETRY','Inside the worst setup path','24 × 24 µm window   /   top-level metal from the LVS input GDS   /   all nets in view')
box(42,155,600,600,'#0a2039',0)
for j in range(1,12):
 pos=50*j
 path(f'M{42+pos} 155v600M42 {155+pos}h600','#1b3651',1)
colors=['#99acc7','#4798ff','#4fe4c4','#ffb25c','#ef87ba','#b59dff']
for i,(key,rects) in enumerate(w['layers'].items()):
 col=colors[i]
 cmds=[]
 for x,y,width,height in rects:
  assert x>=0 and y>=0 and x+width<=24000 and y+height<=24000
  cmds.append(f'M{x} {y}h{width}v{height}h{-width}Z')
 if rects:g.append(f'<path d="{"".join(cmds)}" fill="{col}" fill-opacity=".79" transform="translate(42 755) scale(.025 -.025)"/>')
 y=411+i*37
 box(698,y-13,19,14,col,3)
 text(734,y,key,17,ink,700)
 text(1129,y,len(rects),18,ink,600,'end')
path('M329 455h26M342 442v26',ink,6)
path('M329 455h26M342 442v26',white,2.7)
text(698,187,'CROSSHAIR   /   PLACEMENT ORIGIN',16,blue,700)
text(698,240,sta['cell']+' / '+sta['pin'],36,ink,700)
text(698,278,'x = %.1f µm     y = %.1f µm'%tuple(sta['origin_um']),21,muted)
text(698,317,f"{sta['increment_ps']:.3f} ps   ·   largest STA increment",20,green,700)
path('M698 343H1130',line)
text(698,373,'LAYER',15,muted,700);text(1129,373,'CLIPPED SHAPES',15,muted,700,'end')
path('M698 620H1130',line)
text(698,663,'The crosshair marks the cell origin.',18,ink,600)
text(698,697,'Colors identify metal layers. Vias and',17,muted)
text(698,723,'cell interiors are omitted. Timing arcs',17,muted)
text(698,749,'are shown in the separate path plot.',17,muted)
path('M42 774v8M42 778H167M167 774v8',ink,2)
text(180,784,'5 µm',16,ink,600)
end('routing')

