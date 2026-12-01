import sys, re, os
base = ''.join(open(f).read() + '\n' for f in ('_head.py', '_data06.py', '_cssp.py', 'engine.py', 'figlib.py'))
cells = []
for n in [f'{i:02d}' for i in range(5, 47) if i != 6]:
    src = base + open(f'specs{n}.py').read() + '\n'
    src = re.sub(r'\nemit\(S,[^\n]*\n', '\n', src)
    g = {}; exec(compile(src, f'gen_{n}', 'exec'), g)
    for x in g['S']:
        if '<tspan dy="2.4"' in x['fig'] or 'DejaVu Sans' in x['fig']:
            cells.append(f'<div class="c"><div class="t">{x["key"]}</div>{x["fig"]}</div>')
print(len(cells))
W = 330; cols = 4; per = 24
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for i in range(0, len(cells), per):
        html = f'''<!doctype html><meta charset="utf-8"><style>body{{margin:4px;font-family:"Noto Sans CJK TC",sans-serif;background:#fff}}.g{{display:grid;grid-template-columns:repeat({cols},{W}px);gap:4px}}.c svg{{width:{W}px;height:auto;border:1px solid #ccd}}.t{{font-size:10px;color:#333}}</style><div class="g">{''.join(cells[i:i+per])}</div>'''
        open('_pv.html', 'w').write(html)
        pg = b.new_page(viewport={'width': W * cols + 4 * cols + 8, 'height': 300}, device_scale_factor=1.45)
        pg.goto('file://' + os.path.abspath('_pv.html')); pg.wait_for_timeout(300)
        pg.screenshot(path=f'pvs_{i//per}.png', full_page=True); pg.close()
    b.close()
