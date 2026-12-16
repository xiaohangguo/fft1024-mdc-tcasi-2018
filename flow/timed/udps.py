from pathlib import Path
s=Path("delay.py").read_text()
p=s.index("  emit('reg zq")
q=s.index(" else:\n  body=models",p)
s=s[:p]+"""  emit('wire zq%d; qedge qff%d(zq%d, %s, %s); assign %s %s = zq%d;'%(seq,seq,seq,pin('D'),pin('CK'),delay('CK','Q'),pin('Q'),seq))
 elif c.startswith('CKGT'):
  emit('wire zg%d; qlatch lg%d(zg%d, %s | %s, %s); assign %s %s = zg%d & %s;'%(seq,seq,seq,pin('E'),pin('TE'),pin('CK'),delay('CK','Q'),pin('Q'),seq,pin('CK')))
"""+s[q:]
exec(s.replace('.timed.v','.udp.v'))
