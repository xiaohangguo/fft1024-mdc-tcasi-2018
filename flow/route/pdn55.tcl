set step $::env(SRC)
set dest $::env(DST)
source /reports/start.tcl
foreach n {VDD VSS} {
 check_power_grid -net $n -error_file $dest.$n
}
exit
