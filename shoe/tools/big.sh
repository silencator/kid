#!/bin/bash
# full-size looks: tools/big.sh out.jpg t1 t2 ... (max 8, side by side at half size)
cd "$(dirname "$0")/.."; O=$1; shift; T=$(IFS=,; echo "$*"); rm -rf out/big; A=("$@"); H=$(( (${#A[@]}+1)/2 ))
a=$(IFS=,; echo "${A[*]:0:$H}"); b=$(IFS=,; echo "${A[*]:$H}"); node render.mjs --stills=$a --out=out/big >/dev/null 2>&1 & node render.mjs --stills=$b --out=out/big2 >/dev/null 2>&1; wait
python3 - "$O" <<'P'
import sys,glob;from PIL import Image
f=sorted(glob.glob('out/big/*.png')+glob.glob('out/big2/*.png'),key=lambda x:x.split('/')[-1]);c=min(4,len(f));S=Image.new('RGB',(c*560,-(-len(f)//c)*996))
for i,x in enumerate(f):S.paste(Image.open(x).convert('RGB').resize((560,996)),(i%c*560,i//c*996))
S.save(sys.argv[1],quality=90)
P
rm -rf out/big out/big2
