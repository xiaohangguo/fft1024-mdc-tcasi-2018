set step dr5
source /reports/start.tcl
set_propagated_clock [all_clocks]
puts "All nets routed: [design_is_routed -verbose]"
check_placement -verbose
check_setup -verbose
report_design_area
report_wire_length -detailed_route -summary
exit
