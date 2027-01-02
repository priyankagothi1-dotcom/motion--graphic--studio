import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import type {CSSProperties, ReactNode} from 'react';
import {C, inOut, ramp} from './theme';
import {CAPS} from './captions';

const s = (t: number) => Math.round(t * 30);

/** One graded plate. Cuts sit on a 0.5s grid (the score's pulse). fade = dissolve-in length. */
type Shot = {id: string; at: number; to: number; z0?: number; z1?: number; ox?: number; oy?: number; fade?: number; whip?: number};
const SHOTS: Shot[] = [ // cut to Vibha's recording
  {id: 'A1', at: 0, to: 2.1, z0: 1.06, z1: 1},
  {id: 'D1', at: 2.1, to: 4.95, z0: 1, z1: 1.05, oy: 65}, // "meri daughter ke liye"
  {id: 'A3', at: 4.95, to: 6.4, z0: 1.1, z1: 1.05},
  {id: 'A6', at: 6.4, to: 7.5, z0: 1.12, z1: 1.07},
  {id: 'A4', at: 7.5, to: 9.05, z0: 1, z1: 1.04},
  {id: 'A8', at: 9.05, to: 9.7, z0: 1.02, z1: 1.1},
  {id: 'J1', at: 9.7, to: 11, z0: 1.03, z1: 1.1}, // the first batch of jars
  {id: 'B1', at: 11, to: 11.7, z0: 1.02, z1: 1.05},
  {id: 'M1', at: 11.7, to: 12.7, z0: 1.04, z1: 1.08, whip: 1}, // "11 mothers"
  {id: 'N1', at: 12.7, to: 14.2, z0: 1.03, z1: 1.09, oy: 35}, // handing over the tin: "ko diye... unke feedback par"
  {id: 'C2', at: 14.2, to: 15.15, z0: 1, z1: 1.04},
  {id: 'B2', at: 15.15, to: 16.7, z0: 1.03, z1: 1.08, oy: 35},
  {id: 'M2', at: 16.7, to: 18.1, z0: 1.05, z1: 1.09},
  {id: 'T1', at: 18.1, to: 18.45, z0: 1.05, z1: 1.01},
  {id: 'T2', at: 18.45, to: 18.8, z0: 1.05, z1: 1.01},
  {id: 'T3', at: 18.8, to: 19.15, z0: 1.05, z1: 1.01},
  {id: 'T4', at: 19.15, to: 19.5, z0: 1.05, z1: 1.01},
  {id: 'T5', at: 19.5, to: 22.6, z0: 1.06, z1: 1},
  {id: 'C1', at: 22.3, to: 25, z0: 1.04, z1: 1.14, fade: 0.3},
  {id: 'G1', at: 28.3, to: 29.9, z0: 1, z1: 1.04, oy: 60},
  {id: 'D2', at: 29.9, to: 31.75, z0: 1, z1: 1.05, oy: 65},
  {id: 'G3', at: 31.75, to: 33.2, z0: 1, z1: 1.05, oy: 45},
  {id: 'K0', at: 33.2, to: 34.25, z0: 1, z1: 1.05}, // 4K: the front label going on
  {id: 'K1', at: 34.25, to: 34.9, z0: 1, z1: 1.03}, // NOTHING MORE sticker pressed onto the lid
  {id: 'K3', at: 34.9, to: 36.05, z0: 1.02, z1: 1.08}, // match cut: the same logo, sharp, on "brand"
  {id: 'K2', at: 36.05, to: 36.65, z0: 1.08, z1: 1.04},
  {id: 'R1', at: 36.65, to: 37.55, z0: 1.02, z1: 1.07},
];

const Plate = ({id, z0 = 1, z1 = 1.05, ox = 50, oy = 50, fade = 0, whip = 0, len}: Shot & {len: number}) => {
  const f = useCurrentFrame();
  const w = whip ? 1 - ramp(f, 0, 0.3) : 0; // follows the handing-over arm into the fair
  return (
    <AbsoluteFill style={{opacity: fade ? ramp(f, 0, fade, inOut) : 1, filter: w > 0.02 ? `blur(${w * 9}px)` : undefined}}>
      <OffthreadVideo muted src={staticFile(`shots/${id}.mp4`)}
        style={{width: '100%', height: '100%', objectFit: 'cover', transformOrigin: `${ox}% ${oy}%`, translate: `${w * 90}px 0px`,
          scale: String(interpolate(f, [0, len], [z0, z1]) + w * 0.18)}} />
    </AbsoluteFill>
  );
};

export const Grain = () => {
  const f = Math.floor(useCurrentFrame() / 1);
  return <AbsoluteFill style={{backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '480px 480px', mixBlendMode: 'overlay', opacity: 0.13,
    backgroundPosition: `${Math.floor(random('x' + f) * 480)}px ${Math.floor(random('y' + f) * 480)}px`}} />;
};

const LeafShadow = ({o, blend = 'multiply', dx = 0}: {o: number; blend?: CSSProperties['mixBlendMode']; dx?: number}) => {
  const f = useCurrentFrame();
  return <Img src={staticFile('leafshadow.png')} style={{position: 'absolute', left: -140 + dx, top: -60, width: 1400, mixBlendMode: blend, opacity: o, transformOrigin: '90% 0%',
    rotate: `${Math.sin(f / 46) * 1.3}deg`, translate: `${Math.sin(f / 60) * 16}px ${Math.cos(f / 52) * 9}px`}} />;
};

/** Line-mask reveal. */
const Line = ({a, children, style}: {a: number; children: ReactNode; style?: CSSProperties}) => {
  const f = useCurrentFrame(); const p = ramp(f, a, a + 0.75);
  return <div style={{overflow: 'hidden', padding: '0 24px 0.14em', marginBottom: '-0.14em'}}><div style={{translate: `0px ${(1 - p) * 112}%`, opacity: p, ...style}}>{children}</div></div>;
};

const Headline = ({a, b, l1, l2, size = 104, top = 300}: {a: number; b: number; l1: string; l2?: string; size?: number; top?: number}) => {
  const f = useCurrentFrame(); if (f < s(a) || f > s(b)) return null;
  const o = 1 - ramp(f, b - 0.3, b, inOut);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', inset: '0 0 auto 0', height: 980, opacity: ramp(f, a, a + 0.4), background: 'linear-gradient(180deg, rgba(46,36,18,.66) 0%, rgba(46,36,18,.52) 48%, rgba(38,34,22,0) 100%)'}} />
      <div style={{position: 'absolute', top, width: '100%', textAlign: 'center', fontFamily: 'Cormorant', fontWeight: 500, fontSize: size, lineHeight: 1.02, letterSpacing: '-0.012em', color: C.ivory, textShadow: '0 2px 26px rgba(30,24,14,.45)'}}>
        <Line a={a}>{l1}</Line>{l2 ? <Line a={a + 0.16} style={{fontStyle: 'italic', color: C.cream}}>{l2}</Line> : null}
      </div>
    </AbsoluteFill>
  );
};

const Captions = () => {
  const f = useCurrentFrame(); const c = CAPS.find((x) => x.burn !== false && f >= s(x.a) && f < s(x.b)); if (!c) return null;
  const dark = c.a >= 24.5 && c.a < 28.7; const p = ramp(f, c.a, c.a + 0.35); const o = Math.min(p, 1 - ramp(f, c.b - 0.14, c.b, inOut));
  return (
    <AbsoluteFill>
      {dark ? null : <div style={{position: 'absolute', inset: 'auto 0 0 0', height: 900, opacity: o, background: 'linear-gradient(0deg, rgba(34,28,18,.62) 0%, rgba(34,28,18,.55) 48%, rgba(34,28,18,0) 100%)'}} />}
      <div style={{position: 'absolute', top: dark ? 1590 : 1376, left: 120, right: 120, textAlign: 'center', textWrap: 'balance', opacity: o, translate: `0px ${(1 - p) * 14}px`, fontFamily: 'Manrope', fontWeight: 600, fontSize: 47, lineHeight: 1.34, letterSpacing: '-0.005em', color: dark ? C.coffee : C.ivory, textShadow: dark ? undefined : '0 1px 18px rgba(20,16,8,.55)'} as CSSProperties}>
        {c.t.split('*').map((w, i) => i % 2 ? <span key={i} style={{fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 600, fontSize: 68, lineHeight: 0.9, whiteSpace: 'nowrap', fontFeatureSettings: '"lnum"', color: dark ? C.olive : C.cream}}>{w}</span> : w)}
      </div>
    </AbsoluteFill>
  );
};

const Oily = () => {
  const f = useCurrentFrame(); if (f < s(22.35) || f >= s(25)) return null;
  const p = ramp(f, 22.52, 22.85); const q = ramp(f, 22.72, 23.1); const g = ramp(f, 23.3, 23.7);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(48,36,20,.46)', opacity: ramp(f, 22.3, 22.6)}} />
      <div style={{position: 'absolute', left: 110, top: 650, width: 860, height: 520, borderRadius: 10, background: 'linear-gradient(160deg,#F7F0E3,#EDE2CE)', opacity: p, translate: `0px ${(1 - p) * 46}px`, scale: String(interpolate(f, [s(22.3), s(25)], [0.985, 1.02])), boxShadow: '0 50px 90px -20px rgba(30,18,6,.55), 0 8px 22px rgba(30,18,6,.25)'}}>
        <div style={{position: 'absolute', top: 54, left: 64, fontFamily: 'Manrope', fontWeight: 600, fontSize: 40, letterSpacing: '0', color: C.olive}}>Pehle feedback</div>
        <div style={{position: 'absolute', top: 138, left: 60, fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 500, fontSize: 124, lineHeight: 1, letterSpacing: '-0.02em', color: C.coffee}}><div style={{clipPath: `inset(-10% ${(1 - q) * 100}% -20% -5%)`}}>“Too oily.”</div><div style={{clipPath: `inset(-10% ${(1 - g) * 100}% -20% -5%)`}}>“Greasy.”</div></div>
        <svg width="400" height="40" viewBox="0 0 400 40" style={{position: 'absolute', left: 64, top: 402}}><path d="M4 24 C 90 8, 190 32, 280 16 S 370 14, 380 20" fill="none" stroke={C.olive} strokeWidth="4" strokeLinecap="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - ramp(f, 23.65, 24.1, inOut)} /></svg>
      </div>
    </AbsoluteFill>
  );
};

const NOTES = ['', '', '', '', 'paanch baar.'];
const Counter = ({clean}: {clean: boolean}) => {
  const f = useCurrentFrame(); if (f < s(18.1) || f >= s(22.6)) return null;
  const i = Math.min(4, Math.floor((f - s(18.1)) / 10.5)); const t0 = 18.1 + i * 0.35; const last = i === 4;
  const p = ramp(f, t0, t0 + 0.3); const up = last && !clean ? ramp(f, 19.75, 20.2, inOut) : 0;
  const w = interpolate(f, [s(t0) + 2, s(t0) + 11], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity: 1 - ramp(f, 22.22, 22.5, inOut)}}>
      <AbsoluteFill style={{background: last ? `rgba(44,38,22,${0.28 + 0.26 * up})` : 'rgba(44,38,22,.24)'}} />
      <div style={{position: 'absolute', left: 190, top: 560 - up * 190, width: 700, height: 640, scale: String(1 - up * 0.22), borderRadius: 14, overflow: 'hidden', background: 'rgba(250,246,239,.2)', backdropFilter: 'blur(22px)', border: '1.5px solid rgba(250,246,239,.45)', boxShadow: '0 40px 80px -24px rgba(26,18,6,.5)'}}>
        <div style={{position: 'absolute', top: 40, left: 46, fontFamily: 'Manrope', fontWeight: 600, fontSize: 28, color: C.ivory}}>Trial</div>
        <div style={{position: 'absolute', top: 48, right: 46, display: 'flex', gap: 10}}>{[0, 1, 2, 3, 4].map((k) => <div key={k} style={{width: 34, height: 5, borderRadius: 3, background: C.ivory, opacity: k <= i ? 1 : 0.3}} />)}</div>
        <div style={{position: 'absolute', top: 52, width: '100%', textAlign: 'center', fontFamily: 'Cormorant', fontWeight: 500, fontSize: 440, lineHeight: 1, letterSpacing: '-0.04em', color: C.ivory, fontFeatureSettings: '"lnum"', textShadow: '0 6px 40px rgba(40,26,8,.35)'}}>
          <div style={{overflow: 'hidden', height: 440}}><div style={{translate: `0px ${(1 - p) * 62}%`, opacity: p}}>0{i + 1}</div></div></div>
        <div style={{position: 'absolute', bottom: 48, width: '100%', textAlign: 'center', fontFamily: 'Caveat', fontWeight: 500, fontSize: 76, lineHeight: 1, color: C.cream, rotate: '-2.5deg'}}><span style={{clipPath: `inset(-20% ${(1 - w) * 100}% -20% -5%)`, display: 'inline-block', padding: '0 12px'}}>{NOTES[i]}</span></div>
      </div>
      {last && !clean ? (
        <div style={{position: 'absolute', top: 1010, width: '100%', textAlign: 'center', fontFamily: 'Cormorant', color: C.ivory, textShadow: '0 2px 24px rgba(30,24,14,.5)'}}>
          <Line a={20.1} style={{fontSize: 84, fontWeight: 600, letterSpacing: '0.015em', lineHeight: 1.1, fontFeatureSettings: '"lnum"'}}>IT TOOK FIVE TRIES.</Line>
          <Line a={20.5} style={{fontSize: 62, fontStyle: 'italic', fontWeight: 500, color: C.cream, lineHeight: 1.25}}>Good enough wasn’t enough.</Line>
        </div>) : null}
    </AbsoluteFill>
  );
};

const Card = ({a, x, y, r, w = 700, q, img, h = 130, size = 104, depth}: {a: number; x: number; y: number; r: number; w?: number; q: string; img: string; h?: number; size?: number; depth: number}) => {
  const f = useCurrentFrame(); const p = ramp(f, a, a + 0.85); const drift = Math.sin(f / 40 + depth) * 4;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, opacity: ramp(f, a, a + 0.35), transform: `translate3d(0,${(1 - p) * 120 + drift}px,${depth * 60 - (1 - p) * 260}px) rotateX(${(1 - p) * 16}deg) rotateZ(${r}deg)`, borderRadius: 22, background: 'linear-gradient(150deg, rgba(255,253,248,.95), rgba(250,244,232,.88))', border: '1.5px solid rgba(255,255,255,.85)', boxShadow: '0 46px 70px -28px rgba(84,58,34,.42), 0 10px 24px -8px rgba(84,58,34,.18)', padding: '20px 42px 28px'}}>
      <div style={{fontFamily: 'Cormorant', fontWeight: 600, fontSize: size, lineHeight: 1.06, letterSpacing: '-0.02em', color: C.coffee, marginTop: 4, whiteSpace: 'nowrap'}}>{q}</div>
      <div style={{marginTop: 14, height: h, borderRadius: 12, overflow: 'hidden', background: '#fff', width: 'fit-content', boxShadow: '0 2px 10px rgba(84,58,34,.16)'}}><Img src={staticFile(img)} style={{height: '100%', display: 'block'}} /></div>
    </div>
  );
};

const Validation = ({clean}: {clean: boolean}) => {
  const f = useCurrentFrame(); if (f < s(24.25) || f >= s(28.8)) return null;
  const w = ramp(f, 24.25, 24.75, inOut); const o = 1 - ramp(f, 28.45, 28.8, inOut); const cam = interpolate(f, [s(24.25), s(28.8)], [0, 1]);
  return (
    <AbsoluteFill style={{opacity: o, clipPath: `inset(${(1 - w) * 100}% 0 0 0)`}}>
      <AbsoluteFill style={{background: `radial-gradient(120% 80% at 20% 10%, ${C.ivory}, ${C.oat} 55%, #E3D5BC 100%)`}} />
      <LeafShadow o={0.5} />
      {clean ? null : <div style={{position: 'absolute', top: 262, width: '100%', textAlign: 'center', fontFamily: 'Cormorant', fontWeight: 500, fontSize: 104, lineHeight: 1.0, letterSpacing: '-0.015em', color: C.deep}}>
        <Line a={24.4}>Their words.</Line><Line a={24.55} style={{fontStyle: 'italic', color: C.olive}}>Not ours.</Line></div>}
      <AbsoluteFill style={{perspective: 1700, perspectiveOrigin: '50% 50%'}}>
        <AbsoluteFill style={{transformStyle: 'preserve-3d', transform: `rotateY(${interpolate(cam, [0, 1], [-4.5, 3.5])}deg) rotateX(${interpolate(cam, [0, 1], [2.5, -1])}deg) translateY(${interpolate(cam, [0.4, 1], [0, -18], {extrapolateLeft: 'clamp'})}px)`}}>
          <Card a={24.5} x={80} y={530} r={-1.4} depth={0} w={600} size={88} q="Loved it" img="fb_loved.png" h={112} />
          <Card a={25.3} x={170} y={806} r={0.9} depth={0.3} w={820} size={66} q="The cream is just awesome…." img="fb_awesome.png" h={88} />
          <Card a={26.0} x={90} y={1042} r={-0.8} depth={0.5} w={760} size={76} q="It was really amazing." img="fb_amazing.png" h={88} />
          <Card a={26.7} x={390} y={1282} r={1.1} depth={0.7} w={600} size={88} q="Definitely" img="fb_definitely.png" h={112} />
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Reveal = () => {
  const f = useCurrentFrame(); if (f < s(37.05)) return null;
  const k = ramp(f, 37.05, 37.4, inOut); const z = interpolate(f, [s(37.05), 1344], [1.1, 1.14]);
  const word = ramp(f, 37.2, 38.0, inOut); const leaf = ramp(f, 37.1, 37.9);
  return (
    <AbsoluteFill style={{opacity: k, background: '#14160f'}}>
      <Sequence from={s(37.05)} layout="none">
        <OffthreadVideo muted src={staticFile('shots/R2.mp4')} style={{position: 'absolute', top: -90, width: 1080, height: 1920, scale: String(z), transformOrigin: '48% 80%'}} />
      </Sequence>
      <AbsoluteFill style={{background: 'radial-gradient(60% 34% at 46% 66%, rgba(255,214,150,.20), rgba(0,0,0,0) 100%)', mixBlendMode: 'soft-light'}} />
      <LeafShadow o={0.34} dx={60} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(40,50,30,.95) 0%, rgba(40,50,30,.88) 34%, rgba(40,50,30,.42) 49%, rgba(0,0,0,0) 60%, rgba(20,22,15,0) 82%, rgba(20,22,15,1) 97%)'}} />
      <Img src={staticFile('logo_leaf.png')} style={{position: 'absolute', top: 262, left: 466, width: 148, opacity: leaf, translate: `0px ${(1 - leaf) * 26}px`}} />
      <Img src={staticFile('logo_word.png')} style={{position: 'absolute', top: 478, left: 160, width: 760, height: 'auto', clipPath: `inset(0 ${(1 - word) * 100}% 0 0)`}} />
      <div style={{position: 'absolute', top: 632, width: '100%', textAlign: 'center', fontFamily: 'Manrope', fontWeight: 600, fontSize: 37, letterSpacing: '0.005em', color: C.ivory}}><Line a={38.15} style={{lineHeight: 1.4}}>Waterless Whipped Body Lotion</Line></div>
      <div style={{position: 'absolute', top: 724, width: '100%', textAlign: 'center', fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 500, fontSize: 64, color: C.cream}}><div style={{display: 'flex', justifyContent: 'center'}}><Line a={40.35} style={{lineHeight: 1.25}}>Nothing unnecessary.</Line><div style={{marginLeft: -32}}><Line a={42.05} style={{lineHeight: 1.25}}>Nothing More.</Line></div></div></div>
    </AbsoluteFill>
  );
};

export const Launch = ({clean}: {clean: boolean}) => (
  <AbsoluteFill style={{background: '#14160f'}}>
    {SHOTS.map((x) => <Sequence key={x.id} name={x.id} from={s(x.at)} durationInFrames={s(x.to) - s(x.at)}><Plate {...x} len={s(x.to) - s(x.at)} /></Sequence>)}
    <AbsoluteFill style={{background: 'radial-gradient(90% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(34,24,10,.34) 100%)'}} />
    <Oily />
    <Counter clean={clean} />
    <Validation clean={clean} />
    <Reveal />
    {clean ? null : <>
      <Headline a={0.1} b={2.0} l1="It began with a" l2="mother’s determination." />
      <Headline a={9.0} b={10.3} l1="Made from" l2="scratch." size={132} />
      <Headline a={16.5} b={18.1} l1="Real people." l2="Real opinions." size={118} />
      <Headline a={31.75} b={33.2} l1="My reason" l2="never changed." size={118} />
      <Captions />
    </>}
    <Grain />
    <Audio src={staticFile('audio/mix.wav')} />
  </AbsoluteFill>
);
