#!/bin/bash
# tools/patch.sh "9.267 10.6" "13.483 14.967" ... : re-render only these parts (4 at a time) into out/patch; then tools/assemble.py puts them in
cd "$(dirname "$0")/.."; mkdir -p out/patch logs; rm -f logs/patchdone
python3 - "$@" <<'P'
import sys, os
f = sorted({k for r in sys.argv[1:] for k in range(round(float(r.split()[0]) * 60), round(float(r.split()[1]) * 60))})
n = -(-len(f) // 4)
for i in range(4): open(f'out/patch_{i}.txt', 'w').write(','.join('%.6f' % (k / 60) for k in f[i * n:(i + 1) * n]))
open('out/patch_frames.txt', 'w').write(' '.join(map(str, f))); print(len(f), 'frames')
P
for i in 0 1 2 3; do node render.mjs --stills=$(cat out/patch_$i.txt) --n=4 --msaa=0 --out=out/patch > logs/p$i.log 2>&1 & done; wait; ls out/patch | wc -l; echo done > logs/patchdone
