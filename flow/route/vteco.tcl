proc boost {pass margin count} {
 set fn $pass.paths
 report_checks -path_delay max -group_path_count $count -slack_max $margin -digits 5 > $fn
 set fd [open $fn r]
 set seen [dict create]
 set db [ord::get_db]
 set cnt 0
 while {[gets $fd line]>=0} {
  if {![regexp {\s(\S+)/\w+ \((\w+)_9TSVT\)} $line -> inst basename]} {continue}
  if {[dict exists $seen $inst]} {continue}
  dict set seen $inst 1
  if {[regexp {^(TIE|TAP|CKGT|CLKBUF|DEL)} $basename]} {continue}
  set new ${basename}_9TLVT
  set old ${basename}_9TSVT
  set a [$db findMaster $old]
  set b [$db findMaster $new]
  if {$a=="NULL" || $b=="NULL"} {continue}
  if {[$a getWidth]!=[$b getWidth] || [$a getHeight]!=[$b getHeight]} {continue}
  replace_cell $inst $new
  incr cnt
 }
 close $fd
 puts "Vt changes $pass $cnt"
 report_worst_slack -max -digits 5
 report_worst_slack -min -digits 5
 report_tns
}
