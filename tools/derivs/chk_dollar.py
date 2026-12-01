# 檢查產生的 HTML 有沒有沒被 KaTeX 吃掉的 $、katex-error、或壞掉的圖
import glob, os, json
from playwright.sync_api import sync_playwright
bad = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 695, 'height': 900})
    for f in sorted(glob.glob('P[0-9][0-9]_[12].html')):
        pg.goto('file://' + os.path.abspath(f)); pg.wait_for_function('window.__mathDone===true')
        r = pg.evaluate('''() => {
          const out = [];
          const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => (n.parentElement && ['SCRIPT','STYLE'].includes(n.parentElement.tagName)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
          let n; while (n = w.nextNode()) { if (n.textContent.includes('$') && !n.parentElement.closest('.katex')) out.push(n.textContent.trim().slice(0, 70)); }
          const errs = [...document.querySelectorAll('.katex-error')].map(e => (e.title || e.textContent).slice(0, 80));
          const imgs = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
          const nimg = document.images.length, nsec = document.querySelectorAll('section.pg').length, ncap = document.querySelectorAll('.pcap').length;
          const ov = [...document.querySelectorAll('.side.uph')].filter(s => s.getBoundingClientRect().height > s.parentElement.querySelector('.fig').getBoundingClientRect().height + 6).length;
          return {dollar: out, errs, imgs, nimg, nsec, ncap, ov};
        }''')
        if r['dollar'] or r['errs'] or r['imgs'] or r['nimg'] != r['nsec'] or r['ncap'] != r['nsec']: bad[f] = r
        print(f, r['nsec'], r['nimg'], r['ncap'], 'tall-side:', r['ov'], 'BAD' if f in bad else '')
    b.close()
print(json.dumps(bad, ensure_ascii=False, indent=1)[:3000])
