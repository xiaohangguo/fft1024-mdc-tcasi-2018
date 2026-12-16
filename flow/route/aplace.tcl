set step afloor
source /reports/start.tcl
global_placement -density 0.58 -timing_driven -routability_driven -overflow 0.11 -initial_place_max_iter 8
estimate_parasitics -placement
metrics agp
repair_design
estimate_parasitics -placement
repair_timing -setup -setup_margin 0.035 -repair_tns 30 -max_iterations 60 -max_passes 12 -skip_last_gasp
detailed_placement
check_placement -verbose
estimate_parasitics -placement
metrics aplace
exit
