/** Voiceover subtitles. Driven only by src/chapters/<id>.subtitles.json — empty until the real voiceover exists.
 *  styles: plain, key (white, heavier), serif (emotional), huge (one oversized word), accent (orange). */
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Word} from './chapter';
import {F, ip} from './type';
const S: Record<string, React.CSSProperties> = {plain: {}, key: {fontFamily: F.cond, fontWeight: 800, color: '#fff', fontSize: '1.3em', textTransform: 'uppercase'}, serif: {fontFamily: F.serif, fontStyle: 'italic', fontWeight: 400, fontSize: '1.5em'}, huge: {fontFamily: F.head, fontWeight: 400, fontSize: '3.4em', display: 'block', lineHeight: 1.05, textTransform: 'uppercase'}, accent: {color: '#FC4C02', fontWeight: 600}};
export const Subtitles: React.FC<{lines: Word[][]; y?: number}> = ({lines, y = 1400}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps; const i = lines.findIndex((l, k) => l.length && t >= l[0].start - 0.08 && t < Math.min(l[l.length - 1].end + 0.35, lines[k + 1]?.[0]?.start ?? 1e9)); if (i < 0) return null; const L = lines[i], end = Math.min(L[L.length - 1].end + 0.35, lines[i + 1]?.[0]?.start ?? 1e9) * fps;
  return <AbsoluteFill><div style={{position: 'absolute', left: 110, right: 110, bottom: 1920 - y, textAlign: 'center', fontFamily: F.body, fontWeight: 500, fontSize: 46, lineHeight: 1.28, color: '#F5F5F5', textShadow: '0 2px 22px rgba(0,0,0,.55)', textWrap: 'balance', opacity: ip(f, end - 5, end, 1, 0)}}>{L.map((w, k) => { const s = w.start * fps; return <span key={k} style={{display: w.style === 'huge' ? 'block' : 'inline-block', marginRight: '0.26em', opacity: ip(f, s - 3, s + 5, 0, 1), translate: `0 ${ip(f, s - 3, s + 9, 16, 0)}px`, filter: `blur(${ip(f, s - 3, s + 6, 6, 0)}px)`, ...S[w.style ?? 'plain']}}>{w.text}</span>; })}</div></AbsoluteFill>;
};
