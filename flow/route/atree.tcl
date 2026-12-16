set step aplace
source /reports/start.tcl
source /reports/vt.tcl
estimate_parasitics -placement
clock_tree_synthesis -buf_list {CLKBUFX8_9TSVT CLKBUFX12_9TSVT CLKBUFX16_9TSVT} -root_buf CLKBUFX16_9TSVT -distance_between_buffers 255 -sink_clustering_enable -sink_clustering_size 24 -sink_clustering_max_diameter 155 -repair_clock_nets
set_propagated_clock [all_clocks]
global_connect
detailed_placement
estimate_parasitics -placement
repair_design
detailed_placement
estimate_parasitics -placement
metrics atree
report_clock_skew -setup
boost aboost 0.085 9000
metrics avt
exit
