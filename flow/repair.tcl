set v $::env(V)
set dir $::env(FLOW_HOME)/platforms/nangate45
read_lef $dir/lef/NangateOpenCellLibrary.tech.lef
read_lef $dir/lef/NangateOpenCellLibrary.macro.mod.lef
read_liberty $dir/lib/NangateOpenCellLibrary_typical.lib
read_verilog build/$v.net.v
link_design fft
read_sdc flow/baseline.sdc
initialize_floorplan -utilization 35 -aspect_ratio 1 -core_space 5 -site FreePDK45_38x28_10R_NP_162NW_34O
source $dir/setRC.tcl
set_max_fanout 32 [current_design]
repair_design -pre_placement
report_design_area
report_worst_slack -max
report_worst_slack -min
write_verilog build/$v.buf.v
exit
