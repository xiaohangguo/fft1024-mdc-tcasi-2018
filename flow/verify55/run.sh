#!/usr/bin/env bash
# Run from a new work directory containing these scripts. See docs/verification.md.
set -euo pipefail
export QT_QPA_PLATFORM=offscreen
py=${KLAYOUT_PYTHON:-python3}
test -s /inputs/dr5.odb
test -s /inputs/dr5.def
test -s /inputs/dr5.buf.v
test "$PWD" = /work
python3 inputs.py
for f in N551P6M_ecos.lef ICsprout55_9TSVT_basic.lef lvt/lvt.lef; do cmp "$f" "/inputs/$f"; done
for f in fft.cdl fft.gds fft.lvsdb fft.lyrdb; do test ! -e "$f"; done
bash cells.sh
python3 test_markers.py
bash negative.sh
openroad -threads 2 -no_init -exit export.tcl >export.log 2>&1
cmp check.v /inputs/dr5.buf.v
cmp check.def /inputs/dr5.def
cat S.cdl L.cdl top.cdl >fft.cdl
python3 compare_cdl.py >compare_cdl.json
"$py" merge.py >merge.log
"$py" audit_gds.py >geometry.log
sha256sum fft.gds fft.cdl top.cdl /inputs/dr5.{def,buf.v,odb} ics55.{drc,lvs,map,lyt} {S,L}.{cdl,gds} >evidence.sha256
status=0
if klayout -b -r ics55.lvs -rd input=fft.gds -rd topcell=fft -rd schematic=fft.cdl -rd report=fft.lvsdb -rd target_netlist=fft.extracted.cir -rd run_mode=deep >lvs.log 2>&1 &&
   grep -Fq 'Congratulations! Netlists match.' lvs.log && test -s fft.lvsdb && test -s fft.extracted.cir &&
   python3 audit_lvs.py >digital-lvs.json; then
    echo 'Digital LVS matched'
else
    echo 'Review lvs.log'
    status=1
fi
sha256sum -c evidence.sha256
if klayout -b -r ics55.drc -rd input=fft.gds -rd topcell=fft -rd report=fft.lyrdb -rd threads=2 -rd density_edge=check -rd log=/work/drc.progress >drc.log 2>&1 &&
   python3 markers.py fft.lyrdb drc.progress fft >markers.json; then
    echo 'No markers in this run. Check rule scope separately.'
else
    echo 'Review drc.log, drc.progress and markers.json'
    status=1
fi
sha256sum -c evidence.sha256
exit "$status"
