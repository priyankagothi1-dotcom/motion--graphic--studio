import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {Chapter, CUTS, Word} from './chapter';
import {Aftermath, Elevator, Ending, Motion, Opening, Performance} from './scenes/scenes';
import {Subtitles} from './Subtitles';
export type ReelProps = {chapter: Chapter; lines: Word[][]; samples: number; sound: boolean};
const S: React.FC<{a: number; b: number; name: string; children: React.ReactNode}> = ({a, b, name, children}) => <Sequence from={a} durationInFrames={b - a} name={name}>{children}</Sequence>;
export const Reel: React.FC<ReelProps> = ({chapter: ch, lines, samples, sound}) => <AbsoluteFill style={{background: '#080808'}}>
  <S a={CUTS.opening} b={CUTS.elevator} name="01-02 Moon / THE RESET"><Opening ch={ch} samples={samples} /></S>
  <S a={CUTS.elevator} b={CUTS.motion} name="03 The person behind the promise"><Elevator ch={ch} samples={samples} /></S>
  <S a={CUTS.motion} b={CUTS.performance} name="04 In motion"><Motion ch={ch} /></S>
  <S a={CUTS.performance} b={CUTS.aftermath} name="05 Performance universe"><Performance ch={ch} samples={samples} /></S>
  <S a={CUTS.aftermath} b={CUTS.ending} name="06 The quiet aftermath"><Aftermath ch={ch} /></S>
  <S a={CUTS.ending} b={CUTS.end} name="07 The unfinished story"><Ending ch={ch} samples={samples} /></S>
  <Subtitles lines={lines} />
  {sound ? <><Audio src={staticFile('audio/music.wav')} volume={ch.voiceover ? 0.55 : 1} /><Audio src={staticFile('audio/sfx.wav')} volume={ch.voiceover ? 0.75 : 1} /></> : null}
  {sound && ch.voiceover ? <Audio src={staticFile(ch.voiceover)} /> : null}
</AbsoluteFill>;
