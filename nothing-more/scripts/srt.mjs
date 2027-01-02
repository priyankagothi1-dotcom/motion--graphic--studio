import fs from 'fs';
const src=fs.readFileSync('src/captions.ts','utf8'); const CAPS=eval(src.slice(src.indexOf('= [')+2).replace(/;\s*$/,''));
const t=x=>{const ms=Math.round(x*1000);const p=(n,l=2)=>String(n).padStart(l,'0');return `${p(ms/36e5|0)}:${p((ms/6e4|0)%60)}:${p((ms/1e3|0)%60)},${p(ms%1000,3)}`};
fs.writeFileSync('deliverables/Nothing_More_Subtitles.srt',CAPS.map((c,i)=>`${i+1}\n${t(c.a)} --> ${t(c.b)}\n${c.t.replaceAll('*','').replace(/^[a-z]/,m=>m)}\n`).join('\n'));
