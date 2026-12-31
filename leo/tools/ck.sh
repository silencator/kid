#!/bin/bash
# tools/ck.sh [fps] : the glitch check over the whole film, four parts at once
cd "$(dirname "$0")/.."; F=${1:-15}; for r in "0 21" "21 42" "42 62" "62 83"; do set -- $r; timeout 115 node tools/check.mjs $1 $2 $F > out/ck_$1.txt 2>&1 & done; wait; cat out/ck_{0,21,42,62}.txt | grep -v found | sort -n | cut -c1-125; grep -hc found out/ck_*.txt | tr '\n' ' '
