import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import type {ReactNode} from 'react';
import {C, inOut, ramp} from './theme';
import {Grain} from './Launch';

/** Countdown stories, 7 s each. Text sits at y=270..870, clear of Instagram's top and bottom bars. k enlarges from the top edge so the subject falls below the text. */
type Cut = {id: string; at: number; to: number; k: number; trim?: number; ox?: number};
type Story = {cuts: Cut[]; minutes?: number; head?: [string, string]; lines: {t: string; a: number; b: number}[]; cta: ReactNode; ctaAt: number};
const Pure = <span style={{fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 500, fontSize: 68, lineHeight: 0.8, marginRight: 10}}>“pure”</span>;

export const STORIES: Record<string, Story> = {
  Story1: {
    cuts: [{id: 'A6', at: 0, to: 33, k: 1.2}, {id: 'C2', at: 33, to: 78, k: 1.15}, {id: 'J1', at: 78, to: 118, k: 1.05}, {id: 'R2', at: 118, to: 210, k: 1}],
    lines: [{t: 'It took us five tries.', a: 0.5, b: 3.9}], cta: 'Pre-orders go live', ctaAt: 4,
  },
  Story2: {
    minutes: 30,
    cuts: [{id: 'G1', at: 0, to: 48, k: 1.3}, {id: 'D2', at: 48, to: 98, k: 1.12}, {id: 'G3', at: 98, to: 140, k: 1.36, ox: 46}, {id: 'R2', at: 140, to: 210, k: 1, trim: 60}],
    lines: [{t: 'She made it for her daughter.', a: 0.4, b: 4.6}], cta: 'Yours at 6 PM', ctaAt: 4.7,
  },
  Story3: {
    minutes: 15,
    cuts: [{id: 'K0', at: 0, to: 34, k: 1.35}, {id: 'R1', at: 34, to: 67, k: 1.13, ox: 42}, {id: 'R2', at: 67, to: 210, k: 1, trim: 85}],
    lines: [{t: 'Get your DMs ready.', a: 0.2, b: 2.2}], cta: <>DM {Pure} at 6 PM</>, ctaAt: 2.3,
  },
  Story4: {
    head: ['We’re', 'live.'],
    cuts: [{id: 'G3', at: 0, to: 42, k: 1.36, ox: 46}, {id: 'R1', at: 42, to: 75, k: 1.13, ox: 42}, {id: 'R2', at: 75, to: 210, k: 1, trim: 85}],
    lines: [{t: 'Pre-orders are open.', a: 0.2, b: 2.4}], cta: <>DM {Pure} to pre-order</>, ctaAt: 2.5,
  },
};

const Plate = ({id, k, trim = 0, ox = 50, len}: Cut & {len: number}) => {
  const f = useCurrentFrame();
  return <OffthreadVideo muted trimBefore={trim} src={staticFile(`shots/${id}.mp4`)} style={{width: 1080, height: 1920, transformOrigin: `${ox}% 0%`, scale: String(k * interpolate(f, [0, len], [1, 1.04]))}} />;
};

/** A clock face with only the minutes left still lit; they sweep in one by one. */
const Dial = ({n}: {n: number}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', top: 262, left: 350, width: 380, height: 380}}>
      <svg viewBox="-190 -190 380 380" style={{position: 'absolute', inset: 0}}>
        {Array.from({length: 60}, (_, i) => {
          const lit = i < n; const p = ramp(f, i * 0.012, i * 0.012 + 0.25);
          return <line key={i} x1={0} x2={0} y1={-184} y2={i % 5 ? -166 : -156} stroke={C.cream} strokeWidth={lit ? 6 : 3} strokeLinecap="round" opacity={lit ? p : 0.28} transform={`rotate(${i * 6})`} />;
        })}
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Cormorant', fontWeight: 500, fontSize: 236, lineHeight: 1, color: C.ivory, letterSpacing: '-0.03em', fontFeatureSettings: '"lnum"', paddingBottom: 16}}>{n}</div>
    </div>
  );
};

export const StoryFilm = ({id}: {id: string}) => {
  const f = useCurrentFrame(); const s = STORIES[id]; const c = ramp(f, s.ctaAt, s.ctaAt + 0.5);
  const center = {position: 'absolute', width: '100%', textAlign: 'center'} as const;
  return (
    <AbsoluteFill style={{background: C.deep}}>
      {s.cuts.map((x) => <Sequence key={x.at} from={x.at} durationInFrames={x.to - x.at}><Plate {...x} len={x.to - x.at} /></Sequence>)}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(36,44,26,.9) 0%, rgba(36,44,26,.84) 36%, rgba(36,44,26,.55) 46%, rgba(36,44,26,0) 58%)'}} />
      {s.minutes ? (
        <>
          <Dial n={s.minutes} />
          <div style={{...center, top: 655, fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 500, fontSize: 96, lineHeight: 1, color: C.cream}}>minutes to go</div>
        </>
      ) : (
        <>
          <Img src={staticFile('logo_word.png')} style={{position: 'absolute', top: 280, left: 375, width: 330}} />
          <div style={{...center, top: 345, fontFamily: 'Cormorant', fontWeight: 500, fontSize: 128, lineHeight: 1, color: C.ivory}}>{s.head?.[0] ?? 'Today at'}</div>
          <div style={{...center, top: 455, fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 500, fontSize: 270, lineHeight: 1, letterSpacing: '-0.03em', color: C.cream, fontFeatureSettings: '"lnum"'}}>{s.head?.[1] ?? '6 PM'}</div>
        </>
      )}
      {s.lines.map((l) => <div key={l.t} style={{...center, top: 796, fontFamily: 'Manrope', fontWeight: 500, fontSize: 46, color: C.ivory, opacity: ramp(f, l.a, l.a + 0.4) * (1 - ramp(f, l.b - 0.25, l.b, inOut))}}>{l.t}</div>)}
      <div style={{...center, top: 792, display: 'flex', justifyContent: 'center', opacity: c, translate: `0px ${(1 - c) * 24}px`}}>
        <div style={{background: C.cream, color: '#2A3320', borderRadius: 80, padding: '18px 52px 24px', fontFamily: 'Manrope', fontWeight: 700, fontSize: 48, whiteSpace: 'nowrap'}}>{s.cta}</div>
      </div>
      <Grain />
    </AbsoluteFill>
  );
};
