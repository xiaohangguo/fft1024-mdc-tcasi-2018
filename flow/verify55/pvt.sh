#!/usr/bin/env bash
set -euo pipefail
export MHZ CASE
for MHZ in 600 250 225; do
    out=low$MHZ
    if [[ $MHZ == 600 ]]; then out=pvt; fi
    mkdir -p "$out"
    for CASE in tt_1p0_25c tt_1p0_85c ss_0p9_m40c ss_0p9_85c ss_0p9_125c ff_1p1_m40c ff_1p1_85c ff_1p1_125c; do
        if [[ $MHZ == 250 && $CASE != ss_* ]];then continue;fi
        if [[ $MHZ == 225 && $CASE != ss_0p9_m40c ]];then continue;fi
        openroad -threads 1 -no_init -exit pvt.tcl >"$out/$CASE.log" 2>&1
    done
done
python3 summarize_pvt.py > corners.json
