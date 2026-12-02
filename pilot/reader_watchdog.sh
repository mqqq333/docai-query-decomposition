#!/usr/bin/env bash
# Keep d_reader_api.py running until every row is done; after a quota/outage abort, wait and resume.
# Usage: bash reader_watchdog.sh PAGES_JSON ITEMS_JSONS OUT_JSONL THREADS LOG
P=$1; I=$2; O=$3; T=$4; L=$5
total=$(python -c "import json,sys;print(len(json.load(open(sys.argv[1],encoding='utf-8'))['rows']))" "$P")
for round in $(seq 1 40); do
  python d_reader_api.py "$P" "$I" "$O" auto/deepseek-v4.1-flash "$T" >> "$L" 2>&1
  done_n=$(grep -c . "$O")
  echo "[watchdog $(date '+%F %T')] round $round exit, rows $done_n / $total" >> "$L"
  [ "$done_n" -ge "$total" ] && { echo "[watchdog] ALL DONE" >> "$L"; exit 0; }
  # wait until the time the API names ("Try again after ...Z"), else 10 min, then probe again
  until_ts=$(grep -o 'Try again after [0-9T:-]*Z' "$L" | tail -1 | awk '{print $4}')
  w=600
  if [ -n "$until_ts" ]; then
    s=$(( $(date -d "$until_ts" +%s 2>/dev/null || echo 0) - $(date +%s) + 60 ))
    [ "$s" -gt 0 ] && w=$(( s < 18000 ? s : 18000 ))
  fi
  echo "[watchdog] waiting $w s" >> "$L"; sleep "$w"
done
echo "[watchdog] gave up after 40 rounds" >> "$L"; exit 1
