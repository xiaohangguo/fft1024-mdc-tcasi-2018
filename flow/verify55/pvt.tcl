# The directory /inputs holds the original dr5 ODB, SPEF and timing constraints.
set k $::env(CASE)
set f $::env(MHZ)
set out [expr {$f==600 ? "pvt" : "low$f"}]
file mkdir $out
read_liberty S_$k.lib
read_liberty L_$k.lib
read_db /inputs/dr5.odb
source /inputs/config.tcl
set fd [open /inputs/p600.sdc r]
set sdc [read $fd]
close $fd
set dt [expr {1000.0/$f}]
if {![regsub {(-period )[0-9.]+} $sdc "\\1$dt" sdc]} {error "no clock period"}
set fd [open $out/$k.sdc w]
puts -nonewline $fd $sdc
close $fd
read_sdc $out/$k.sdc
set_propagated_clock [all_clocks]
read_spef /inputs/dr5.wire.spef
report_parasitic_annotation
check_setup -verbose > $out/$k.coverage
puts "$f MHz $k"
report_clock_min_period -include_port_paths
report_worst_slack -max -digits 6
report_worst_slack -min -digits 6
report_tns -digits 6
report_check_types -max_slew -max_capacitance -max_fanout -min_pulse_width -min_period -clock_gating_setup -clock_gating_hold -max_delay -min_delay -violators -digits 6 > $out/$k.viol
foreach sense {max min} {
 report_checks -path_delay $sense -format full_clock_expanded -digits 6 -group_path_count 3 > $out/$k.$sense
}
exit
