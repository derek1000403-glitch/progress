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
  console.log(JSON.stringify(rep, null, 1));
  await p.pdf({
    path: out, preferCSSPageSize: true, printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;text-align:center;font-size:7px;color:#8a96a3;font-family:\'Noto Sans CJK TC\',sans-serif">' + (process.argv[4]||'') + '　<span class="pageNumber"></span> / <span class="totalPages"></span></div>'
  });
  await b.close();
})();
