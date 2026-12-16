set step gr4
source /reports/start.tcl
replace_cell _203312_ DFFQX1_9TLVT
replace_cell _179664_ DFFQX1_9TSVT
global_connect
check_placement -verbose
write_db two.odb
exit
