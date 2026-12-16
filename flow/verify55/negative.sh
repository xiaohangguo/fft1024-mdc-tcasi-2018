set -eu
sed -E '0,/ W=[0-9.e+-]+/s// W=9999e-9/' testS.cdl >negative.cdl
test "$(diff testS.cdl negative.cdl |grep -c '^> ')" = 1
klayout -b -r ics55.lvs -rd input=S.gds -rd topcell=DFFQX1_9TSVT -rd schematic=negative.cdl -rd report=negative.lvsdb -rd target_netlist=negative.cir >negative.log 2>&1
grep -F "Netlists don't match" negative.log
