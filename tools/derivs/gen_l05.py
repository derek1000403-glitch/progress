# L05 推導 PDF（節奏版）產生器：同一份資料產生 完整版 / 接話版 / 默寫版
import html
from mods_l05 import MODS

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

# ---------- 資料 ----------
# 拍：v=視角, sw=換視角(from,to), thing=出來的東西, why=原因, eq=式子(latex 或 None), mod=數學模組
D = []

D.append(dict(
 key='D1', title='等加速度的三條式子', t='影片 44:00–52:00',
 goal=r'由 $a=$ 定值，推出 $v=v_0+at$、$x-x_0=v_0t+\tfrac12at^2$、$v^2=v_0^2+2a\Delta x$',
 stand='站在直線軌道旁邊，像看桌上的小車實驗', fig=FIG1,
 beats=[
  dict(v='桌子旁邊', thing='小車在 $x_0$，初速箭頭 ① 往右', why='題目給的 $t=0$ 狀態', eq=r'x(0)=x_0,\ v(0)=v_0'),
  dict(v='桌子旁邊', thing='加速度箭頭 ② 刺出來，長度永遠不變', why='等加速度＝固定改變速度', eq=r'a=\dfrac{dv}{dt}=\text{定值}'),
  dict(v='數學模組', thing='把 $a=\\frac{dv}{dt}$ 拉出去算', why='分離變數：同類擺一邊、兩邊積分', eq=None, mod=dict(
     name='M1', src='第 2 拍',
     s=[('框起來', r'\boxed{a=\dfrac{dv}{dt}}'),
        ('打開', r'a\,dt=dv\ \Rightarrow\ \textstyle\int a\,dt=\int dv\ \Rightarrow\ at+C_1=v+C_2'),
        ('配對', r'\textcolor{#be185d}{C_1、C_2}\ \text{併成一個}\ C:\ v=at+C'),
        ('常數逼出來', r'\text{代 } t=0:\ v(0)=\textcolor{#be185d}{C}\ \Rightarrow\ C=v_0'),
        ('結果', r'\boxed{v=v_0+at}')], back='送回第 4 拍', why={'配對': '常數不會算 → 代 t=0 逼出來'})),
  dict(v='桌子旁邊', thing='速度箭頭 ① 隨時間一格一格變長', why='每秒加同樣多的 $a$', eq=r'v=v_0+at=\dfrac{dx}{dt}'),
  dict(v='數學模組', thing='把 $\\frac{dx}{dt}=v_0+at$ 拉出去算', why='同一招：分離變數', eq=None, mod=dict(
     name='M2', src='第 4 拍',
     s=[('框起來', r'\boxed{\dfrac{dx}{dt}=v_0+at}'),
        ('打開', r'dx=(v_0+at)\,dt\ \Rightarrow\ x=v_0t+\tfrac12at^2+C'),
        ('常數逼出來', r'\text{代 } t=0:\ x(0)=\textcolor{#be185d}{C}=x_0'),
        ('結果', r'\boxed{x-x_0=v_0t+\tfrac12at^2}')], back='送回第 6 拍')),
  dict(sw=('桌子旁邊', '不看時間（題目沒給 $t$、也不問 $t$）'), thing='時間 $t$ 從畫面上消失', why='不需要時間的資訊，就把 $t$ 換掉', eq=None, mod=dict(
     name='M3', src='第 6 拍',
     s=[('框起來', r'\text{從 M1 拿 }\boxed{t=\dfrac{v-v_0}{a}}'),
        ('打開', r'x-x_0=v_0\Big(\dfrac{v-v_0}{a}\Big)+\dfrac12a\Big(\dfrac{v-v_0}{a}\Big)^2'),
        ('配對', r'\text{兩邊乘 }2a:\ 2a\Delta x=2v_0v-2v_0^2+v^2-2vv_0+v_0^2'),
        ('結果', r'\textcolor{#be185d}{2v_0v\ \text{與}\ -2vv_0\ \text{抵消}}\ \Rightarrow\ \boxed{v^2=v_0^2+2a\Delta x}')], back='三條式子收齊')),
 ],
 check='速度是斜直線、位置是拋物線；不要時間 → 用第三條。'))

D.append(dict(
 key='D2', title='阻力和速度成正比 $a=-kv$', t='影片 58:00–71:00',
 goal=r'初速 $v_0$，$a=-kv$。速度減成 $\tfrac{v_0}{n}$ 時，已走距離 ÷ 總共能走的距離 ＝ ？',
 stand='站在桌子旁邊看小球往右滾', fig=FIG2,
 beats=[
  dict(v='桌子旁邊', thing='小球往右，速度箭頭 ①', why='題目給的初速；只在乎走多遠，不妨設起點 $x=0$', eq=r'v(0)=v_0,\ x(0)=0'),
  dict(v='桌子旁邊', thing='阻力箭頭 ② 往左刺出，長度跟 ① 成正比', why='阻力和速度成正比，方向相反', eq=r'a=\dfrac{dv}{dt}=-kv'),
  dict(v='數學模組', thing='把 $\\frac{dv}{dt}=-kv$ 拉出去算', why='分離變數：$v$ 的擺一邊、$t$ 的擺一邊', eq=None, mod=dict(
     name='M1', src='第 2 拍',
     s=[('框起來', r'\boxed{\dfrac{dv}{dt}=-kv}'),
        ('打開', r'\dfrac{dv}{v}=-k\,dt\ \Rightarrow\ \ln v=-kt+C'),
        ('配對', r'v=e^{-kt+C}=\textcolor{#be185d}{C_0}e^{-kt}\quad(\text{代 }t=0:\ C_0=v_0)'),
        ('結果', r'\boxed{v=v_0e^{-kt}}\quad\text{（一式）}')], back='送回第 4 拍')),
  dict(v='桌子旁邊', thing='速度箭頭 ① 越來越短，但永遠不會變成 0', why='$e^{-kt}>0$，永遠往右走', eq=r'v=v_0e^{-kt}=\dfrac{dx}{dt}'),
  dict(v='數學模組', thing='把 $\\frac{dx}{dt}=v_0e^{-kt}$ 拉出去算', why='再用一次老招', eq=None, mod=dict(
     name='M2', src='第 4 拍',
     s=[('框起來', r'\boxed{dx=v_0e^{-kt}\,dt}'),
        ('打開', r'x=-\dfrac{v_0}{k}e^{-kt}+C'),
        ('常數逼出來', r'\text{代 }t=0,\ x=0:\ \textcolor{#be185d}{C=\dfrac{v_0}{k}}'),
        ('結果', r'\boxed{x=\dfrac{v_0}{k}\big(1-e^{-kt}\big)}\quad\text{（二式）}')], back='送回第 6 拍')),
  dict(sw=('桌子旁邊', '看 $x$-$t$ 圖'), thing='曲線往上爬、越爬越平，靠近一條水平線', why='$t\\to\\infty$ 時 $e^{-kt}\\to0$；$a=-kv<0$ 所以凹口向下', eq=r'x_{\max}=\dfrac{v_0}{k}'),
  dict(sw=('$x$-$t$ 圖', '回到桌子旁邊，盯住 $v=\\frac{v_0}{n}$ 那一刻'), thing='那一刻的時間叫 $t_1$', why='題目指定的瞬間', eq=r'\dfrac{v_0}{n}=v_0e^{-kt_1}\ \Rightarrow\ e^{-kt_1}=\dfrac1n', note='用的是一式'),
  dict(v='數學模組', thing='$t_1$ 不用解出來，$e^{-kt_1}$ 整包代', why='二式裡本來就只有 $e^{-kt}$ 這一包', eq=None, mod=dict(
     name='M3', src='第 7 拍',
     s=[('框起來', r'\text{二式：}\ x(t_1)=\dfrac{v_0}{k}\big(1-\boxed{e^{-kt_1}}\big)'),
        ('配對', r'\boxed{e^{-kt_1}}\ \leftarrow\ \dfrac1n\quad\text{（從第 7 拍送過來）}'),
        ('結果', r'x(t_1)=\dfrac{v_0}{k}\cdot\dfrac{n-1}{n}'),
        ('比例', r'\dfrac{x(t_1)}{x_{\max}}=\boxed{\dfrac{n-1}{n}}')], back='答案', why={'比例': '$\\frac{v_0}{k}$ 上下約掉'})),
 ],
 check='$n=2$：速度剩一半時，已經走了總距離的一半。'))

D.append(dict(
 key='D3', title='拋體運動與軌跡', t='影片 118:00–158:00',
 goal=r'從原點以 $v_0$、仰角 $\theta$ 拋出：寫出 $x(t)$、$y(t)$，再求軌跡 $y(x)$',
 stand='站在側面平視，球從左下往右上飛', fig=FIG3,
 beats=[
  dict(v='側面平視', thing='初速箭頭 ① 從原點射出，仰角 $\\theta$', why='題目給的', eq=None),
  dict(v='側面平視', thing='① 拆成水平、鉛直兩根分量 ②', why='向量可以分量各自處理', eq=r'v_{0x}=v_0\cos\theta,\ \ v_{0y}=v_0\sin\theta'),
  dict(sw=('側面平視', '只看水平方向（假裝看不到 $y$）'), thing='水平方向沒有任何箭頭刺出來', why='重力是垂直的；$x$ 歸 $x$、$y$ 歸 $y$', eq=r'x=v_0\cos\theta\cdot t'),
  dict(sw=('只看水平', '只看鉛直方向'), thing='重力箭頭 ④ 往下刺', why='地球在拉，$a=-g$', eq=r'y=v_0\sin\theta\cdot t-\tfrac12gt^2'),
  dict(sw=('只看鉛直', '外星人看 10 張疊起來的照片'), thing='一條拋物線，但分不出哪張是哪個時刻', why='疊在一起就失去 $t$ 的資訊', eq=None, mod=dict(
     name='M1', src='第 5 拍',
     s=[('框起來', r'\text{從第 3 拍拿 }\boxed{t=\dfrac{x}{v_0\cos\theta}}'),
        ('打開', r'y=v_0\sin\theta\cdot\dfrac{x}{v_0\cos\theta}-\dfrac12g\Big(\dfrac{x}{v_0\cos\theta}\Big)^2'),
        ('配對', r'\textcolor{#be185d}{v_0}\ \text{約掉},\ \ \textcolor{#be185d}{\dfrac{\sin\theta}{\cos\theta}=\tan\theta}'),
        ('結果', r'\boxed{y=x\tan\theta-\dfrac{g\,x^2}{2v_0^2\cos^2\theta}}')], back='軌跡')),
 ],
 check='這條軌跡的前提：從 $(0,0)$ 出發、向右、仰角 $\\theta$、重力朝 $-y$。前提不合就不能直接套。'))

D.append(dict(
 key='D4', title='斜坡上的拋射（例題一）', t='影片 158:00–171:00',
 goal=r'坡角 $\theta$，從坡底 $O$ 以 $v_0$、相對坡面 $\alpha$ 射出，落在坡上 $A$。求 (1) 著地時間 (2) $OA$ (3) 射最遠的 $\alpha$',
 stand='站在山坡的側面', fig=FIG4,
 beats=[
  dict(v='坡的側面', thing='斜坡 ①，傾角 $\\theta$；$x$ 軸架水平', why='題目給的；水平架軸，重力才只在 $y$', eq=None),
  dict(v='坡的側面', thing='初速箭頭 ②，跟坡面夾 $\\alpha$', why='$\\alpha$ 是相對坡面量的', eq=r'\text{真正的拋角}=\alpha+\theta'),
  dict(sw=('坡的側面', '只看水平'), thing='水平沒有箭頭', why='要時間，就從 $x(t)$、$y(t)$ 下手', eq=r'x=v_0\cos(\alpha+\theta)\,t'),
  dict(sw=('只看水平', '只看鉛直'), thing='重力箭頭 ④ 往下刺', why='地球在拉', eq=r'y=v_0\sin(\alpha+\theta)\,t-\tfrac12gt^2'),
  dict(sw=('只看鉛直', '回到坡的側面，盯住落點'), thing='落點 $A$ ⑤ 在坡上', why='落地必須落在斜面上', eq=r'\begin{aligned}OA\cos\theta&=v_0\cos(\alpha+\theta)\,t &&\text{（一）}\\ OA\sin\theta&=v_0\sin(\alpha+\theta)\,t-\tfrac12gt^2 &&\text{（二）}\end{aligned}'),
  dict(v='數學模組', thing='(一) ÷ (二)', why='$OA$ 消掉、$t$ 約掉一個，只剩 $t$ 一個未知', eq=None, mod=dict(
     name='M1', src='第 5 拍',
     s=[('框起來', r'\dfrac{\cos\theta}{\sin\theta}=\dfrac{v_0\cos(\alpha+\theta)}{v_0\sin(\alpha+\theta)-\tfrac12gt}'),
        ('打開', r'\text{交叉相乘，有 } t \text{ 的擺一邊：}\ \tfrac12g\cos\theta\,t=v_0\big[\sin(\alpha+\theta)\cos\theta-\cos(\alpha+\theta)\sin\theta\big]'),
        ('配對', r'\textcolor{#be185d}{\sin(A-B)}:\ \sin\big((\alpha+\theta)-\theta\big)=\sin\alpha'),
        ('結果', r'\boxed{t=\dfrac{2v_0\sin\alpha}{g\cos\theta}}\quad\text{（三）}')], back='送回第 7 拍（代回 (一)）', why={'配對': '和角公式的減法'})),
  dict(v='坡的側面', thing='把 (三) 送回 (一)，$OA$ 出來', why='(一) 裡只剩 $OA$ 一個未知', eq=r'\boxed{OA=\dfrac{2v_0^2\sin\alpha\cos(\alpha+\theta)}{g\cos^2\theta}}'),
  dict(sw=('坡的側面', '轉動發射角 $\\alpha$，看落點跑遠跑近'), thing='$\\alpha$ 從小變大，落點先遠後近，只有一個最遠', why='能選的是拋射角 → 對 $\\alpha$ 微分', eq=None, mod=dict(
     name='M2', src='第 8 拍',
     s=[('框起來', r'OA\propto\boxed{\sin\alpha\cos(\alpha+\theta)}\quad(\textcolor{#be185d}{2,\ g,\ v_0^2,\ \cos^2\theta}\ \text{礙事的先離開})'),
        ('打開', r'\dfrac{d}{d\alpha}:\ \cos\alpha\cos(\alpha+\theta)-\sin\alpha\sin(\alpha+\theta)=0'),
        ('配對', r'\textcolor{#be185d}{\cos(A+B)}:\ \cos(2\alpha+\theta)=0'),
        ('結果', r'2\alpha+\theta=90^\circ\ \Rightarrow\ \boxed{\alpha=\dfrac{\pi}{4}-\dfrac{\theta}{2}}')], back='答案', why={'打開': '常數不影響極值位置'})),
 ],
 check='$\\theta=0$（平地）→ $\\alpha=45^\\circ$。要時間 → 從 $x(t)$、$y(t)$ 下手；只要落點 → 用軌跡式。'))

D.append(dict(
 key='D5', title='向四面八方射出的小球（例題二）', t='影片 171:00–181:00',
 goal=r'原點同時以相同速率 $v_0$ 向各方向射出小球（重力朝 $-z$）。證明任何時刻都在同一個球面上，求球心與半徑',
 stand='站在放映室中間的原點旁邊', fig=FIG5,
 beats=[
  dict(v='原點旁邊', thing='任選一顆球：初速箭頭 ①，跟 $z$ 軸夾 $\\theta$', why='隨便選一顆，證明對每一顆都成立', eq=r'v_z=v_0\cos\theta'),
  dict(sw=('原點旁邊', '從正上方往下看 $xy$ 平面'), thing='① 的影子 ②，長 $v_0\\sin\\theta$，跟 $x$ 軸夾 $\\varphi$', why='要先投影到 $xy$ 平面，才讀得出 $x$、$y$', eq=r'v_x=v_0\sin\theta\cos\varphi,\ \ v_y=v_0\sin\theta\sin\varphi'),
  dict(sw=('正上方', '回到側面看 $z$'), thing='重力箭頭 ③ 往 $-z$ 刺', why='重力只在 $z$：$x$、$y$ 等速，$z$ 等加速', eq=r'\begin{aligned}x&=v_0\sin\theta\cos\varphi\,t,\quad y=v_0\sin\theta\sin\varphi\,t\\ z&=v_0\cos\theta\,t-\tfrac12gt^2\end{aligned}'),
  dict(v='數學模組', thing='把 $\\theta$、$\\varphi$ 消掉', why='湊平方，讓 $\\sin^2+\\cos^2=1$ 吃掉角度', eq=None, mod=dict(
     name='M1', src='第 3 拍',
     s=[('框起來', r'\boxed{x^2+y^2}\quad\text{和}\quad\boxed{z+\tfrac12gt^2}'),
        ('打開', r'x^2+y^2=v_0^2\sin^2\theta\,t^2(\textcolor{#be185d}{\cos^2\varphi+\sin^2\varphi})=v_0^2\sin^2\theta\,t^2'),
        ('配對', r'(z+\tfrac12gt^2)^2=v_0^2\cos^2\theta\,t^2\ \Rightarrow\ \text{相加：}\ v_0^2t^2(\textcolor{#be185d}{\sin^2\theta+\cos^2\theta})'),
        ('結果', r'\boxed{x^2+y^2+\big(z+\tfrac12gt^2\big)^2=(v_0t)^2}')], back='送回第 5 拍', why={'打開': '$\\cos^2\\varphi+\\sin^2\\varphi=1$', '配對': '$\\sin^2\\theta+\\cos^2\\theta=1$'})),
  dict(sw=('側面', '退後看整個放映室'), thing='所有球都在一個紫色球面上 ⑤', why='式子裡沒有 $\\theta$、$\\varphi$ → 選哪顆都一樣', eq=r'\text{球心 }(0,0,-\tfrac12gt^2),\ \text{半徑 }v_0t'),
  dict(v='退後看全場', thing='球心往下掉、球面一邊長大', why='球心做自由落體；半徑以 $v_0t$ 長大', eq=None),
 ],
 check='$\\theta$ 從 $z$ 軸量下來（不是仰角）：水平投影是 $\\sin\\theta$、$z$ 是 $\\cos\\theta$。'))

BL = '<span class="bl">　　　　　　</span>'

def beat_rows(d, mode):
    out = []; n = 0
    for b in d['beats']:
        n += 1
        if b.get('sw'):
            a, c = b['sw']
            out.append(f'<div class="sw"><span class="swk">換視角</span>{a}<span class="arr">→</span><b>{c}</b></div>')
            view = c
        else:
            view = b['v']
        mod = b.get('mod')
        cls = 'beat mod-beat' if view == '數學模組' else 'beat'
        why = b['why'] if mode == 'full' else BL
        eq = ''
        if b.get('eq'):
            eq = f'$${b["eq"]}$$' if mode == 'full' else '<div class="blank-eq">式子：</div>'
        note = f'<span class="cite">↩ {b["note"]}</span>' if b.get('note') and mode == 'full' else ''
        vtag = '' if b.get('sw') else f'<span class="vw">{view}</span>'
        out.append(f'''<div class="{cls}"><div class="bn">{n}</div><div class="bb">
<div class="line1">{vtag}<span class="thing">{b["thing"]}</span>{note}</div>
<div class="why"><span class="wk">原因</span>{why}</div>{eq}''')
        if mod:
            out.append(module(dict(mod, s3=MODS.get((d['key'], mod['name']))), mode))
        out.append('</div></div>')
    return '\n'.join(out)

def module(m, mode):
    rows = []
    steps = m.get('s3') or [(a, b, m.get('why', {}).get(a)) for a, b in m['s']]
    for i, st in enumerate(steps):
        lab, tex = st[0], st[1]; why = None
        last = i == len(steps) - 1
        wtxt = f'<span class="mwhy">{why}</span>' if why and mode == 'full' else ''
        body = f'$${tex}$$' if (mode == 'full' or i == 0) else '<div class="blank-eq"></div>'
        cont = ' cont' if not lab else ''
        rows.append(f'<div class="ms{cont}"><span class="mk{" mres" if last else ""}">{lab}</span><div class="mb">{body}{wtxt}</div></div>')
    if mode != 'full':
        rows = rows[:1] + [f'<div class="ms"><span class="mk"></span><div class="mb"><div class="blank-eq tall"></div></div></div>']
    return f'''<div class="module"><div class="mh"><span class="mname">數學模組 {m["name"]}</span>從{m["src"]}拉出來</div>
{''.join(rows)}<div class="back">↩ {m["back"]}</div></div>'''

def deriv_block(d, mode, first):
    head = f'''<div class="dh"><span class="dk">{d["key"]}</span><span class="dt">{d["title"]}</span><span class="tm">{d["t"]}</span></div>
<div class="goal"><span class="lbl" style="--c:var(--red)">目標</span>{d["goal"]}</div>'''
    stage = f'''<div class="stage"><div class="fig">{d["fig"]}</div><div class="stand"><span class="lbl" style="--c:var(--violet)">你站在哪</span>{d["stand"]}</div></div>''' if True else f'<div class="stand1"><span class="lbl" style="--c:var(--violet)">你站在哪</span>{d["stand"]}</div>'
    chk = f'<div class="chk"><span class="lbl" style="--c:var(--teal)">回頭檢查</span>{d["check"]}</div>' if mode == 'full' else ''
    return f'<section class="deriv">{head}{stage}<div class="beats">{beat_rows(d, mode)}</div>{chk}</section>'

CSS = open('base.css.html').read().replace('@page{size:120mm 213mm;margin:9mm 7mm 11mm 7mm}', '@page{size:A4;margin:12mm 13mm 14mm 13mm}').replace('font-size:9.6pt', 'font-size:10.4pt')
CSS = CSS.replace('</style>', '''
.pb{break-before:page}
.deriv{margin-top:6mm;padding-top:3mm;border-top:2.5px solid var(--ink)}
.deriv .dh{break-after:avoid}
.goal,.stage{break-after:avoid}
.dh{display:flex;align-items:baseline;gap:2.5mm;background:var(--ink);color:#fff;border-radius:2mm;padding:2mm 3.5mm;margin-bottom:2mm}
.dk{font-family:"Noto Serif CJK TC",serif;font-size:16pt;font-weight:700;line-height:1}
.dt{font-size:13.5pt;font-weight:700}
.dt .katex{color:#fff}
.dh .tm{margin-left:auto;font-size:8pt;opacity:.75;white-space:nowrap}
.goal{background:#fff6f5;border:1.3px solid #e8a39c;border-radius:2mm;padding:1.8mm 3mm;margin:2mm 0}
.stage{display:grid;grid-template-columns:1.6fr 1fr;gap:3mm;align-items:center;margin:1.5mm 0 1.5mm;break-inside:avoid}
.stand,.stand1{font-size:9.6pt;line-height:1.6}
.stand1{margin:1.5mm 0 2.5mm}
.beats{margin-top:1mm}
.beat{display:grid;grid-template-columns:9mm 1fr;gap:2.5mm;padding:1.1mm 0;border-bottom:1px dashed var(--line);break-inside:avoid}
.bn{font-family:"Noto Serif CJK TC",serif;font-size:15pt;font-weight:700;color:#fff;background:var(--blue);border-radius:50%;width:8.5mm;height:8.5mm;display:flex;align-items:center;justify-content:center;line-height:1}
.mod-beat .bn{background:var(--pink)}
.line1{font-size:10.6pt;line-height:1.55}
.vw{display:inline-block;font-size:7.8pt;color:var(--violet);border:1px solid #cbbde9;background:#f7f5fc;border-radius:3mm;padding:0 1.8mm;margin-right:1.8mm;line-height:1.6;vertical-align:1px}
.thing{font-weight:700}
.why{font-size:9.6pt;color:#3d4a57;margin-top:.6mm}
.wk{display:inline-block;font-size:7.6pt;font-weight:700;color:var(--amber);border:1px solid #f0d9b5;background:#fdf6ec;border-radius:1mm;padding:0 1.3mm;margin-right:1.6mm;line-height:1.55;vertical-align:1px}
.cite{display:inline-block;font-size:7.8pt;color:var(--pink);border:1px solid #f3b6cf;border-radius:3mm;padding:0 1.6mm;margin-left:1.6mm;vertical-align:1px}
.sw{margin:1.8mm 0 .3mm 11.5mm;font-size:9.4pt;color:var(--violet);border-top:1.6px solid #cbbde9;padding-top:1.2mm;break-after:avoid}
.swk{display:inline-block;font-size:8pt;font-weight:700;color:#fff;background:var(--violet);border-radius:1mm;padding:0 1.8mm;margin-right:2mm;line-height:1.65}
.sw .arr{margin:0 1.8mm;font-weight:700}
.module{border:1.5px solid #f3b6cf;background:#fff8fb;border-radius:2mm;padding:1.2mm 2.8mm 1.6mm;margin:2mm 0 .5mm}
.mh{font-size:8.6pt;color:var(--pink);margin-bottom:.6mm}
.mname{display:inline-block;font-weight:700;color:#fff;background:var(--pink);border-radius:1mm;padding:0 1.6mm;margin-right:1.8mm;line-height:1.6}
.ms{display:grid;grid-template-columns:17mm 1fr;gap:2mm;align-items:center;padding:.4mm 0;border-bottom:1px dotted #f3c9da}
.ms:last-of-type{border-bottom:none}
.mk{font-size:7.8pt;font-weight:700;color:var(--pink);text-align:right}
.mk.mres{color:var(--blue)}
.mb .katex-display{margin:.6mm 0;text-align:left}
.mb .katex-display>.katex{text-align:left}
.mwhy{display:inline-block;font-size:7.8pt;color:var(--pink);margin-left:1mm}
.back{text-align:right;font-size:8.6pt;font-weight:700;color:var(--pink);margin-top:.6mm}
.chk{margin-top:3mm;background:#effaf8;border:1px solid #bfe6df;border-radius:2mm;padding:1.8mm 3mm;break-inside:avoid}
.bl{min-width:40mm}
.blank-eq{border:1px dashed #b9c4d0;border-radius:1.5mm;height:9mm;margin:1mm 0;font-size:7.8pt;color:#8a96a3;padding:.6mm 1.6mm}
.partcover{border:2px solid var(--ink);border-radius:3mm;padding:2.5mm 4mm;margin:0 0 2mm}
.partcover h2{margin:0 0 1mm;font-family:"Noto Serif CJK TC",serif;font-size:17pt}
.drill td{height:9mm}
.katex-display{overflow:hidden;padding:0 3mm}
.gR,.gL{color:#be185d}
.gL{text-shadow:2px 0 rgba(190,24,93,.4),4px 0 rgba(190,24,93,.22),6px 0 rgba(190,24,93,.1)}
.gR{text-shadow:-2px 0 rgba(190,24,93,.4),-4px 0 rgba(190,24,93,.22),-6px 0 rgba(190,24,93,.1)}
.mod-beat{break-inside:auto}
.module{break-inside:auto}
.ms{break-inside:avoid}
.nw{color:#0f766e;background:#d9f2ee;border-radius:2px}
.ms.cont{border-top:none}
.ms.cont .mb .katex-display{margin-top:0}
.leg{float:right;font-size:7.4pt;color:var(--muted)}
.gdemo{color:#be185d;font-weight:700;text-shadow:-2px 0 rgba(190,24,93,.35),-4px 0 rgba(190,24,93,.18)}
.ndemo{color:#0f766e;background:#d9f2ee;font-weight:700;padding:0 .8mm}
.blank-eq.tall{height:30mm}
.cx{color:#be185d}
.mb{position:relative}
.mb.hasmv .katex-display{padding-top:6mm}
.mvsvg{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
.mvs{color:#be185d}
.mvd{color:#be185d;opacity:.55;outline:1px dashed #be185d;outline-offset:1px;border-radius:2px}
</style>''')

def doc(book):
    parts = []
    parts.append(f'''<section class="cover">
<div class="kicker">物奧第一期・推導 PDF（樣品）</div>
<h1>L05　運動學與拋體：推導</h1>

<div class="src">依 LEC05 教學檔整理｜2026/11/30</div>
<table class="tbl"><tr><th>編號</th><th>推導</th><th>拍數</th></tr>
{''.join(f'<tr><td class="c">{d["key"]}</td><td>{d["title"]}</td><td class="c">{len(d["beats"])}</td></tr>' for d in D)}
</table>
</section>''')
    if book == 1:
     parts.append('<section class="pb"><div class="partcover"><h2>第一輪　完整版</h2></div></section>')
    for i, d in enumerate(D):
        if book == 1: parts.append(deriv_block(d, 'full', i == 0))
    if book == 2:
     parts.append('<section class="pb"><div class="partcover"><h2>第二輪　接話版</h2></div></section>')
    for i, d in enumerate(D):
        if book == 2: parts.append(deriv_block(d, 'drill', i == 0))
    rows = ''.join(f'<tr><td class="c">{d["key"]}</td><td>{d["goal"]}</td><td></td><td></td><td></td></tr>' for d in D)
    if book == 3: parts.append(f'''<section class="pb"><div class="partcover"><h2>第三輪　默寫</h2></div>
<table class="tbl drill"><tr><th>編號</th><th>目標</th><th class="c" style="width:16mm">第一輪</th><th class="c" style="width:16mm">第二輪</th><th class="c" style="width:16mm">第三輪</th></tr>{rows}</table>
<div class="box prob" style="margin-top:4mm"><span class="lbl">今天的習題（講義 L05）</span>
<table class="tbl drill" style="margin-top:2mm"><tr><th style="width:12mm">題</th><th>你站在哪／第一根箭頭</th><th style="width:22mm">完成</th></tr>
<tr><td class="c">Q5</td><td></td><td></td></tr><tr><td class="c">Q8</td><td></td><td></td></tr><tr><td class="c">Q10</td><td></td><td></td></tr></table></div>
</section>''')
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>L05 推導</title>
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<script src="node_modules/katex/dist/katex.min.js"></script>
<script src="node_modules/katex/dist/contrib/auto-render.min.js"></script>
{CSS}</head><body>
{''.join(parts)}
<script>
document.addEventListener('DOMContentLoaded',function(){{
  renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}],throwOnError:false,trust:true,macros:{{'\\\\gR':'\\\\htmlClass{{gR}}{{#1}}','\\\\gL':'\\\\htmlClass{{gL}}{{#1}}','\\\\nw':'\\\\htmlClass{{nw}}{{#1}}','\\\\cx':'\\\\htmlClass{{cx}}{{\\\\cancel{{#1}}}}','\\\\mvs':'\\\\htmlClass{{mvs mv#1}}{{#2}}','\\\\mvd':'\\\\htmlClass{{mvd mv#1}}{{#2}}'}}}});
  document.fonts.ready.then(function(){{
   document.querySelectorAll('.mb').forEach(function(mb){{
    var srcs=mb.querySelectorAll('.mvs'); if(!srcs.length) return;
    mb.classList.add('hasmv');
    var R=mb.getBoundingClientRect();
    var ns='http://www.w3.org/2000/svg';
    var sv=document.createElementNS(ns,'svg'); sv.setAttribute('class','mvsvg');
    sv.setAttribute('width',R.width); sv.setAttribute('height',R.height);
    sv.innerHTML='<defs><marker id="mh" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#be185d"/></marker></defs>';
    srcs.forEach(function(s){{
      var g=[].find.call(s.classList,function(c){{return /^mv\\d+$/.test(c)}});
      var a=s.getBoundingClientRect();
      mb.querySelectorAll('.mvd.'+g).forEach(function(d){{
        var b=d.getBoundingClientRect();
        var x1=a.left+a.width/2-R.left, y1=a.top-R.top+1, x2=b.left+b.width/2-R.left, y2=b.top-R.top-1;
        var top=Math.min(y1,y2)-Math.min(22,10+Math.abs(x2-x1)*0.12);
        var p=document.createElementNS(ns,'path');
        p.setAttribute('d','M'+x1+','+y1+' C'+x1+','+top+' '+x2+','+top+' '+x2+','+y2);
        p.setAttribute('fill','none'); p.setAttribute('stroke','#be185d'); p.setAttribute('stroke-width','1.3');
        p.setAttribute('marker-end','url(#mh)'); sv.appendChild(p);
      }});
    }});
    mb.appendChild(sv);
   }});
   window.__mathDone=true;
  }});
}});
</script></body></html>'''

for k in (1, 2, 3):
    open(f'l05_{k}.html', 'w').write(doc(k))
print('ok')
