from pathlib import Path
import re,collections
s=Path('ahead.net.v').read_text()
assert not re.search(r'^  \\\$',s,re.M)
rx=re.compile(r'  EDFFQX1_9TSVT (\S+) \(\s*\.CK\(clk\),\s*\.D\((.*?)\),\s*\.E\((.*?)\),\s*\.Q\((.*?)\)\s*\);')
rows=rx.findall(s); count=collections.Counter(e for _,_,e,_ in rows)
assert len(rows)==s.count('  EDFFQX1_9TSVT ')
seq=collections.Counter()
def split(e):
 seq[e]+=1
 return (e,(seq[e]-1)//64)
chunks=collections.Counter(split(e) for _,_,e,_ in rows if count[e]>=16)
seq.clear()
g={e:'memclk'+str(i) for i,(e,n) in enumerate(chunks.items())}
def subst(m):
 name,d,e,q=m.groups()
 if count[e]<16:return m[0]
 return f'  DFFQX1_9TSVT {name} (.CK({g[split(e)]}),.D({d}),.Q({q}));'
o=rx.sub(subst,s)
pos=o.index(';')+1
gates=''.join(f"\n wire {w}; CKGTX2_9TSVT g{w} (.CK(clk),.E({e}),.TE(1'h0),.Q({w}));" for (e,i),w in g.items())
Path('aheadg.net.v').write_text(o[:pos]+gates+o[pos:])
print('enables',len(count),'ICG',len(g),'gated FF',sum(chunks.values()),'max fanout',max(chunks.values()))

