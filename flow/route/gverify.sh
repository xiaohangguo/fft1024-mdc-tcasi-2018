#!/bin/bash
set -eu
cd /reports
v=$1
lat=$2
yosys -ql "$v.aig.log" -p "read_liberty -ignore_miss_func tt.lib; read_liberty -ignore_miss_func lvt/tt.lib; read_verilog $v.sync.v; hierarchy -top fft; flatten; opt_clean; techmap; dffunmap; opt_clean; aigmap; write_aiger -ascii -map $v.map $v.aag"
g++ -std=c++20 -O3 replay.cpp -o "$v.check"
./$v.check "$v" "$lat" >"$v.check.log"

