#!/bin/bash
# like ck.sh, for some short pieces at once: tools/ckp.sh "16.5 23.5" "29 31"
cd "$(dirname "$0")/.."; rm -f out/ck_*.txt; for p in "$@"; do set -- $p; python3 -c "
a,b=$1,$2;n=max(1,round((b-a)/2));[print(round(a+(b-a)*i/n,3),round(a+(b-a)*(i+1)/n,3)) for i in range(n)]"; done | xargs -P4 -L1 bash -c 'timeout 300 node tools/check.mjs $0 $1 60 > out/ck_$(printf %06.2f $0).txt 2>&1'
cat out/ck_*.txt | grep -v found | sort -n | cut -c1-125; echo "parts done: $(grep -lE '[0-9]+ found' out/ck_*.txt | wc -l)/$(ls out/ck_*.txt | wc -l)"
