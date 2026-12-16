#!/usr/bin/env bash
# Diagnostic only. Top-level routing is checked separately by run.sh.
set -euo pipefail
export LC_ALL=C
mkdir cell_lvs
awk '/^COMPONENTS /{p=1;next}/^END COMPONENTS/{exit}p&&$1=="-"{print $3}' check.def | sort | uniq -c > cell_lvs/counts
test "$(wc -l <cell_lvs/counts)" = 339
test "$(awk '{s+=$1}END{print s}' cell_lvs/counts)" = 216114
echo "cell,placed,reference_mos,extracted_mos,status" > cell_lvs/results.csv
while read -r count name;do
 case "$name" in
   TAPX1_9TSVT) echo "$name,$count,,,TAP_UNCHECKED" >>cell_lvs/results.csv;continue;;
   *_9TSVT) vt=S;;
   *_9TLVT) vt=L;;
   *) exit 2;;
 esac
 out=cell_lvs/$name
 awk -v name="$name" '/^[.]SUBCKT /{p=($2==name)}p{print} /^[.]ENDS/{p=0}' "$vt.cdl" >"$out.cdl"
 test "$(grep -c '^[.]SUBCKT ' "$out.cdl")" = 1
 ref=$(grep -c '^M' "$out.cdl")
 status=ERROR
 if klayout -b -r ics55.lvs -rd input="$vt.gds" -rd topcell="$name" -rd schematic="$out.cdl" -rd report="$out.lvsdb" -rd target_netlist="$out.cir" -rd run_mode=deep >"$out.log" 2>&1 && test -s "$out.lvsdb" && test -s "$out.cir";then
   status=MISMATCH
   if grep -Fxq 'Congratulations! Netlists match.' "$out.log" && ! grep -q 'ERROR' "$out.log";then status=MATCH;fi
 fi
 ext=$(grep -c '^M' "$out.cir" || true)
 echo "$name,$count,$ref,$ext,$status" >>cell_lvs/results.csv
done <cell_lvs/counts
test "$(grep -c ',MATCH$' cell_lvs/results.csv)" = 338
