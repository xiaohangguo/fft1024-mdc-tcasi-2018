read_db /inputs/dr5.odb
write_verilog -remove_cells {TAPX1_9TSVT} check.v
write_def check.def
write_cdl -include_fillers -masters {S.cdl L.cdl} top.cdl
