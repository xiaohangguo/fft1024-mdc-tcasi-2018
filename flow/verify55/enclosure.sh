#!/usr/bin/env bash
# Optional independent diagnostics. Keep the full DRC run in run.sh.
set -euo pipefail
export QT_QPA_PLATFORM=offscreen
sha256sum --quiet -c evidence.sha256
for tag in ordinary heavy;do
  base=enc_$tag
  test ! -e "$base.lyrdb"
  filter='^(CT_EN_1|CT_EN_2a|CT_EN_2b|CT_EN_3a_3b_3c|CT_EN_4d|V4_EN_2a_2b_2c|V4_EN_5a_5b|T4V2_EN_2_EN_3|T4V2_EN_5_EN_6|RV_EN_1_2|RV_EN_3_4)$'
  if [[ $tag == heavy ]];then filter='^(CT_EN_4a_4b_4c)$';fi
  klayout -b -r ics55.drc -rd input=fft.gds -rd topcell=fft -rd report="$base.lyrdb" -rd threads=2 -rd density_edge=check -rd "select=$filter" -rd sv_verbose_flag=1 -rd log="/work/$base.progress" >"$base.log" 2>&1
  sha256sum --quiet -c evidence.sha256
done
python3 enclosure.py >enclosure.json
