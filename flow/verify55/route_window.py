"""Export only top-level route geometry. Excludes all referenced library geometry."""
import klayout.db as k
import json,sys,hashlib
from pathlib import Path
gds=Path(sys.argv[1])
stages=json.loads(Path(sys.argv[2]).read_text())['stages']
point=max(stages,key=lambda p:p['increment_ps'])
x,y=[round(1000*v) for v in point['origin_um']]
ly=k.Layout()
ly.read(str(gds))
top=ly.top_cell()
assert top.name=='fft' and ly.dbu==0.001
clip=k.Box(x-12000,y-12000,x+12000,y+12000)
layers={}
for num,tag in [(81,'MET1'),(82,'MET2'),(83,'MET3'),(84,'MET4'),(85,'MET5'),(103,'T4M2')]:
    shapes=top.shapes(ly.find_layer(num,1))
    rects=[]
    for shape in shapes.each_overlapping(clip):
        if shape.is_text():continue
        if not (shape.is_box() or shape.is_polygon() or shape.is_path()):raise ValueError(str(shape))
        poly=shape.polygon
        if poly.area()!=shape.bbox().area():raise ValueError('non-rectangular route')
        b=shape.bbox() & clip
        if b.area()>0:rects.append([b.left-clip.left,b.bottom-clip.bottom,b.width(),b.height()])
    layers[tag]=sorted(rects)
print(json.dumps(dict(gds_sha256=hashlib.sha256(gds.read_bytes()).hexdigest(),
    center_nm=[x,y],width_nm=clip.width(),layers=layers),separators=(',',':')))
