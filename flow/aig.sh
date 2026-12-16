#!/bin/bash
set -eu
cd build
lib=$FLOW_HOME/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib
for v in "$@"; do
 yosys -ql $v.aig.log -p "read_liberty -ignore_miss_func $lib; read_verilog $v.buf.v; hierarchy -top fft; flatten; opt_clean; techmap; opt_clean; aigmap; write_aiger -ascii -map $v.map $v.aag"
done
