// Safe manual runtime check on our own page: hostile-looking strings in the inputs.
import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
const html = '<!doctype html><html><head><meta charset="utf-8"></head><body>' + readFileSync('code/index.html', 'utf8') + '</body></html>';
const b = await chromium.launch(); const p = await b.newPage();
await p.setContent(html);
const out: string[] = [];
for (const s of ['<b>x</b>', '<img src=x onerror=alert(1)>', '"; DROP TABLE bookings; --']) {
  await p.fill('#start', s); await p.fill('#duration', '60'); await p.click('button[type=submit]');
  const code = await p.locator('#result-code').innerText();
  const injected = await p.locator('#result b, #result img').count();
  out.push(`start=${JSON.stringify(s)} -> ${code}; injected elements in result: ${injected}`);
}
await b.close(); writeFileSync('shots/code-dast.txt', out.join('\n') + '\n'); console.log(out.join('\n'));
