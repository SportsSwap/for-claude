#!/usr/bin/env bash
# Round 8: (re)start the gold + ASX 200 Dukascopy download (Dec 2012 - Dec 2025 only, never 2026) and, when it
# finishes, build the coverage report. Idempotent and resumable: files already in vendor_cache are never re-fetched.
#   bash scripts/research_bots/round8/fetch_gold_asx.sh [log dir]      # progress: tail <log dir>/r8_fetch.log
set -uo pipefail
cd "$(dirname "$0")/../../.."
S=${1:-/tmp/claude-0/s/721108676186/scratchpad}
mkdir -p "$S"
if pgrep -f "fetch_dukascopy.py --out vendor_input/dukascopy_r8" >/dev/null; then
  echo "download already running"
else
  [ -f "$S/r8_fetch.log" ] && mv "$S/r8_fetch.log" "$S/r8_fetch_$(date +%s).log"
  setsid nohup bash -c ".venv/bin/python -I scripts/fetch_dukascopy.py --out vendor_input/dukascopy_r8 \
    --cache vendor_cache/dukascopy --markets GOLD,ASX --start 2012-12-02 --end 2025-12-31 --min-interval 1.0 \
    --retry-wait 2 --streak 40 --cool-down 120 > $S/r8_fetch.log 2>&1; echo EXIT \$? >> $S/r8_fetch.log; \
    grep -q '^EXIT 0' $S/r8_fetch.log && .venv/bin/python -I scripts/research_bots/round8/r8_data_check.py \
    > $S/r8_check.log 2>&1" >/dev/null 2>&1 </dev/null &
  echo "download (re)started; log $S/r8_fetch.log"
fi
C=vendor_cache/dukascopy
echo "cached day files: gold $(ls $C/XAUUSD 2>/dev/null | wc -l), ASX $(ls $C/AUSIDXAUD 2>/dev/null | wc -l) (each needs ~4,080)"
