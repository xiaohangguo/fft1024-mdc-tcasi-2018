read_lef $::env(FLOW_HOME)/platforms/nangate45/lef/NangateOpenCellLibrary.tech.lef
read_lef $::env(FLOW_HOME)/platforms/nangate45/lef/NangateOpenCellLibrary.macro.mod.lef
set v $::env(V)
read_liberty $::env(FLOW_HOME)/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib
read_verilog build/$v.buf.v
link_design fft
read_sdc flow/baseline.sdc
check_setup -verbose
report_checks -path_delay max -digits 4
report_checks -path_delay min -digits 4
report_worst_slack -max -digits 4
report_worst_slack -min -digits 4
report_tns
foreach mode {steady batch} {
 puts "WINDOW $mode"
 source build/$v.$mode.tcl
 report_activity_annotation
 report_power -digits 7
}
exit
