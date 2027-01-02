/** Editorial typography system. */
import React from 'react';
import {continueRender, delayRender, Easing, interpolate, staticFile, useCurrentFrame} from 'remotion';
const faces: [string, string, string, string?][] = [
  ['Anton', 'anton-latin-400-normal', '400'], ['Barlow Condensed', 'barlow-condensed-latin-500-normal', '500'], ['Barlow Condensed', 'barlow-condensed-latin-600-normal', '600'], ['Barlow Condensed', 'barlow-condensed-latin-800-normal', '800'],
  ['Manrope', 'manrope-latin-500-normal', '500'], ['Manrope', 'manrope-latin-600-normal', '600'], ['IBM Plex Mono', 'ibm-plex-mono-latin-400-normal', '400'], ['IBM Plex Mono', 'ibm-plex-mono-latin-500-normal', '500'], ['Instrument Serif', 'instrument-serif-latin-400-italic', '400', 'italic']];
if (typeof document !== 'undefined') { const h = delayRender('fonts'); Promise.all(faces.map(([f, u, w, s]) => new FontFace(f, `url(${staticFile(`fonts/${u}.woff2`)})`, {weight: w, style: s ?? 'normal'}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h)); }
export const F = {head: 'Anton', cond: '"Barlow Condensed"', body: 'Manrope', mono: '"IBM Plex Mono"', serif: '"Instrument Serif"'};
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const; export const OUT = Easing.bezier(0.16, 1, 0.3, 1), INOUT = Easing.bezier(0.76, 0, 0.24, 1);
export const ip = (f: number, a: number, b: number, x: number, y: number, e = OUT) => interpolate(f, [a, b], [x, y], {...cl, easing: e});

/** Letters rise out of a mask, staggered, while tracking settles. */
export const Rise: React.FC<{text: string; at: number; out?: number; stagger?: number; dur?: number; style?: React.CSSProperties; track?: [number, number]; from?: 'below' | 'above'}> = ({text, at, out = 1e6, stagger = 1.1, dur = 22, style, track = [0.06, 0], from = 'below'}) => {
  const f = useCurrentFrame(); const d = from === 'below' ? 1 : -1;
  return <div style={{whiteSpace: 'pre', letterSpacing: `${ip(f, at, at + 60, track[0], track[1])}em`, lineHeight: 1.06, ...style}}>{[...text].map((c, i) => { const y = ip(f, at + i * stagger, at + i * stagger + dur, 115, 0) * d - ip(f, out + i * stagger * 0.4, out + i * stagger * 0.4 + 11, 0, 115, Easing.bezier(0.7, 0, 0.84, 0)) * d;
    return <span key={i} style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', padding: '0.04em 0 0.06em', margin: '-0.04em 0 -0.06em'}}><span style={{display: 'inline-block', transform: `translateY(${y}%)`}}>{c}</span></span>; })}</div>;
};
/** Focus-pull reveal for quiet lines. */
export const Focus: React.FC<{text: string; at: number; out?: number; dur?: number; style?: React.CSSProperties; track?: [number, number]; blur?: number}> = ({text, at, out = 1e6, dur = 26, style, track = [0.5, 0.3], blur = 10}) => {
  const f = useCurrentFrame(); return <div style={{whiteSpace: 'pre', letterSpacing: `${ip(f, at, at + 90, track[0], track[1])}em`, opacity: ip(f, at, at + dur, 0, 1, Easing.linear) * ip(f, out, out + 12, 1, 0, Easing.linear), filter: `blur(${ip(f, at, at + dur, blur, 0) + ip(f, out, out + 12, 0, blur)}px)`, ...style}}>{text}</div>;
};
/** Technical text that types on. */
export const Mono: React.FC<{text: string; at: number; out?: number; cps?: number; style?: React.CSSProperties; dot?: boolean}> = ({text, at, out = 1e6, cps = 0.9, style, dot}) => {
  const f = useCurrentFrame(); const n = Math.floor((f - at) * cps); if (f < at || f > out + 10) return null;
  return <div style={{fontFamily: F.mono, fontWeight: 500, fontSize: 30, letterSpacing: '0.22em', color: '#C7C9CC', whiteSpace: 'pre', opacity: ip(f, out, out + 10, 1, 0), ...style}}>{dot ? <span style={{display: 'inline-block', width: 13, height: 13, background: '#FC4C02', marginRight: 20, borderRadius: 7, transform: 'translateY(-3px)'}} /> : null}{[...text].map((c, i) => <span key={i} style={{opacity: i < n ? 1 : 0}}>{c}</span>)}</div>;
};
