#!/bin/bash
# sheet.sh out.jpg t1,t2,... [columns] [width]
cd "$(dirname "$0")"; D=$(mktemp -d); node render.mjs --stills=$2 --out=$D | grep -v "GL Driver\|^GPU" ; ls $D/*.png | sort > $D/l; montage $(cat $D/l) -tile ${3:-4}x -geometry ${4:-400}x+4+4 $1 2>/dev/null || ffmpeg -v error -y -pattern_type glob -i "$D/*.png" -vf "scale=${4:-400}:-2,tile=${3:-4}x$(( ($(wc -l < $D/l) + ${3:-4} - 1) / ${3:-4} ))" -frames:v 1 $1
