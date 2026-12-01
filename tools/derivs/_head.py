# L05 推導 PDF（節奏版）產生器：同一份資料產生 完整版 / 接話版 / 默寫版
import html
from mods_l06s import MODS

E = html.escape

# ---------- 圖（放映室） ----------
ARROW_DEFS = '''<defs>
<marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#1e4fb8"/></marker>
<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#b42318"/></marker>
<marker id="ag" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#0f766e"/></marker>
<marker id="ak" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5a6a79"/></marker>
</defs>'''
def num(x, y, n, c='#1b2430'):
    return f'<circle cx="{x}" cy="{y}" r="8" fill="{c}"/><text x="{x}" y="{y+3.6}" font-size="10.5" fill="#fff" text-anchor="middle" font-weight="700">{n}</text>'
def eye(x, y, label):
    return (f'<g transform="translate({x},{y})"><ellipse rx="11" ry="6.5" fill="#fff" stroke="#5b3fa0" stroke-width="1.6"/>'
            f'<circle r="3.4" fill="#5b3fa0"/></g><text x="{x}" y="{y+18}" font-size="9" fill="#5b3fa0" text-anchor="middle">{label}</text>')
def room(x, y, w, h, dx=34, dy=-20):
    # 3D 放映室：前框、後框、四條稜、地板
    X2, Y2 = x + w, y + h
    floor = f'<polygon points="{x},{Y2} {X2},{Y2} {X2+dx},{Y2+dy} {x+dx},{Y2+dy}" fill="#e9eef5"/>'
    back = f'<rect x="{x+dx}" y="{y+dy}" width="{w}" height="{h}" fill="#f7f9fb" stroke="#b7c3d0"/>'
    edges = ''.join(f'<line x1="{a}" y1="{b}" x2="{a+dx}" y2="{b+dy}" stroke="#b7c3d0"/>' for a, b in [(x, y), (X2, y), (x, Y2), (X2, Y2)])
    grid = ''.join(f'<line x1="{x+k*w/8}" y1="{Y2}" x2="{x+k*w/8+dx}" y2="{Y2+dy}" stroke="#d5dde6" stroke-width=".7"/>' for k in range(1, 8))
    front = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#8d9aa8" stroke-width="1.2"/>'
    lab = f'<text x="{x+dx+6}" y="{y+dy+12}" font-size="9" fill="#8a96a3">3D 放映室</text>'
    return back + floor + grid + edges + lab, front
GRAD = '<radialGradient id="ball" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#9fb3c8"/></radialGradient>'
def cart(x, y, w, h, dx=10, dy=-6):
    return (f'<polygon points="{x},{y} {x+dx},{y+dy} {x+w+dx},{y+dy} {x+w},{y}" fill="#c4d2e0" stroke="#1b2430"/>'
            f'<polygon points="{x+w},{y} {x+w+dx},{y+dy} {x+w+dx},{y+h+dy} {x+w},{y+h}" fill="#a9bbcd" stroke="#1b2430"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#dbe4ee" stroke="#1b2430"/>')
def rail(x1, x2, y, dx=20, dy=-12):
    return (f'<polygon points="{x1},{y} {x2},{y} {x2+dx},{y+dy} {x1+dx},{y+dy}" fill="#d7c8a8" stroke="#8a7650"/>'
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#1b2430" stroke-width="2"/>')
def svg(w, h, body):
    return f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-height:62mm" font-family="Noto Sans CJK TC, sans-serif">{ARROW_DEFS}<defs>{GRAD}</defs>{body}</svg>'

RFIG1 = room(14,30,360,112)
FIG1 = svg(420, 150, f'''
{RFIG1[0]}
{rail(40, 360, 105)}
<line x1="70" y1="100" x2="70" y2="112" stroke="#1b2430"/><text x="70" y="124" font-size="10" text-anchor="middle">0</text>
<text x="392" y="122" font-size="11" text-anchor="end" font-style="italic">x</text>
{cart(120, 80, 44, 25)}
<line x1="142" y1="100" x2="142" y2="112" stroke="#1b2430"/><text x="142" y="124" font-size="10" text-anchor="middle">x₀</text>
<line x1="164" y1="88" x2="236" y2="88" stroke="#1e4fb8" stroke-width="2.6" marker-end="url(#ab)"/>{num(250, 86, 1, '#1e4fb8')}<text x="262" y="91" font-size="10" fill="#1e4fb8">v₀</text>
<line x1="142" y1="62" x2="196" y2="62" stroke="#b42318" stroke-width="2.6" marker-end="url(#ar)"/>{num(210, 60, 2, '#b42318')}<text x="222" y="65" font-size="10" fill="#b42318">a（長度永遠不變）</text>
{eye(330, 52, '你：桌子旁邊')}{RFIG1[1]}''')

RFIG2 = room(14,30,360,112)
FIG2 = svg(420, 150, f'''
{RFIG2[0]}
{rail(40, 360, 105)}
<text x="392" y="122" font-size="11" text-anchor="end" font-style="italic">x</text>
<circle cx="150" cy="93" r="12" fill="url(#ball)" stroke="#1b2430"/>
<line x1="162" y1="93" x2="250" y2="93" stroke="#1e4fb8" stroke-width="2.6" marker-end="url(#ab)"/>{num(264, 91, 1, '#1e4fb8')}<text x="276" y="96" font-size="10" fill="#1e4fb8">v</text>
<line x1="150" y1="68" x2="106" y2="68" stroke="#b42318" stroke-width="2.6" marker-end="url(#ar)"/>{num(92, 66, 2, '#b42318')}<text x="122" y="60" font-size="9.5" fill="#b42318">阻力（v 越短它越短）</text>
{eye(340, 52, '你：桌子旁邊')}{RFIG2[1]}''')

RFIG3 = room(14,30,360,142)
FIG3 = svg(420, 178, f'''
{RFIG3[0]}
<line x1="50" y1="140" x2="385" y2="140" stroke="#5a6a79" marker-end="url(#ak)"/><text x="382" y="155" font-size="11" font-style="italic">x</text>
<line x1="60" y1="150" x2="60" y2="22" stroke="#5a6a79" marker-end="url(#ak)"/><text x="66" y="30" font-size="11" font-style="italic">y</text>
<path d="M60,140 Q190,-20 320,140" fill="none" stroke="#1b2430" stroke-width="1.6" stroke-dasharray="5 3"/>
<line x1="60" y1="140" x2="112" y2="80" stroke="#1e4fb8" stroke-width="2.6" marker-end="url(#ab)"/>{num(122, 70, 1, '#1e4fb8')}<text x="98" y="66" font-size="10" fill="#1e4fb8">v₀</text>
<path d="M82,140 A22,22 0 0 0 74,124" fill="none" stroke="#1e4fb8"/><text x="88" y="132" font-size="10" fill="#1e4fb8">θ</text>
<line x1="60" y1="140" x2="112" y2="140" stroke="#0f766e" stroke-width="2" stroke-dasharray="4 2" marker-end="url(#ag)"/>
<line x1="60" y1="140" x2="60" y2="80" stroke="#0f766e" stroke-width="2" stroke-dasharray="4 2" marker-end="url(#ag)"/>{num(46, 106, 2, '#0f766e')}
<circle cx="250" cy="72" r="7" fill="url(#ball)" stroke="#1b2430"/>
<line x1="250" y1="79" x2="250" y2="118" stroke="#b42318" stroke-width="2.6" marker-end="url(#ar)"/>{num(264, 108, 4, '#b42318')}<text x="276" y="112" font-size="10" fill="#b42318">g</text>
{eye(350, 40, '你：側面平視')}{RFIG3[1]}''')

RFIG4 = room(14,30,360,150)
FIG4 = svg(420, 186, f'''
{RFIG4[0]}
<line x1="60" y1="155" x2="385" y2="155" stroke="#5a6a79"/>
<polygon points="60,155 370,155 392,142 82,142" fill="#ddd3bf" stroke="#8a7650"/><polygon points="370,155 392,142 392,11 370,24" fill="#cfc3a8" stroke="#8a7650"/><polygon points="60,155 82,142 392,11 370,24" fill="#e8dfcc" stroke="#8a7650"/><polygon points="60,155 370,155 370,24" fill="#efe9dd" fill-opacity=".85" stroke="#1b2430" stroke-width="1.4"/>
<path d="M110,155 A50,50 0 0 0 106,136" fill="none" stroke="#1b2430"/><text x="116" y="148" font-size="11">θ</text>{num(132, 146, 1)}
<path d="M60,155 Q165,-25 300,54" fill="none" stroke="#1b2430" stroke-width="1.6" stroke-dasharray="5 3"/>
<line x1="60" y1="155" x2="98" y2="100" stroke="#1e4fb8" stroke-width="2.6" marker-end="url(#ab)"/>{num(86, 86, 2, '#1e4fb8')}<text x="100" y="94" font-size="10" fill="#1e4fb8">v₀</text>
<path d="M96,140 A40,40 0 0 0 84,124" fill="none" stroke="#1e4fb8"/><text x="94" y="126" font-size="10" fill="#1e4fb8">α</text>
<circle cx="300" cy="54" r="4" fill="#b42318"/><text x="306" y="50" font-size="11" fill="#b42318">A</text>{num(318, 40, 5, '#b42318')}
<text x="52" y="168" font-size="11">O</text>
<line x1="300" y1="54" x2="300" y2="155" stroke="#5a6a79" stroke-dasharray="3 3"/><text x="304" y="112" font-size="9" fill="#5a6a79">OA sinθ</text>
<text x="170" y="170" font-size="9" fill="#5a6a79">OA cosθ</text>
<line x1="190" y1="62" x2="190" y2="98" stroke="#b42318" stroke-width="2.4" marker-end="url(#ar)"/>{num(204, 88, 4, '#b42318')}<text x="196" y="110" font-size="10" fill="#b42318">g</text>
{eye(70, 44, '你：坡的側面')}{RFIG4[1]}''')

RFIG5 = room(14,30,360,162)
FIG5 = svg(420, 198, f'''
{RFIG5[0]}
<line x1="190" y1="70" x2="190" y2="22" stroke="#5a6a79" marker-end="url(#ak)"/><text x="196" y="30" font-size="11" font-style="italic">z</text>
<line x1="190" y1="70" x2="300" y2="70" stroke="#5a6a79" marker-end="url(#ak)"/><text x="300" y="84" font-size="11" font-style="italic">y</text>
<line x1="190" y1="70" x2="140" y2="104" stroke="#5a6a79" marker-end="url(#ak)"/><text x="130" y="112" font-size="11" font-style="italic">x</text>
<circle cx="190" cy="70" r="3" fill="#1b2430"/>
<line x1="190" y1="70" x2="232" y2="34" stroke="#1e4fb8" stroke-width="2.4" marker-end="url(#ab)"/>{num(244, 28, 1, '#1e4fb8')}<text x="210" y="40" font-size="10" fill="#1e4fb8">v₀</text>
<path d="M190,48 A22,22 0 0 1 206,55" fill="none" stroke="#1e4fb8"/><text x="200" y="47" font-size="9" fill="#1e4fb8">θ</text>
<line x1="232" y1="34" x2="232" y2="88" stroke="#0f766e" stroke-dasharray="3 3"/><line x1="190" y1="70" x2="232" y2="88" stroke="#0f766e" stroke-width="2" stroke-dasharray="4 2" marker-end="url(#ag)"/>{num(246, 94, 2, '#0f766e')}<text x="200" y="98" font-size="9" fill="#0f766e">φ</text>
<ellipse cx="190" cy="125" rx="58" ry="58" fill="none" stroke="#5b3fa0" stroke-width="1.6"/>
<ellipse cx="190" cy="125" rx="58" ry="14" fill="none" stroke="#5b3fa0" stroke-width="1" stroke-dasharray="3 3"/>
<circle cx="190" cy="125" r="3.5" fill="#b42318"/>
<line x1="190" y1="72" x2="190" y2="120" stroke="#b42318" stroke-width="2" marker-end="url(#ar)"/>{num(176, 98, 3, '#b42318')}
<text x="252" y="128" font-size="9.5" fill="#b42318">球心：往下 ½gt²</text>
<line x1="190" y1="125" x2="244" y2="146" stroke="#5b3fa0" stroke-width="1.4"/><text x="222" y="152" font-size="9.5" fill="#5b3fa0">v₀t</text>{num(262, 160, 5, '#5b3fa0')}
{eye(345, 40, '你：退後看全場')}{RFIG5[1]}''')

