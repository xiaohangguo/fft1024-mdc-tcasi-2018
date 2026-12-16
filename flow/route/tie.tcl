cd /reports
set v $::env(V)
read_lef tech.lef
read_lef svt.lef
read_liberty tt.lib
if {![file exists $v.tied.v]} {exit}
read_verilog $v.tied.v
link_design fft
read_sdc peak.sdc
initialize_floorplan -utilization 35 -aspect_ratio 1 -core_space 5 -site SC9T_site
set_max_fanout 32 [current_design]
repair_design -pre_placement
report_design_area
write_verilog $v.buf.v
check_setup -verbose
report_checks -path_delay max -digits 4
report_checks -path_delay min -digits 4
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns
exit
