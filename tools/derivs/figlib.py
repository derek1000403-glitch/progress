# 精簡的 3D 放映室畫圖工具（依賴 _head.py 的 room/svg/num/eye/cart）
import math as _m
COL = dict(k='#1b2430', b='#1e4fb8', r='#b42318', p='#be185d', t='#0f766e', g='#5a6a79', v='#7c3aed', o='#b45309')
MK = dict(b='ab', r='ar', t='ag', g='ak', k='ak', p='ar', v='ak', o='ar')
class Fig:
    def __init__(s, eye=(56, 50, '你：正面平視'), room_=(14, 26, 360, 150)):
        s.R = room(*room_); s.b = []; s.eye = eye
    def add(s, x): s.b.append(x); return s
    def line(s, x1, y1, x2, y2, c='k', w=1.4, dash=False):
        return s.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{COL[c]}" stroke-width="{w}"{" stroke-dasharray=\"4 3\"" if dash else ""}/>')
    def arrow(s, x1, y1, x2, y2, c='r', lab=None, w=2.4, dx=4, dy=-4, n=None):
        s.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{COL[c]}" stroke-width="{w}" marker-end="url(#{MK[c]})"/>')
        if lab: s.text(x2 + dx, y2 + dy, lab, c)
        if n: s.add(num(x1 + (x2 - x1) * .5 - 10, y1 + (y2 - y1) * .5 - 10, n, COL[c]))
        return s
    def text(s, x, y, t, c='k', fs=9.5, it=False, anchor='start'):
        import re as _re
        t = str(t)
        if '<' not in t and '_' in t:
            t = _re.sub(r'_([A-Za-z0-9\u0370-\u03ff]+)', lambda m: f'<tspan dy="2.4" font-size="72%">{m.group(1)}</tspan><tspan dy="-2.4">\u200b</tspan>', t)
        if 'DejaVu' not in t and _re.search('[\u0300-\u036f\u20d0-\u20ff\u1e00-\u1eff]', t):
            t = _re.sub('(.[\u0300-\u036f\u20d0-\u20ff]+|[\u1e00-\u1eff])', lambda m: f'<tspan font-family="DejaVu Sans">{m.group(1)}</tspan>', t)
        return s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" fill="{COL[c]}"{" font-style=\"italic\"" if it else ""} text-anchor="{anchor}">{t}</text>')
    def path(s, d, c='k', w=1.8, dash=False, fill='none', arrow=False):
        return s.add(f'<path d="{d}" fill="{fill}" stroke="{COL[c]}" stroke-width="{w}"{" stroke-dasharray=\"5 3\"" if dash else ""}{f" marker-end=\"url(#{MK[c]})\"" if arrow else ""}/>')
    def poly(s, pts, c='k', w=1.8, dash=False, fill='none'):
        return s.add(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{COL[c]}" stroke-width="{w}"{" stroke-dasharray=\"5 3\"" if dash else ""}/>')
    def curve(s, f, x0, x1, n=40, c='k', w=1.8, dash=False):
        return s.poly([f(x0 + (x1 - x0) * i / n) for i in range(n + 1)], c, w, dash)
    def ball(s, x, y, r=9, lab=None, c='k'):
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="url(#ball)" stroke="{COL[c]}"/>')
        if lab: s.text(x, y + 3.5, lab, c, 9, True, 'middle')
        return s
    def dot(s, x, y, c='k', r=3):
        return s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{COL[c]}"/>')
    def block(s, x, y, w, h, lab=None):
        s.add(cart(x, y, w, h))
        if lab: s.text(x + w / 2, y + h / 2 + 4, lab, 'k', 11, True, 'middle')
        return s
    def incline(s, x, y, w, h, ang_lab=None):
        s.add(f'<polygon points="{x},{y} {x+w},{y} {x+w},{y-h}" fill="#d7c8a8" stroke="#8a7650" stroke-width="1.4"/>')
        if ang_lab: s.text(x + 30, y - 5, ang_lab, 'g', 9.5, True)
        return s
    def floor(s, x1, x2, y, c='k'):
        return s.line(x1, y, x2, y, c, 1.6)
    def wall(s, x, y1, y2):
        return s.add(f'<rect x="{x-4}" y="{y1}" width="8" height="{y2-y1}" fill="#cfd6df" stroke="#5a6a79"/>')
    def spring(s, x1, y1, x2, y2, n=8, a=6, c='g'):
        L = _m.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L; px, py = -uy, ux
        pts = [(x1, y1)] + [(x1 + ux * L * (i + .5) / n / 1 * 1 + px * a * (1 if i % 2 else -1), y1 + uy * L * (i + .5) / n + py * a * (1 if i % 2 else -1)) for i in range(n)] + [(x2, y2)]
        return s.poly(pts, c, 1.5)
    def pulley(s, x, y, r=12):
        return s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e9eef5" stroke="#1b2430" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="2" fill="#1b2430"/>')
    def axes(s, x0, y0, w, h, xl='x', yl='y'):
        s.add(f'<line x1="{x0}" y1="{y0}" x2="{x0+w}" y2="{y0}" stroke="#5a6a79" marker-end="url(#ak)"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0-h}" stroke="#5a6a79" marker-end="url(#ak)"/>')
        s.text(x0 + w - 4, y0 + 12, xl, 'k', 10, True); s.text(x0 - 12, y0 - h + 8, yl, 'k', 10, True)
        return s
    def circle(s, x, y, r, c='k', dash=False, fill='none', w=1.6):
        return s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{COL[c]}" stroke-width="{w}"{" stroke-dasharray=\"4 3\"" if dash else ""}/>')
    def ellipse(s, x, y, rx, ry, c='k', dash=False, fill='none'):
        return s.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{COL[c]}" stroke-width="1.5"{" stroke-dasharray=\"5 3\"" if dash else ""}/>')
    def rect(s, x, y, w, h, c='k', fill='none', dash=False):
        return s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{COL[c]}" stroke-width="1.4"{" stroke-dasharray=\"4 3\"" if dash else ""}/>')
    def n(s, x, y, k, c='k'):
        return s.add(num(x, y, k, COL[c]))
    def raw(s, x): return s.add(x)
    def svg(s):
        e = eye(*s.eye) if s.eye else ''
        return svg(420, 186, s.R[0] + ''.join(s.b) + e + s.R[1])

# ── spec 速寫 ──
def L(id, hand, eq, **k): return dict(id=id, kind='law', hand=hand, eq=eq, **k)
def N(id, c, hand, eq, circ=None, **k): return dict(id=id, kind='nd', c=c, hand=hand, eq=eq, circ=circ, **k)
def RS(id, c, hand, eq, circ=None, **k): return dict(id=id, kind='res', c=c, hand=hand, eq=eq, circ=circ, **k)
def A(id, eq, circ=None, hand=None, **k): return dict(id=id, kind='ans', c='teal', hand=hand, eq=eq, circ=circ, **k)
def row(*cells, cols=None, mt=9):
    d = dict(cells=list(cells), mt=mt)
    if cols: d['cols'] = cols
    return d
NOTES = [('物理定律', 'first'), ('拆解<br>計算過程', 'circ'), ('合併・化簡', 'last')]
NOTES_DEF = [('定義', 'first'), ('拆解<br>計算過程', 'circ'), ('合併・化簡', 'last')]
def D(key, title, t, goal, fig, stand, rows, edges, ul=(), notes=None, photos=()):
    return dict(key=key, title=title, t=t, goal=goal, fig=fig, stand=stand, rows=rows, edges=edges, ul=list(ul), notes=notes or NOTES, photos=list(photos))

def emit(S, tag, title):
    import json as _pj, os as _po, re as _pr
    if _po.path.exists('photos_r1.json') and not _po.environ.get('NOUPH'):
        _U = {1: _pj.load(open('photos_r1.json')), 2: _pj.load(open('photos_r2.json'))}
        for x in S:
            k = _pr.sub(r'^(LEC|L)', '', x['key'])
            x['uph'] = {}
            for _m_ in (1, 2):
                if k in _U[_m_]:
                    v = _U[_m_][k]
                    cue = _pr.sub(r'（[^（）]*\.(?:jpe?g|png|svg|JPE?G|PNG)）', '', v.get('cue', ''))
                    x['uph'][_m_] = dict(path=v['path'], w=v['w'], h=v['h'], cue=cue, rel=v.get('rel', ''))
    if _po.path.exists('photos.json'):
        _PH = _pj.load(open('photos.json'))
        for x in S:
            k = _pr.sub(r'^(LEC|L)', '', x['key'])
            if not x.get('photos') and k in _PH: x['photos'] = [(_PH[k]['path'], _PH[k]['cap'])]
    for m, k in (('full', 1), ('drill', 2)):
        open(f'{tag}_{k}.html', 'w').write(doc(S, m, title))
    import json as _jj
    _jj.dump([dict(key=x['key'], title=x['title'], goal=x['goal']) for x in S], open(f'{tag}_meta.json', 'w'), ensure_ascii=False)
    print('ok', tag, len(S))
