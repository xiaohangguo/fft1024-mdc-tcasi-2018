# Produce a flat gate design and a table of per-input conditional path delays.
from pathlib import Path
import json,sys
v=sys.argv[1]
src=Path('arcs.py').read_text().split('import sys\ncellfile=')[0]
exec(src)
s=s.replace('.arc.v','.link.v')
p=s.index('  if len(rows)>1')
q=s.index('  expr=dict',p)
s=s[:p]+'''  multi=len(rows)>1 and len(p)>2
  if multi:
   assert set(r[1] for r in rows)=={'Y'}
   assert set(p)-{'Y'}==set(r[0] for r in rows),(p,rows)
   paths.write(json.dumps([seq,rows])+'\\\\n')
   for a in p:
    if a!='Y':
     tag='apin%d%s'%(seq,a)
     emit('wire %s = %s;'%(tag,pin(a)))
     p[a]=tag
'''+s[q:]
s=s.replace("   emit('assign %s %s = %s;'%(delay(None,y),pin(y),value))","""   if multi:
    emit('wire %s aout%d = %s; assign %s = aout%d;'%(delay(None,y),seq,value,pin(y),seq))
   else:emit('assign %s %s = %s;'%(delay(None,y),pin(y),value))""")
paths=open(v+'.arcs','w')
exec(s)
paths.close()
