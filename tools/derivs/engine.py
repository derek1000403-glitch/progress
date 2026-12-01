# 通用「從定律往下拆」一頁版面
# 需先 exec _head.py（room/svg/num/eye/cart）與 _tail1p.py 的前半（CSSP）
import json as _json

def E(tex, mode, keep=False, w=26):
    if mode == 'full' or keep:
        return tex if tex.startswith('<') else '$' + tex.replace('<', r'\lt ').replace('>', r'\gt ') + '$'
    return f'<span class="blk" style="width:{w}mm"></span>'

def C(lines, mode, cls=''):
    if not lines: return ''
    out = []
    for lab, body in lines:
        if mode == 'full':
            b = body if (body.startswith('<') or body == '' or '$' in body or body.startswith('!')) else f'${body}$'
            b = b[1:] if b.startswith('!') else b
            if b.startswith('$') and b.endswith('$') and b.count('$') == 2 and body == b[1:-1]: b = '$' + body.replace('<', r'\lt ').replace('>', r'\gt ') + '$'
        else:
            b = '<span class="wav">〰〰〰〰〰</span>' if body else ''
        out.append(f'<div class="cl"><span class="ck">{lab}</span>{b}</div>')
    return f'<div class="circ {cls}">{"".join(out)}</div>'

def cell(c, mode):
    kind = c.get('kind', 'nd')
    hand = f'<div class="hand{" sm" if kind!="law" else ""}">{c["hand"]}</div>' if c.get('hand') else ''
    keep = c.get('keep', kind == 'law')
    node = f'<div class="{kind} k-{c.get("c","ink")}" id="{c["id"]}n">{E(c["eq"], mode, keep, c.get("w",26))}</div>'
    circ = C(c.get('circ'), mode, 'c-' + c.get('c', 'ink'))
    side = ' side' if c.get('side') else ''
    return f'<div class="cell{side}" id="{c["id"]}" style="{c.get("st","")}">{hand}{node}{circ}</div>'

def _uph(s, mode):
    u = (s.get('uph') or {}).get(1 if mode == 'full' else 2)
    if not u: return None
    sc = min(48 / u['w'], 32 / u['h']); w, h = u['w'] * sc, u['h'] * sc
    cap = ''
    if u.get('cue') or u.get('rel'):
        cap = f'<div class="pcap"><span class="pl">配圖</span><span class="pc">{u.get("cue","")}</span><span class="pr">{u.get("rel","")}</span></div>'
    return f'<div class="uphb"><img src="{u["path"]}" style="width:{w:.2f}mm;height:{h:.2f}mm"></div>', cap

def page(s, mode):
    up = _uph(s, mode)
    ph = ''.join(f'<div class="pho"><img src="{p[0]}"><div class="cap">{p[1]}</div></div>' for p in s.get('photos', []))
    phs = f'<div class="phs n{len(s.get("photos",[]))}">{ph}</div>' if ph else ''
    rows = []
    for r in s['rows']:
        cols = r.get('cols', ' '.join(['1fr'] * len(r['cells'])))
        rows.append(f'<div class="row" style="grid-template-columns:{cols};margin-top:{round(r.get("mt",8)*0.7,2)}mm">{"".join(cell(c, mode) for c in r["cells"])}</div>')
    notes = ''.join(f'<div class="note" data-at="{a}">{t}</div>' for t, a in s.get('notes', []))
    import re as _re
    fb = {}
    for r in s['rows']:
        for c in r['cells']:
            for hid in _re.findall(r'\\htmlId\{(\w+)\}', c['eq']): fb[hid] = c['id']
    spec = _json.dumps(dict(edges=s.get('edges', []), ul=s.get('ul', []), fb=fb), ensure_ascii=False)
    return f'''<section class="pg">
<div class="dh"><span class="dk">{s["key"]}</span><span class="dt">{s["title"]}</span><span class="tm">{"第一輪 完整版" if mode=="full" else "第二輪 接話版"}　·　{s["t"]}</span></div>
<div class="goal"><span class="lbl" style="--c:var(--red)">目標</span>{s["goal"]}</div>
<div class="stage{' nph' if not ph else ''}"><div class="fig">{s["fig"]}</div>{('<div class="side uph">' + up[0] + '<div class="sr"><div class="stand"><span class="lbl" style="--c:var(--violet)">你站在哪</span>' + s["stand"] + '</div>' + up[1] + '</div></div>') if up else ('<div class="side' + ('' if ph else ' ph0') + '">' + (phs if ph else '<div class="phbox"></div>') + '<div class="stand"><span class="lbl" style="--c:var(--violet)">你站在哪</span>' + s["stand"] + '</div></div>')}</div>
<div class="tz" data-spec='{spec}'>{notes}{"".join(rows)}</div></section>'''

CSSE = CSSP.replace('</style>', '''
html,body{width:704px}
.pg{break-after:page}
.pg:last-child{break-after:auto}
.stage,.stage.nph{grid-template-columns:0.9fr 1.3fr}
.phs.n1{grid-template-columns:1fr}
.side.ph0{display:grid;grid-template-columns:48mm 1fr;gap:2.5mm;align-items:start}
.phbox{height:32mm;border:1px dashed #b9c4d0;border-radius:1.5mm;background:#fbfcfd}
.phs.n1 .pho img{height:28mm}
.side.uph{display:grid;grid-template-columns:auto 1fr;gap:2.8mm;align-items:start}
.uphb{display:flex;align-items:flex-start;justify-content:center}
.uphb img{display:block;border-radius:1.2mm}
.sr{min-width:0}
.pcap{margin-top:1.3mm;font-size:6.3pt;line-height:1.4;color:#7b8794;border-left:1.6px solid #d5dbe2;padding-left:1.6mm}
.pcap .pl{display:inline-block;font-size:5.4pt;font-weight:700;color:#fff;background:#8a96a3;border-radius:.9mm;padding:0 1.1mm;margin-right:1.1mm;line-height:1.5;vertical-align:.2mm}
.pcap .pc{color:#3d4a57;font-weight:600}
.pcap .pr{display:block}
.tz{padding:0 19mm 1mm 2mm}
.row{display:grid;gap:3mm;align-items:start;position:relative;z-index:1}
.cx{color:#be185d}
.cell{display:flex;flex-direction:column;align-items:center;text-align:center;min-width:0}
.law{font-size:14pt;border-bottom:2.4px solid #1b2430;padding:0 2mm;line-height:1.35}
.nd{font-size:11pt;border-bottom:2.2px solid;padding:.2mm 2mm}
.res{font-size:11pt;border:1.6px solid;border-radius:1.5mm;padding:.4mm 2.5mm;background:#fff}
.ans{font-size:13pt;border:2px solid #0f766e;border-radius:1.5mm;padding:.6mm 3mm;background:#effaf8}
.k-ink{border-color:#1b2430}.k-blue{border-color:#1e4fb8}.k-pink{border-color:#be185d}.k-teal{border-color:#0f766e}.k-gray{border-color:#8a96a3}.k-violet{border-color:#7c3aed}
.cell .circ{white-space:normal;margin-top:1.4mm;padding:1mm 3.5mm;border-radius:5mm;font-size:8.3pt;max-width:100%;box-sizing:border-box}
.cell .cl{white-space:normal}
.circ.c-blue{border-color:#9db4e6}.circ.c-pink{border-color:#eaa9c6}.circ.c-teal{border-color:#9fd6cc}.circ.c-violet{border-color:#c4b5fd}
.c-blue .ck{color:#1e4fb8}.c-pink .ck{color:#be185d}.c-teal .ck{color:#0f766e}.c-violet .ck{color:#7c3aed}
.hand.sm{font-size:8.6pt;color:#1b2430;margin-bottom:.6mm}
.note{width:21mm;right:-1mm;font-size:10pt}
.g9b{margin:.8mm 0;font-size:9pt}
.g9{display:grid;grid-template-columns:8mm repeat(3,10mm);gap:0;margin:.8mm auto;font-size:8pt;width:max-content}
.g9 span{border:1px solid #b8c0c8;height:5.4mm;line-height:5.4mm;text-align:center;margin:-.5px 0 0 -.5px}
.g9 .gh{border:none;font-size:7pt;color:#5a6a79;font-weight:700}
.g9 .gx{color:#b8c0c8}.g9 .ga{background:#fde7f0}.g9 .gb{background:#e3ecfb}.g9 .gc{background:#e4f5f1}
.blk{display:inline-block;height:7mm;border:1px dashed #b9c4d0;border-radius:1.2mm;vertical-align:middle}
''' + '</style>')

JSE = r'''<script>
document.addEventListener('DOMContentLoaded',function(){
 renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false,trust:true,macros:{'\\cx':'\\htmlClass{cx}{\\cancel{#1}}','\\nw':'\\htmlClass{nw}{#1}'}});
 document.fonts.ready.then(function(){
  function drawTz(tz){try{
   var old=tz.querySelector('svg.tzsvg');if(old)old.remove();
   var pr=document.createElement('div');pr.style.cssText='position:absolute;left:0;top:0;width:100px;height:1px;visibility:hidden';tz.appendChild(pr);
   var sc=pr.getBoundingClientRect().width/100||1;pr.remove();
   var S=JSON.parse(tz.getAttribute('data-spec')),R0=tz.getBoundingClientRect(),R={left:R0.left,top:R0.top,width:R0.width/sc,height:R0.height/sc},ns='http://www.w3.org/2000/svg';
   var cols={ink:'#1b2430',blue:'#1e4fb8',pink:'#be185d',teal:'#0f766e',gray:'#8a96a3',violet:'#7c3aed'};
   var sv=document.createElementNS(ns,'svg');sv.setAttribute('class','tzsvg');sv.setAttribute('width',R.width);sv.setAttribute('height',R.height);
   var mk='';for(var k in cols){mk+='<marker id="m'+k+tz.dataset.i+'" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="'+cols[k]+'"/></marker>';}
   sv.innerHTML='<defs>'+mk+'</defs>';
   function B(e){if(typeof e=='string')e=document.getElementById(e);if(!e)return null;var b=e.getBoundingClientRect();return{l:(b.left-R.left)/sc,r:(b.right-R.left)/sc,t:(b.top-R.top)/sc,b:(b.bottom-R.top)/sc,cx:((b.left+b.right)/2-R.left)/sc,cy:((b.top+b.bottom)/2-R.top)/sc};}
   function P(d,c,w,dash,arrow){var p=document.createElementNS(ns,'path');p.setAttribute('d',d);p.setAttribute('stroke',cols[c]);p.setAttribute('stroke-width',w||1.6);p.setAttribute('fill','none');if(dash)p.setAttribute('stroke-dasharray','4 3');if(arrow!==false)p.setAttribute('marker-end','url(#m'+c+tz.dataset.i+')');sv.appendChild(p);}
   function T(x,y,s,c,a){var t=document.createElementNS(ns,'text');t.setAttribute('x',x);t.setAttribute('y',y);t.setAttribute('fill',cols[c]);t.setAttribute('font-size','9.5');t.setAttribute('font-weight','700');t.setAttribute('text-anchor',a||'middle');var ps=String(s).split(/_([A-Za-z0-9]+)/);if(ps.length==1){t.textContent=s;}else{var sh=false;for(var i=0;i<ps.length;i++){if(!ps[i])continue;var ts=document.createElementNS(ns,'tspan');ts.textContent=ps[i];if(i%2==1){ts.setAttribute('dy','2.4');ts.setAttribute('font-size','7');sh=true;}else if(sh){ts.setAttribute('dy','-2.4');sh=false;}t.appendChild(ts);}}sv.appendChild(t);}
   (S.ul||[]).forEach(function(u){var a=B(u[0]);if(a)P('M'+a.l+','+(a.b+3)+' H'+a.r,u[1],2.4,false,false);});
   (S.edges||[]).forEach(function(e){
     var fid=e[0],tid=e[1],c=e[2]||'ink',lab=e[3],st=e[4]||'';
     var fe=document.getElementById(fid)||document.getElementById((S.fb||{})[fid]);var a=B(fe);if(!a)return;
     var te=document.getElementById(tid)||document.getElementById(tid+'n');var b=B(te);if(!b)return;
     var x1=a.cx,y1=a.b+(fe.classList.contains('cell')?1:4),x2=b.cx,y2=b.t-2;
     if(st.indexOf('L')>=0){var fa1=B(document.getElementById(fid+'n'))||a,tb1=B(document.getElementById(tid+'n'))||b;x1=fa1.l-4;y1=fa1.cy;x2=tb1.l-4;y2=tb1.cy;var lx=Math.max(4,Math.min(x1,x2)-40);P('M'+x1+','+y1+' C'+lx+','+y1+' '+lx+','+y2+' '+(x2-2)+','+y2,c,2,st.indexOf('d')>=0);if(lab)T(lx+2,(y1+y2)/2,lab,c,'start');return;}
     if(st.indexOf('U')>=0){var y=Math.max(a.b,b.b)+14;P('M'+a.cx+','+(a.b+1)+' C'+a.cx+','+y+' '+b.cx+','+y+' '+b.cx+','+(b.b+2),c,1.4,true);if(lab)T((a.cx+b.cx)/2,y+2,lab,c);return;}
     if(st.indexOf('H')>=0){var fa=B(document.getElementById(fid+'n'))||a,tb=B(document.getElementById(tid+'n'))||b;x1=fa.r+3;y1=fa.cy;x2=tb.l-4;y2=tb.cy;if(x2-x1<14){y2=y1;}}
     P('M'+x1+','+y1+' L'+x2+','+y2,c,1.6,st.indexOf('d')>=0);
     if(lab){var side=(x2>=x1)?7:-7;T(x1+(x2-x1)*0.4+side,y1+(y2-y1)*0.4+3,lab,c,Math.abs(x2-x1)<4?'start':(side>0?'start':'end'));}
   });
   tz.querySelectorAll('.note').forEach(function(n){var at=n.getAttribute('data-at'),el=at=='circ'?tz.querySelector('.circ'):(at=='last'?[].slice.call(tz.querySelectorAll('.row')).pop():tz.querySelector('.row'));var b=B(el);if(b)n.style.top=(b.t)+'px';else n.style.display='none';});
   tz.appendChild(sv);
  }catch(err){console.log('TZERR',err)}}
  window.__drawTz=drawTz;
  document.querySelectorAll('.tz').forEach(drawTz);
  window.__mathDone=true;
 });
});
</script>'''

def doc(specs, mode, title):
    for i, s in enumerate(specs): pass
    body = ''.join(page(s, mode) for s in specs)
    body = body.replace("<div class=\"tz\"", "<div class=\"tz\"", 1)
    # give each tz an index for unique marker ids
    parts = body.split('<div class="tz"'); body = parts[0] + ''.join(f'<div class="tz" data-i="{i}"' + p for i, p in enumerate(parts[1:]))
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<script src="node_modules/katex/dist/katex.min.js"></script>
<script src="node_modules/katex/dist/contrib/auto-render.min.js"></script>
{CSSE}</head><body>{body}{JSE}</body></html>'''
