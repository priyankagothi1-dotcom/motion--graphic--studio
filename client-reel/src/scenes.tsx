import React from 'react';
import {AbsoluteFill, Easing, Img, staticFile, useCurrentFrame} from 'remotion';
import {At, Camera, CREAM, Plate, RED, Silhouette, Stroke, Subject, Word, inout, mw, out, back, track, tw, useT, wob} from './engine';
import {Ball, Clip, GlassCard, LogoCard, NeonSP, TornStrip} from './props';

const BW = 'grayscale(1) contrast(1.22) brightness(.86)';

// 1 — "I'm gonna be RUDE when I say this"
export const S1: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const bw = tw(t, .92, 1.06, 0, 1); const flt = bw > 0 ? `grayscale(${bw}) contrast(${1 + .22 * bw}) brightness(${1 - .12 * bw})` : undefined;
  return <Camera id="s1" keys={[{t: 0, s: 1.22, y: -120}, {t: .3, s: 1.2, y: -110}, {t: .7, s: 1.12, y: -40, e: out}, {t: .84, s: 1.0, y: 0, e: out}, {t: 1.1, s: 1.03, r: 0}, {t: 1.5, s: 1.12, x: 10, y: -50, r: -2.4}, {t: 2, s: 1.16, x: 14, y: -60, r: -3, e: Easing.linear}]}>
    <Plate sid="s1" style={{filter: flt}}/>
    <Word text="RUDE" at={.68} x={540} y={575} size={430} look="slab" sy={1.62} align="c" from="slam" float={.6}/>
    <Subject sid="s1" style={{filter: `brightness(1.1) ${flt ?? ''}`}}/>
    {t < .3 && <Silhouette sid="s1" glow={26}><Word text="!!!" at={-1} x={575} y={850} size={190} look="slabwhite" align="c" sy={1.3} float={0}/></Silhouette>}
    <Word text="I'm" at={.33} x={96} y={1040} size={128} look="red" from="left" rot={-4}/>
    <Word text="gonna" at={.42} x={250} y={1165} size={122} from="up" rot={2}/>
    <Word text="be" at={.56} x={612} y={1188} size={122} from="up" rot={5}/>
    <Word text="when" at={.92} x={650} y={1295} size={112} from="right" rot={18}/>
    <Word text="I" at={1.1} x={856} y={1440} size={112} from="spin" rot={30}/>
    <Word text="say" at={1.2} x={630} y={1490} size={118} from="spin" rot={-12}/>
    <Word text="this" at={1.4} x={160} y={1530} size={236} look="red" rot={-17} from="scale" stag={.03}/>
    <Stroke d="M170 1640 C330 1610 480 1560 600 1500" at={1.58} dur={.25} w={12}/>
  </Camera>;
};

// 2 — "Nobody cares about your logo as much as you think they do" : the logo gets scaled down by its own handles
export const S2: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const k = tw(t, 1.42, 2.4, 1, .27, Easing.bezier(.6, 0, .25, 1)); const inn = tw(t, .98, 1.2, 0, 1, back);
  const h = track('s2', f).head, h0 = track('s2', 0).head, dx = (h[0] - h0[0]) * .7, dy = (h[1] - h0[1]) * .7; const w = 640 * k, hh = 290 * k; const L = 215, T = 1090;
  const box = tw(t, .92, 1.1, 0, 1);
  return <Camera id="s2" keys={[{t: 0, s: 1.3, y: 120}, {t: .3, s: 1.04, y: 10, e: out}, {t: 1.3, s: 1.09, y: -20}, {t: 2.88, s: 1.0, y: 0, e: inout}]}>
    <Plate sid="s2"/>
    <div style={{position: 'absolute', transform: `translate(${dx}px,${dy}px)`}}><Word text="Nobody" at={0} size={176} look="red" arc={{cx: 520, cy: 760, r: 395, a: -72}} from="spin" stag={.03}/></div>
    <Subject sid="s2"/>
    <div style={{position: 'absolute', transform: `translate(${dx}px,${dy}px)`}}>
      <Word text="cares" at={.32} size={128} arc={{cx: 520, cy: 760, r: 400, a: 17}} from="spin" stag={.025}/>
      <Word text="about" at={.58} x={96} y={985} size={104} from="up" rot={-3}/><Word text="your" at={.84} x={386} y={1000} size={104} from="up" rot={2} look="white"/>
      <div style={{position: 'absolute', left: L, top: T, width: w, height: hh, opacity: box}}>
        <div style={{position: 'absolute', inset: 0, border: '3px dashed #FF2A1C', boxShadow: '0 0 34px rgba(255,40,20,.45), inset 0 0 44px rgba(255,40,20,.18)'}}/>
        {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([a, b], i) => <div key={i} style={{position: 'absolute', left: a * w - 13, top: b * hh - 13, width: 26, height: 26, background: '#FF2A1C', boxShadow: '0 0 16px rgba(255,40,20,.8), 0 3px 6px rgba(0,0,0,.5)'}}/>)}
        <div style={{position: 'absolute', left: 0, top: 0, width: 640, height: 290, transform: `scale(${k})`, transformOrigin: '0 0'}}><Word text="logo" at={.98} x={320} y={122} size={268} look="red" align="c" from="scale" float={0} stag={.03}/></div>
        <svg width="64" height="72" viewBox="0 0 32 36" style={{position: 'absolute', left: w - 6, top: hh - 4, filter: 'drop-shadow(0 6px 8px rgba(0,0,0,.6))', transform: `scale(${1.15 - .15 * tw(t, 1.3, 1.42, 0, 1)})`, opacity: inn}}><path d="M3 2 L3 27 L10 21 L14.5 31 L19 29 L14.6 19.6 L23.5 19 Z" fill="#fff" stroke="#111" strokeWidth="1.6"/></svg>
      </div>
      <Word text="as much as" at={1.3} x={470} y={1300} size={104} from="right" stag={.02} rot={-2}/>
      <Word text="you think" at={1.86} x={420} y={1420} size={176} look="script" rot={-5} dur={.36}/>
      <Word text="they do" at={2.26} x={430} y={1555} size={150} look="red" from="up" stag={.025} rot={-2}/>
    </div>
  </Camera>;
};

// 3 — "You spend 10,000, 20,000 or 50,000 on just REBRANDING" : paper-collage money wall
export const S3: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const inC = t >= .36; const wipe = tw(t, .34, .56, 0, 1, out), endW = tw(t, 4.2, 4.42, 0, 1, Easing.in(Easing.cubic));
  const edge = 'drop-shadow(5px 0 0 #f4efe6) drop-shadow(-5px 0 0 #f4efe6) drop-shadow(0 -5px 0 #f4efe6) drop-shadow(0 26px 30px rgba(0,0,0,.6))';
  return <Camera id="s3" keys={[{t: 0, s: 1.1}, {t: .34, s: 1.14, e: Easing.linear}, {t: .5, s: 1.0, e: out}, {t: 1.06, s: 1.02}, {t: 1.16, s: 1.06, y: -8, e: out}, {t: 1.84, s: 1.07}, {t: 1.96, s: 1.13, y: -30, e: out}, {t: 2.6, s: 1.14, y: -30}, {t: 3.2, s: 1.02, y: 0}, {t: 4.42, s: 1.06, e: Easing.linear}]}>
    <Plate sid="s3"/>
    {inC && <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `translateY(${(1 - wipe) * -1920}px)`}}>
      <Img src={staticFile('tex/red.jpg')} style={{position: 'absolute', left: -60, top: -60, width: 1200, height: 2040}}/>
      <Word text="10,000" at={.38} x={540} y={420} size={250} look="slabwhite" align="c" from="slam" exit={1.04} float={.5}/>
      <Word text="20,000" at={1.08} x={540} y={430} size={282} look="slabwhite" align="c" from="slam" exit={1.8} float={.5}/>
      <Word text="50,000" at={1.86} x={540} y={478} size={308} look="slabwhite" align="c" from="slam" float={.5}/>
      <TornStrip img="strip2" at={.42} y={900} h={600} rot={-7} dir={-1} clip="money"/>
    </div>}
    <Word text="or" at={1.72} x={92} y={760} size={120} look="script" rot={-10} exit={2.5}/>
    <Subject sid="s3" style={{filter: inC ? `brightness(1.12) ${edge}` : 'brightness(1.1)'}}/>
    <Word text="You" at={0} x={110} y={1080} size={140} look="red" from="left" exit={.42} rot={-4}/><Word text="spend" at={.15} x={250} y={1200} size={150} from="up" exit={.46}/>
    <Word text="on" at={2.62} x={120} y={1235} size={128} from="up" rot={-4}/><Word text="just" at={2.94} x={300} y={1225} size={190} look="script" rot={-6}/>
    <TornStrip img="strip1" at={3.2} y={1290} h={330} rot={-3.5}>
      <div style={{position: 'absolute', left: 700, top: 158}}><Word text="REBRANDING" at={3.3} x={0} y={-52} size={158} look="slab" align="c" sy={1.32} from="down" stag={.035} float={0} css={{textShadow: '2px 2px 0 #3a0303,4px 4px 0 #3a0303'}}/></div></TornStrip>
    <AbsoluteFill style={{background: '#fff3dc', opacity: endW * .0}}/>
  </Camera>;
};

// 4 — "But what if people don't understand what your brand does?" : message out of focus behind frosted glass
export const S4: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const jum = 'understand'.split(''); const foc = 14 + wob(t, 2, 5);
  return <Camera id="s4" keys={[{t: 0, s: 1.18, x: 60, y: 40}, {t: .3, s: 1.02, e: out}, {t: 1.1, s: 1.06, y: -10}, {t: 1.5, s: 1.14, y: -70, e: inout}, {t: 2.42, s: 1.18, y: -80, e: Easing.linear}]}>
    <Plate sid="s4"/>
    {[[150, 440, 300, -16, .55], [890, 420, 360, 14, .7], [560, 285, 190, 4, .85]].map(([x, y, s, r, a], i) => <Word key={i} text="?" at={a as number} x={x as number} y={y as number} size={s as number} look="red" align="c" rot={r as number} from="scale" float={3} blur={i === 0 ? 4 : 0}/>)}
    <Subject sid="s4"/>
    <Word text="what if" at={.02} x={80} y={960} size={110} from="up" exit={1.02} rot={-3}/><Word text="people" at={.32} x={90} y={1070} size={132} from="left" exit={1.02} rot={-3}/>
    <Word text="don't" at={.56} x={560} y={1085} size={150} look="red" from="scale" exit={1.3} rot={4}/>
    {t > .84 && jum.map((c, i) => { const k = tw(t, .86 + i * .02, 1.22 + i * .01, 0, 1, inout); const sd = Math.sin(i * 12.9) ; return <At key={i} x={130 + mw("understand".slice(0, i), "800 148px Urb") + (1 - k) * sd * 160} y={1215 + (1 - k) * Math.cos(i * 7.3) * 170} tr={`rotate(${(1 - k) * sd * 160 + sd * 9}deg)`} op={tw(t, .84, .92, 0, 1) * (1 - tw(t, 1.34, 1.5, 0, 1))}>
      <div style={{fontFamily: 'Urb', fontWeight: 800, fontSize: 148, lineHeight: 1, color: CREAM, textShadow: '0 0 18px rgba(255,226,180,.5),0 12px 26px rgba(0,0,0,.6)'}}>{c}</div></At>; })}
    <Word text="what" at={1.18} x={116} y={985} size={120} from="up" rot={-3} exit={2.6}/>
    {t > 1.44 && <div style={{position: 'absolute', left: 130, top: 1075, width: 780, height: 270, transform: `perspective(1300px) rotateY(${-9 + wob(t, 1, 3)}deg) rotateZ(-2deg) scale(${tw(t, 1.44, 1.8, .7, 1, back)})`, opacity: tw(t, 1.44, 1.56, 0, 1), borderRadius: 44, overflow: 'hidden', background: 'linear-gradient(150deg,rgba(255,255,255,.36),rgba(255,255,255,.12))', backdropFilter: 'blur(20px)', boxShadow: '0 40px 70px rgba(0,0,0,.5), inset 0 1.5px 0 rgba(255,255,255,.7), inset 0 0 0 1.2px rgba(255,255,255,.25)'}}>
      <div style={{position: 'absolute', left: 58, top: 42, fontFamily: 'Out', fontWeight: 900, fontSize: 152, lineHeight: 1, letterSpacing: -5, color: CREAM, filter: `blur(${tw(t, 1.44, 1.66, 0, foc, inout)}px)`, whiteSpace: 'pre'}}>your <span style={{color: '#e0201a'}}>brand</span></div>
      <div style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', background: `linear-gradient(110deg,transparent ${tw(t, 1.5, 2.3, -40, 110, Easing.linear)}%,rgba(255,255,255,.3) ${tw(t, 1.5, 2.3, -20, 130, Easing.linear)}%,transparent ${tw(t, 1.5, 2.3, 0, 150, Easing.linear)}%)`}}/></div>}
    <Word text="your brand" at={1.5} x={150} y={1405} size={96} from="left" rot={-2} stag={.02}/><Word text="does?" at={1.92} x={600} y={1420} size={180} look="script" rot={-6}/>
  </Camera>;
};

// 5 — "Aur tum logon se kaise alag ho, aur woh tumhe kyun choose karein?" : one that stands apart
export const S5: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const bx = [120, 330, 540, 750, 960];
  return <Camera id="s5" keys={[{t: 0, s: 1.24, x: -90, y: 60}, {t: .28, s: 1.02, e: out}, {t: 1.05, s: 1.03}, {t: 1.35, s: 1.1, x: -20, y: 60, e: out}, {t: 2.4, s: 1.12, x: -24, y: 66, e: Easing.linear}, {t: 2.8, s: 1.02, y: 0}, {t: 3.46, s: 1.05, e: Easing.linear}]}>
    <Plate sid="s5"/>
    {bx.map((x, i) => <Ball key={i} x={x} y={400 + Math.abs(i - 2) * 26} r={88} at={.12 + i * .06} hot={i === 3 ? 1.1 : undefined} seed={i * 1.7}/>)}
    <Stroke d="M905 250 C880 150 690 130 620 240 C560 345 640 480 760 480 C890 476 940 350 890 240 C870 200 820 170 770 165" at={2.62} dur={.42} w={12}/>
    <Subject sid="s5"/>
    <Word text="aur" at={.02} x={86} y={1000} size={96} from="up" exit={1.78} rot={-3}/><Word text="tum" at={.14} x={262} y={992} size={120} from="up" exit={1.78} rot={-3}/>
    <Word text="logon se" at={.44} x={96} y={1112} size={128} from="left" exit={1.78} rot={-3}/><Word text="kaise" at={.86} x={620} y={1092} size={176} look="script" exit={1.78} rot={-6}/>
    <Word text="alag" at={1.1} x={120} y={1300} size={310} look="red" from="slam" exit={1.78} rot={-4} spread={[-.08, 0]}/><Word text="ho," at={1.5} x={800} y={1330} size={130} from="up" exit={1.78} rot={-3}/>
    <Word text="aur woh" at={1.86} x={100} y={1010} size={112} from="up" rot={3}/><Word text="tumhe" at={2.06} x={540} y={1040} size={128} from="right" rot={3}/>
    <Word text="kyun" at={2.36} x={110} y={1165} size={220} look="script" rot={-4} dur={.28}/>
    <Word text="choose" at={2.64} x={130} y={1330} size={228} look="red" from="up" rot={-3} stag={.03}/><Word text="karein?" at={3.0} x={470} y={1480} size={130} from="up" rot={-3}/>
  </Camera>;
};

// 6 — "Okay, so that's where we have a PROBLEM. Your customers are not just buying a pretty logo."
export const S6: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const br = t >= 1.6 && t < 2.28; const h = track('s6', f).head, h0 = track('s6', 60).head, dx = (h[0] - h0[0]) * .5, dy = (h[1] - h0[1]) * .5;
  return <AbsoluteFill><Camera id="s6" keys={[{t: 0, s: 1.26, y: 60}, {t: .22, s: 1.05, e: out}, {t: 1.02, s: 1.08, e: Easing.linear}, {t: 1.16, s: 1.0, e: out}, {t: 1.6, s: 1.03, e: Easing.linear}, {t: 2.27, s: 1.0}, {t: 2.29, s: 1.14, y: -20}, {t: 2.6, s: 1.02, y: 0, e: out}, {t: 3.84, s: 1.08, y: -20, e: Easing.linear}]}>
    <Plate sid="s6"/>
    <Word text="PROBLEM" at={1.1} x={540} y={440} size={270} look="slab" align="c" from="slam" exit={1.62} sy={1.75} float={.5}/>
    <Subject sid="s6"/>
    {t < .13 && <Silhouette sid="s6" color="#B30A08" glow={34}/>}
    <Word text="okay," at={.02} x={90} y={1130} size={150} look="script" rot={-7} exit={1.62} dur={.18}/><Word text="so that's" at={.18} x={110} y={1262} size={122} from="up" exit={1.62} stag={.018}/>
    <Word text="where" at={.62} x={640} y={1250} size={122} look="red" from="up" exit={1.62}/><Word text="we have a" at={.78} x={250} y={1392} size={122} from="right" exit={1.62} stag={.018}/>
    {t > 2.28 && <div style={{position: 'absolute', transform: `translate(${dx}px,${dy}px)`}}>
      <Word text="are" at={2.24} x={90} y={1135} size={104} from="left"/><Word text="not" at={2.32} x={262} y={1130} size={150} look="red" from="scale" rot={-4}/><Word text="just" at={2.48} x={530} y={1135} size={104} from="up"/><Word text="buying a" at={2.66} x={130} y={1245} size={112} from="up" stag={.02}/>
      <Word text="pretty" at={3.1} x={150} y={1380} size={240} look="script" rot={-6} dur={.3}/>
      <Word text="logo" at={3.36} x={500} y={1535} size={210} from="scale" rot={-3} css={{fontWeight: 800}}/>
      {[[900, 1330, 44], [965, 1410, 26], [104, 1490, 30]].map(([x, y, s], i) => { const k = tw(t, 3.22 + i * .07, 3.42 + i * .07, 0, 1, back) * (1 - tw(t, 3.62, 3.76, 0, 1)); return <svg key={i} style={{position: 'absolute', left: x - s, top: y - s, transform: `scale(${k}) rotate(${t * 60}deg)`, filter: 'drop-shadow(0 0 12px #ffe3b0)'}} width={s * 2} height={s * 2} viewBox="-1 -1 2 2"><path d="M0-1Q.1-.1 1 0Q.1.1 0 1Q-.1.1-1 0Q-.1-.1 0-1Z" fill={CREAM}/></svg>; })}
      <Stroke d="M460 1585 C590 1525 790 1515 960 1480" at={3.56} dur={.16} w={20}/><Stroke d="M960 1585 C790 1535 610 1505 470 1470" at={3.66} dur={.14} w={20}/>
    </div>}
  </Camera>
  {br && <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}><Clip name="shopper" at={1.6} zoom={[1.3, 1.08]}/>
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%,transparent 30%,rgba(0,0,0,.6))'}}/>
    <Word text="Your" at={1.6} x={110} y={1080} size={150} from="up" rot={-4}/><Word text="customers" at={1.7} x={104} y={1240} size={196} look="red" from="up" rot={-4} stag={.022}/></AbsoluteFill>}
  </AbsoluteFill>;
};

// 7 — trust / experiences / confidence build up around her as glass cards
export const S7: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24;
  return <Camera id="s7" keys={[{t: 0, s: 1.3, y: 80}, {t: .3, s: 1.06, e: out}, {t: 1.3, s: 1.02}, {t: 3.1, s: 1.0, e: Easing.linear}, {t: 3.36, s: 1.06, y: 20, e: out}, {t: 4.2, s: 1.08, y: 20, e: Easing.linear}, {t: 4.6, s: 1.0, y: -10}, {t: 5.71, s: 1.05, y: -20, e: Easing.linear}]}>
    <Plate sid="s7"/>
    <GlassCard at={.54} x={215} y={470} w={350} h={470} clip="handshake" ry={24} rz={-6} label="trust" exit={3.2}/>
    <GlassCard at={1.5} x={865} y={440} w={350} h={470} clip="cafe" ry={-24} rz={6} label="experience" flip exit={3.2}/>
    <Word text="CONFIDENCE" at={3.26} x={540} y={330} size={220} look="slab" sy={2.0} align="c" from="up" stag={.022} dur={.25} float={.5}/>
    <Subject sid="s7"/>
    <Word text="so they are" at={.06} x={90} y={1330} size={104} from="up" stag={.016} exit={1.0}/><Word text="buying" at={.38} x={622} y={1330} size={104} from="up" stag={.016} exit={1.0}/><Word text="trust" at={.54} x={300} y={1475} size={230} look="red" from="scale" rot={-4} exit={1.0}/>
    <Word text="they are buying" at={1.05} x={170} y={1330} size={108} from="up" stag={.018} exit={2.4}/><Word text="experiences" at={1.5} x={130} y={1475} size={206} look="script" rot={-5} dur={.5} exit={2.4}/>
    <Word text="and they are buying" at={2.5} x={120} y={1360} size={98} from="up" stag={.022} exit={4.3}/><Word text="the" at={3.12} x={420} y={1515} size={170} look="script" rot={-5} exit={4.3}/>
    <Word text="that" at={4.36} x={90} y={1400} size={140} look="script" rot={-6}/><Word text="you" at={4.5} x={300} y={1420} size={116} from="up"/><Word text="actually" at={4.68} x={520} y={1420} size={116} from="up" stag={.018}/><Word text="promise" at={5.0} x={230} y={1555} size={206} look="red" from="scale" rot={-3}/><Stroke d="M250 1660 C430 1640 700 1615 960 1590" at={5.3} dur={.25} w={12} color={CREAM}/>
  </Camera>;
};

// 8 — "that you will DELIVER"
export const S8: React.FC = () => {
  const t = useT();
  return <Camera id="s8" keys={[{t: 0, s: 1.36, y: 40}, {t: .24, s: 1.18, y: 30, e: out}, {t: .52, s: 1.2, y: 30}, {t: .7, s: 1.32, y: 60, e: out}, {t: 1.13, s: 1.35, y: 64, e: Easing.linear}]}>
    <Plate sid="s8"/>
    <Word text="that you will" at={.06} size={96} arc={{cx: 510, cy: 640, r: 350, a: -62}} from="spin" stag={.022} float={.5}/>
    <Subject sid="s8"/>
    <Word text="deliver" at={.5} x={510} y={1130} size={212} look="red" align="c" from="slam" rot={-5} spread={[-.09, -.01]}/>
    <Stroke d="M250 1290 L330 1360 L500 1215" at={.72} dur={.2} w={22} color={CREAM}/>
  </Camera>;
};

// 9 — "And that's something that no logo can do on its own. / Your brand doesn't just need a good identity."
export const S9: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const bar = tw(t, .82, 1.12, 0, 1, out) * (1 - tw(t, 2.42, 2.58, 0, 1, inout)); const fr = tw(t, 2.5, 2.86, 0, 1, out);
  const cards = <><LogoCard at={.86} dur={1.7} p0={[1250, 380]} p1={[180, 560]} rot={[30, -60, 20, -20, 90, -40]} s0={.7} s1={.9} mark={0}/><LogoCard at={1.0} dur={1.6} p0={[-200, 700]} p1={[930, 520]} rot={[-20, 50, -30, 30, -80, 60]} s0={.6} s1={.8} mark={1}/></>;
  const inner = <>
    <Plate sid="s9"/>{cards}<Subject sid="s9"/>
    <LogoCard at={1.1} dur={1.5} p0={[1300, 1080]} p1={[960, 1240]} rot={[10, 40, -12, 24, -110, -30]} s0={1.0} s1={1.25} mark={2}/>
    <LogoCard at={1.3} dur={1.3} p0={[1300, 1500]} p1={[-260, 1290]} rot={[-10, -50, 24, 30, 120, 30]} s0={1.7} s1={2.1} blur={9} mark={0}/></>;
  return <AbsoluteFill style={{background: '#050505'}}>
    {fr > 0 && <AbsoluteFill><Img src={staticFile('tex/red.jpg')} style={{width: 1080, height: 1920}}/><AbsoluteFill style={{background: 'radial-gradient(circle at 22% 8%,rgba(255,60,40,.55),transparent 45%),linear-gradient(200deg,transparent 30%,rgba(8,6,8,.92) 88%)'}}/></AbsoluteFill>}
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `translate(0px,${fr * 150}px) scale(${1 - fr * .25})`, borderRadius: fr * 60, overflow: 'hidden', boxShadow: fr ? '0 60px 120px rgba(0,0,0,.7), 0 0 60px rgba(255,60,30,.25)' : undefined, clipPath: bar > 0 ? `inset(${bar * 430}px 0 ${bar * 430}px 0)` : undefined}}>
      <Camera id="s9" keys={[{t: 0, s: 1.24, y: 60}, {t: .24, s: 1.02, e: out}, {t: .84, s: 1.05, e: Easing.linear}, {t: 1.12, s: 1.18, y: -30, e: out}, {t: 2.42, s: 1.26, y: -40, e: Easing.linear}, {t: 2.6, s: 1.0, y: 0}, {t: 5.38, s: 1.06, e: Easing.linear}]}>{inner}</Camera>
      {fr > 0 && <AbsoluteFill style={{backgroundImage: `url(${staticFile('tex/dot.png')})`, opacity: .20 * fr, WebkitMaskImage: 'radial-gradient(circle at 50% 42%,transparent 26%,#000 62%)'}}/>}
      {fr > 0 && <AbsoluteFill style={{borderRadius: 60, boxShadow: 'inset 0 0 0 2px rgba(255,255,255,.28), inset 0 -500px 340px -200px rgba(0,0,0,.65)'}}/>}
    </div>
    <Word text="and that's" at={.04} x={110} y={1190} size={112} from="up" stag={.018} exit={.86}/><Word text="something" at={.5} x={270} y={1330} size={158} look="red" from="up" rot={-3} exit={.95}/>
    <Word text="that" at={.78} x={120} y={1290} size={96} look="script" exit={2.42}/><Word text="no logo" at={1.0} x={540} y={1410} size={216} look="red" align="c" from="slam" rot={-2} exit={2.42}/>
    <Word text="can do" at={1.44} x={150} y={1560} size={112} from="up" exit={2.42}/><Word text="on its own" at={1.78} x={500} y={1560} size={112} from="up" stag={.02} exit={2.42}/>
    <Word text="your" at={2.52} x={150} y={262} size={118} from="up" rot={-3}/><div style={{position: "absolute", left: 428, top: 172, width: 430 * tw(t, 2.76, 2.98, 0, 1), height: 142, background: CREAM, transform: "rotate(-3deg)", transformOrigin: "0 50%", boxShadow: "0 0 50px rgba(255,220,170,.55), 0 14px 26px rgba(0,0,0,.4)"}}/><Word text="brand" at={2.82} x={446} y={246} size={150} look="red" from="up" rot={-3}/><Word text="doesn't" at={3.22} x={170} y={392} size={126} from="left" rot={-3}/><Word text="just" at={3.58} x={600} y={370} size={176} look="script" rot={-7}/><Word text="need a" at={3.86} x={330} y={500} size={112} from="up" rot={-3} stag={.02}/>
    <Word text="good" at={4.32} x={230} y={1240} size={250} look="script" rot={-6} dur={.24}/>
    <Word text="IDENTITY" at={4.54} x={540} y={1460} size={220} look="slabwhite" sy={1.3} align="c" from="up" stag={.03} dur={.24} rot={-3}/>
  </AbsoluteFill>;
};

// 10 — content → strategy → presence → TRUST
export const S10: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const tr = track('s10', f), hd = tr.head; const c1 = t >= .6 && t < 1.25;
  const P = [[150, 520], [420, 330], [760, 260], [945, 520], [880, 800], [160, 850]], E = [[0, 1], [1, 2], [2, 3], [3, 4], [0, 5], [1, 3]];
  return <AbsoluteFill><Camera id="s10" keys={[{t: 0, s: 1.3, y: -40}, {t: .26, s: 1.12, y: -30, e: out}, {t: .6, s: 1.14, y: -30, e: Easing.linear}, {t: 1.25, s: 1.24, y: -60}, {t: 1.5, s: 1.12, y: -40, e: out}, {t: 2.05, s: 1.12, y: -40}, {t: 2.4, s: 1.0, y: 0}, {t: 4.4, s: 1.03, e: Easing.linear}, {t: 4.62, s: 1.0, e: out}, {t: 5.5, s: 1.0}, {t: 5.92, s: 1.5, y: -160, e: Easing.in(Easing.cubic)}]}>
    <Plate sid="s10"/>
    {t > 1.2 && t < 2.2 && Array.from({length: 6}, (_, i) => { const k = ((t - 1.2) * .9 + i / 6) % 1; return <div key={i} style={{position: 'absolute', left: 500 - 760 * k, top: 760 - 760 * k, width: 1520 * k, height: 1520 * k, borderRadius: '50%', border: `${10 * (1 - k) + 2}px solid ${i % 2 ? '#fff0d8' : '#e2231b'}`, opacity: (1 - k) * .9 * tw(t, 1.2, 1.3, 0, 1) * (1 - tw(t, 2.05, 2.18, 0, 1)), boxShadow: '0 0 26px rgba(255,120,70,.35)'}}/>; })}
    {t > 2.05 && t < 3.6 && <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: 1080, height: 1920, opacity: 1 - tw(t, 3.36, 3.52, 0, 1), filter: 'drop-shadow(0 0 12px rgba(255,190,130,.6)) drop-shadow(0 12px 14px rgba(0,0,0,.5))'}}>
      {E.map(([a, b], i) => <path key={i} d={`M${P[a][0]} ${P[a][1]} Q${(P[a][0] + P[b][0]) / 2} ${(P[a][1] + P[b][1]) / 2 - 70} ${P[b][0]} ${P[b][1]}`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - tw(t, 2.62 + i * .06, 2.95 + i * .06, 0, 1, inout)} stroke={i % 2 ? '#ff3a28' : CREAM} strokeWidth="7" fill="none"/>)}
      {P.map(([x, y], i) => { const k = tw(t, 2.12 + i * .06, 2.4 + i * .06, 0, 1, back); return <g key={i} transform={`translate(${x},${y + wob(t, i, 5)}) scale(${k * (1 + .25 * tw(t, 2.85, 3, 0, 1) - .25 * tw(t, 3, 3.3, 0, 1))})`}><circle r="38" fill={i % 2 ? '#c4120e' : '#f7efe1'}/><circle r="38" fill="none" stroke="rgba(0,0,0,.25)" strokeWidth="3"/><circle r="13" fill={i % 2 ? '#f7efe1' : '#c4120e'}/></g>; })}</svg>}
    <Word text="TRUST" at={4.48} x={540} y={560} size={400} look="slab" sy={1.75} align="c" from="slam" float={.4}/>
    <Subject sid="s10"/>
    <Word text="it needs" at={.06} x={130} y={1290} size={124} from="up" stag={.018} exit={.62}/><Word text="the" at={.4} x={640} y={1280} size={160} look="script" exit={.62}/>
    <Word text="that" at={1.25} x={110} y={1290} size={150} look="script" rot={-6} exit={2.08}/><Word text="communicates" at={1.32} x={110} y={1420} size={126} look="red" from="left" stag={.028} rot={-3} exit={2.08}/>
    <Word text="the" at={2.08} x={110} y={1270} size={112} from="up" exit={3.34}/><Word text="strategy" at={2.16} x={290} y={1262} size={176} look="red" from="up" exit={3.34} rot={-2}/><Word text="that" at={2.6} x={180} y={1420} size={150} look="script" exit={3.34} rot={-6}/><Word text="connects" at={2.86} x={420} y={1430} size={142} from="scale" stag={.03} exit={3.34}/>
    <Word text="builds" at={4.2} x={330} y={1420} size={176} from="up" exit={5.5} rot={-3}/>
  </Camera>
  {c1 && <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}><Clip name="filming" at={.6} zoom={[1.2, 1.04]}/><AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(0,0,0,.25),transparent 35%,rgba(0,0,0,.6))'}}/>
    <Word text="CONTENT" at={.62} x={540} y={1130} size={270} look="slab" sy={1.7} align="c" from="up" stag={.022} dur={.2}/></AbsoluteFill>}
  {t >= 3.32 && t < 4.4 && <AbsoluteFill style={{overflow: 'hidden', background: '#000', transform: `translateY(${tw(t, 4.2, 4.4, 0, 1, Easing.in(Easing.cubic)) * -2100}px)`}}><Clip name="phone" at={3.32} len={30} zoom={[1.24, 1.06]}/><AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(0,0,0,.2),transparent 35%,rgba(0,0,0,.5))'}}/>
    <Word text="and the" at={3.34} x={110} y={1110} size={118} from="up" rot={-4}/><TornStrip img="strip1" at={3.46} y={1165} h={330} rot={-4} dir={-1}><div style={{position: 'absolute', left: 700, top: 160}}><Word text="PRESENCE" at={3.56} x={0} y={-52} size={176} look="slab" align="c" sy={1.2} from="down" stag={.025} float={0} css={{textShadow: '2px 2px 0 #3a0303,4px 4px 0 #3a0303'}}/></div></TornStrip>
    <Word text="that" at={3.92} x={640} y={1540} size={180} look="script" rot={-6}/></AbsoluteFill>}
  </AbsoluteFill>;
};

// 11 — "Okay, so that's what we work on at Social Priyanka"
export const S11: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const on = tw(t, 1.6, 1.9, 0, 1);
  return <Camera id="s11" keys={[{t: 0, s: 1.5, y: -160}, {t: .3, s: 1.06, y: 0, e: out}, {t: 1.55, s: 1.1, y: -10, e: Easing.linear}, {t: 1.85, s: 1.08, y: 72, e: out}, {t: 3.84, s: 1.11, y: 92, e: Easing.linear}]}>
    <Plate sid="s11" style={{filter: `brightness(${1 - .28 * on})`}}/>
    <NeonSP at={1.6} x={590} y={210} s={1.3}/>
    <AbsoluteFill style={{opacity: on * .55, background: 'radial-gradient(circle at 56% 20%,rgba(255,170,110,.55),transparent 55%)', mixBlendMode: 'screen'}}/>
    <Subject sid="s11"/>
    <AbsoluteFill style={{opacity: on * .3, background: 'radial-gradient(circle at 60% 18%,rgba(255,170,110,.6),transparent 42%)', mixBlendMode: 'screen'}}/>
    <Word text="okay," at={.06} x={100} y={1150} size={150} look="script" rot={-7} exit={1.5} dur={.2}/><Word text="so that's" at={.27} x={420} y={1180} size={112} from="up" stag={.018} exit={1.5}/>
    <Word text="what we" at={.72} x={130} y={1300} size={120} from="up" stag={.02} exit={1.5}/><Word text="work on" at={1.0} x={270} y={1440} size={204} look="red" from="up" rot={-3} exit={1.5}/>
    <Word text="at" at={1.45} x={110} y={1195} size={120} look="script" rot={-6}/>
    <Word text="social." at={1.66} x={240} y={1200} size={190} from="up" stag={.03} rot={-3} css={{fontWeight: 800}}/><Word text="priyanka" at={2.05} x={190} y={1385} size={220} look="redscript" rot={-6} dur={.55}/>
    <Stroke d="M190 1520 C420 1490 700 1470 930 1430" at={2.55} dur={.35} w={10}/>
  </Camera>;
};

// 12 — short brand sign-off, built from her own silhouette
export const End: React.FC = () => {
  const f = useCurrentFrame(), t = f / 24; const n = 91; const o = 1 - tw(t, .12, .3, 0, 1);
  return <AbsoluteFill style={{background: '#050304'}}>
    <Img src={staticFile(`seq/s11/f${String(n - 1).padStart(4, '0')}.webp`)} style={{display: 'none'}}/>
    <AbsoluteFill style={{opacity: o, filter: `blur(${tw(t, .04, .3, 0, 60)}px)`, transform: `scale(${tw(t, 0, .3, 1, 1.12)})`}}><AbsoluteFill style={{background: '#D3130E', WebkitMaskImage: `url(${staticFile(`seq/s11/f${String(n - 1).padStart(4, '0')}.webp`)})`, WebkitMaskSize: '1080px 1920px'}}/></AbsoluteFill>
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 42%,rgba(190,24,14,.34),transparent 48%)', opacity: tw(t, .04, .4, 0, 1)}}/>
    <NeonSP at={.12} x={556} y={760} s={1.0}/>
    <Word text="@social.priyanka" at={.42} x={540} y={1050} size={92} align="c" from="up" stag={.018} float={.3}/>
  </AbsoluteFill>;
};
