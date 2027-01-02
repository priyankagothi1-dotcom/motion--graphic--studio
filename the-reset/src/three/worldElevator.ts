/** Scene 03: the selfie re-projected onto a real box room, so the push-in has true perspective.
 *  Type stands between the lift doors and the (untouched) subject cut-out. */
import * as THREE from 'three';
import type {BuildWorld} from './Stage';
import {clamp, ease, headline, lin, loadFont, loadTex, mix} from './kit';

const F = 1300, VX = 597, VY = 1030, X = (p: number) => ((p - VX) / F) * 10, Y = (p: number) => ((VY - p) / F) * 10;
export const elevatorWorld = (lines: string[]): BuildWorld => async () => {
  const [font, bg, sub] = await Promise.all([loadFont(), loadTex('img/elevator_bg.jpg'), loadTex('img/elevator_subject.webp')]);
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(50, 9 / 16, 0.1, 60); camera.matrixAutoUpdate = true;
  const n = 0.1, pm = new THREE.Matrix4().makePerspective((-VX / F) * n, ((1080 - VX) / F) * n, (VY / F) * n, (-(1920 - VY) / F) * n, n, 60); camera.projectionMatrix.copy(pm); camera.projectionMatrixInverse.copy(pm).invert();
  const U = {map: {value: bg}, k: {value: 0}, e: {value: 0}, tl: {value: new THREE.Vector2(0, 0)}};
  const dim = {value: 1};
  const mat = (map: THREE.Texture, alpha: boolean) => new THREE.ShaderMaterial({side: THREE.DoubleSide, transparent: alpha, depthWrite: !alpha, uniforms: {...U, map: {value: map}, g: alpha ? {value: 1} : dim},
    vertexShader: 'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    // light travels outwards from the ceiling ring: first only the lamp, then the room
    fragmentShader: `uniform sampler2D map;uniform float k,e,g;varying vec3 w;void main(){vec2 px=vec2(${VX}.,${VY}.)+${F}.*vec2(w.x,-w.y)/(-w.z);vec2 uv=vec2(px.x/1080.,1.-px.y/1920.);vec4 c=texture2D(map,clamp(uv,.001,.999));
      float d=length((px-vec2(550.,257.))*vec2(1.,1.15));float lum=dot(c.rgb,vec3(.3,.5,.2));float lamp=smoothstep(.55,.85,lum)*smoothstep(330.,210.,d);
      float room=smoothstep(0.,1.,clamp(k*2.6-d/1100.,0.,1.));float m=mix(room,1.,lamp);c.rgb*=m*(1.+e)*(1.+lamp*.45)*mix(g,1.,lamp);gl_FragColor=vec4(c.rgb,${alpha ? 'c.a' : '1.'});}`});
  const room = mat(bg, false); const plane = (w: number, h: number) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), room); const L = X(245), Rr = X(917), Tp = Y(521), B = -9, zn = -1.2, len = 10 + zn, zc = (-10 + zn) / 2;
  const back = plane(Rr - L, Tp - B); back.position.set((L + Rr) / 2, (Tp + B) / 2, -10); const lw = plane(len, Tp - B); lw.rotation.y = Math.PI / 2; lw.position.set(L, (Tp + B) / 2, zc); const rw = plane(len, Tp - B); rw.rotation.y = -Math.PI / 2; rw.position.set(Rr, (Tp + B) / 2, zc); const ce = plane(Rr - L, len); ce.rotation.x = Math.PI / 2; ce.position.set((L + Rr) / 2, Tp, zc);
  scene.add(back, lw, rw, ce);
  const SZ = -7.1, k = -SZ / F; const s = new THREE.Mesh(new THREE.PlaneGeometry(1500 * k, 1920 * k), mat(sub, true)); s.position.set((540 - VX) * k, (VY - 960) * k, SZ); s.renderOrder = 10; scene.add(s);
  // type: lit from the ring above, with a soft contact shadow on the doors
  const TZ = -9.1, face = new THREE.MeshStandardMaterial({color: '#f1f1ef', roughness: 0.6, metalness: 0, emissive: '#f4f2ec', emissiveIntensity: 0, clippingPlanes: []}), side = new THREE.MeshStandardMaterial({color: '#6d675c', roughness: 0.7});
  const lamp = new THREE.PointLight('#fff8ec', 0, 0, 0.9); lamp.position.set(-0.3, 3.7, -7.4); const fill = new THREE.AmbientLight('#e8e2d6', 0); scene.add(lamp, fill);
  const W = (Rr - L) * 0.925, gap = 0.24; const rows = lines.map((t) => headline(font, t, {width: W, mat: [face, side], depth: 0.1, bevel: 0.006, track: 0.014})); let y = Y(584) * 0.91;
  const clips: THREE.Plane[] = []; const shadows: THREE.Mesh[] = [];
  rows.forEach((g) => { const cap = g.cap; y -= cap; g.position.set((L + Rr) / 2 - W / 2, y, TZ); const cp = new THREE.Plane(new THREE.Vector3(0, 1, 0), -(y - 0.02)); clips.push(cp); const f2 = face.clone(), s2 = side.clone(); f2.clippingPlanes = [cp]; s2.clippingPlanes = [cp]; g.letters.forEach((m) => (m.material = [f2, s2])); scene.add(g);
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = Math.round((1024 * (cap + 1)) / (W + 1)); const c = cv.getContext('2d')!; c.filter = 'blur(16px)'; c.fillStyle = '#000'; const q = 1024 / (W + 1); 
    for (const m of g.letters) { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox!; c.fillRect((0.5 + m.x0 + b.min.x + 0.05) * q, 0.5 * q, (b.max.x - b.min.x - 0.1) * q, cap * q); }
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(W + 1, cap + 1), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(cv), transparent: true, opacity: 0, depthWrite: false})); sh.position.set(g.position.x + W / 2 + 0.05, y + cap / 2 - 0.2, -9.96); scene.add(sh); shadows.push(sh); y -= gap; });
  return {scene, camera, tone: 'none', bloom: (t) => 0.36 + 1.7 * (1 - lin(t, 0, 0.5)), vignette: 0.42,
    update: (t) => {
      // lamp stutters once, then the room wakes
      dim.value = mix(1, 0.56, ease.sine(lin(t, 0.7, 1.7))); const wake = ease.io(lin(t, 0.1, 0.85)); U.k.value = wake * (t > 0.3 && t < 0.37 ? 0.35 : 1); const shot = Math.exp(-Math.max(0, t - 2.0) * 9) * (t >= 2.0 ? 1 : 0); U.e.value = shot * 0.9;
      const p = lin(t, 0.15, 4), q = ease.sine(p); camera.position.set(mix(0, 0.16, q) - 0.12 * Math.sin(p * Math.PI), mix(0, 0.1, q), -mix(0, 1.25, mix(q, p, 0.5)) - 1.1 * ease.in4(lin(t, 3.6, 4.05))); camera.rotation.set(0, 0, mix(0, -0.008, q));
      rows.forEach((g) => g.letters.forEach((m) => ((m.material as THREE.MeshStandardMaterial[])[0].emissiveIntensity = 0.5 * U.k.value))); lamp.intensity = 2.5 * U.k.value * (1 + shot * 0.6); fill.intensity = 0.95 * U.k.value;
      rows.forEach((g, r) => { const t0 = [0.75, 1.15, 1.5][r]; const cap = g.cap; g.letters.forEach((m, i) => { const k2 = ease.expo(lin(t, t0 + i * (r ? 0.024 : 0.05), t0 + 0.95 + i * (r ? 0.024 : 0.05))); m.position.y = -(1 - k2) * cap * 1.12; m.visible = k2 > 0; }); (shadows[r].material as THREE.MeshBasicMaterial).opacity = 0.42 * ease.sine(lin(t, t0 + 0.2, t0 + 1)); });
    }};
};
