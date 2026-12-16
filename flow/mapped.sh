#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
g++ -std=c++20 -O3 flow/replay.cpp -o build/replay
for v in var uni; do
    export V="$v"
    openroad -threads 2 -no_init -exit flow/repair.tcl > "build/$v.buf.log"
    bash flow/aig.sh "$v"
    (cd build && ./replay "$v") | tee "build/$v.replay.log"
    openroad -threads 2 -no_init -exit flow/power.tcl > "build/$v.power.log"
    grep -E 'worst slack|^Total ' "build/$v.power.log"
done
