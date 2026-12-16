cd /reports
read_lef tech.lef
read_lef svt.lef
read_lef lvt/lvt.lef
read_liberty tt.lib
read_liberty lvt/tt.lib
read_verilog aheadgM.buf.v
link_design fft
read_sdc stretch.sdc
initialize_floorplan -utilization 44 -aspect_ratio 1 -core_space 10 -site SC9T_site
make_tracks
source config.tcl
add_global_connection -net VDD -pin_pattern {^(VDD|VNW)$} -power
add_global_connection -net VSS -pin_pattern {^(VSS|VPW)$} -ground
global_connect
place_pins -hor_layers MET3 -ver_layers MET4
tapcell -distance 25 -tapcell_master TAPX1_9TSVT
global_connect
set_voltage_domain -name CORE -power VDD -ground VSS
define_pdn_grid -name grid -voltage_domains CORE -pins {MET5 T4M2}
add_pdn_stripe -grid grid -layer MET1 -width 0.30 -pitch 3.6 -offset 0 -followpins
add_pdn_stripe -grid grid -layer MET4 -width 0.60 -pitch 40 -offset 3.1 -spacing 1.40
add_pdn_stripe -grid grid -layer MET5 -width 1.2 -pitch 40 -offset 3.1 -spacing 2.8
add_pdn_stripe -grid grid -layer T4M2 -width 2.4 -pitch 80 -offset 6.5 -spacing 5.6
add_pdn_connect -grid grid -layers {MET1 MET4}
add_pdn_connect -grid grid -layers {MET4 MET5}
add_pdn_connect -grid grid -layers {MET5 T4M2}
pdngen -failed_via_report afailed_vias.rpt
report_design_area
write_db afloor.odb
write_def afloor.def
exit
