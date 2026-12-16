from pathlib import Path
base=Path('udps.py').read_text().split('exec(s.replace')[0]
exec(base)
s=s.replace('.timed.v','.arc.v').replace('links={}', 'conditional={};condition="";mods={};links={}').replace("if l.startswith('(COND '):cond+=1","if l.startswith('(COND '):cond+=1;condition=l[6:]").replace('pair=parse(delay)','''pair=parse(delay)
  conditional.setdefault(name,[]).append((a,b,condition,pair))
  condition=""''')
s=s.replace("d=arcs.pop(n,{})","d=arcs.pop(n,{});rows=conditional.pop(n,[])")
s=s.replace("  body=models[c]",'''  body=models[c]
  if len(rows)>1 and len(p)>2:
   key=c,tuple((a,b,cond) for a,b,cond,_ in rows)
   if key not in mods:
    mod="arc"+str(len(mods))
    mods[key]=mod
    logic=[]
    for j,(a,b,cond,pair) in enumerate(rows):
     pre="if ("+cond+") " if cond else ""
     lo=j*32
     logic.append("  %s(%s => %s) = (0.001*T[%d:%d],0.001*T[%d:%d]);"%(pre,a,b,lo+15,lo,lo+31,lo+16))
    module=body.replace("module "+c+"(","module "+mod+" #(parameter [%d:0] T=0)("%(len(rows)*32-1))
    cellfile.write(module.replace("endmodule","specify\\n"+"\\n".join(logic)+"\\nendspecify\\nendmodule\\n"))
   vals=[round(t*1000) for _,_,_,pair in rows for t in pair]
   assert min(vals)>=0 and max(vals)<65536
   packed="".join("%04x"%x for x in reversed(vals))
   emit("%s #(%d'h%s) t%d("%(mods[key],16*len(vals),packed,seq)+",".join("."+a+"("+pin(a)+")" for a in p)+");")
   continue''')
import sys
cellfile=open(sys.argv[1]+'.cells.v','w')
cellfile.write(chr(96)+'timescale 1ns/1ps\n')
exec(s)
cellfile.close()
print('modules',len(mods))
