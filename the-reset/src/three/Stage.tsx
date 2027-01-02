import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import type * as THREE from 'three';
import {Engine, World} from './engine';

export type BuildWorld = (r: THREE.WebGLRenderer, aspect: number) => Promise<World>;
/** Hosts a three.js world on the Remotion timeline. offset = frames already elapsed in the world. */
export const Stage: React.FC<{build: BuildWorld; samples: number; offset?: number}> = ({build, samples, offset = 0}) => {
  const ref = useRef<HTMLCanvasElement>(null), eng = useRef<{e: Engine; w: World} | null>(null);
  const [ready, setReady] = useState(false); const [hold] = useState(() => delayRender('Building 3D world', {timeoutInMilliseconds: 240000}));
  const frame = useCurrentFrame(); const {width, height, fps} = useVideoConfig();
  useLayoutEffect(() => { let dead = false; const k = window.devicePixelRatio || 1; const e = new Engine(ref.current!, Math.round(width * k), Math.round(height * k));
    build(e.r, width / height).then((w) => { if (dead) return; eng.current = {e, w}; setReady(true); }).catch((x) => cancelRender(x)); return () => { dead = true; e.dispose(); eng.current = null; }; }, [build, width, height]);
  useLayoutEffect(() => { if (!ready || !eng.current) return; eng.current.e.render(eng.current.w, (frame + offset) / fps, fps, samples); continueRender(hold); }, [ready, frame, fps, samples, offset, hold]);
  return <AbsoluteFill style={{background: '#080808'}}><canvas ref={ref} style={{width: '100%', height: '100%'}} /></AbsoluteFill>;
};
