#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/regen/rtl
python3 sim/model.py | tee build/model.log
(cd build/regen && python3 ../../sim/generate.py)
for f in build/regen/rtl/*; do cmp "$f" "rtl/$(basename "$f")"; done
for mode in uni var ahead; do
    variant=$mode
    core=core
    latency=529
    if [[ $mode == ahead ]]; then variant=var; core=ahead; latency=577; fi
    iverilog -g2012 -s tb -DGOLD="\"build/$variant.hex\"" -DVCD="\"build/$mode.vcd\"" -DLAT="$latency" \
      -o "build/$mode.vvp" "rtl/$core.sv" "rtl/$variant.sv" sim/tb.sv
    vvp "build/$mode.vvp" > "build/$mode.log"
    echo "$mode $(grep '^PASS pairs=' "build/$mode.log")"
    grep -q '^PASS pairs=' "build/$mode.log"
done
python3 sim/occupancy.py | tee build/occupancy.log
