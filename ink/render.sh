#!/bin/bash
# the whole film in 3 parts at once, 720x1280, 30 fps
cd "$(dirname "$0")"; for i in 0 1 2; do node render.mjs --video --fps=30 --crf=14 --from=$(python3 -c "print(round($i*10/3*30)/30)") --to=$(python3 -c "print(round(($i+1)*10/3*30)/30)") --out=out/p/$i.mp4 > out/p/$i.log 2>&1 & done; wait; echo done > out/p/done
