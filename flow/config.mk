export DESIGN_NAME = fft
export PLATFORM = nangate45
export SYNTH_NETLIST_FILES = $(FFT_ROOT)/build/var.buf.v
export SDC_FILE = $(FFT_ROOT)/flow/baseline.sdc
export CORE_UTILIZATION = 35
export PLACE_DENSITY_LB_ADDON = 0.15
export TNS_END_PERCENT = 10
export SYNTH_REPEATABLE_BUILD = 1
