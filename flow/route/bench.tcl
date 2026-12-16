cd /reports
set v $::env(V)
read_lef tech.lef
read_lef svt.lef
read_liberty tt.lib
if {[info exists ::env(MIX)]} {
 read_lef lvt/lvt.lef
 read_liberty lvt/tt.lib
}
read_verilog $v.buf.v
link_design fft
read_sdc $::env(SDC)
check_setup -verbose
report_design_area
report_checks -path_delay max -digits 4
report_checks -path_delay min -digits 4
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns
foreach mode {steady batch} {
 puts "WINDOW $mode"
 source $v.$mode.tcl
 report_activity_annotation
 report_power -digits 7
}
exit
