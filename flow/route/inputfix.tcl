# Preserve external clock path. Explicit delay before reconvergent logic.
set index 0
foreach port [get_ports {rst_n in_valid din*}] {
 set n [get_full_name $port]
 incr index
 set f [expr {$n=="rst_n" ? 2 : 3}]
 for {set i 1} {$i<=$f} {incr i} {
  set inst prepad${index}_$i
  set bc [expr {$i==1 ? "BUFX12_9TSVT" : "DEL4X2_9TSVT"}]
  insert_buffer -net $n -buffer_cell $bc -buffer_name $inst -net_name datadelay${index}_$i
  set_dont_touch [get_cells ${inst}*]
 }
}
puts "Padded $index data input ports"
unset_dont_touch [get_cells prepad*]
global_connect
detailed_placement
estimate_parasitics -placement
report_worst_slack -min -digits 5
report_worst_slack -max -digits 5
