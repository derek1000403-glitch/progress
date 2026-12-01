# 從成品 PDF 把大川放的照片抽回 photos_u/（照 photos_r1.json / photos_r2.json 裡記的 md5 對應）
# 用法：python3 restore_photos.py 高一基礎物理_第一輪.pdf 高一基礎物理_第二輪.pdf [輸出資料夾，預設 .]
import pymupdf, json, hashlib, os, sys
def run(pdf, pj, base='.'):
    P = json.load(open(pj)); want = {}
    for k, v in P.items(): want.setdefault(v['md5'], []).append(v['path'])
    d = pymupdf.open(pdf); done = 0; seen = set()
    for i in range(len(d)):
        for im in d[i].get_images(full=True):
            x = im[0]
            if x in seen: continue
            seen.add(x); raw = d.xref_stream_raw(x); h = hashlib.md5(raw).hexdigest()
            for path in want.get(h, []):
                p = os.path.join(base, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(raw); done += 1
    print(pdf, 'restored', done, '/', len(P))
if __name__ == '__main__':
    base = sys.argv[3] if len(sys.argv) > 3 else '.'
    run(sys.argv[1], 'photos_r1.json', base); run(sys.argv[2], 'photos_r2.json', base)
