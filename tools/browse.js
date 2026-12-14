#!/usr/bin/env node
// Agent browser: opens a real page in Chromium, screenshots it to the Studio Hub, prints the page text.
//   node tools/browse.js <url> [--agent niche-scout] [--scroll 2] [--max 6000]
// The screenshot shows up live on the hub's screen wall. YouTube consent pages are clicked through.
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..');
const EVENTS = path.join(ROOT, 'ops/hub/events.jsonl'), SHOTS = path.join(ROOT, 'ops/hub/shots');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const url = args.find(a => /^https?:\/\//.test(a));
const agent = opt('agent', 'product-owner'), scroll = +opt('scroll', 1), max = +opt('max', 6000);
const now = () => new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const log = e => fs.appendFileSync(EVENTS, JSON.stringify({ ts: now(), agent, kind: 'browse', ...e }) + '\n');

(async () => {
  if (!url) { console.error('usage: node tools/browse.js <url> [--agent id]'); process.exit(2); }
  fs.mkdirSync(SHOTS, { recursive: true });
  log({ status: 'running', msg: 'Opening ' + url, url });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 800 }, locale: 'en-US' });
  try {
    await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
    for (const t of ['Accept all', 'Reject all', 'I agree']) {
      const btn = p.getByRole('button', { name: t }).first();
      if (await btn.isVisible({ timeout: 1500 }).catch(() => false)) { await btn.click().catch(() => {}); break; }
    }
    await p.waitForTimeout(2500);
    for (let i = 1; i < scroll; i++) { await p.mouse.wheel(0, 900); await p.waitForTimeout(1200); }
    const name = `${now().replace(/[-:]/g, '').replace('Z', '')}-${agent}.png`;
    await p.screenshot({ path: path.join(SHOTS, name) });
    const title = await p.title();
    const text = (await p.evaluate(() => document.body.innerText)).replace(/\n{3,}/g, '\n\n').slice(0, max);
    log({ status: 'done', msg: 'Looked at: ' + (title || url), url, shot: name });
    console.log(`# ${title}\n${url}\nscreenshot: ops/hub/shots/${name}\n\n${text}`);
  } catch (e) {
    log({ status: 'error', msg: 'Could not open ' + url + ': ' + String(e.message).slice(0, 120), url });
    console.error(String(e)); process.exitCode = 1;
  } finally { await b.close(); }
})();
