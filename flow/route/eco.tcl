set step $::env(SRC)
set dest $::env(DST)
source /reports/start.tcl
source /reports/vteco.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -global_routing
report_worst_slack -max -digits 5
report_worst_slack -min -digits 5
boost $dest 0.12 14000
global_connect
check_placement -verbose
write_db $dest.odb
exit
