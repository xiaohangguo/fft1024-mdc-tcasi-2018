create_clock -name clk -period 1.538 [get_ports clk]
set_input_delay 0.2 -clock clk [get_ports {rst_n in_valid din*}]
set_output_delay 0.2 -clock clk [all_outputs]
set_load 0.005 [all_outputs]
set_input_transition 0.05 [all_inputs]

