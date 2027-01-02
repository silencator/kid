#!/bin/bash
# tools/sheet.sh name t1,t2,... : stills in 3 parallel browsers, joined in one contact sheet stills/name.jpg
cd "$(dirname "$0")/.."; rm -rf stills/$1; mkdir -p stills/$1; IFS=, read -ra A <<< "$2"; n=${#A[@]}
for k in 0 1 2; do L=(); for ((i=k;i<n;i+=3)); do L+=("${A[i]}"); done; [ ${#L[@]} -gt 0 ] && (IFS=,; timeout 100 node render.mjs --stills="${L[*]}" --out=stills/$1 2>&1 | grep -v "still\|GPU") & done; wait
montage $(ls stills/$1/*.png | sort) -resize 380x -geometry +5+5 -tile ${3:-6}x stills/$1.jpg 2>/dev/null || ffmpeg -y -v error -pattern_type glob -i "stills/$1/*.png" -vf "scale=380:-1,tile=${3:-6}x$(( (n + ${3:-6} - 1) / ${3:-6} )):padding=8" -frames:v 1 stills/$1.jpg
