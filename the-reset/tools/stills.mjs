// node tools/stills.mjs <outDir> <scale> <samples> <frame,frame,...>  — quick contact frames with timings
import {bundle} from '@remotion/bundler'; import {renderStill, selectComposition, openBrowser} from '@remotion/renderer'; import path from 'path'; import fs from 'fs';
const [out, scale, samples, frames, comp = 'chapter-01'] = process.argv.slice(2); fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')}); const ch = JSON.parse(fs.readFileSync(`src/chapters/${comp.replace('-cover', '')}.json`)); const inputProps = {chapter: ch, lines: [], samples: +samples, sound: false};
const chromiumOptions = {gl: 'swangle'}, browserExecutable = process.env.CHROME || '/opt/pw-browsers/chromium_headless_shell';
const puppeteerInstance = await openBrowser('chrome', {chromiumOptions, browserExecutable}); const composition = await selectComposition({serveUrl, id: comp, inputProps, puppeteerInstance, browserExecutable, chromiumOptions});
for (const f of frames.split(',')) { const t = Date.now(); await renderStill({composition, serveUrl, inputProps, frame: +f, scale: +scale, output: `${out}/${String(f).padStart(4, '0')}.jpeg`, imageFormat: 'jpeg', jpegQuality: 92, puppeteerInstance, chromiumOptions, timeoutInMilliseconds: 240000, onBrowserLog: (l) => l.type === 'error' && console.log('LOG', l.text.slice(0, 600))}); console.log(f, Date.now() - t, 'ms'); }
await puppeteerInstance.close({silent: true}); process.exit(0);
