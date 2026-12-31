import React from 'react';
import {AbsoluteFill, Easing, Img, staticFile, useCurrentFrame} from 'remotion';
import {CREAM, RED, Stroke, inout, out, back, tw, useT, wob} from './engine';

const n4 = (n: number) => String(Math.max(0, n)).padStart(4, '0');
export const Clip: React.FC<{name: string; at: number; len?: number; style?: React.CSSProperties; zoom?: [number, number]}> = ({name, at, len = 60, style, zoom = [1.06, 1.16]}) => {
  const f = useCurrentFrame() - Math.round(at * 24), t = f / 24;
  return <Img src={staticFile(`broll/${name}/${n4(Math.min(len - 1, f))}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${tw(t, 0, 2.5, zoom[0], zoom[1], Easing.linear)})`, ...style}}/>;
};
/** Frosted-glass card holding real footage; tilts in 3D and settles with a specular sweep. */
export const GlassCard: React.FC<{at: number; x: number; y: number; w: number; h: number; clip?: string; ry?: number; rz?: number; label?: string; exit?: number; children?: React.ReactNode; flip?: boolean}> = ({at, x, y, w, h, clip, flip, ry = 0, rz = 0, label, exit, children}) => {
  const t = useT(); if (t < at || (exit && t > exit + .25)) return null;
  const k = tw(t, at, at + .5, 0, 1, back), o = tw(t, at, at + .15, 0, 1) * (exit ? 1 - tw(t, exit, exit + .22, 0, 1) : 1), sh = tw(t, at + .12, at + .95, -60, 160, inout);
  return <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: o, transform: `perspective(1400px) translateY(${(1 - k) * 160 + wob(t, x, 5)}px) rotateY(${ry + (1 - k) * -50 + wob(t, x + 2, 1.6)}deg) rotateZ(${rz + (1 - k) * 8}deg) scale(${.6 + .4 * k})`}}>
    <div style={{position: 'absolute', inset: 0, borderRadius: 34, background: 'linear-gradient(150deg,rgba(255,255,255,.34),rgba(255,255,255,.10))', backdropFilter: 'blur(22px)', boxShadow: '0 40px 70px rgba(0,0,0,.55), 0 8px 18px rgba(0,0,0,.35), inset 0 1.5px 0 rgba(255,255,255,.65), inset 0 0 0 1.2px rgba(255,255,255,.22)'}}/>
    <div style={{position: 'absolute', inset: 14, bottom: label ? 74 : 14, borderRadius: 24, overflow: 'hidden', background: '#111'}}>{clip ? <Clip name={clip} at={at}/> : children}
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(115deg,transparent ${sh - 22}%,rgba(255,255,255,.38) ${sh}%,transparent ${sh + 22}%)`}}/>
      <div style={{position: 'absolute', inset: 0, borderRadius: 24, boxShadow: 'inset 0 0 0 1px rgba(255,255,255,.18), inset 0 -60px 80px rgba(0,0,0,.25)'}}/></div>
    {label && <div style={{position: 'absolute', left: 30, right: 30, bottom: 20, fontFamily: 'Space', fontWeight: 600, fontSize: 32, color: CREAM, display: 'flex', flexDirection: flip ? 'row-reverse' : 'row', justifyContent: 'space-between', alignItems: 'center'}}><span>{label}</span><span style={{width: 14, height: 14, borderRadius: 9, background: RED, boxShadow: '0 0 14px #ff3b2f'}}/></div>}
  </div>;
};
/** A generic, unbranded business card in true CSS 3D (bends toward camera via perspective). */
export const LogoCard: React.FC<{at: number; dur: number; p0: number[]; p1: number[]; rot: number[]; s0?: number; s1?: number; blur?: number; mark?: number}> = ({at, dur, p0, p1, rot, s0 = 1, s1 = 1, blur = 0, mark = 0}) => {
  const t = useT(); if (t < at || t > at + dur) return null; const k = (t - at) / dur, e = Easing.bezier(.2, .6, .5, 1)(k), L = (a: number, b: number) => a + (b - a) * e;
  const col = [RED, '#17181a', '#1c3fb0'][mark % 3];
  return <div style={{position: 'absolute', left: L(p0[0], p1[0]) - 190, top: L(p0[1], p1[1]) - 115, width: 380, height: 230, filter: blur ? `blur(${blur}px)` : undefined, transform: `perspective(1100px) scale(${L(s0, s1)}) rotateX(${rot[0] + e * rot[3]}deg) rotateY(${rot[1] + e * rot[4]}deg) rotateZ(${rot[2] + e * rot[5]}deg)`}}>
    <div style={{position: 'absolute', inset: 0, borderRadius: 10, overflow: 'hidden', boxShadow: '0 40px 60px rgba(0,0,0,.55), 2px 3px 0 #b9b2a6'}}>
      <Img src={staticFile('tex/paper.jpg')} style={{position: 'absolute', width: 700}}/>
      <svg viewBox="0 0 380 230" style={{position: 'absolute', inset: 0}}>
        {mark % 3 === 0 && <><circle cx="70" cy="80" r="26" fill={col}/><circle cx="96" cy="80" r="26" fill="none" stroke="#17181a" strokeWidth="6"/></>}
        {mark % 3 === 1 && <path d="M44 106 L70 54 L96 106 Z M96 106 L122 54 L122 106 Z" fill={col}/>}
        {mark % 3 === 2 && <><rect x="44" y="54" width="52" height="52" rx="14" fill={col}/><rect x="60" y="70" width="52" height="52" rx="14" fill="none" stroke="#17181a" strokeWidth="5"/></>}
        <text x="44" y="176" fontFamily="Out" fontWeight="900" fontSize="46" fill="#17181a" letterSpacing="-1">your logo</text><rect x="44" y="192" width="150" height="4" fill={RED}/></svg>
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(${100 + e * 80}deg,rgba(255,255,255,.35),transparent 45%,rgba(0,0,0,.28))`}}/>
    </div></div>;
};
export const Ball: React.FC<{x: number; y: number; r: number; at: number; hot?: number; seed: number}> = ({x, y, r, at, hot, seed}) => {
  const t = useT(); const k = tw(t, at, at + .45, 0, 1, back); if (t < at) return null; const h = hot ? tw(t, hot, hot + .35, 0, 1, back) : 0; const R = r * (1 + .42 * h);
  const g = (a: string, b: string, c: string) => `radial-gradient(circle at 34% 28%, #fff 0%, ${a} 9%, ${b} 46%, ${c} 88%)`;
  return <div style={{position: 'absolute', left: x - R, top: y - R - h * 70 + wob(t, seed, 7), width: 2 * R, height: 2 * R, transform: `scale(${k})`}}>
    <div style={{position: 'absolute', left: '8%', right: '8%', top: `${96 + h * 26}%`, height: '26%', borderRadius: '50%', background: 'rgba(0,0,0,.5)', filter: 'blur(16px)'}}/>
    <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: g('#d9d6d0', '#8b8d8e', '#33383b'), boxShadow: 'inset -14px -18px 34px rgba(0,0,0,.45)'}}/>
    <div style={{position: 'absolute', inset: 0, borderRadius: '50%', opacity: Math.min(1, h), background: g('#ff8d7c', '#d8170f', '#4a0303'), boxShadow: 'inset -14px -18px 34px rgba(40,0,0,.5), 0 0 90px rgba(255,40,20,.6)'}}/></div>;
};
export const TornStrip: React.FC<{img: string; at: number; y: number; h: number; rot?: number; dir?: 1 | -1; exit?: number; children?: React.ReactNode; clip?: string; w?: number}> = ({img, at, y, h, rot = 0, dir = 1, exit, children, clip, w = 1400}) => {
  const t = useT(); if (t < at || (exit && t > exit + .2)) return null; const k = tw(t, at, at + .34, 0, 1), q = exit ? tw(t, exit, exit + .2, 0, 1, Easing.in(Easing.cubic)) : 0;
  return <div style={{position: 'absolute', left: (1080 - w) / 2, top: y, width: w, height: h, transform: `translateX(${dir * (1 - k) * 1400 - dir * q * 1500}px) rotate(${rot + (1 - k) * 5 * dir}deg)`, filter: 'drop-shadow(0 22px 26px rgba(0,0,0,.55)) drop-shadow(0 3px 3px rgba(0,0,0,.4))'}}>
    <Img src={staticFile(`tex/${img}.png`)} style={{position: 'absolute', width: '100%', height: '100%'}}/>
    {clip && <div style={{position: 'absolute', inset: 0, overflow: 'hidden', WebkitMaskImage: `url(${staticFile(`tex/${img}_mask.png`)})`, WebkitMaskSize: '100% 100%'}}><Clip name={clip} at={at}/><Img src={staticFile(`tex/${img}.png`)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', mixBlendMode: 'multiply', opacity: .5}}/></div>}
    {children}</div>;
};
/** Perspective ring of type that orbits her body: draw once behind and once in front. */
export const Ring: React.FC<{text: string; at: number; exit?: number; cx: number; cy: number; rx: number; ry: number; size: number; front: boolean; speed?: number; color?: string; tilt?: number; phase?: number}> = ({text, at, exit, cx, cy, rx, ry, size, front, speed = 40, color = CREAM, tilt = -8, phase = 0}) => {
  const t = useT(); if (t < at || (exit && t > exit + .25)) return null; const chars = [...text]; const k = tw(t, at, at + .7, 0, 1);
  const o = tw(t, at, at + .25, 0, 1) * (exit ? 1 - tw(t, exit, exit + .22, 0, 1) : 1);
  return <div style={{position: 'absolute', left: cx, top: cy, transform: `rotate(${tilt}deg)`, opacity: o}}>{chars.map((c, i) => {
    const th = ((i / chars.length) * 360 * k + phase - (t - at) * speed) * Math.PI / 180; const z = Math.cos(th), x = Math.sin(th); if ((z >= 0) !== front) return null;
    const s = .78 + .32 * z; return <div key={i} style={{position: 'absolute', left: x * rx, top: z * ry, fontFamily: 'Out', fontWeight: 900, fontSize: size, lineHeight: 1, color: front ? color : '#c4160f', textShadow: front ? '2px 2px 0 #5A0404,3px 4px 0 #5A0404,0 10px 24px rgba(0,0,0,.6)' : '0 6px 18px rgba(0,0,0,.6)', filter: z < 0 ? `blur(${(-z * 3).toFixed(1)}px)` : undefined, transform: `translate(-50%,-50%) perspective(900px) rotateY(${th * 180 / Math.PI * .62}deg) scale(${s})`, opacity: Math.min(1, Math.abs(z) * 4 + .15)}}>{c}</div>; })}</div>;
};
export const NeonSP: React.FC<{at: number; x: number; y: number; s: number}> = ({at, x, y, s}) => {
  const t = useT(); if (t < at) return null; const d = t - at; const fl = d < .06 ? .8 : d < .12 ? .1 : d < .2 ? 1 : d < .26 ? .25 : 1; const o = fl * (1 + wob(t, 3, .03));
  const S = 'M150 40 H60 Q20 40 20 80 V110 Q20 150 60 150 H110 Q150 150 150 190 V220 Q150 260 110 260 H20', P = 'M200 260 V40 H290 Q335 40 335 85 V120 Q335 165 290 165 H200';
  return <svg viewBox="-60 -40 480 380" style={{position: 'absolute', left: x - 240 * s, top: y - 190 * s, width: 480 * s, height: 380 * s, overflow: 'visible', opacity: o}}>
    <g fill="none" strokeLinecap="square" strokeLinejoin="miter"><g style={{filter: 'blur(26px)'}} stroke="#ff5a3a" strokeWidth="44" opacity=".75"><path d={S}/><path d={P}/></g>
      <g style={{filter: 'blur(9px)'}} stroke="#ffd2a8" strokeWidth="30"><path d={S}/><path d={P}/></g><g stroke="#fffaf0" strokeWidth="21"><path d={S}/><path d={P}/></g></g></svg>;
};
export {Stroke};
