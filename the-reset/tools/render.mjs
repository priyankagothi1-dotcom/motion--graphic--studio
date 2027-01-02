// node tools/render.mjs <preview|final> [chapter-01] [concurrency]
// Renders the silent picture in resumable 60-frame segments to out/<mode>/. Re-run after an interruption and it carries on.
import {bundle} from '@remotion/bundler'; import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer'; import fs from 'fs'; import path from 'path';
const [mode = 'preview', id = 'chapter-01', conc] = process.argv.slice(2); const M = {preview: {scale: 2 / 3, samples: 4, crf: 14, c: 4}, final: {scale: 2, samples: 8, crf: 10, c: 3}}[mode];
const out = `out/${id}/${mode}`; fs.mkdirSync(out, {recursive: true}); const ch = JSON.parse(fs.readFileSync(`src/chapters/${id}.json`)), lines = JSON.parse(fs.readFileSync(`src/chapters/${id}.subtitles.json`)).lines;
const inputProps = {chapter: ch, lines, samples: M.samples, sound: false}; const chromiumOptions = {gl: process.env.GL || 'swangle'}; const browserExecutable = process.env.CHROME || (fs.existsSync('/opt/pw-browsers/chromium_headless_shell') ? '/opt/pw-browsers/chromium_headless_shell' : undefined);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')}); const composition = await selectComposition({serveUrl, id, inputProps, browserExecutable, chromiumOptions}); const N = composition.durationInFrames, L = 60; const t0 = Date.now();
for (let a = 0; a < N; a += L) { const b = Math.min(N, a + L) - 1, f = `${out}/seg_${String(a).padStart(4, '0')}.mp4`; if (fs.existsSync(f)) continue; const t = Date.now();
  await renderMedia({composition, serveUrl, inputProps, codec: 'h264', crf: M.crf, x264Preset: 'veryfast', pixelFormat: 'yuv420p', colorSpace: 'bt709', scale: M.scale, frameRange: [a, b], concurrency: +(conc || M.c), imageFormat: 'jpeg', jpegQuality: 97, muted: true, outputLocation: f + '.part.mp4', browserExecutable, chromiumOptions, timeoutInMilliseconds: 600000, offthreadVideoCacheSizeInBytes: 400e6, logLevel: 'error'});
  fs.renameSync(f + '.part.mp4', f); console.log(`${mode} ${a}-${b}  ${((Date.now() - t) / 1000).toFixed(0)}s  total ${((Date.now() - t0) / 60000).toFixed(1)}m`); }
process.exit(0);
