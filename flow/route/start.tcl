cd /reports
read_liberty tt.lib
read_liberty lvt/tt.lib
read_db $step.odb
read_sdc stretch.sdc
source config.tcl
proc metrics {name} {
 report_design_area
 report_worst_slack -max -digits 5
 report_worst_slack -min -digits 5
 report_tns
 report_checks -path_delay max -digits 5 > $name.max
 report_checks -path_delay min -digits 5 > $name.min
 report_check_types -max_slew -max_capacitance -max_fanout -violators > $name.drv
 write_db $name.odb
 write_def $name.def
}
