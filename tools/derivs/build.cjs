const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(process.env.VW||401), height: 800 } });
  await p.emulateMedia({ media: 'print' });
  await p.goto('file://' + path.join(__dirname, process.argv[3]), { waitUntil: 'networkidle' });
  await p.waitForFunction(() => window.__mathDone === true);
  await p.evaluate(() => document.fonts.ready);
  // checks
  const rep = await p.evaluate(() => {
    const W = document.body.clientWidth;
    const errs = [...document.querySelectorAll('.katex-error')].map(e => e.title || e.textContent).slice(0, 20);
    const over = [];
    document.querySelectorAll('.katex, img, table, .res, .der, .box, .f, .st').forEach(el => {
      const r = el.getBoundingClientRect();
      if (r.right > W + 0.5) over.push(el.className + ' | ' + (el.textContent || el.getAttribute('src') || '').slice(0, 60) + ' | right=' + r.right.toFixed(1));
    });
    const imgs = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
    const dollars = [...document.body.querySelectorAll('*')].filter(el => el.childNodes && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.includes('$'))).map(el => el.textContent.slice(0, 80)).slice(0, 10);
    return { W, errs, over: over.slice(0, 40), imgs, dollars };
  });
  if (process.env.PACK) {
    rep.pack = await p.evaluate(() => {
      const t = document.createElement('div'); t.style.height = '279mm'; document.body.appendChild(t);
      const H = t.getBoundingClientRect().height - 40; t.remove();
      const g = document.createElement('div'); g.style.height = '7mm'; document.body.appendChild(g);
      const GAP = g.getBoundingClientRect().height; g.remove();
      const secs = [...document.querySelectorAll('section.pg')];
      const hs = secs.map(s => s.getBoundingClientRect().height);
      let used = 0, pages = 0, prev = null, pz = [];
      secs.forEach((s, i) => {
        s.style.breakInside = 'avoid';
        let z = 0;
        if (prev && used + GAP + hs[i] > H && pz.length == 1) { z = (H - GAP) / (used + hs[i]); if (z < 0.86) z = 0; }
        if (prev && (used + GAP + hs[i] <= H || z)) {
          prev.style.breakAfter = 'auto';
          if (z) { [pz[0], s].forEach(el => { const w = el.getBoundingClientRect().width; el.style.width = w + 'px'; el.style.zoom = z; el.style.marginLeft = 'auto'; el.style.marginRight = 'auto'; }); used = (used + hs[i]) * z + GAP; } else used += GAP + hs[i];
          pz.push(s);
          s.style.marginTop = '3.5mm'; s.style.paddingTop = '3.5mm'; s.style.borderTop = '1.2px dashed #b9c4d0';
        } else { pages++; used = hs[i]; pz = [s]; }
        prev = s;
      });
      return { H: Math.round(H), pages, n: secs.length, zoomed: secs.filter(x => x.style.zoom).length, max: Math.round(Math.max(...hs)) };
    });
  }
  console.log(JSON.stringify(rep, null, 1));
  await p.pdf({
    path: out, preferCSSPageSize: true, printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;text-align:center;font-size:7px;color:#8a96a3;font-family:\'Noto Sans CJK TC\',sans-serif">' + (process.argv[4]||'') + (process.env.NOPN ? '' : '　<span class="pageNumber"></span> / <span class="totalPages"></span>') + '</div>'
  });
  await b.close();
})();
