# usage: python3 crop.py P30_1.pdf "LEC30 D11" out.png [dpi]  → crop from that heading to the next heading / page end
import pymupdf, sys, re
pdf, key, out = sys.argv[1], sys.argv[2], sys.argv[3]; dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 110
d = pymupdf.open(pdf)
for i, pg in enumerate(d):
    r = pg.search_for(key)
    r = [x for x in r if x.x0 < 80]
    if not r: continue
    y0 = r[0].y0 - 8
    # next heading on the same page
    heads = []
    for b in pg.get_text('blocks'):
        m = re.match(r'(L|LEC)\d\d D\d+', b[4].strip())
        if m and b[1] > y0 + 20 and b[0] < 80: heads.append(b[1])
    y1 = (min(heads) - 6) if heads else pg.rect.height - 22
    pix = pg.get_pixmap(dpi=dpi, clip=pymupdf.Rect(10, y0, pg.rect.width - 10, y1)); pix.save(out); print(out, 'page', i + 1, pix.width, pix.height); break
else: print('not found', key)
