#!/bin/bash
# R5-C: download Binance daily klines (spot USDT pairs) and USDT-M funding rates from data.binance.vision.
# Untrusted data, own directories. Nothing after 2025-12 is downloaded or kept (the user: 2026 stays unseen).
# usage: r5c_fetch.sh klines|funding
set -u
BASE=/home/user/for-claude/pa_lab/vendor_cache/binance
S3="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
list_files() {  # $1 = prefix ; prints keys
  local m="" t
  while :; do
    p=$(curl -sS --retry 3 "$S3?prefix=$1&marker=$m")
    echo "$p" | grep -o '<Key>[^<]*' | cut -d'>' -f2
    t=$(echo "$p" | grep -o '<IsTruncated>[a-z]*' | cut -d'>' -f2)
    [ "$t" = "true" ] || break
    m=$(echo "$p" | grep -o '<Key>[^<]*' | tail -1 | cut -d'>' -f2)
  done
}
get_one() {  # $1 key, $2 out dir
  local f="$2/$(basename "$1")"
  [ -s "$f" ] && return
  code=$(curl -sS --retry 3 -o "$f.part" -w "%{http_code}" "https://data.binance.vision/$1")
  if [ "$code" = "200" ]; then mv "$f.part" "$f"; else rm -f "$f.part"; fi
}
export -f get_one
keep_2025() { grep '\.zip$' | awk -F- '{ym=$(NF-1)$NF; sub(/\.zip/,"",ym); if (ym+0 <= 202512) print}'; }
if [ "$1" = klines ]; then
  OUT=$BASE/daily; mkdir -p $OUT
  grep 'USDT$' $BASE/listing/symbols.txt | grep -E '^[A-Z0-9]+$' > $OUT/../usdt_symbols.txt
  cat $BASE/usdt_symbols.txt | xargs -P 16 -I{} bash -c "mkdir -p $OUT/{}; \
    curl -sS --retry 3 '$S3?prefix=data/spot/monthly/klines/{}/1d/' | grep -o '<Key>[^<]*' | cut -d'>' -f2 > $OUT/{}/.keys"
  for d in $OUT/*/; do cat $d/.keys | keep_2025 | sed "s#\$# $d#"; done | xargs -P 24 -n 2 bash -c 'get_one "$0" "$1"'
elif [ "$1" = funding ]; then
  OUT=$BASE/funding; mkdir -p $OUT
  curl -sS "$S3?delimiter=/&prefix=data/futures/um/monthly/fundingRate/" | grep -o '<Prefix>[^<]*' | cut -d'>' -f2 | sed 's#.*fundingRate/##; s#/$##' | grep 'USDT$' > $OUT/.symbols
  cat $OUT/.symbols | xargs -P 16 -I{} bash -c "mkdir -p $OUT/{}; \
    curl -sS --retry 3 '$S3?prefix=data/futures/um/monthly/fundingRate/{}/' | grep -o '<Key>[^<]*' | cut -d'>' -f2 > $OUT/{}/.keys"
  for d in $OUT/*/; do cat $d/.keys | keep_2025 | sed "s#\$# $d#"; done | xargs -P 24 -n 2 bash -c 'get_one "$0" "$1"'
fi
find $BASE -name '*-2026-*' -delete
echo DONE $1
