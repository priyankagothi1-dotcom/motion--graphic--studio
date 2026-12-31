import React from 'react';
import {AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';

export const FPS = 24, W = 1080, H = 1920;
export const CREAM = '#FFF6E6', RED = '#CF1410', DEEP = '#5A0404';

// ---------- fonts ----------
const FONTS: [string, string][] = [['Urb', 'Urbanist'], ['Out', 'Outfit'], ['Dafoe', 'MrDafoe'], ['Anton', 'Anton'], ['Space', 'SpaceGrotesk'], ['Man', 'Manrope']];
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all(FONTS.map(async ([n, f]) => {
    const ff = new FontFace(n, `url(${staticFile(`fonts/${f}.ttf`)})`, {weight: '100 900'});
    await ff.load(); (document as any).fonts.add(ff);
  })).then(() => continueRender(h));
}

// ---------- time & easing ----------
const Ctx = React.createContext<{sid: string; start: number}>({sid: '', start: 0});
export const useT = () => useCurrentFrame() / FPS;
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const inout = Easing.bezier(0.76, 0, 0.18, 1);
export const back = Easing.bezier(0.34, 1.5, 0.5, 1);
export const tw = (t: number, a: number, b: number, x: number, y: number, e = out) =>
  interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const wob = (t: number, s: number, amp = 1) => amp * (Math.sin(t * 1.7 + s) * .6 + Math.sin(t * 2.9 + s * 2.3) * .4);
const pad = (n: number) => String(Math.max(0, n)).padStart(4, '0');

// ---------- tracking ----------
export type Tr = {head: number[]; top: number[]; chin: number[]; mouth: number[]; eyeL: number[]; eyeR: number[]; hands: number[][]; cx: number; crown: number}[];
import tracks from './tracks.json';
export const track = (sid: string, f: number) => { const t = (tracks as any)[sid] as Tr; return t[Math.max(0, Math.min(t.length - 1, Math.round(f)))]; };

// ---------- camera with real velocity-driven motion blur ----------
export type Key = {t: number; s: number; x?: number; y?: number; r?: number; e?: (n: number) => number};
const cam = (keys: Key[], t: number) => {
  let i = 0; while (i < keys.length - 1 && t >= keys[i + 1].t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = a === b ? 0 : (b.e ?? inout)(Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))));
  const L = (p: number, q: number) => p + (q - p) * k;
  return {s: L(a.s, b.s), x: L(a.x ?? 0, b.x ?? 0), y: L(a.y ?? 0, b.y ?? 0), r: L(a.r ?? 0, b.r ?? 0)};
};
export const Camera: React.FC<{keys: Key[]; children: React.ReactNode; id: string; depth?: number}> = ({keys, children, id}) => {
  const f = useCurrentFrame(), t = f / FPS;
  const c = cam(keys, t), p = cam(keys, t - .5 / FPS), n = cam(keys, t + .5 / FPS);
  const bx = Math.min(70, Math.max(0, Math.abs(n.x - p.x) - 14) * .3 + Math.max(0, Math.abs(n.s - p.s) - .022) * 200), by = Math.min(70, Math.max(0, Math.abs(n.y - p.y) - 14) * .3 + Math.max(0, Math.abs(n.s - p.s) - .022) * 200);
  const on = bx > 2 || by > 2;
  return <AbsoluteFill style={{overflow: 'hidden'}}>
    {on && <svg width="0" height="0" style={{position: 'absolute'}}><filter id={`mb${id}`} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={`${bx} ${by}`} edgeMode="duplicate"/></filter></svg>}
    <AbsoluteFill style={{filter: on ? `url(#mb${id})` : undefined}}>
      <AbsoluteFill style={{transform: `translate(${c.x}px,${c.y}px) rotate(${c.r}deg) scale(${c.s})`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  </AbsoluteFill>;
};

// ---------- plates ----------
const full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: W, height: H};
export const Plate: React.FC<{sid: string; style?: React.CSSProperties; at?: number}> = ({sid, style, at}) => {
  const f = at ?? useCurrentFrame(); const n = (tracks as any)[sid].length;
  return <Img src={staticFile(`seq/${sid}/b${pad(Math.min(n - 1, f))}.jpg`)} style={{...full, ...style}}/>;
};
export const Subject: React.FC<{sid: string; style?: React.CSSProperties; at?: number}> = ({sid, style, at}) => {
  const f = at ?? useCurrentFrame(); const n = (tracks as any)[sid].length;
  return <Img src={staticFile(`seq/${sid}/f${pad(Math.min(n - 1, f))}.webp`)} style={{...full, filter: 'brightness(1.1)', ...style}}/>;
};
export const Silhouette: React.FC<{sid: string; color?: string; glow?: number; op?: number; children?: React.ReactNode}> = ({sid, color = '#B30A08', glow = 0, op = 1, children}) => {
  const f = Math.min((tracks as any)[sid].length - 1, useCurrentFrame()); const u = `url(${staticFile(`seq/${sid}/f${pad(f)}.webp`)})`;
  return <AbsoluteFill style={{opacity: op}}>
    <Img src={staticFile(`seq/${sid}/f${pad(f)}.webp`)} style={{display: 'none'}}/>
    {glow > 0 && <AbsoluteFill style={{filter: `blur(${glow}px)`}}><AbsoluteFill style={{background: '#FF1A12', WebkitMaskImage: u, WebkitMaskSize: '1080px 1920px'}}/></AbsoluteFill>}
    <AbsoluteFill style={{background: color, WebkitMaskImage: u, WebkitMaskSize: '1080px 1920px'}}/>
    {children}
  </AbsoluteFill>;
};

// ---------- typography ----------
let _c: CanvasRenderingContext2D | null = null;
export const mw = (txt: string, font: string) => { _c = _c ?? document.createElement('canvas').getContext('2d')!; _c.font = font; return _c.measureText(txt).width; };
export type Look = 'white' | 'red' | 'script' | 'redscript' | 'slab' | 'slabwhite' | 'dark';
const layers = (n: number, dx: number, dy: number, c: string) => Array.from({length: n}, (_, i) => `${((i + 1) * dx).toFixed(1)}px ${((i + 1) * dy).toFixed(1)}px 0 ${c}`).join(',');
const LOOK = (l: Look, size: number): {fam: string; wt: number; css: React.CSSProperties; sy: number; ls: number} => {
  const g = size / 100, d = Math.max(3, Math.round(6 * g));
  const soft = `0 ${10 * g}px ${26 * g}px rgba(0,0,0,.55)`;
  switch (l) {
    case 'white': return {fam: 'Urb', wt: 700, sy: 1, ls: -.012, css: {color: CREAM, textShadow: `0 0 ${16 * g}px rgba(255,226,180,.5), 0 2px 5px rgba(0,0,0,.35), ${soft}`}};
    case 'dark': return {fam: 'Urb', wt: 800, sy: 1, ls: -.02, css: {color: '#17181a'}};
    case 'red': return {fam: 'Out', wt: 900, sy: 1, ls: -.02, css: {color: RED, textShadow: `${layers(d, .8, .9, DEEP)}, 0 0 ${30 * g}px rgba(255,30,15,.35), ${soft}`}};
    case 'script': return {fam: 'Dafoe', wt: 400, sy: 1, ls: 0, css: {color: CREAM, textShadow: `0 0 ${18 * g}px rgba(255,226,180,.55), 0 2px 6px rgba(0,0,0,.45), ${soft}`}};
    case 'redscript': return {fam: 'Dafoe', wt: 400, sy: 1, ls: 0, css: {color: '#F5281C', textShadow: `${layers(3, .7, .8, DEEP)}, ${soft}`}};
    case 'slab': return {fam: 'Anton', wt: 400, sy: 1.62, ls: -.01, css: {color: RED, textShadow: `${layers(Math.max(4, Math.round(5 * g)), 1, .55, '#EFE6DA')}, ${layers(Math.max(6, Math.round(8 * g)), 1.2, .7, '#3a0303')}, 0 ${14 * g}px ${40 * g}px rgba(0,0,0,.6)`}};
    case 'slabwhite': return {fam: 'Anton', wt: 400, sy: 1.62, ls: -.01, css: {color: CREAM, textShadow: `${layers(Math.max(4, Math.round(6 * g)), 1, .6, '#8d0b08')}, 0 0 ${40 * g}px rgba(255,220,170,.35), 0 ${14 * g}px ${40 * g}px rgba(0,0,0,.6)`}};
  }
};
export type WordP = {
  text: string; at: number; x?: number; y?: number; size?: number; look?: Look; rot?: number; stag?: number; dur?: number;
  from?: 'fade' | 'up' | 'down' | 'left' | 'right' | 'scale' | 'slam' | 'spin'; exit?: number; align?: 'l' | 'c'; sy?: number; sx?: number; spread?: [number, number];
  arc?: {cx: number; cy: number; r: number; a: number; flip?: boolean}; float?: number; css?: React.CSSProperties; z?: number; blur?: number;
};
/** One word. Letters are laid out individually (straight or on an arc) so every reveal can be staggered differently. */
export const Word: React.FC<WordP> = (p) => {
  const t = useT(); const {text, at, size = 90, look = 'white', rot = 0, dur = .3, from = 'fade', stag = p.from === 'slam' ? 0 : .022, exit, align = 'l', arc, float = 1} = p;
  if (t < at - .03 || (exit !== undefined && t > exit + .22)) return null;
  const L = LOOK(look, size), font = `${L.wt} ${size}px ${L.fam}`, sy = p.sy ?? L.sy, sx = p.sx ?? 1;
  const ls = (L.ls + (p.spread ? tw(t, at, at + .9, p.spread[0], p.spread[1]) : 0)) * size;
  const script = look === 'script' || look === 'redscript';
  const ex = exit !== undefined ? tw(t, exit, exit + .2, 0, 1, Easing.in(Easing.cubic)) : 0;
  const chars = [...text]; const off = chars.map((_, i) => mw(chars.slice(0, i).join(''), font) + ls * i), total = mw(text, font) + ls * (chars.length - 1);
  const fx = (i: number) => {
    const k = tw(t, at + i * stag, at + i * stag + dur, 0, 1), o = tw(t, at + i * stag, at + i * stag + dur * .45, 0, 1), q = 1 - k; let tr = '';
    if (from === 'up') tr = `translateY(${q * size * .7}px)`; if (from === 'down') tr = `translateY(${-q * size * .9}px)`;
    if (from === 'left') tr = `translateX(${-q * size}px)`; if (from === 'right') tr = `translateX(${q * size}px)`;
    if (from === 'scale') tr = `scale(${.3 + .7 * tw(t, at + i * stag, at + i * stag + dur, 0, 1, back)})`; if (from === 'spin') tr = `rotate(${q * 70}deg) translateY(${q * size * .5}px)`;
    const b = q * (from === 'slam' ? 0 : size * .09);
    return {opacity: o, tr, filter: b > .6 ? `blur(${b.toFixed(1)}px)` : undefined};
  };
  const slam = from === 'slam' ? tw(t, at, at + .2, 1.75, 1, Easing.bezier(.3, .9, .3, 1)) : 1, slamO = from === 'slam' ? tw(t, at, at + .06, 0, 1) : 1;
  const base: React.CSSProperties = {fontFamily: L.fam, fontWeight: L.wt, fontSize: size, lineHeight: 1, whiteSpace: 'pre', ...L.css, ...p.css};
  const fl = float * 3; const wrapO = slamO * (1 - ex);
  const wf = [p.blur ? `blur(${p.blur}px)` : '', ex > 0 ? `blur(${ex * 12}px)` : '', from === 'slam' && slam > 1.02 ? `blur(${(slam - 1) * 12}px)` : ''].join(' ').trim();
  if (arc) {
    const {cx, cy, r, a, flip} = arc; const dir = flip ? -1 : 1;
    return <div style={{position: 'absolute', left: cx, top: cy, transform: `rotate(${wob(t, a, float * .8)}deg)`, opacity: wrapO, filter: wf || undefined}}>
      {chars.map((c, i) => { const cw = mw(c, font), mid = off[i] + cw / 2, ang = a + dir * (mid / r) * 180 / Math.PI, F = fx(i);
        return <div key={i} style={{...base, position: 'absolute', left: -cw / 2, top: -size / 2, width: cw, transformOrigin: '50% 50%', opacity: F.opacity, filter: F.filter,
          transform: `rotate(${ang + (flip ? 180 : 0)}deg) translateY(${flip ? r : -r}px) ${F.tr}`}}>{c}</div>; })}
    </div>;
  }
  const x0 = align === 'c' ? -total / 2 : 0;
  return <div style={{position: 'absolute', left: (p.x ?? 0) + wob(t, at * 5 + 1, fl), top: (p.y ?? 0) + wob(t, at * 7, fl), transform: `rotate(${rot}deg) scale(${slam * sx},${slam * sy})`, transformOrigin: '0 0', opacity: wrapO, filter: wf || undefined}}>
    {script
      ? <div style={{...base, position: 'absolute', left: x0, top: -size / 2, padding: `${size * .3}px`, margin: `-${size * .3}px`, WebkitMaskImage: `linear-gradient(100deg,#000 ${tw(t, at, at + Math.max(dur, text.length * .045), -15, 100, Easing.out(Easing.quad))}%,transparent ${tw(t, at, at + Math.max(dur, text.length * .045), 0, 118, Easing.out(Easing.quad))}%)`}}>{text}</div>
      : chars.map((c, i) => { const F = fx(i); return <span key={i} style={{...base, position: 'absolute', left: x0 + off[i], top: -size / 2, opacity: F.opacity, transform: F.tr, filter: F.filter}}>{c}</span>; })}
  </div>;
};

// ---------- drawn marks ----------
export const Stroke: React.FC<{d: string; at: number; dur?: number; w?: number; color?: string; exit?: number; glow?: boolean; len?: number; dash?: string}> = ({d, at, dur = .35, w = 9, color = '#E01A14', exit, glow = true}) => {
  const t = useT(); if (t < at || (exit && t > exit + .15)) return null; const k = tw(t, at, at + dur, 0, 1, Easing.bezier(.4, 0, .1, 1));
  return <svg style={{...full, overflow: 'visible', opacity: exit ? 1 - tw(t, exit, exit + .15, 0, 1) : 1, filter: glow ? 'drop-shadow(0 0 10px rgba(255,40,20,.55)) drop-shadow(0 4px 6px rgba(0,0,0,.4))' : undefined}} viewBox="0 0 1080 1920">
    <path d={d} pathLength={1} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1 1" strokeDashoffset={1 - k}/></svg>;
};
export const At: React.FC<{x: number; y: number; children: React.ReactNode; tr?: string; z?: number; op?: number; origin?: string; filter?: string}> = ({x, y, children, tr = '', op = 1, origin = '0 0', filter}) =>
  <div style={{position: 'absolute', left: x, top: y, transform: tr, transformOrigin: origin, opacity: op, filter}}>{children}</div>;
