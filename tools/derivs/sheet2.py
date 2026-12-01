import sys,glob,os
from PIL import Image,ImageDraw
src,out=sys.argv[1],sys.argv[2]
fs=sorted(sum([glob.glob(src+'/*.'+e) for e in ('jpg','jpeg','png')],[]))
os.makedirs(out,exist_ok=True)
W,H,C,R=820,500,2,3
for i in range(0,len(fs),C*R):
    g=Image.new('RGB',(W*C,H*R),'white');d=ImageDraw.Draw(g)
    for j,f in enumerate(fs[i:i+C*R]):
        im=Image.open(f).convert('RGB')
        if im.size==(1363,936): im=im.crop((35,140,1290,885))
        im.thumbnail((W-6,H-18))
        x,y=(j%C)*W,(j//C)*H;g.paste(im,(x,y+16));d.text((x+4,y+2),os.path.basename(f),fill='red')
    g.save(f'{out}/s{i//(C*R):02d}.jpg',quality=82)
print(len(fs), (len(fs)+5)//6)
