#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
lib=${LIBERTY:-${FLOW_HOME:?set FLOW_HOME to ORFS flow directory}/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib}
test -r "$lib"
for v in "${@:-var}"; do
    core=core; top=$v
    case "$v" in uni|var) ;; ahead) core=ahead; top=var;; *) exit 2;; esac
    yosys -ql "build/$v.syn.log" -p "read_verilog -sv rtl/$core.sv rtl/$top.sv; synth -top fft -noabc; dfflibmap -liberty $lib; abc -liberty $lib; clean; stat -liberty $lib; flatten; clean; rename -enumerate; read_liberty -lib -ignore_miss_func $lib; check -assert; stat -liberty $lib; write_verilog -noattr -noexpr -simple-lhs build/$v.net.v"
done
