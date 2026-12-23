#!/usr/bin/env bash
# Parallel ranged download of oc client — resumes partial parts on re-run
set -u
cd ~/ocp-lab || exit 1
mkdir -p parts
total=44693228
chunk=7448872
for i in 0 1 2 3 4 5; do
  s=$((i*chunk))
  e=$((s+chunk-1))
  [ $i -eq 5 ] && e=$((total-1))
  f="parts/p$i"
  want=$((e-s+1))
  have=0
  [ -f "$f" ] && have=$(stat -c%s "$f")
  if [ "$have" -lt "$want" ]; then
    ( curl -sk --connect-timeout 8 -r $((s+have))-$e -o - >> "$f" ) &
  fi
done
wait
done_all=1
for i in 0 1 2 3 4 5; do
  s=$((i*chunk)); e=$((s+chunk-1)); [ $i -eq 5 ] && e=$((total-1))
  want=$((e-s+1)); have=$(stat -c%s "parts/p$i" 2>/dev/null || echo 0)
  echo "part$i: $have / $want"
  [ "$have" -lt "$want" ] && done_all=0
done
[ $done_all -eq 1 ] && echo ALL_PARTS_COMPLETE
