# 三輪合併、去封面，依主題拆成十本；每本內：樹根表 → 第一輪 → 第二輪 → 第三輪默寫
import pymupdf, re, subprocess, os
B1, B2, B3 = 'out/高一基礎物理_第一輪.pdf', 'out/高一基礎物理_第二輪.pdf', 'out/高一基礎物理_第三輪默寫.pdf'
OUT = 'out/十冊'
os.makedirs(OUT, exist_ok=True)
LES = ['05', '06'] + [f'{i:02d}' for i in range(7, 47)]
name = lambda x: ('L' if int(x) <= 22 else 'LEC') + x
r1, r2 = {}, {}
p1, p2 = 3, 2                       # 第一輪：第 1 頁封面、第 2 頁樹根表；第二輪：第 1 頁封面
for x in LES:
    a = len(pymupdf.open(f'P{x}_1.pdf')); b = len(pymupdf.open(f'P{x}_2.pdf'))
    r1[x] = (p1, p1 + a - 1); p1 += a
    r2[x] = (p2, p2 + b - 1); p2 += b
d3 = pymupdf.open(B3); r3 = {}; cur = None
for i, p in enumerate(d3):
    m = re.match(r'\s*(?:做法[^\n]*\n)?[\s\S]{0,400}?\b(LEC\d\d|L\d\d)　第三輪', p.get_text())
    if i == 0: cur = '05'
    elif m: cur = m.group(1).replace('LEC', '').replace('L', '')
    a, b = r3.get(cur, (i + 1, i + 1)); r3[cur] = (a, i + 1)
assert p1 - 1 == len(pymupdf.open(B1)) and p2 - 1 == len(pymupdf.open(B2)) and sorted(r3) == sorted(LES), (p1, p2, sorted(r3))
TOPICS = [('運動學與動量', ['05', '06', '07']), ('數學工具', ['08', '09', '13', '14']), ('功能與碰撞', ['10', '11', '12']),
          ('熱學', ['15', '16', '17', '18']), ('角動量、簡諧與非慣性系', ['19', '20', '21', '22', '23']),
          ('剛體與彈性', [f'{i}' for i in range(24, 31)]), ('連心力與天體', ['31', '32', '33', '34']),
          ('流體靜力與表面張力', ['35', '36', '37']), ('流體動力與熱傳', ['38', '39', '40', '41']),
          ('耦合振盪與波動', ['42', '43', '44', '45', '46'])]
assert sorted(x for _, l in TOPICS for x in l) == sorted(LES)
tot = 0
for n, (t, ls) in enumerate(TOPICS, 1):
    fn = f'{OUT}/高一基礎物理_{n:02d}_{t}.pdf'
    rg = lambda r: ','.join(f'{r[x][0]}-{r[x][1]}' for x in ls)
    subprocess.run(['qpdf', '--object-streams=generate', '--empty', '--pages', B1, '2,' + rg(r1), B2, rg(r2), B3, rg(r3), '--', fn], check=True)
    toc = [[1, '樹根表', 1], [1, '第一輪（完整版）', 2]]; pg = 2
    for x in ls: toc.append([2, name(x), pg]); pg += r1[x][1] - r1[x][0] + 1
    toc.append([1, '第二輪（接話版）', pg])
    for x in ls: toc.append([2, name(x), pg]); pg += r2[x][1] - r2[x][0] + 1
    toc.append([1, '第三輪（默寫）', pg])
    for x in ls: toc.append([2, name(x), pg]); pg += r3[x][1] - r3[x][0] + 1
    d = pymupdf.open(fn); assert len(d) == pg - 1
    d.set_toc(toc); d.set_metadata({'title': f'高一基礎物理 {n:02d}・{t}', 'author': '', 'subject': '', 'keywords': '', 'creator': '', 'producer': ''})
    d.save(fn, incremental=True, encryption=pymupdf.PDF_ENCRYPT_KEEP); tot += len(d)
    print(f'{n:02d} {t}｜{name(ls[0])}–{name(ls[-1])}｜{len(d)} 頁｜{os.path.getsize(fn)/1e6:.1f} MB')
print('total pages', tot)
