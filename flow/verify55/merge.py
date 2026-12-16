import klayout.db as k
import collections
from pathlib import Path
lib=k.Layout()
for p in ['S.gds','L.gds']:lib.read(p)
print('lib',lib.cells(),lib.dbu,flush=True)
tech=k.Technology()
tech.load('ics55.lyt')
opts=tech.load_layout_options
c=opts.lefdef_config
c.lef_files=['/inputs/N551P6M_ecos.lef','/inputs/ICsprout55_9TSVT_basic.lef','/inputs/lvt/lvt.lef']
c.map_file='/work/ics55.map'
c.produce_obstructions=False
c.produce_lef_labels=False
c.produce_lef_pins=False
c.produce_cell_outlines=False
c.produce_blockages=False
c.produce_labels=True
c.produce_pins=True
c.produce_net_names=False
c.produce_pin_names=False
opts.lefdef_config=c
ly=k.Layout()
ly.read('/inputs/dr5.def',opts)
top=ly.cell('fft')
assert top and lib.dbu==ly.dbu==.001
cnt=collections.Counter(i.cell.name for i in top.each_inst())
std={n:v for n,v in cnt.items() if '_9T' in n}
print('placed',sum(std.values()),'types',len(std),'others',[(n,cnt[n]) for n in cnt if n not in std][:12],flush=True)
assert sum(std.values())==216114
for name in std:
 cell=ly.cell(name)
 src=lib.cell(name)
 assert src and not src.is_empty(),name
 cell.clear()
 cell.copy_tree(src)
print('layers',[(str(ly.get_info(i)),top.shapes(i).size()) for i in ly.layer_indexes() if top.shapes(i).size()],flush=True)
assert all(not ly.cell(n).is_empty() for n in cnt)
print('bbox',top.bbox(),flush=True)
top.write('fft.gds')
