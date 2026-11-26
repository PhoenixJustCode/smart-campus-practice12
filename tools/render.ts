import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
const [html, pdf] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://' + html); await p.waitForLoadState('networkidle');
await p.pdf({ path: pdf, format: 'A4', preferCSSPageSize: true, printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
  footerTemplate: '<div style="font:8px Arial;width:100%;text-align:center;color:#555">Practice #12 · Demchenko Alexandr · <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
  margin: { top: '16mm', bottom: '18mm', left: '16mm', right: '16mm' } });
await b.close();
