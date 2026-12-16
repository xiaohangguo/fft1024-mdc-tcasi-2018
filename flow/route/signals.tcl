proc assess {tag} {
 check_setup -verbose > $tag.checks
 report_design_area
 report_clock_min_period -include_port_paths
 report_worst_slack -max -digits 6
 report_worst_slack -min -digits 6
 report_tns
 report_clock_skew -setup
 report_clock_skew -hold
 report_check_types -max_slew -max_capacitance -max_fanout -min_pulse_width -min_period -clock_gating_setup -clock_gating_hold -max_delay -min_delay -violators -digits 6 > $tag.viol
 foreach sense {max min} {
  report_checks -path_delay $sense -format full_clock_expanded -digits 6 -group_path_count 10 > $tag.$sense
 }
}
proc power55 {v} {
 foreach mode {steady batch} {
  puts "WINDOW $mode"
  source $v.$mode.tcl
  report_activity_annotation
  report_power -digits 7
 }
}
