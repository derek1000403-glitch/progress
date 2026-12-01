import json, os, re, sys
tags = sys.argv[1].split(',')
d = json.load(open('/home/claude/progress/data.json'))
def exs(tag):
    n = int(tag); name = f'L{n:02d}' if n <= 22 else f'二期LEC{n}'
    return [(day['date'][5:].replace('-', '/'), q['topic'], q['q'], q['diff']) for day in d['days'] for q in day['items'] if q.get('lesson') == name and q['id'] < 15000]
secs = []
for tag in tags:
    meta = json.load(open(f'P{tag}_meta.json'))
    lname = f'L{tag}' if int(tag) <= 22 else f'LEC{tag}'
    r1 = ''.join(f'<tr><td class="c b">{m["key"].split()[-1]}</td><td>{m["title"]}<div class="g">{m["goal"]}</div></td><td></td><td class="ck"></td><td class="ck"></td><td class="ck"></td></tr>' for m in meta)
    ex = exs(tag)
    r2 = ''.join(f'<tr><td class="c">{a}</td><td>{b} {c}</td><td class="c">{e}</td><td></td><td class="ck"></td></tr>' for a, b, c, e in ex)
    t2 = f'''<h2>{lname} 習題（排程）</h2><table class="t2"><tr><th style="width:14mm">日期</th><th style="width:40mm">題目</th><th style="width:10mm">難度</th><th>你站在哪／樹根</th><th class="ck">完成</th></tr>{r2}</table>''' if ex else ''
    secs.append(f'''<section class="ls"><div class="hd"><h1>{lname}　第三輪　默寫</h1><span>不看講義，從樹根一路推到答案</span></div>
<table class="t1"><tr><th style="width:9mm">編號</th><th>題目</th><th style="width:50mm">樹根（第一行）</th><th class="ck">第一輪</th><th class="ck">第二輪</th><th class="ck">第三輪</th></tr>{r1}</table>{t2}</section>''')
html = f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>推導 默寫</title>
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<script src="node_modules/katex/dist/katex.min.js"></script><script src="node_modules/katex/dist/contrib/auto-render.min.js"></script>
<style>@page{{size:A4;margin:10mm 12mm 11mm 12mm}}html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:"Noto Sans CJK TC",sans-serif;font-size:9.4pt;color:#1b2430;margin:0;line-height:1.42}}
.ls{{break-before:page}}.ls:first-of-type{{break-before:auto}}
.hd{{display:flex;align-items:baseline;gap:3mm;background:#1b2430;color:#fff;border-radius:2mm;padding:1.6mm 3.5mm;margin-bottom:2mm}}
.hd h1{{margin:0;font-family:"Noto Serif CJK TC",serif;font-size:14pt}}.hd span{{font-size:8.4pt;opacity:.85}}
.how{{font-size:8.8pt;color:#3d4a57;margin:0 0 2mm}}
h2{{font-size:10.5pt;margin:3.5mm 0 1.4mm;border-left:4px solid #1e4fb8;padding-left:2mm}}
table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #c4ceda;padding:.8mm 1.5mm;vertical-align:middle}}
th{{background:#eef2f7;font-size:8.4pt}}.c{{text-align:center}}.b{{font-weight:700;color:#fff;background:#1e4fb8}}
.g{{font-size:7.8pt;color:#5a6a79}}.ck{{width:12mm}}.t1 td{{height:11mm}}.t2 td{{height:8mm}}tr{{break-inside:avoid}}
</style></head><body>
<div class="how" style="margin-top:0">做法：先在「樹根」欄寫下第一行（哪一條定律或定義、寫成式子），再拿白紙把整棵樹推完；推得出來才打勾。卡住就回第一輪那一頁看是哪一格卡住。寫習題前先寫「你站在哪」和「樹根是哪一條」。</div>
{''.join(secs)}
<script>document.addEventListener('DOMContentLoaded',function(){{renderMathInElement(document.body,{{delimiters:[{{left:'$',right:'$',display:false}}],throwOnError:false}});document.fonts.ready.then(function(){{window.__mathDone=true}})}});</script>
</body></html>'''
open('book3all.html', 'w').write(html); print('ok', len(secs))
