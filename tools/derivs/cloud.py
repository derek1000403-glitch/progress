#!/usr/bin/env python3
"""關鍵詞雲：把每個推導的「題目關鍵詞」排進講義 PDF 的空白處（後製疊圖，不動原頁）。

用法：
  python3 cloud.py in.pdf out.pdf [--pages 3-8] [--dbg dir] [--kw kw.json]

做法：逐頁找推導標題列 → 每個推導在各頁的範圍 → 把頁面點陣化找空白（離內容至少 MARGIN）
→ 在空白口袋裡由大到小放詞（不同字體、淺色、少數直排）→ Chromium 輸出透明疊圖 PDF → qpdf --overlay。
"""
import sys, os, re, json, math, hashlib, argparse, subprocess, tempfile, time
import numpy as np, pymupdf
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
FONTDIR = os.path.join(SCR, 'fonts', 'node_modules', '@fontsource')

S = 1.5            # 點陣解析度：每 pt 幾個像素
MARGIN = 5.0       # 詞離原有內容至少幾 pt
XL, XR, YT, YB = 27.0, 568.0, 20.0, 811.0   # 可用範圍（pt）
RC = 6.5           # 口袋核心半徑（pt）：空白至少這麼「寬」才算一個口袋
AMIN = 500.0       # 口袋最小面積（pt²）
S_MAX, S_MIN = 27.0, 12.0
RWIN = 16.0        # 樹內部的縱向閉合（pt）：列與列之間小於 2×RWIN 的空隙算樹的內部
BOTTOM_MIN = 45.0  # 樹下方的空白至少這麼高才獨立成一區
FS_MIN = 6.0       # 最小字級（pt）

FONTS = [
    dict(id='sans',  fam="'Noto Sans CJK TC'",  w=(900, 700, 500), css=None),
    dict(id='kai',   fam="'LXGW WenKai TC'",    w=(700, 700, 400), css='lxgw-wenkai-tc'),
    dict(id='serif', fam="'Noto Serif CJK TC'", w=(900, 700, 600), css=None),
    dict(id='round', fam="'Huninn'",            w=(400, 400, 400), css='huninn'),
    dict(id='hand',  fam="'Iansui'",            w=(400, 400, 400), css='iansui'),
]
# 淺色調色盤（色相, 飽和度）
HUES = [(212, 58), (262, 46), (338, 52), (22, 62), (152, 38), (188, 50), (42, 60), (290, 34)]


def hsl(h, s, fs, thin=False):
    l = 86 if fs >= 26 else 83 if fs >= 19 else 80 if fs >= 14 else 76 if fs >= 10.5 else 72 if fs >= 8 else 68
    if h in (42, 22):
        l -= 3
    if thin:
        l -= 4 if fs < 14 else 2
    if fs < 10.5:
        s = min(70, s + 8)
    return f'hsl({h},{s}%,{l}%)'


def g_of(w):
    return 0.36 * (1.33 ** w)


def hsh(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)


# ---------------------------------------------------------------- fonts
def font_css():
    out = []
    for f in FONTS:
        if not f['css']:
            continue
        d = os.path.join(FONTDIR, f['css'])
        for wt in sorted(set(f['w'])):
            p = os.path.join(d, f'{wt}.css')
            if os.path.exists(p):
                out.append(f'<link rel="stylesheet" href="file://{p}">')
    return '\n'.join(out)


def coverage(f):
    if not f['css']:
        return None
    cov = set()
    p = os.path.join(FONTDIR, f['css'], f"{f['w'][0]}.css")
    for m in re.finditer(r'unicode-range:\s*([^;]+);', open(p).read()):
        for r in m.group(1).split(','):
            r = r.strip()[2:]
            if '-' in r:
                a, b = r.split('-')
                cov.update(range(int(a, 16), int(b, 16) + 1))
            elif '?' in r:
                cov.update(range(int(r.replace('?', '0'), 16), int(r.replace('?', 'f'), 16) + 1))
            else:
                cov.add(int(r, 16))
    return cov


for _f in FONTS:
    _f['cov'] = coverage(_f)


def font_ok(f, text):
    return f['cov'] is None or all(ord(c) in f['cov'] for c in text)


def measure(items):
    """items: list of (fontidx, weight, text) → {key: width_em}（用瀏覽器實測）"""
    cache_p = os.path.join(SCR, 'kw', 'measure.json')
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    need = sorted({(fi, wt, t) for fi, wt, t in items if f'{fi}|{wt}|{t}' not in cache})
    if need:
        from playwright.sync_api import sync_playwright
        spans = ''.join(
            f'<span style="font-family:{FONTS[fi]["fam"]},\'Noto Sans CJK TC\',sans-serif;font-weight:{wt}">{t}</span>'
            for fi, wt, t in need)
        html = ('<!doctype html><meta charset="utf-8">' + font_css() +
                '<style>span{position:absolute;left:0;top:0;font-size:100px;line-height:1;white-space:nowrap}</style>' + spans)
        tmp = os.path.join(SCR, 'kw', '_measure.html')
        open(tmp, 'w').write(html)
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page()
            pg.goto('file://' + tmp)
            pg.evaluate('document.fonts.ready')
            pg.wait_for_timeout(600)
            pg.evaluate('document.fonts.ready')
            ws = pg.evaluate('[...document.querySelectorAll("span")].map(s=>s.getBoundingClientRect().width)')
            b.close()
        for (fi, wt, t), w in zip(need, ws):
            cache[f'{fi}|{wt}|{t}'] = round(w / 100, 4)
        json.dump(cache, open(cache_p, 'w'), ensure_ascii=False)
    return cache


# ---------------------------------------------------------------- page analysis
def find_headers(page):
    out = []
    for q in page.get_drawings():
        r = q['rect']
        f = q.get('fill')
        if not f or len(f) != 3:
            continue
        if abs(f[0] - 0.106) > 0.02 or abs(f[1] - 0.141) > 0.02 or abs(f[2] - 0.188) > 0.02:
            continue
        if r.width < 250 or r.x1 > 600 or r.x0 < 15 or not (12 < r.height < 45):
            continue
        t = page.get_text('text', clip=r).strip().replace('\n', ' ')
        m = re.match(r'^(L\d\d|LEC\d\d)\s+(D\d+)', t)
        if m:
            key = m.group(1) + ' ' + m.group(2)
        else:
            m = re.match(r'^(D\d+)(?!\d)', t)
            if not m:
                continue
            key = 'L06 ' + m.group(1)     # 舊版面的 L06 標題列沒有課次
        out.append((r.y0, r.y1, key))
    out.sort()
    res = []
    for h in out:
        if res and abs(h[0] - res[-1][0]) < 5:
            continue
        res.append(h)
    return res


def stage_lines(page):
    ys = []
    for q in page.get_drawings():
        r = q['rect']
        f = q.get('fill')
        if not f or len(f) != 3 or r.width < 300 or r.height > 2.5:
            continue
        if abs(f[0] - 0.8275) < 0.02 and abs(f[1] - 0.8588) < 0.02 and abs(f[2] - 0.8941) < 0.02:
            ys.append(r.y1)
    return sorted(ys)


def label_boxes(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                if sp['color'] == 0xa3adb8 and sp['text'].strip():
                    out.append(sp['bbox'])
    return out


def page_masks(page):
    pix = page.get_pixmap(matrix=pymupdf.Matrix(S, S), colorspace=pymupdf.csGRAY, alpha=False)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    content = a < 250
    core = content.copy()
    for (x0, y0, x1, y1) in label_boxes(page):
        core[max(0, int((y0 - 2) * S)):int((y1 + 2) * S) + 1, max(0, int((x0 - 2) * S)):int((x1 + 2) * S) + 1] = False
    m = int(round(MARGIN * S))
    occ = ndi.maximum_filter(content.astype(np.uint8), size=2 * m + 1) > 0
    occ[:, :int(XL * S)] = True
    occ[:, int(XR * S):] = True
    occ[:int(YT * S), :] = True
    occ[int(YB * S):, :] = True
    return content, occ, core


class Region:
    def __init__(self, pno, py0, occ_slice):
        self.pno = pno
        self.py0 = py0
        self.py1 = py0 + occ_slice.shape[0]
        self.shape = occ_slice.shape
        self.packed = np.packbits(occ_slice, axis=1)      # 省記憶體：用到時才展開
        self.pockets = []

    def load(self):
        self.base = np.unpackbits(self.packed, axis=1)[:, :self.shape[1]].astype(bool)
        self.occ = self.base.copy()
        self.pockets = []
        self._prep()

    def unload(self):
        for a in ('base', 'occ', 'lab', 'sat'):
            if hasattr(self, a):
                delattr(self, a)
        self.pockets = []

    def _prep(self):
        free = ~self.occ
        if free.sum() < 50:
            self.lab = np.zeros(self.occ.shape, np.int32)
            return
        dt = ndi.distance_transform_edt(free)
        core = dt >= RC * S
        lab, n = ndi.label(core)
        keep = 0
        newlab = np.zeros_like(lab)
        anchors = []
        for k in range(1, n + 1):
            msk = lab == k
            if msk.sum() / S / S < AMIN * 0.12:
                continue
            keep += 1
            newlab[msk] = keep
            d2 = np.where(msk, dt, 0)
            ys, xs = np.nonzero(d2 >= 0.8 * d2.max())
            my, mx = np.nonzero(msk)
            j = int(((ys - my.mean()) ** 2 + (xs - mx.mean()) ** 2).argmin())
            ay, ax = ys[j], xs[j]
            anchors.append((int(ay), int(ax), float(dt[ay, ax]) / S))
        if keep == 0:
            self.lab = newlab
            return
        idx = ndi.distance_transform_edt(newlab == 0, return_distances=False, return_indices=True)
        full = newlab[idx[0], idx[1]]
        full[~free] = 0
        self.lab = full
        for k in range(1, keep + 1):
            area = float((full == k).sum()) / S / S
            if area < AMIN:
                continue
            ay, ax, rad = anchors[k - 1]
            ys, xs = np.nonzero(full == k)
            self.pockets.append(dict(reg=self, k=k, ay=ay, ax=ax, rad=rad, area=area, used=0.0, n=0,
                                     z=min(1.6, max(0.88, (area / 40000.0) ** 0.27)),      # 空白越大字越大
                                     bw=(xs.max() - xs.min()) / S, bh=(ys.max() - ys.min()) / S))

    def reset(self):
        self.occ = self.base.copy()
        self._sat()
        for p in self.pockets:
            p['used'] = 0.0
            p['n'] = 0

    def _sat(self):
        self.sat = np.zeros((self.occ.shape[0] + 1, self.occ.shape[1] + 1), np.int32)
        self.sat[1:, 1:] = self.occ.astype(np.int32).cumsum(0).cumsum(1)

    def try_place(self, pocket, bw, bh):
        H, W = self.occ.shape
        if bw >= W or bh >= H or bw < 1 or bh < 1:
            return None
        I = self.sat
        s = I[bh:, bw:] - I[:-bh, bw:] - I[bh:, :-bw] + I[:-bh, :-bw]
        F = (s == 0)
        cy, cx = bh // 2, bw // 2
        F &= (self.lab[cy:cy + F.shape[0], cx:cx + F.shape[1]] == pocket['k'])
        if not F.any():
            return None
        ys, xs = np.nonzero(F)
        asp = min(2.0, max(0.5, (pocket['bw'] + 1) / (pocket['bh'] + 1)))   # 口袋寬高比 → 雲的寬高比
        d = asp * (ys + cy - pocket['ay']).astype(np.float64) ** 2 + (xs + cx - pocket['ax']).astype(np.float64) ** 2 / asp
        i = int(d.argmin())
        return int(ys[i]), int(xs[i])

    def mark(self, y, x, bw, bh):
        self.occ[y:y + bh, x:x + bw] = True
        self._sat()


# ---------------------------------------------------------------- layout of one derivation
def layout(key, words, regions, widths):
    """words: [(text, weight)] → placements [(pno, x_pt, y_pt, fs, text, fontidx, wt, vertical, color)]"""
    for r in regions:
        r.load()
    pockets = [p for r in regions for p in r.pockets]
    area = sum(p['area'] for p in pockets)
    if not pockets or not words:
        for r in regions:
            r.unload()
        return [], 0.0, area
    words = sorted(words, key=lambda t: (-t[1], hsh(key + t[0])))
    h0 = hsh(key)
    spec = []
    for i, (t, w) in enumerate(words):
        g = g_of(w)
        fi = (h0 + i) % len(FONTS)
        for _ in range(len(FONTS)):
            if font_ok(FONTS[fi], t):
                break
            fi = (fi + 1) % len(FONTS)
        wt = FONTS[fi]['w'][0 if i < 3 else 1 if g >= 0.6 else 2]
        cjk = re.fullmatch(r'[一-鿿]+', t) is not None
        vert = cjk and 2 <= len(t) <= 4 and (hsh(key + t + 'v') % 100) < 24
        hue, sat = HUES[(h0 // 7 + i * 3) % len(HUES)]
        spec.append(dict(t=t, w=w, g=g, fi=fi, wt=wt, cjk=cjk, vert=vert, hue=hue, sat=sat,
                         em=widths.get(f'{fi}|{wt}|{t}', float(len(t)))))
    A = sum(p['area'] for p in pockets)
    U = sum(s['g'] ** 2 * s['em'] for s in spec)
    tot_share = sum(p['area'] ** 0.85 for p in pockets)
    for p in pockets:
        p['share'] = p['area'] ** 0.85 / tot_share

    def run(S0, allow_drop):
        for r in regions:
            r.reset()
        placed = []
        ttl = sum((max(FS_MIN, s['g'] * S0)) ** 2 * s['em'] for s in spec)
        for s in spec:
            order = sorted(pockets, key=lambda p: -(p['share'] * ttl - p['used'] / p['z'] ** 2))
            done = False
            orients = [s['vert'], not s['vert']] if s['cjk'] and len(s['t']) <= 6 else [False]
            for vert in orients:
                for p in order:
                    fs = max(FS_MIN, s['g'] * S0 * p['z'])
                    pad = max(1.6, 0.13 * fs)
                    wpt, hpt = s['em'] * fs, fs
                    bwpt, bhpt = (hpt, wpt) if vert else (wpt, hpt)
                    bw = int(math.ceil((bwpt + 2 * pad) * S))
                    bh = int(math.ceil((bhpt + 2 * pad) * S))
                    if bwpt + 2 * pad > p['bw'] + 2 * RC or bhpt + 2 * pad > p['bh'] + 2 * RC:
                        continue
                    pos = p['reg'].try_place(p, bw, bh)
                    if pos is None:
                        continue
                    y, x = pos
                    p['reg'].mark(y, x, bw, bh)
                    p['used'] += fs * fs * s['em']
                    p['n'] += 1
                    placed.append((p['reg'].pno, x / S + pad, (y + p['reg'].py0) / S + pad, fs, s['t'], s['fi'], s['wt'],
                                   vert, hsl(s['hue'], s['sat'], fs, FONTS[s['fi']]['id'] in ('hand', 'round') or s['wt'] <= 400), bwpt, bhpt))
                    done = True
                    break
                if done:
                    break
            if not done and not allow_drop:
                return None
        return placed

    S_est = math.sqrt(0.55 * A / max(U, 1e-6))
    cand = []
    s0 = min(S_MAX, max(S_MIN, S_est))
    while s0 >= S_MIN - 1e-6:
        cand.append(s0)
        s0 *= 0.9
    if not cand or cand[-1] > S_MIN + 0.3:
        cand.append(S_MIN)
    out = None
    for s0 in cand:
        res = run(s0, False)
        if res is not None:
            out = (res, s0, area)
            break
    if out is None:
        out = (run(S_MIN, True), S_MIN, area)
    for r in regions:
        r.unload()
    return out


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp')
    ap.add_argument('out')
    ap.add_argument('--pages', default='')
    ap.add_argument('--dbg', default='')
    ap.add_argument('--kw', default=os.path.join(SCR, 'kw', 'kw.json'))
    a = ap.parse_args()
    KW = json.load(open(a.kw))
    t0 = time.time()
    src = a.inp
    if a.pages:
        lo, hi = [int(x) for x in a.pages.split('-')]
        tmp = tempfile.mktemp(suffix='.pdf')
        subprocess.run(['qpdf', a.inp, '--pages', '.', f'{lo}-{hi}', '--', tmp], check=True)
        src = tmp
    doc = pymupdf.open(src)
    NP = len(doc)
    PW, PH = doc[0].rect.width, doc[0].rect.height
    # 1. 每個推導在各頁的範圍
    regs = {}
    order = []
    cur = None
    masks = {}
    for pno in range(NP):
        if pno and pno % 10 == 0:       # MuPDF 的圖片快取只增不減：每 10 頁重開一次檔案
            doc.close()
            doc = pymupdf.open(src)
        page = doc[pno]
        hs = find_headers(page)
        spans = []
        if not hs:
            if cur:
                spans.append((cur, YT, YB, None))
        else:
            if cur and hs[0][0] - YT > 60:
                spans.append((cur, YT, hs[0][0] - 8, None))
            for i, (y0, y1, key) in enumerate(hs):
                yb = hs[i + 1][0] - 8 if i + 1 < len(hs) else YB
                spans.append((key, y0 - 2, yb, y1))
                cur = key
        if not spans:
            continue
        content, occ, core = page_masks(page)
        masks[pno] = (np.packbits(content, axis=1), content.shape)
        sl = stage_lines(page)
        Hp, Wp = occ.shape
        cols = np.arange(Wp)[None, :]
        for key, y0, y1, hy1 in spans:
            if key not in regs:
                regs[key] = []
                order.append(key)
            top = y0
            if hy1 is not None:                      # 有標題列：跳過目標列＋放映室那一段
                below = [y for y in sl if hy1 < y < y1]
                top = (below[0] + 1.5) if below else (hy1 + 4)
            a0, a1 = int(max(0, top) * S), int(min(Hp, y1 * S))
            if a1 - a0 < 20:
                continue
            sub = occ[a0:a1].copy()
            cs = core[a0:a1]
            anyc = cs.any(1)
            xmin = np.where(anyc, cs.argmax(1), Wp)
            xmax = np.where(anyc, Wp - 1 - cs[:, ::-1].argmax(1), -1)
            win = int(2 * RWIN * S) + 1
            xmin = ndi.minimum_filter1d(xmin, win, mode='nearest')
            xmax = ndi.maximum_filter1d(xmax, win, mode='nearest')
            sub |= (cols >= xmin[:, None]) & (cols <= xmax[:, None])       # 樹的內部不放詞
            rows = np.nonzero(content[a0:a1].any(1))[0]
            cut = (int(rows.max()) + int(MARGIN * S)) if len(rows) else 0
            if len(rows) and (a1 - a0 - cut) >= BOTTOM_MIN * S and cut > 30:
                regs[key].append(Region(pno, a0, sub[:cut]))
                regs[key].append(Region(pno, a0 + cut, sub[cut:]))
            else:
                regs[key].append(Region(pno, a0, sub))
    print(f'pages {NP}, derivations found {len(order)}, {time.time() - t0:.1f}s', flush=True)
    miss = [k for k in order if k not in KW]
    if miss:
        print('no words for', miss)
    # 2. 量字寬
    items = []
    for key in order:
        ws = sorted([(r[0], r[1]) for r in KW.get(key, [])], key=lambda t: (-t[1], hsh(key + t[0])))
        h0 = hsh(key)
        for i, (t, w) in enumerate(ws):
            g = g_of(w)
            fi = (h0 + i) % len(FONTS)
            for _ in range(len(FONTS)):
                if font_ok(FONTS[fi], t):
                    break
                fi = (fi + 1) % len(FONTS)
            wt = FONTS[fi]['w'][0 if i < 3 else 1 if g >= 0.6 else 2]
            items.append((fi, wt, t))
    widths = measure(items)
    # 3. 排版
    per_page = {p: [] for p in range(NP)}
    rep = []
    for n, key in enumerate(order):
        ws = [(r[0], r[1]) for r in KW.get(key, [])]
        pl, s0, area = layout(key, ws, regs[key], widths)
        pl = pl or []
        for it in pl:
            per_page[it[0]].append(it)
        rep.append(dict(key=key, placed=len(pl), total=len(ws), S0=round(s0, 1), area=round(area),
                        pages=sorted({r.pno + 1 for r in regs[key]}), missing=[t for t, _ in ws if t not in {x[4] for x in pl}]))
        if (n + 1) % 40 == 0:
            print(f'  {n + 1}/{len(order)} {time.time() - t0:.0f}s', flush=True)
    # 4. 疊圖 HTML → PDF
    html = ['<!doctype html><html><head><meta charset="utf-8">', font_css(), '<style>',
            f'@page{{size:{PW}pt {PH}pt;margin:0}}',
            'html,body{margin:0;padding:0;background:transparent;-webkit-print-color-adjust:exact;print-color-adjust:exact}',
            f'.pg{{position:relative;width:{PW}pt;height:{PH - 0.5}pt;overflow:hidden;break-after:page}}',
            '.pg:last-child{break-after:auto}',
            '.w{position:absolute;white-space:nowrap;line-height:1;margin:0;padding:0;font-kerning:none}',
            '.v{writing-mode:vertical-rl;text-orientation:upright}',
            '</style></head><body>']
    for pno in range(NP):
        html.append('<div class="pg">')
        for (_, x, y, fs, t, fi, wt, vert, col, bw, bh) in per_page[pno]:
            fam = FONTS[fi]['fam'] + ",'Noto Sans CJK TC',sans-serif"
            html.append(f'<span class="w{" v" if vert else ""}" style="left:{x:.2f}pt;top:{y:.2f}pt;font-size:{fs:.2f}pt;'
                        f'font-family:{fam};font-weight:{wt};color:{col}">{t}</span>')
        html.append('</div>')
    html.append('</body></html>')
    hp = a.out[:-4] + '_ovl.html'
    op = a.out[:-4] + '_ovl.pdf'
    open(hp, 'w').write('\n'.join(html))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        pg.goto('file://' + os.path.abspath(hp))
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(1500)
        pg.evaluate('document.fonts.ready')
        pg.pdf(path=op, prefer_css_page_size=True, print_background=True)
        b.close()
    ov = pymupdf.open(op)
    print('overlay pages', len(ov), ov[0].rect, 'size', round(os.path.getsize(op) / 1e6, 2), 'MB')
    assert len(ov) == NP, (len(ov), NP)
    # 5. 檢查：詞的墨跡不可壓到原內容
    bad = []
    for pno in range(NP):
        if not per_page[pno] or pno not in masks:
            continue
        pix = ov[pno].get_pixmap(matrix=pymupdf.Matrix(S, S), colorspace=pymupdf.csGRAY, alpha=False)
        ink = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width) < 250
        pk, shp = masks[pno]
        c = np.unpackbits(pk, axis=1)[:, :shp[1]].astype(bool)
        hh, ww = min(ink.shape[0], c.shape[0]), min(ink.shape[1], c.shape[1])
        n = int((ink[:hh, :ww] & c[:hh, :ww]).sum())
        if n:
            bad.append((pno + 1, n))
    print('pages with overlap:', bad)
    r = subprocess.run(['qpdf', '--object-streams=generate', src, '--overlay', op, '--', a.out])
    assert r.returncode in (0, 3), r.returncode
    json.dump(rep, open(a.out[:-4] + '_rep.json', 'w'), ensure_ascii=False, indent=0)
    tot = sum(r['total'] for r in rep)
    plc = sum(r['placed'] for r in rep)
    few = [(r['key'], r['placed'], r['total'], r['area']) for r in rep if r['placed'] < min(4, r['total'])]
    print(f'placed {plc}/{tot} words in {len(rep)} derivations; fewer than 4: {len(few)}')
    print(few[:60])
    print(f'done {time.time() - t0:.0f}s →', a.out, round(os.path.getsize(a.out) / 1e6, 1), 'MB')
    if a.dbg:
        os.makedirs(a.dbg, exist_ok=True)
        d2 = pymupdf.open(a.out)
        for pno in range(min(NP, 12)):
            d2[pno].get_pixmap(dpi=110).save(os.path.join(a.dbg, f'p{pno + 1:03d}.png'))


if __name__ == '__main__':
    main()
