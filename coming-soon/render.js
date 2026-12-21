// Usage: node render.js <outDir> <startFrame> <endFrame> [step]
// Serves this folder, opens index.html in headless Chromium and saves one JPEG per frame.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

const [outDir, start = '0', end = '432', step = '1'] = process.argv.slice(2);
const FPS = 30;
const types = { '.png': 'image/png', '.woff2': 'font/woff2', '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };

const server = http.createServer((req, res) => {
  const p = path.join(__dirname, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(__dirname) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const port = server.address().port;
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  page.on('console', m => { if (m.type() === 'error') console.error('CONSOLE', m.text()); });
  await page.goto(`http://localhost:${port}/index.html${process.env.QUERY || ''}`);   // QUERY='?clean' renders raw B-roll
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000 });
  const t0 = Date.now();
  for (let f = +start; f < +end; f += +step) {
    await page.evaluate(t => window.__render(t), f / FPS);
    await page.screenshot({ path: path.join(outDir, `f_${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 95 });
    if (f % 30 === 0) console.log(`frame ${f} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  await browser.close(); server.close();
})().catch(e => { console.error(e); process.exit(1); });
