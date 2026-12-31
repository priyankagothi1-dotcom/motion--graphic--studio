// node scripts/stills.mjs out.jpg s1:0.4 s2:1.2 ... -> contact sheet of exact moments
import {bundle} from '@remotion/bundler'; import {renderStill,selectComposition,openBrowser} from '@remotion/renderer';
import fs from 'fs'; import path from 'path'; import {execFileSync} from 'child_process';
const root=path.resolve(import.meta.dirname,'..'); const tr=JSON.parse(fs.readFileSync(root+'/src/tracks.json')); const [outp,...m]=process.argv.slice(2);
const st={};let p=0;for(const k of Object.keys(tr)){st[k]=p;p+=tr[k].length} st.end=p;
const glob=d=>fs.existsSync(d)?fs.readdirSync(d).filter(x=>x.startsWith('chromium_headless_shell-')).map(x=>`${d}/${x}/chrome-headless-shell-linux64/chrome-headless-shell`):[]; const ex=[process.env.CHROME,...glob('/opt/pw-browsers')].find(e=>e&&fs.existsSync(e));
const serveUrl=await bundle({entryPoint:root+'/src/index.ts',publicDir:root+'/public',symlinkPublicDir:true});
const browser=await openBrowser('chrome',{browserExecutable:ex}); const composition=await selectComposition({serveUrl,id:'Reel',puppeteerInstance:browser,browserExecutable:ex});
const tmp=fs.mkdtempSync('/tmp/st-'); const jobs=m.map((x,i)=>{const [s,t]=x.split(':');return {i,f:st[s]+Math.round(+t*24)}});
const w=async()=>{for(let j;j=jobs.shift();)await renderStill({serveUrl,composition,frame:j.f,output:`${tmp}/${String(j.i).padStart(2,'0')}.jpg`,imageFormat:'jpeg',jpegQuality:88,scale:.4,puppeteerInstance:browser,browserExecutable:ex,timeoutInMilliseconds:60000})};
await Promise.all([w(),w(),w()]); await browser.close({silent:true});
const c=Math.min(m.length,+(process.env.COLS||5)); execFileSync('ffmpeg',['-v','error','-y','-i',tmp+'/%02d.jpg','-vf',`tile=${c}x${Math.ceil(m.length/c)}`,'-frames:v','1',outp]); console.log('ok',composition.durationInFrames);
