set -eu
for vt in S L;do
 name=DFFQX1_9T${vt}VT
 awk -v name="$name" '/^.SUBCKT /{p=($2==name)}p{print} /^.ENDS/{p=0}' "$vt.cdl" >"test$vt.cdl"
 klayout -b -r ics55.lvs -rd input="$vt.gds" -rd topcell="$name" -rd schematic="test$vt.cdl" -rd report="test$vt.lvsdb" -rd target_netlist="test$vt.cir" >"test$vt.lvs.log" 2>&1
 grep 'Netlists match' "test$vt.lvs.log"
done
klayout -b -r ics55.drc -rd input=S.gds -rd topcell=DFFQX1_9TSVT -rd report=test.lyrdb -rd density_edge=check -rd threads=1 >test.drc.log 2>&1
