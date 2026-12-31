import React from 'react';
import {AbsoluteFill, Composition, Sequence} from 'remotion';
import tracks from './tracks.json';
import {FPS} from './engine';
import * as S from './scenes';
const order: [string, React.FC][] = [['s1', S.S1], ['s2', S.S2], ['s3', S.S3], ['s4', S.S4], ['s5', S.S5], ['s6', S.S6], ['s7', S.S7], ['s8', S.S8], ['s9', S.S9], ['s10', S.S10], ['s11', S.S11]];
const END = 42; let p = 0; const at = order.map(([id, C]) => { const from = p, n = (tracks as any)[id].length; p += n; return {id, C, from, n}; }); const total = p + END;
const Reel: React.FC = () => <AbsoluteFill style={{background: '#000'}}>
  {at.map(({id, C, from, n}) => <Sequence key={id} from={from} durationInFrames={n} name={id}><C/></Sequence>)}
  <Sequence from={p} durationInFrames={END} name="end"><S.End/></Sequence></AbsoluteFill>;
export const Root: React.FC = () => <Composition id="Reel" component={Reel} durationInFrames={total} fps={FPS} width={1080} height={1920}/>;
