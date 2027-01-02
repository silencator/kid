#!/bin/bash
# render2.sh film2 1440x1080 out.mp4 : ten seconds in 4 parts at once, 30 fps
cd "$(dirname "$0")"; rm -rf out/q; mkdir -p out/q; for i in 0 1 2 3; do node render.mjs --move=$1 --style=$2 --video --fps=30 --crf=12 --from=$(python3 -c "print($i*75/30)") --to=$(python3 -c "print(($i+1)*75/30)") --out=out/q/$i.mp4 > out/q/$i.log 2>&1 & done; wait; echo done > out/q/done
