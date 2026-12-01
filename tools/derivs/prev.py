# usage: python3 prev.py out.png cols 07:D3 11:D4,D5 ...   → render only the 放映室 figures
import sys, re, os
out = sys.argv[1]; cols = int(sys.argv[2]); cells = ''
base = ''.join(open(f).read() + '\n' for f in ('_head.py', '_data06.py', '_cssp.py', 'engine.py', 'figlib.py'))
for a in sys.argv[3:]:
    n, ds = a.split(':'); ds = ds.split(',')
    src = base + open(f'specs{n}.py').read() + '\n'
    src = re.sub(r'\nemit\(S,[^\n]*\n', '\n', src)
    g = {}; exec(compile(src, f'gen_{n}', 'exec'), g)
    for x in g['S']:
        k = x['key'].split()[-1]
        if k in ds or ds == ['all']:
            cells += f'<div class="c"><div class="t">{x["key"]}　{x["title"]}</div>{x["fig"]}</div>'
W = 430
html = f'''<!doctype html><meta charset="utf-8"><style>body{{margin:6px;font-family:"Noto Sans CJK TC",sans-serif;background:#fff}}.g{{display:grid;grid-template-columns:repeat({cols},{W}px);gap:6px}}.c svg{{width:{W}px;height:auto;border:1px solid #ccd}}.t{{font-size:11px;color:#333}}</style><div class="g">{cells}</div>'''
open('_pv.html', 'w').write(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': W * cols + 6 * cols + 12, 'height': 300}, device_scale_factor=1.6)
    pg.goto('file://' + os.path.abspath('_pv.html')); pg.wait_for_timeout(300)
    pg.screenshot(path=out, full_page=True); b.close()
print(out)
