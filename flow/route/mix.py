import re,sys
from pathlib import Path
v=sys.argv[1]
cells=set(re.findall(r'\s(\S+?)/\w+ \(\w+_9TSVT\)',Path(v+'.detail').read_text()))
lib=set(re.findall(r'^MACRO (\w+)',Path('lvt/lvt.lef').read_text(),re.M))
n=0
def change(m):
 global n
 cell=m[1].replace('_9TSVT','_9TLVT')
 if m[2] in cells and cell in lib:
  n+=1
  return ' '+cell+' '+m[2]+' ('
 return m[0]
s=re.sub(r'^ (\w+_9TSVT) (\S+) \(',change,Path(v+'.buf.v').read_text(),flags=re.M)
print(len(cells),n)
assert n>0
Path(v+'M.buf.v').write_text(s)
