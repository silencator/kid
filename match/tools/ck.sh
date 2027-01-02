#!/bin/bash
# tools/ck.sh [fps] [from] [to] : the glitch check, in ten parts, four at once
cd "$(dirname "$0")/.."; F=${1:-15}; A=${2:-0}; B=${3:-73.5}; rm -f out/ck_*.txt
python3 -c "n=${4:-10};[print(round($A+($B-$A)*i/n,3),round($A+($B-$A)*(i+1)/n,3)) for i in range(n)]" | xargs -P4 -L1 bash -c 'timeout 400 node tools/check.mjs $0 $1 '$F' > out/ck_$(printf %06.2f $0).txt 2>&1'
cat out/ck_*.txt | grep -v found | sort -n | cut -c1-125; echo "parts done: $(grep -lE '[0-9]+ found' out/ck_*.txt | wc -l)/${4:-10}"
