set step $::env(SRC)
set dest $::env(DST)
source /reports/start.tcl
set_propagated_clock [all_clocks]
unset_dont_touch [get_cells prepad*]
global_connect
check_placement -verbose
global_route -congestion_iterations 35 -congestion_report_file $dest.congestion -guide_file $dest.guide -verbose
estimate_parasitics -global_routing
metrics $dest
report_clock_skew -setup
report_clock_skew -hold
report_check_types -max_delay -min_delay -violators -digits 5 > $dest.viol
write_verilog -remove_cells {TAPX1_9TSVT} $dest.buf.v
exit
