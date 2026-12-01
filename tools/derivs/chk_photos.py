# 驗證：每一題的照片都還在那一題所在的頁面上（比對 JPEG 內容雜湊／尺寸）
import pymupdf, json, re, hashlib, sys, os
def run(pdf, pj, rnd):
    P = json.load(open(pj)); d = pymupdf.open(pdf)
    want = {}
    for k, v in P.items():
        b = open(v['path'], 'rb').read(); want[k] = (hashlib.md5(b).hexdigest(), v['w'], v['h'])
    found = {}; pages = {}; nimg = 0
    for i, pg in enumerate(d):
        txt = pg.get_text()
        keys = re.findall(r'\b(L|LEC)(\d\d) (D\d+)\b', txt)
        keys = [f'{n} {dk}' for _, n, dk in keys]
        ims = pg.get_images(full=True); nimg += len(ims)
        sig = set(); dims = set()
        for im in ims:
            x = im[0]
            try:
                raw = d.xref_stream_raw(x); sig.add(hashlib.md5(raw).hexdigest())
            except Exception: pass
            dims.add((im[2], im[3]))
        for k in keys:
            if k in want:
                pages.setdefault(k, i + 1)
                if want[k][0] in sig: found[k] = 'hash'
                elif (want[k][1], want[k][2]) in dims: found.setdefault(k, 'dims')
    miss = [k for k in want if k not in found]
    print(pdf, 'pages', len(d), 'images', nimg, 'derivs with photo verified', len(found), '/', len(want), 'by hash', sum(v == 'hash' for v in found.values()), 'missing', miss[:10])
    return pages
if __name__ == '__main__':
    p1 = run('out/高一基礎物理_第一輪.pdf', 'photos_r1.json', 1)
    p2 = run('out/高一基礎物理_第二輪.pdf', 'photos_r2.json', 2)
    # page map for the report (round 1), keys like 'L07 D3' / 'LEC30 D8'
    pm = {}
    for k, pg in p1.items():
        n, dk = k.split(); pm[('L' if int(n) <= 22 else 'LEC') + n + ' ' + dk] = pg
    d = pymupdf.open('out/高一基礎物理_第一輪.pdf')
    for i, pg in enumerate(d):
        if 'L06' in pg.get_text()[-40:] or re.search(r'^D\d ', pg.get_text()):
            m = re.match(r'(D\d)', pg.get_text().strip())
            if m: pm.setdefault('L06 ' + m.group(1), i + 1)
    json.dump(pm, open('../rep/pages.json', 'w'), ensure_ascii=False)
    print('page map', len(pm), [(k, pm[k]) for k in ('L05 D1', 'L06 D6', 'L07 D3', 'LEC30 D8', 'LEC46 D9') if k in pm])
