#!/bin/bash
# frames side by side: tools/strip.sh name t0 t1 n [cols] [width]
cd "$(dirname "$0")/.."; T=$(python3 -c "import sys;a,b,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);print(','.join(f'{round((a+(b-a)*i/(n-1))*60)/60:.3f}' for i in range(n)))" $2 $3 $4); d=out/st_$1; rm -rf $d; node render.mjs --stills=$T --out=$d 2>&1 | grep -i "error\|film.js"; montage $d/*.png -resize ${6:-360}x -geometry +3+3 -tile ${5:-8}x out/st_$1.jpg; rm -rf $d
