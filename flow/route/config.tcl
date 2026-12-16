set_wire_rc -signal -layer MET3
set_wire_rc -clock -layer MET4
set_routing_layers -signal MET2-T4M2 -clock MET3-T4M2
set_global_routing_layer_adjustment MET2-MET5 0.20
set_global_routing_layer_adjustment T4M2 0.30
set_max_fanout 32 [current_design]
