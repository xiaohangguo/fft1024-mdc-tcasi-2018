"""Aggregate anonymous DEF component origins. Usage: python3 flow/density.py design.def"""
import sys,re,json
n=64
grid=[[0]*n for _ in range(n)]
with open(sys.argv[1]) as f:
    for row in f:
        if row.startswith("DIEAREA"):
            x0,y0,x1,y1=map(int,re.findall(r'-?\d+',row))
        if row.startswith("COMPONENTS "):
            count=int(row.split()[1])
            break
    for row in f:
        if row.startswith('END COMPONENTS'):break
        point=re.search(r'(?:FIXED|PLACED) \( (\d+) (\d+) \)',row)
        if point:
            x,y=map(int,point.groups())
            grid[n-1-(y-y0)*n//(y1-y0)][(x-x0)*n//(x1-x0)]+=1
assert sum(map(sum,grid))==count
print(json.dumps(grid))
