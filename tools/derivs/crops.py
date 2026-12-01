# usage: python3 crops.py out.png  "21:L21 D5" "22:L22 D8" ...   (round 1 PDFs) → side-by-side montage
import pymupdf, sys, re
from PIL import Image
def crop(pdf, key, dpi=92):
    d = pymupdf.open(pdf)
    for i, pg in enumerate(d):
        r = [x for x in pg.search_for(key) if x.x0 < 80]
        if not r: continue
        y0 = r[0].y0 - 8; heads = []
        for b in pg.get_text('blocks'):
            if re.match(r'(L|LEC)\d\d D\d+', b[4].strip()) and b[1] > y0 + 20 and b[0] < 80: heads.append(b[1])
        y1 = (min(heads) - 6) if heads else pg.rect.height - 22
        pix = pg.get_pixmap(dpi=dpi, clip=pymupdf.Rect(10, y0, pg.rect.width - 10, y1))
        return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    print('not found', key); return Image.new('RGB', (10, 10), 'white')
out = sys.argv[1]; rnd = '1'
ims = []
for a in sys.argv[2:]:
    if a in ('-1', '-2'): rnd = a[1]; continue
    n, key = a.split(':'); ims.append(crop(f'P{n}_{rnd}.pdf', key))
W = sum(i.width for i in ims) + 8 * (len(ims) - 1); H = max(i.height for i in ims)
M = Image.new('RGB', (W, H), 'white'); x = 0
for i in ims: M.paste(i, (x, 0)); x += i.width + 8
M.save(out); print(out, M.size)
