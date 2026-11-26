// Runs T1–T8 through the code-based page in headless Chromium and saves screenshots.
import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
const html = '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + readFileSync('/home/claude/p12/code/index.html', 'utf8') + '</body></html>';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 900, height: 820 }, deviceScaleFactor: 1 });
await page.setContent(html, { waitUntil: 'load' });
const cases = [
  ['T1', '11:30', '60', false, 'Available', 'OK'], ['T2', '10:30', '60', false, 'Unavailable', 'OVERLAP'],
  ['T3', '11:30', '60', true, 'Unavailable', 'ROOM_BLOCKED'], ['T4', '11:30', '0', false, 'Unavailable', 'INVALID_DURATION'],
  ['T5', '11:30', '121', false, 'Unavailable', 'INVALID_DURATION'], ['T6', '08:00', '60', false, 'Unavailable', 'PAST_START'],
  ['T7', '11:00', '60', false, 'Available', 'OK'],
] as const;
const rows: string[] = [];
const before = await page.locator('#bookings').innerText();
for (const [id, s, d, b, expTitle, expCode] of cases) {
  await page.fill('#start', s); await page.fill('#duration', d);
  await page.setChecked('#blocked', b);
  await page.click('button[type=submit]');
  const title = await page.locator('#result-title').innerText();
  const code = await page.locator('#result-code').innerText();
  const msg = await page.locator('#result-message').innerText();
  const pass = title === expTitle && code === expCode;
  rows.push(`${id} | ${s} | ${d} | ${b ? 'on' : 'off'} | ${expTitle} [${expCode}] | ${title} [${code}] ${msg} | ${pass ? 'PASS' : 'FAIL'}`);
  await page.screenshot({ path: `/home/claude/p12/shots/code-${id}.png`, fullPage: true });
}
const after = await page.locator('#bookings').innerText();
rows.push(`T8 | after T1–T7 | | | bookings unchanged (10:00–11:00) | before "${before}", after "${after}" | ${before === after && after === '10:00–11:00' ? 'PASS' : 'FAIL'}`);
await page.screenshot({ path: '/home/claude/p12/shots/code-T8.png', fullPage: true });
const mobile = await browser.newPage({ viewport: { width: 375, height: 760 }, deviceScaleFactor: 2 });
await mobile.setContent(html, { waitUntil: 'load' });
await mobile.fill('#start', '10:30'); await mobile.click('button[type=submit]');
const overflow = await mobile.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
await mobile.screenshot({ path: '/home/claude/p12/shots/code-mobile.png', fullPage: true });
rows.push(`Narrow screen 375 px: horizontal overflow = ${overflow}`);
await browser.close();
const out = 'test | start | duration | blocked | expected | observed | result\n' + rows.join('\n');
writeFileSync('/home/claude/p12/code-ui-tests.txt', out + '\n'); console.log(out);
