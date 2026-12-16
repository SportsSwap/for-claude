#!/bin/bash
# R4-C: download Binance spot 1h klines (public data.binance.vision zips) for the declared 8 coins.
# Monthly zips up to 2026-10, daily zips 2026-11-01..06 (nothing after 2026-11-06). 404 = month not listed yet.
OUT=${1:-/home/user/for-claude/pa_lab/vendor_cache/binance/raw}
mkdir -p "$OUT"
for S in BTCUSDT ETHUSDT BNBUSDT SOLUSDT XRPUSDT ADAUSDT DOGEUSDT LTCUSDT; do
  mkdir -p "$OUT/$S"
  for Y in $(seq 2017 2026); do for M in 01 02 03 04 05 06 07 08 09 10 11 12; do
    [ "$Y$M" \> "202512" ] && continue   # addendum 1: nothing after 2025-12-31
    F="$OUT/$S/$S-1h-$Y-$M.zip"; [ -s "$F" ] && continue
    code=$(curl -sS --retry 3 -o "$F.part" -w "%{http_code}" "https://data.binance.vision/data/spot/monthly/klines/$S/1h/$S-1h-$Y-$M.zip")
    if [ "$code" = "200" ]; then mv "$F.part" "$F"; else rm -f "$F.part"; fi
  done; done
  for D in; do   # addendum 1: no 2026 daily files
    F="$OUT/$S/$S-1h-2026-11-$D.zip"; [ -s "$F" ] && continue
    code=$(curl -sS --retry 3 -o "$F.part" -w "%{http_code}" "https://data.binance.vision/data/spot/daily/klines/$S/1h/$S-1h-2026-11-$D.zip")
    if [ "$code" = "200" ]; then mv "$F.part" "$F"; else rm -f "$F.part"; fi
  done
  echo "$S $(ls $OUT/$S | wc -l)"
done
echo DONE
