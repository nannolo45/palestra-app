// v39: offline first and the Android app, in a real browser. Run: node tests/offline.cjs (Playwright with Chromium).
// 1. Opened once, the app starts again with no network at all.
// 2. Changes made with no signal stay on the phone and go up when the signal comes back.
// 3. Inside the Android app (a stand-in for Capacitor): no service worker, the native share menu, keep-awake, and
//    the bar that offers a newer APK.
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff': 'font/woff', '.webp': 'image/webp' };
function serve() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p === '/') p = '/index.html';
      const f = path.join(ROOT, p);
      if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
      fs.createReadStream(f).pipe(res);
    });
    srv.listen(0, () => resolve(srv));
  });
}

// a small fake GitHub contents API
const repo = new Map();
let shaN = 0;
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, accept, content-type, x-github-api-version', 'Access-Control-Allow-Methods': 'GET, PUT, OPTIONS' };
async function fakeGithub(route) {
  const req = route.request();
  const ok = (o) => route.fulfill({ ...o, headers: { ...CORS, ...(o.headers || {}) } });
  if (req.method() === 'OPTIONS') return ok({ status: 204 });
  const url = new URL(req.url());
  const m = url.pathname.match(/^\/repos\/[^/]+\/[^/]+(?:\/contents\/(.*))?$/);
  if (!m) return ok({ status: 404, body: '{}' });
  const p = m[1];
  if (req.method() === 'GET') {
    if (p && repo.has(p)) { const f = repo.get(p); return ok({ status: 200, contentType: 'application/json', body: JSON.stringify({ sha: f.sha, size: f.text.length, content: Buffer.from(f.text).toString('base64') }) }); }
    const kids = [...repo.keys()].filter((k) => k.startsWith(`${p}/`) && !k.slice(p.length + 1).includes('/'));
    if (kids.length) return ok({ status: 200, contentType: 'application/json', body: JSON.stringify(kids.map((k) => ({ type: 'file', path: k, sha: repo.get(k).sha, size: 1 }))) });
    return ok({ status: 404, body: '{}' });
  }
  if (req.method() === 'PUT') {
    const body = JSON.parse(req.postData());
    const sha = `sha${++shaN}`;
    repo.set(p, { text: Buffer.from(body.content, 'base64').toString('utf8'), sha });
    return ok({ status: 200, contentType: 'application/json', body: JSON.stringify({ content: { sha } }) });
  }
  return ok({ status: 405, body: '{}' });
}

let failed = 0;
function check(cond, label) { console.log(`${cond ? '  ok ' : 'FAIL '} ${label}`); if (!cond) failed++; }

(async () => {
  const srv = await serve();
  const base = `http://localhost:${srv.address().port}/`;
  const browser = await chromium.launch();

  // ---- 1 and 2: the web app ----
  {
    const ctx = await browser.newContext({ viewport: { width: 400, height: 800 } });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(base);
    await page.waitForFunction(() => navigator.serviceWorker.controller, null, { timeout: 20000 });
    await page.waitForTimeout(1500); // the first install reloads the page once

    await ctx.setOffline(true);
    for (const h of ['', '#/plans', '#/history', '#/settings']) {
      await page.goto(base + h);
      await page.waitForSelector('#view > *', { timeout: 5000 }).catch(() => {});
      const text = await page.locator('#view').innerText();
      check(text.trim().length > 20 && !/^Offline$/.test(text.trim()), `starts with no network: ${h || 'Oggi'}`);
    }

    // connected to GitHub, no signal: a change stays on the phone and waits
    await page.evaluate(async () => { const s = await import('./js/store.js'); await s.saveSettings({ owner: 'me', repo: 'palestra-data', token: 'test-token' }); });
    await page.reload();
    await page.waitForTimeout(500);
    const res = await page.evaluate(async () => {
      const s = await import('./js/store.js');
      s.upsert('routines', { id: 'off1', name: 'Fatta senza rete', items: [] });
      const sync = await import('./js/sync.js');
      return { res: await sync.syncNow(), dirty: s.state.meta.dirty, kept: Boolean(s.get('routines', 'off1')) };
    });
    check(res.res.offline || res.res.error === 'network', `sync with no signal gives up (${JSON.stringify(res.res)})`);
    check(res.dirty && res.kept, 'the change is kept on the phone, marked to upload');
    const status = await page.locator('#nav-sync').getAttribute('class');
    check(/st-offline/.test(status), `the sync dot says offline (${status})`);

    // a request that never answers (one bar of signal) must not hold the sync forever
    await page.evaluate(() => {
      const real = window.fetch;
      window.__realFetch = real;
      // GitHub never answers, but the request can still be cancelled
      window.fetch = (url, init = {}) => (String(url).startsWith('https://api.github.com/') ? new Promise((_, no) => init.signal?.addEventListener('abort', () => no(new DOMException('aborted', 'AbortError')))) : real(url, init));
    });
    await ctx.setOffline(false); // 'online': the app tries straight away
    const hung = await page.evaluate(async () => {
      const sync = await import('./js/sync.js');
      const t = Date.now();
      const r = await Promise.race([sync.syncNow(), new Promise((ok) => setTimeout(() => ok({ still: true }), 50000))]);
      window.fetch = window.__realFetch;
      return { r, ms: Date.now() - t, syncing: sync.isSyncing() };
    });
    check(!hung.r.still && hung.r.error === 'network' && !hung.syncing, `a hung request times out (${Math.round(hung.ms / 1000)} s)`);

    // signal back: the change goes up by itself. (Playwright can't route requests from a page a service worker
    // controls, so the fake GitHub answers through the page's fetch.)
    await page.exposeFunction('__gh', (method, url, body) => new Promise((resolve) => {
      fakeGithub({ request: () => ({ method: () => method, url: () => url, postData: () => body, headers: () => ({}) }), fulfill: (o) => resolve({ status: o.status, body: o.body || '' }) });
    }));
    await page.evaluate(() => {
      const real = window.__realFetch;
      window.fetch = async (url, init = {}) => {
        if (!String(url).startsWith('https://api.github.com/')) return real(url, init);
        const r = await window.__gh(init.method || 'GET', String(url), init.body || null);
        return new Response(r.status === 204 ? null : r.body, { status: r.status, headers: { 'Content-Type': 'application/json' } });
      };
    });
    await page.evaluate(() => window.dispatchEvent(new Event('online')));
    await page.waitForFunction(async () => { const s = await import('./js/store.js'); return !s.state.meta.dirty && s.state.meta.lastSync; }, null, { timeout: 15000 }).catch(() => {});
    const up = repo.get('data/routines.json');
    check(Boolean(up && up.text.includes('Fatta senza rete')), 'back online, the change is uploaded');
    check(errors.length === 0, `no errors in the page ${errors.join(' | ')}`);
    await ctx.close();
  }

  // ---- 3: inside the Android app ----
  {
    const ctx = await browser.newContext({ viewport: { width: 400, height: 800 } });
    await ctx.addInitScript(() => {
      window.__calls = [];
      window.Capacitor = {
        isNativePlatform: () => true,
        Plugins: {
          Share: { share: async (o) => { window.__calls.push(['share', o.title]); } },
          KeepAwake: { keepAwake: async () => { window.__calls.push(['awake']); }, allowSleep: async () => { window.__calls.push(['sleep']); } },
          SystemBars: { setStyle: async (o) => { window.__calls.push(['bars', o.style]); } },
        },
      };
    });
    await ctx.route('https://api.github.com/repos/nannolo45/palestra-app/releases/latest', (r) => r.fulfill({ status: 200, contentType: 'application/json', headers: CORS, body: JSON.stringify({ tag_name: 'v99' }) }));
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(base);
    await page.waitForTimeout(1500);
    check(await page.evaluate(() => document.documentElement.classList.contains('native')), 'the page knows it is in the app');
    check(await page.evaluate(async () => (await navigator.serviceWorker.getRegistrations()).length === 0), 'no service worker in the app');
    check(await page.locator('#update-bar.show a[href$="palestra.apk"]').count() === 1, 'a newer APK shows the Scarica bar');
    const shared = await page.evaluate(async () => { const d = await import('./js/ui/dialogs.js'); return d.shareText({ title: 'Gambe', text: 'SCHEDA: Gambe' }); });
    check(shared === 'shared' && (await page.evaluate(() => window.__calls.some((c) => c[0] === 'share' && c[1] === 'Gambe'))), 'Condividi opens the Android share menu');
    check(await page.evaluate(() => window.__calls.some((c) => c[0] === 'bars')), 'the status bar follows the theme');
    // the strip behind the status bar doesn't push anything sideways
    check(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'nothing scrolls sideways');
    check(errors.length === 0, `no errors in the page ${errors.join(' | ')}`);
    await ctx.close();
  }

  await browser.close();
  srv.close();
  console.log(failed ? `\n${failed} failed` : '\nall passed');
  process.exit(failed ? 1 : 0);
})();
