# 檢查疊圖後的成品：原本的每個像素都沒變（除了詞的墨跡），詞沒有蓋到原內容
import pymupdf, numpy as np, sys, os
from scipy import ndimage as ndi
new, old, ov = sys.argv[1:4]
a = pymupdf.open(new); b = pymupdf.open(old); o = pymupdf.open(ov)
assert len(a) == len(b) == len(o), (len(a), len(b), len(o))
bad = []; ink_pages = 0
M = pymupdf.Matrix(1.2, 1.2)
def g(pg):
    px = pg.get_pixmap(matrix=M, colorspace=pymupdf.csGRAY, alpha=False)
    return np.frombuffer(px.samples, np.uint8).reshape(px.height, px.width)
N = len(a)
for i in range(N):
    if i and i % 10 == 0:
        a.close(); b.close(); a = pymupdf.open(new); b = pymupdf.open(old)
    pa = g(a[i]).astype(np.int16); pb = g(b[i]).astype(np.int16); po = g(o[i])
    ink = po < 253
    ink_pages += bool(ink.any())
    v = int(((np.abs(pa - pb) > 10) & ~ndi.binary_dilation(ink, iterations=2)).sum())
    cov = int((ink & (pb < 250)).sum())
    if v or cov:
        bad.append((i + 1, v, cov))
    del pa, pb, po, ink
    pymupdf.TOOLS.store_shrink(100)
print(os.path.basename(new), 'pages', N, 'with cloud', ink_pages, '| pages where an original pixel changed / was covered:', bad[:30])
print(' title:', a.metadata.get('title'), '| MB', round(os.path.getsize(new) / 1e6, 1))
