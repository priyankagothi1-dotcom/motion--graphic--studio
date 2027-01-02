import React, {useMemo} from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {Chapter} from './chapter';
import {Stage, BuildWorld} from './three/Stage';
import {C, dust, headline, loadFont, loadTex, metal, ring, studio} from './three/kit';
import {F} from './type';
const coverWorld = (title: string[]): BuildWorld => async (r, aspect) => {
  const [font, sub] = await Promise.all([loadFont(), loadTex('img/elevator_subject.webp')]); const scene = new THREE.Scene(); scene.background = new THREE.Color(0.0016, 0.0016, 0.0018); scene.environment = studio(r); scene.environmentRotation.set(0, 0.35, 0);
  const camera = new THREE.PerspectiveCamera(30, aspect, 0.1, 60); camera.position.set(0, 0.23, 11.36); /* pulled back and raised so all type sits inside the 3:4 profile-grid crop */ const mats = [metal({color: '#e2e4e6', roughness: 0.38}), metal({color: '#85878b', roughness: 0.26, brush: 0.3})];
  const b = headline(font, title[1], {width: 2.62, mat: mats, depth: 0.24, bevel: 0.014, track: 0.018, seg: 20}), a = headline(font, title[0], {size: b.size, mat: mats, depth: 0.24, bevel: 0.014, track: 0.018, seg: 20}); const cap = b.cap; b.position.set(-1.31, 0.16, 0); a.position.set(-1.31, 0.16 + cap + 0.1, 0); scene.add(a, b);
  const orbit = metal({roughness: 0.34, envMapIntensity: 0.5, brush: 0.7}); const mk = (rr: number, x: number, y: number, z: number, o: object, spin = 0) => { const g = ring({r: rr, mat: orbit, ...o}); g.rotation.set(x, y, z); g.position.set(0, 0.35, rr === 1.12 ? 0 : -1.5); g.spin(spin); scene.add(g); return g; };
  mk(1.55, 1.25, 0.3, 0, {w: 0.02, d: 0.035, ticks: 160, track: true, dot: 0.04, trail: 1.2}, -0.75); mk(1.95, 1.05, -0.5, 0, {tube: 0.009, hair: 1.9}); mk(2.5, 1.2, 0.6, 0, {w: 0.03, d: 0.015, track: true, dot: 0.035, trail: 0.8}, 2.4); mk(1.3, 1.42, -0.15, 0, {w: 0.009, d: 0.03}); mk(1.12, 1.33, 0.12, 0.2, {w: 0.014, d: 0.03, track: true, dot: 0.034, trail: 1.4}, -1.5).position.y = -0.9;
  // the original selfie cut-out, graded down and dissolved into black at the waist
  const s = 0.00285, m = new THREE.Mesh(new THREE.PlaneGeometry(1080 * s, 1920 * s), new THREE.ShaderMaterial({transparent: true, uniforms: {m: {value: sub}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D m;varying vec2 v;void main(){vec4 c=texture2D(m,v);float y=1.-v.y;gl_FragColor=vec4(c.rgb*1.15,c.a*smoothstep(.735,.56,y));}'})); m.position.set(-0.12, -0.03, 0.5); scene.add(m);
  const k = new THREE.DirectionalLight('#fff', 1.2); k.position.set(-3, 5, 6); const o = new THREE.PointLight(C.orange, 2.5, 5); o.position.set(1.5, 0.2, 1.2); scene.add(k, o, dust(420, [6, 10, 8], 12, 0.022));
  return {scene, camera, bloom: 0.6, vignette: 0.5, update: () => undefined, lens: () => ({focus: 10.96, aperture: 0.02})};
};
export const Cover: React.FC<{chapter: Chapter}> = ({chapter: ch}) => { const b = useMemo(() => coverWorld(ch.series), [ch]); return <AbsoluteFill><Stage build={b} samples={24} />
  <AbsoluteFill style={{scale: '0.88', translate: '0 73px'}}><div style={{position: 'absolute', top: 1322, left: 0, right: 0, textAlign: 'center', color: '#F5F5F5'}}><div style={{fontFamily: F.cond, fontWeight: 600, fontSize: 92, letterSpacing: '0.1em', lineHeight: 1}}>{ch.chapter}</div><div style={{fontFamily: F.body, fontWeight: 500, fontSize: 40, letterSpacing: '0.34em', marginTop: 22, paddingLeft: '0.34em'}}>{ch.title}</div><div style={{fontFamily: F.mono, fontWeight: 500, fontSize: 32, letterSpacing: '0.22em', color: '#C7C9CC', marginTop: 34}}><span style={{display: 'inline-block', width: 13, height: 13, borderRadius: 7, background: '#FC4C02', marginRight: 20, translate: '0 -3px'}} />{ch.date}</div></div></AbsoluteFill></AbsoluteFill>; };
