/** Scenes 01 + 02 in one continuous space: moon -> through its orbit -> THE RESET. */
import * as THREE from 'three';
import type {BuildWorld} from './Stage';
import {C, clamp, draw, dust, ease, headline, lin, loadFont, loadTex, metal, mix, ring, studio, sweep, track} from './kit';

const TZ = -46; // where the title lives
export const RING_MATCH = {cx: 550, cy: 257, rx: 198, ry: 98}; // the elevator ceiling light, in 1080x1920 photo pixels

export const openingWorld = (title: [string, string]): BuildWorld => async (r, aspect) => {
  const [font, moonT] = await Promise.all([loadFont(), loadTex('img/moon.png')]);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0.0016, 0.0016, 0.0018); scene.environment = studio(r);
  const camera = new THREE.PerspectiveCamera(38, aspect, 0.05, 200); scene.add(camera);
  // ---- moon
  const moon = new THREE.Group(); moon.position.y = 0.62; scene.add(moon);
  const mm = new THREE.MeshBasicMaterial({map: moonT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}); const mp = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 2.5), mm); moon.add(mp);
  const steel = metal({brush: 0.6, roughness: 0.3, envMapIntensity: 0.9});
  const r1 = ring({r: 0.98, w: 0.008, d: 0.016, ticks: 120, hair: 1.03, mat: steel}); const r2 = ring({r: 1.3, tube: 0.0065, mat: steel, track: true, dot: 0.026, trail: 1.5}); const r3 = ring({r: 1.56, w: 0.014, d: 0.006, hair: 1.5, mat: steel});
  r2.rotation.set(1.12, 0.32, 0); r3.rotation.set(-1.02, 0.55, 0); moon.add(r1, r2, r3);
  const d1 = dust(520, [7, 11, 16], 5, 0.02); d1.position.z = 2; scene.add(d1);
  const d3 = dust(420, [5, 9, 40], 21, 0.028); d3.position.z = -24; scene.add(d3);
  // ---- title
  const face = metal({roughness: 0.36, brush: 1.1, color: '#e0e2e5', envMapIntensity: 1.75}), side = metal({roughness: 0.28, brush: 0.4, color: '#8b8d91'});
  const T = new THREE.Group(); T.position.set(0, 0.2, TZ); scene.add(T);
  const l2 = headline(font, title[1], {width: 3.22, mat: [face, side], depth: 0.3, bevel: 0.016, track: 0.02}); const l1 = headline(font, title[0], {size: l2.size, mat: [face, side], depth: 0.3, bevel: 0.016, track: 0.02});
  const cap = l2.cap; l1.position.set(-l2.w / 2, 0.07, 0); l2.position.set(-l2.w / 2, -cap - 0.07, 0); T.add(l1, l2);
  for (const l of [...l1.letters, ...l2.letters]) { const u = l.geometry.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 0.9, u.getY(i) * 0.9); }
  const orbit = metal({roughness: 0.44, envMapIntensity: 0.42, brush: 0.7});
  const rs = [ring({mat: orbit, r: 2.15, w: 0.016, d: 0.034, ticks: 180, track: true, dot: 0.045, trail: 1.1}), ring({mat: orbit, r: 2.62, tube: 0.012, hair: 2.55, track: true, dot: 0.032, trail: 0.8}), ring({mat: orbit, r: 1.72, w: 0.012, d: 0.05}), ring({mat: orbit, r: 3.35, w: 0.03, d: 0.014, hair: 3.2})];
  const rot = [[1.28, 0.22, 0], [1.05, -0.62, 0], [1.42, -0.16, 0], [1.16, 0.75, 0]]; rs.forEach((g, i) => { g.rotation.set(rot[i][0], rot[i][1], rot[i][2]); g.position.y = [-0.5, 0, -0.55, 0][i]; T.add(g); });
  const d2 = dust(700, [8, 12, 14], 9, 0.022); d2.position.z = TZ + 3; scene.add(d2);
  const key = new THREE.DirectionalLight('#ffffff', 4); key.position.set(-3, 5, 6); const keyT = new THREE.Object3D(); keyT.position.set(0, 0.2, TZ); key.target = keyT; const warm = new THREE.PointLight(C.orange, 0, 7); T.add(warm); scene.add(key, keyT);
  key.position.z += TZ;
  // ---- the ring that becomes the ceiling light (lives in camera space)
  const f = 960 / Math.tan((38 / 2) * (Math.PI / 180)), D = 6, R = (RING_MATCH.rx / f) * D; const tilt = Math.acos(RING_MATCH.ry / RING_MATCH.rx);
  const flat = new THREE.MeshBasicMaterial({color: '#fff', side: THREE.DoubleSide, transparent: true, depthTest: false, depthWrite: false}); const pts = Array.from({length: 241}, (_, i) => new THREE.Vector3(Math.cos((i / 240) * 6.28318) * R, Math.sin((i / 240) * 6.28318) * R, 0));
  const light = new THREE.Mesh(sweep(pts, new THREE.Vector3(0, 0, 1), [[-R * 0.115, 0], [R * 0.115, 0]], false), flat); light.renderOrder = 50; camera.add(light);
  const target = new THREE.Vector3(((RING_MATCH.cx - 540) / f) * D, (-(RING_MATCH.cy - 960) / f) * D, -D);
  // ---- camera: [t, x, y, z, lookX, lookY, lookZ, roll]
  const cam = track([[0, 0.25, -0.1, 11.2, 0.06, 0.1, 0, -0.05], [3.15, 0, 0.02, 8.1, 0, 0.14, 0, 0.0], [3.75, 0, 0.5, 2.6, 0, 0.5, -12, 0.03], [4.25, 0, 0.35, -24, 0, 0.1, TZ, 0.05], [4.75, -0.85, -0.5, TZ + 10.2, 0, 0, TZ, -0.02], [7.1, 0.55, 0.16, TZ + 9.1, 0, 0.02, TZ, 0.0], [8, 0.1, 0.05, TZ + 8.7, 0, 0.02, TZ, 0]]);
  return {scene, camera, bloom: 0.62, boost: (t) => (t > 3.35 && t < 4.7 ? 2.4 : 1), vignette: 0.55, lens: (t) => (t < 3.4 ? {focus: 9.4, aperture: 0.035} : t < 4.6 ? {focus: 12, aperture: 0} : {focus: Math.abs(camera.position.z - TZ) - 0.1, aperture: 0.045}),
    update: (t) => {
      const [x, y, z, a, b, c, roll] = cam(t); camera.position.set(x, y, z); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(a, b, c); camera.up.set(0, 1, 0);
      const A = t < 4.35; moon.visible = d1.visible = A; d3.visible = t > 3 && t < 5; T.visible = d2.visible = t > 3.88;
      const near = clamp((camera.position.z - 1) / 3); mm.color.setScalar(1.5 * ease.out3(lin(t, 0.0, 1.0)) * near); mp.quaternion.copy(camera.quaternion);
      const e = (s: number, d: number) => ease.io(lin(t, s, s + d)); r1.reveal(e(0.25, 1.3)); r2.reveal(e(0.45, 1.3)); r3.reveal(e(0.7, 1.5));
      r1.rotation.z = 0.5 + t * 0.12; r2.spin(-0.6 + t * 1.55); r2.rotation.z = 0.12 * t; r3.rotation.z = -0.1 * t;
      scene.environmentRotation.set(0, t < 4.2 ? t * 0.45 : mix(-1.1, 0.35, ease.out3(lin(t, 4.2, 6.0))) + (t - 4.3) * 0.06, 0);
      const k = ease.sine(lin(t, 4.15, 4.8)), out = 1 - ease.sine(lin(t, 7.25, 7.8)); scene.environmentIntensity = t < 3.87 ? 1 : mix(0.02, 1, k) * out; key.intensity = 4.2 * k * out * (0.6 + 0.4 * Math.sin(t * 0.9)); warm.intensity = 0.9 * k * out;
      [...l1.letters, ...l2.letters].forEach((l, i) => { const q = ease.out(lin(t, 4.22 + i * 0.055, 5.25 + i * 0.055)); l.position.z = (1 - q) * -2.6; l.rotation.y = (1 - q) * -0.85; l.position.x = l.x0 + (1 - q) * 0.25 + (1 - ease.out3(lin(t, 4.2, 8))) * (l.x0 - 1.6) * 0.05; });
      rs.forEach((g, i) => { g.reveal(ease.io(lin(t, 4.3 + i * 0.14, 5.5 + i * 0.16))); g.spin(1.2 + i * 2.1 + (t - 4) * (i % 2 ? -1.1 : 1.35)); g.glow(out); g.rotation.z = (t - 4) * [0.22, -0.3, 0.42, -0.12][i]; g.rotation.x = rot[i][0] + Math.sin(t * 0.5 + i) * 0.1; });
      warm.position.set(Math.cos(1.2 + (t - 4) * 1.35) * 2.2, 0.3, 1.2 + Math.sin(t) * 0.5); for (const d of [d1, d2, d3]) d.material.uniforms.t.value = t; d2.material.uniforms.k.value = out;
      // hand-off: orbit settles into the exact ellipse of the elevator light
      const m = ease.io(lin(t, 6.95, 7.93)); light.visible = m > 0.001; light.position.set(mix(0, target.x, m), mix(0, target.y, m), mix(-9.4, -D, m)); light.rotation.set(mix(-1.35, -tilt, m), mix(0.9, 0, m), mix(-1.2, 0, m)); const s = mix(3.1, 1, m); light.scale.set(s, s, s); flat.opacity = clamp(m * 2.2); flat.color.setScalar(mix(0.35, 3.2, ease.in(m)));
    }};
};
