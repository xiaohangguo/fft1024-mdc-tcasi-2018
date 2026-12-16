cd /reports
set step $::env(SRC)
set key $::env(DST)
set mode $::env(MODE)
read_liberty tt.lib
read_liberty lvt/tt.lib
read_db $step.odb
source config.tcl
source signals.tcl
set hz $::env(MHZ)
set period [expr {1000.0/$hz}]
set fd [open stretch.sdc r]
set constraints [string map [list 1.5384615 $period] [read $fd]]
close $fd
set op [open $key.sdc w]
puts $op $constraints
close $op
read_sdc $key.sdc
set_propagated_clock [all_clocks]
if {$mode=="placement"} {
 estimate_parasitics -placement
} elseif {$mode=="global"} {
 estimate_parasitics -global_routing -spef_file $key.spef
} else {
 read_spef $mode
}
report_parasitic_annotation
report_parasitic_annotation -report_unannotated > $key.annotation
puts "Point $step $hz MHz $mode"
assess $key
if {[info exists ::env(ACT)]} {
 write_sdf -include_typ -digits 6 $key.sdf
 write_verilog -remove_cells {TAPX1_9TSVT} $key.buf.v
 power55 $::env(ACT)
}
exit
