set step $::env(SRC)
set dest $::env(DST)
source /reports/start.tcl
set_propagated_clock [all_clocks]
detailed_route -output_drc $dest.drc -output_guide_coverage $dest.coverage -drc_report_iter_step 5 -droute_end_iter 48 -verbose 1
write_db $dest.odb
write_def $dest.def
write_verilog -remove_cells {TAPX1_9TSVT} $dest.buf.v
check_placement -verbose
check_antennas -report_file $dest.ant
exit
