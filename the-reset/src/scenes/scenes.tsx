import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, Freeze, Img, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Chapter} from '../chapter';
import {F, Focus, INOUT, ip, Mono, OUT, Rise} from '../type';
import {Stage} from '../three/Stage';
import {openingWorld} from '../three/worldOpening';
import {elevatorWorld} from '../three/worldElevator';
import {performanceWorld} from '../three/worldPerformance';
import {endingWorld} from '../three/worldEnding';
import route from '../route.json';

type P = {ch: Chapter; samples: number};
const at = (top: number, x: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', ...x});
const Scrim: React.FC<{css: string}> = ({css}) => <AbsoluteFill style={{background: css}} />;
export const Grain: React.FC<{k?: number}> = ({k = 0.3}) => { const f = useCurrentFrame(); return <AbsoluteFill style={{backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '640px', backgroundPosition: `${Math.floor(random(`x${f}`) * 640)}px ${Math.floor(random(`y${f}`) * 640)}px`, mixBlendMode: 'overlay', opacity: k}} />; };
const Preload: React.FC = () => <Img src={staticFile('grain.png')} style={{width: 1, height: 1, opacity: 0}} />;

export const Opening: React.FC<P> = ({ch, samples}) => {
  const build = useMemo(() => openingWorld([ch.series[0], ch.series[1]]), [ch]);
  return <AbsoluteFill><Stage build={build} samples={samples} />
    <div style={at(1232)}><Mono text={ch.date} at={20} out={91} dot style={{fontSize: 34}} /></div>
    <div style={at(1290)}><Rise text={ch.copy.opening} at={34} out={91} style={{fontFamily: F.cond, fontWeight: 600, fontSize: 104, color: '#F5F5F5'}} track={[0.16, 0.05]} /></div>
    <div style={at(1392)}><Mono text={ch.chapter} at={162} out={214} dot style={{fontSize: 34}} /></div>
    <div style={at(1448)}><Focus text={ch.title} at={170} out={214} style={{fontFamily: F.body, fontWeight: 500, fontSize: 40, color: '#F5F5F5'}} track={[0.62, 0.34]} /></div>
  </AbsoluteFill>;
};
export const Elevator: React.FC<P> = ({ch, samples}) => {
  const build = useMemo(() => elevatorWorld(ch.copy.elevator), [ch]); const f = useCurrentFrame(); const b = f >= 60 ? Math.exp(-(f - 60) / 3.2) : 0;
  return <AbsoluteFill><Stage build={build} samples={Math.max(4, Math.round(samples * 0.75))} /><AbsoluteFill style={{background: '#fff', opacity: 0.4 * b, mixBlendMode: 'soft-light'}} /><Grain k={0.12} /></AbsoluteFill>;
};

const Plate: React.FC<{id: string; style?: React.CSSProperties; freeze?: number}> = ({id, style, freeze}) => { const v = <OffthreadVideo muted src={staticFile(`plates/${id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />; return freeze === undefined ? v : <Freeze frame={freeze}>{v}</Freeze>; };
const VIG = 'radial-gradient(115% 80% at 50% 44%, rgba(8,8,8,0) 42%, rgba(8,8,8,.62) 100%)';
/** hard cut with a short decaying push: energy without a whoosh */
const Hit: React.FC<{children: React.ReactNode; k?: number; drift?: number}> = ({children, k = 0.07, drift = 0.0006}) => { const f = useCurrentFrame(); return <AbsoluteFill style={{scale: `${1.012 + k * Math.exp(-f / 4.2) + f * drift}`}}>{children}</AbsoluteFill>; };

const Split: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(); const H = 628, G = 18; const ids = ['s4c1', 's4c2', 's4c3'];
  return <AbsoluteFill style={{background: '#080808'}}>{ids.map((id, i) => { const k = ip(f, i * 2, i * 2 + 13, 1, 0), dir = i % 2 ? -1 : 1, o = ip(f, 38 + i, 46 + i, 0, 1, Easing.bezier(0.7, 0, 0.84, 0));
    return <div key={id} style={{position: 'absolute', left: 0, right: 0, top: i * (H + G), height: H, overflow: 'hidden', translate: `${(k - o) * 1120 * dir}px 0`}}><div style={{position: 'absolute', inset: 0, scale: `${1.1 - f * 0.0012}`, translate: `${k * -360 * dir}px 0`}}><Plate id={id} style={{filter: i === 1 ? 'brightness(.62) contrast(1.05)' : undefined}} /></div></div>; })}
    <div style={at(H + G, {height: H, alignItems: 'center'})}><Rise text={text} at={8} out={37} stagger={0.8} dur={16} style={{fontFamily: F.head, fontSize: 206, color: '#F5F5F5'}} track={[0.05, 0.005]} /></div>
  </AbsoluteFill>;
};
const Masked: React.FC<{lines: string[]}> = ({lines}) => {
  const f = useCurrentFrame(), FR = 42, n = Math.min(f, FR), fz = f >= FR ? f - FR : 0, on = f >= FR; const pull = on ? ip(fz, 0, 18, 0, 1) : 0;
  return <AbsoluteFill><AbsoluteFill style={{filter: on ? `grayscale(${0.75 * pull}) brightness(${1 - 0.42 * pull})` : undefined, scale: `${1 + pull * 0.03}`}}>{on ? <Plate id="s4dz" freeze={0} /> : <Plate id="s4d" freeze={n} />}</AbsoluteFill>
    <Scrim css="linear-gradient(180deg, rgba(8,8,8,.55) 0%, rgba(8,8,8,.12) 42%, rgba(8,8,8,0) 60%)" />
    <div style={at(158, {justifyContent: 'flex-start', paddingLeft: 66})}><Rise text={lines[0]} at={3} stagger={1.4} dur={17} style={{fontFamily: F.cond, fontWeight: 600, fontSize: 92, color: '#F5F5F5'}} track={[0.3, 0.14]} /></div>
    <div style={at(236, {scale: `${1 + f * 0.0007}`})}><Rise text={lines[1]} at={7} stagger={1.2} dur={18} style={{fontFamily: F.head, fontSize: 328, color: '#F5F5F5', lineHeight: 1.02}} track={[0.03, -0.004]} /></div>
    <AbsoluteFill style={{scale: `${1 + pull * 0.055}`, transformOrigin: '50% 70%'}}><Img src={staticFile(`plates/${on ? 's4dz_subject/000' : `s4d_subject/${String(n).padStart(3, '0')}`}.webp`)} style={{width: '100%', height: '100%'}} /></AbsoluteFill>
    {on ? <Brackets k={pull} /> : null}{on ? <AbsoluteFill style={{background: '#fff', opacity: 0.55 * Math.exp(-fz / 1.5)}} /> : null}
  </AbsoluteFill>;
};
/** tracking brackets on the freeze frame */
const Brackets: React.FC<{k: number}> = ({k}) => { const x = 272 - (1 - k) * 90, y = 470 - (1 - k) * 90, w = 580 + (1 - k) * 180, h = 690 + (1 - k) * 180, L = 54; const c = (a: number, b: number, sx: number, sy: number) => `M${a + sx * L} ${b}H${a}V${b + sy * L}`;
  return <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, opacity: Math.min(1, k * 1.6)}}><path d={c(x, y, 1, 1) + c(x + w, y, -1, 1) + c(x, y + h, 1, -1) + c(x + w, y + h, -1, -1)} fill="none" stroke="#FC4C02" strokeWidth={4} /></svg>; };

export const Motion: React.FC<{ch: Chapter}> = ({ch}) => <AbsoluteFill style={{background: '#080808'}}><Preload />
  <Sequence durationInFrames={45}><Hit k={0.12}><Plate id="s4a" /></Hit><Scrim css={VIG} /><Scrim css="linear-gradient(0deg, rgba(8,8,8,.72) 8%, rgba(8,8,8,.38) 30%, rgba(8,8,8,0) 48%)" />
    <div style={at(1202)}><Focus text={ch.copy.promiseSmall} at={6} out={38} dur={14} style={{fontFamily: F.cond, fontWeight: 600, fontSize: 64, color: '#C7C9CC'}} track={[0.55, 0.38]} blur={7} /></div>
    <div style={at(1280)}><Rise text={ch.copy.promiseBig} at={11} out={37} stagger={0.8} dur={17} style={{fontFamily: F.head, fontSize: 158, color: '#F5F5F5'}} track={[0.05, 0.004]} /></div></Sequence>
  <Sequence from={45} durationInFrames={15}><Hit k={0.1} drift={0.004}><Plate id="s4b" /></Hit><Scrim css={VIG} /></Sequence>
  <Sequence from={60} durationInFrames={45}><Split text={ch.copy.split} /></Sequence>
  <Sequence from={105} durationInFrames={60}><Masked lines={ch.copy.masked} /><Scrim css={VIG} /></Sequence>
  <Sequence from={165} durationInFrames={20}><Hit k={0.12}><Plate id="s4e" /></Hit><Scrim css={VIG} /></Sequence>
  <Sequence from={185} durationInFrames={25}><Ground /></Sequence>
  <Grain k={0.2} />
</AbsoluteFill>;
/** the real path, tipping into the black space where the route will be drawn */
const Ground: React.FC = () => { const f = useCurrentFrame(); return <AbsoluteFill style={{background: '#050505'}}><AbsoluteFill style={{scale: `${1.03 + f * 0.003 + ip(f, 14, 25, 0, 0.32, Easing.bezier(0.6, 0, 0.9, 0.4))}`, filter: `brightness(${ip(f, 13, 25, 1, 0.05, Easing.linear)}) grayscale(${ip(f, 8, 22, 0, 0.9)})`}}><Plate id="s4f" /></AbsoluteFill><Scrim css={VIG} />
  <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}><path d="M500 1900 L535 1180 L556 640 L566 300" pathLength={1} fill="none" stroke="#FC4C02" strokeWidth={9} strokeDasharray="1 1" strokeDashoffset={ip(f, 10, 24, 1, 0, Easing.bezier(0.5, 0, 0.3, 1))} style={{filter: 'drop-shadow(0 0 14px rgba(252,76,2,.7))', opacity: ip(f, 9, 11, 0, 1)}} /></svg></AbsoluteFill>; };

export const Performance: React.FC<P> = ({ch, samples}) => {
  const build = useMemo(() => performanceWorld(ch, route.points), [ch]);
  return <AbsoluteFill><Stage build={build} samples={samples} />
    <div style={at(1000, {justifyContent: 'flex-start', paddingLeft: 84})}><Mono text={ch.stats.distance.label} at={62} out={110} dot style={{fontSize: 34}} /></div>
  </AbsoluteFill>;
};
export const Aftermath: React.FC<{ch: Chapter}> = ({ch}) => { const f = useCurrentFrame(); const o = ip(f, 0, 26, 1, 0, INOUT), c = ip(f, 104, 120, 0, 1, Easing.bezier(0.7, 0, 0.84, 0)); return <AbsoluteFill style={{background: '#080808'}}>
  <div style={{position: 'absolute', left: 0, right: 0, top: 262, height: 1350, overflow: 'hidden', clipPath: `inset(${o * 50}% ${o * 12}%)`, opacity: 1 - c}}><div style={{position: 'absolute', inset: 0, scale: `${1.11 - f * 0.0007}`, translate: `0 ${ip(f, 0, 120, 14, -14, Easing.linear)}px`, filter: `brightness(${ip(f, 0, 30, 0.5, 1)})`}}><Plate id="s6" /></div><Scrim css="linear-gradient(180deg, rgba(8,8,8,.66) 0%, rgba(8,8,8,.3) 24%, rgba(8,8,8,0) 42%, rgba(8,8,8,0) 78%, rgba(8,8,8,.45) 100%)" /><Grain k={0.18} /></div>
  <div style={{position: 'absolute', left: 84, top: 352}}><Focus text={ch.copy.aftermathSmall} at={22} out={103} style={{fontFamily: F.body, fontWeight: 600, fontSize: 34, color: '#F5F5F5'}} track={[0.42, 0.26]} /></div>
  <div style={{position: 'absolute', left: 80, top: 404}}><Focus text={ch.copy.aftermathSerif} at={48} out={103} dur={30} style={{fontFamily: F.serif, fontStyle: 'italic', fontSize: 118, color: '#F5F5F5'}} track={[0.02, -0.005]} /></div>
</AbsoluteFill>; };
export const Ending: React.FC<P> = ({ch, samples}) => {
  const build = useMemo(() => endingWorld(ch.copy.sign), [ch]); const f = useCurrentFrame(); const dark = ip(f, 131, 147, 1, 0, Easing.inOut(Easing.sin));
  return <AbsoluteFill><Stage build={build} samples={samples} /><AbsoluteFill style={{opacity: dark}}>
    <div style={at(790)}><Rise text={ch.copy.ending[0]} at={8} out={44} style={{fontFamily: F.cond, fontWeight: 600, fontSize: 118, color: '#F5F5F5'}} track={[0.14, 0.05]} /></div><div style={at(906)}><Rise text={ch.copy.ending[1]} at={14} out={46} style={{fontFamily: F.cond, fontWeight: 600, fontSize: 118, color: '#F5F5F5'}} track={[0.14, 0.05]} /></div>
    <div style={at(1040)}><Mono text={`${ch.chapter} — ${ch.title}`} at={86} cps={1.5} style={{fontSize: 31, letterSpacing: '0.14em'}} /></div>
    <div style={at(1216)}><Focus text={ch.copy.continued} at={104} dur={16} style={{fontFamily: F.body, fontWeight: 500, fontSize: 36, color: '#F5F5F5'}} track={[0.7, 0.44]} /></div></AbsoluteFill>
  </AbsoluteFill>;
};
void OUT;
