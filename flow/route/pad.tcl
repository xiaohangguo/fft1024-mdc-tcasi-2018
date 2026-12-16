set step $::env(SRC)
set dest $::env(DST)
source /reports/start.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -placement
report_worst_slack -max -digits 5
report_worst_slack -min -digits 5
repair_design -slew_margin 8 -cap_margin 8
detailed_placement
estimate_parasitics -placement
repair_timing -setup -setup_margin 0.03 -max_passes 12 -max_iterations 100 -repair_tns 25 -skip_last_gasp
detailed_placement
estimate_parasitics -placement
source /reports/inputfix.tcl
repair_timing -hold -allow_setup_violations -hold_margin 0.04 -max_buffer_percent 25 -max_iterations 1500
global_connect
detailed_placement
check_placement -verbose
estimate_parasitics -placement
metrics $dest
report_clock_skew -setup
report_clock_skew -hold
report_check_types -max_delay -min_delay -violators -digits 5 > $dest.viol
exit
