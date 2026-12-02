#!/bin/bash
# 合併成兩本：封面（使用者的）＋樹根表（僅第一輪）＋各課，再疊上關鍵詞雲
set -e
cd "$(dirname "$0")"
p1=(cover1.pdf b_root_new.pdf); p2=(cover2.pdf)
for x in 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46; do p1+=(P${x}_1.pdf); p2+=(P${x}_2.pdf); done
mkdir -p out/nocloud
qpdf --empty --pages "${p1[@]}" -- out/_b1.pdf
qpdf --empty --pages "${p2[@]}" -- out/_b2.pdf
python3 - <<'PY'
import pymupdf, os
for src, dst, title in (('out/_b1.pdf', 'out/nocloud/高一基礎物理_第一輪.pdf', '高一基礎物理・第一輪'), ('out/_b2.pdf', 'out/nocloud/高一基礎物理_第二輪.pdf', '高一基礎物理・第二輪')):
    d = pymupdf.open(src); d.set_metadata({'title': title, 'author': '', 'subject': '', 'keywords': '', 'creator': '', 'producer': ''})
    d.save(dst, garbage=3, deflate=True); d.close(); os.remove(src)
    d = pymupdf.open(dst); print(dst, len(d), 'pages', round(os.path.getsize(dst) / 1e6, 1), 'MB', d.metadata['title'])
PY
# 關鍵詞雲：疊在空白處（詞表 ../kw/kw.json；字體 ../fonts）。out/nocloud/ 是沒有雲圖的底稿。
for n in 一 二; do
  python3 cloud.py out/nocloud/高一基礎物理_第${n}輪.pdf out/高一基礎物理_第${n}輪.pdf | grep -E "overlap|placed|done"
  python3 chk_cloud.py out/高一基礎物理_第${n}輪.pdf out/nocloud/高一基礎物理_第${n}輪.pdf out/高一基礎物理_第${n}輪_ovl.pdf
done
