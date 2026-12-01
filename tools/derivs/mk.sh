#!/bin/bash
# usage: ./mk.sh 07   (specs07.py → L07_1.pdf L07_2.pdf + sheet)
set -e
cd "$(dirname "$0")"
X=$1
cat _head.py _data06.py _cssp.py engine.py figlib.py specs$X.py > gen_$X.py
python3 gen_$X.py
for k in 1 2; do
  PACK=1 NOPN=1 VW=704 node build.cjs P$X\_$k.pdf P$X\_$k.html "$([ $((10#$X)) -gt 22 ] && echo LEC$X || echo L$X) 推導" | python3 -c "import json,sys;d=json.load(sys.stdin);e=d['errs'];o=d['over'];print('$k errs',e[:3],'over',o[:3],'pack',d.get('pack'))"
done
node cons.cjs P${X}_1.html; node cons.cjs P${X}_2.html
n=$(python3 -c "import json;print(len(json.load(open('P${X}_meta.json'))))")
for k in 1 2; do echo "pages $k: $(pdfinfo P$X\_$k.pdf | awk '/Pages/{print $2}') (derivs $n)"; done
mkdir -p sh$X && rm -f sh$X/*.png && pdftoppm -r 45 -png P$X\_1.pdf sh$X/a
python3 - <<PY
from PIL import Image; import glob
fs=sorted(glob.glob('sh$X/a-*.png'),key=lambda f:int(f.split('-')[-1][:-4]))
ims=[Image.open(f) for f in fs]; w,h=ims[0].size; c=5; r=(len(ims)+c-1)//c
S=Image.new('RGB',(w*c,h*r),'white')
for i,im in enumerate(ims): S.paste(im,((i%c)*w,(i//c)*h))
S.save('sh$X/sheet.png')
PY
