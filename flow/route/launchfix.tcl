set step $::env(SRC)
set dest $::env(DST)
source /reports/start.tcl
set_propagated_clock [all_clocks]
estimate_parasitics -global_routing
report_checks -path_delay max -group_path_count 2500 -slack_max 0.016 -digits 6 > $dest.paths
set fd [open $dest.paths r]
set seen [dict create]
set db [ord::get_db]
set cnt 0
while {[gets $fd line]>=0} {
 if {![regexp {^\s*([0-9.]+)\s+[0-9.]+\s+[v^] (\S+)/\w+ \((\w+)X(0P5|1|2)_9T[SL]VT\)} $line -> delay inst base power]} {continue}
 if {[dict exists $seen $inst] || $delay < 0.177 || ![regexp {^DFFQ$} $base]} {continue}
 set scale [dict get {0P5 2 1 2 2 4} $power]
 set cell ${base}X${scale}_9TLVT
 if {[$db findMaster $cell]=="NULL"} {continue}
 dict set seen $inst 1
 replace_cell $inst $cell
 incr cnt
}
close $fd
puts "Drive strength replacements $cnt"
replace_cell _113749_ XNOR4X0P5_9TLVT
global_connect
detailed_placement
check_placement -verbose
write_db $dest.odb
exit
