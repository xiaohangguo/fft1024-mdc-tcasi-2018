import re
for v in ('var','uni'):
 ids={}; windows={}
 for line in open('build/'+v+'.vcd'):
  if line.startswith('$var'):
   _,_,w,i,n,*_=line.split()
   if re.fullmatch('[bv][0-9]+',n) and w=='1':ids[i]=n
  elif line.startswith('#'):now=int(line[1:])
  elif line[0] in '01' and line[1:].strip() in ids:
   name=ids[line[1:].strip()]
   if line[0]=='1' or name in windows: windows.setdefault(name,[]).append(now)
 peak=[]
 for s in range(1,10):
  a,b=windows['b'+str(s)]
  c,d=windows['v'+str(s+1)]
  assert b-a==d-c==11264*10000
  # Compare transactions entering and leaving at the same sampling edge.
  pending=(c-a)//10000
  peak.append(2*(pending-1))
  assert peak[-1]==1024>>s
 print(v,'memory-only complex samples',peak,sum(peak),'incl output registers',sum(peak)+18)
