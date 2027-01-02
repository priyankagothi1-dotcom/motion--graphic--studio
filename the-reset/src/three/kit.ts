/** The series' 3D vocabulary: brushed metal, orbital rings, tracking points, glass panels. */
import * as THREE from 'three';
import {TTFLoader} from 'three/examples/jsm/loaders/TTFLoader.js';
import {Font} from 'three/examples/jsm/loaders/FontLoader.js';
import {TextGeometry} from 'three/examples/jsm/geometries/TextGeometry.js';
import {staticFile} from 'remotion';

export const C = {obsidian: '#080808', carbon: '#111111', graphite: '#242424', silver: '#C7C9CC', white: '#F5F5F5', orange: '#FC4C02'};
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lin = (x: number, a: number, b: number) => clamp((x - a) / (b - a));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const ease = {
  out: (x: number) => 1 - (1 - x) ** 4, out3: (x: number) => 1 - (1 - x) ** 3, in: (x: number) => x ** 3, in4: (x: number) => x ** 4,
  io: (x: number) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), sine: (x: number) => 0.5 - 0.5 * Math.cos(Math.PI * x),
  expo: (x: number) => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)),
};
export const rng = (s: number) => () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

let fontP: Promise<Font> | null = null;
export const loadFont = () => (fontP ??= new TTFLoader().loadAsync(staticFile('fonts/anton.ttf')).then((d) => new Font(d as never)));
export const loadTex = async (p: string, srgb = true) => { const t = await new THREE.TextureLoader().loadAsync(staticFile(p)); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; return t; };

/** Studio lighting as an environment: a black room with a few hard strip lights. */
export const studio = (r: THREE.WebGLRenderer) => {
  const s = new THREE.Scene(); const box = (x: number, y: number, z: number, w: number, h: number, i: number, c = '#ffffff') => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide})); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.background = new THREE.Color(0.012, 0.0125, 0.014);
  box(-7, 3, 5, 1.1, 11, 11); box(7.5, 1, 3, 0.7, 12, 7, '#dfe8ff'); box(0, 9, 1, 12, 2.2, 7); box(0, -8, 4, 10, 1, 1.4, '#cfd8ea'); box(3, 4, -9, 5, 1.2, 5); box(-2.5, 1.2, 10, 0.35, 7, 4);
  const g = new THREE.PMREMGenerator(r); const t = g.fromScene(s, 0.012).texture; g.dispose(); return t;
};
let brushed: {n: THREE.Texture; r: THREE.Texture} | null = null;
export const brushTex = () => {
  if (brushed) return brushed; const W = 512, rnd = rng(7); const H = new Float32Array(W * W);
  for (let y = 0; y < W; y++) { let v = rnd(); for (let x = 0; x < W; x++) { if (rnd() < 0.012) v = rnd(); H[y * W + x] = v * 0.6 + rnd() * 0.05 + 0.4 * H[((y - 1 + W) % W) * W + x]; } }
  const mk = (f: (x: number, y: number) => number[]) => { const d = new Uint8Array(W * W * 4); for (let y = 0; y < W; y++) for (let x = 0; x < W; x++) { const c = f(x, y); d.set([c[0], c[1], c[2], 255], (y * W + x) * 4); } const t = new THREE.DataTexture(d, W, W); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; };
  brushed = {n: mk((x, y) => { const d = H[((y + 1) % W) * W + x] - H[((y - 1 + W) % W) * W + x]; return [128, clamp(128 + d * 70, 0, 255), 250]; }), r: mk((x, y) => { const v = 150 + H[y * W + x] * 90; return [v, v, v]; })};
  return brushed;
};
export const metal = (o: THREE.MeshStandardMaterialParameters & {brush?: number} = {}) => {
  const {brush = 1, ...rest} = o; const m = new THREE.MeshStandardMaterial({color: '#c7c9cc', metalness: 1, roughness: 0.34, ...rest});
  if (brush) { const b = brushTex(); m.normalMap = b.n; m.normalScale.set(0.35 * brush, 0.35 * brush); m.roughnessMap = b.r; }
  return m;
};

/** Sweeps a 2D profile along a path; triangles are ordered along the path so setDrawRange can "draw" it. */
export const sweep = (pts: THREE.Vector3[], up: THREE.Vector3, profile: [number, number][], closedProfile = true, colors?: (u: number, v: number) => [number, number, number]) => {
  const n = pts.length, k = profile.length, pos: number[] = [], uv: number[] = [], col: number[] = [], idx: number[] = []; const T = new THREE.Vector3(), Sd = new THREE.Vector3(); let L = 0;
  for (let i = 0; i < n; i++) {
    T.copy(pts[Math.min(n - 1, i + 1)]).sub(pts[Math.max(0, i - 1)]); if (T.lengthSq() < 1e-9) T.set(1, 0, 0); T.normalize(); Sd.crossVectors(T, up).normalize(); if (i) L += pts[i].distanceTo(pts[i - 1]);
    for (let j = 0; j < k; j++) { const [a, b] = profile[j]; pos.push(pts[i].x + Sd.x * a + up.x * b, pts[i].y + Sd.y * a + up.y * b, pts[i].z + Sd.z * a + up.z * b); uv.push(L, j / (k - 1)); if (colors) col.push(...colors(i / (n - 1), j / (k - 1))); }
  }
  const e = closedProfile ? k : k - 1;
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < e; j++) { const a = i * k + j, b = i * k + ((j + 1) % k), c = a + k, d = b + k; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); if (colors) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
};
const circle = (r: number, seg: number, a0 = 0, a1 = Math.PI * 2) => Array.from({length: seg + 1}, (_, i) => { const a = mix(a0, a1, i / seg); return new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, 0); });
const round = (r: number, n = 10): [number, number][] => Array.from({length: n}, (_, i) => [Math.cos((i / n) * 6.28318) * r, Math.sin((i / n) * 6.28318) * r]);
const Z = new THREE.Vector3(0, 0, 1);
export const draw = (m: THREE.Mesh, k: number) => { const g = m.geometry, n = g.index!.count; g.setDrawRange(0, Math.floor((n * clamp(k)) / 3) * 3); m.visible = k > 0.0005; };

export type Ring = THREE.Group & {reveal: (k: number) => void; spin: (a: number) => void; glow: (k: number) => void};
/** A machined orbital ring: body, hairline companion, engraved ticks, orange tracking point with a decaying trail. */
export const ring = (o: {r: number; w?: number; d?: number; tube?: number; ticks?: number; hair?: number; track?: boolean; dot?: number; mat?: THREE.Material; arc?: number; trail?: number}): Ring => {
  const g = new THREE.Group() as Ring, m = o.mat ?? metal(), w = o.w ?? 0.03, d = o.d ?? 0.05, A = o.arc ?? Math.PI * 2; const c = Math.min(w, d) * 0.25;
  const prof: [number, number][] = o.tube ? round(o.tube) : [[-w, -d + c], [-w + c, -d], [w - c, -d], [w, -d + c], [w, d - c], [w - c, d], [-w + c, d], [-w, d - c]];
  const body = new THREE.Mesh(sweep(circle(o.r, 300, 0, A), Z, prof), m); g.add(body);
  let hair: THREE.Mesh | null = null, ticks: THREE.InstancedMesh | null = null;
  if (o.hair) { hair = new THREE.Mesh(sweep(circle(o.hair, 240, 0, A), Z, round(o.r * 0.0022 + 0.0012, 6)), m); g.add(hair); }
  if (o.ticks) { ticks = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({color: new THREE.Color(0.42, 0.43, 0.45)}), o.ticks); const M = new THREE.Matrix4(), q = new THREE.Quaternion();
    for (let i = 0; i < o.ticks; i++) { const a = (i / o.ticks) * A, L = (i % 10 === 0 ? 0.055 : i % 5 === 0 ? 0.034 : 0.018) * o.r, rr = o.r - w - 0.02 * o.r - L / 2; q.setFromAxisAngle(Z, a); M.compose(new THREE.Vector3(Math.cos(a) * rr, Math.sin(a) * rr, 0), q, new THREE.Vector3(L, 0.0035 * o.r, 0.0035 * o.r)); ticks.setMatrixAt(i, M); } g.add(ticks); }
  let orb: THREE.Group | null = null; const dm = new THREE.MeshBasicMaterial({color: new THREE.Color(C.orange).multiplyScalar(1.9)}); const tm = new THREE.MeshBasicMaterial({vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.DoubleSide});
  if (o.track) { orb = new THREE.Group(); const R = o.r + w + (o.tube ?? 0) + 0.012 * o.r, s = o.dot ?? 0.03 * o.r, col = new THREE.Color(C.orange);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(s, 20, 16), dm); ball.position.x = R; orb.add(ball);
    orb.add(new THREE.Mesh(sweep(circle(R, 90, -(o.trail ?? 1.25), 0), Z, round(s * 0.22, 6), true, (u) => { const k = u ** 2.6 * 1.7; return [col.r * k, col.g * k, col.b * k]; }), tm)); g.add(orb); }
  g.reveal = (k) => { draw(body, k); if (hair) draw(hair, clamp(k * 1.25 - 0.25)); if (ticks) ticks.count = Math.floor(o.ticks! * clamp(k * 1.1 - 0.1)); if (orb) orb.visible = k > 0.15; };
  g.spin = (a) => { if (orb) orb.rotation.z = a; }; g.glow = (k) => { dm.color.set(C.orange).multiplyScalar(1.9 * k); tm.color.setScalar(k); if (ticks) (ticks.material as THREE.MeshBasicMaterial).color.setRGB(0.42 * k, 0.43 * k, 0.45 * k); };
  return g;
};

export type Letter = THREE.Mesh & {x0: number};
/** Extruded headline, one mesh per letter, scaled to an exact width. */
export const headline = (font: Font, str: string, o: {width?: number; size?: number; depth?: number; bevel?: number; mat: THREE.Material | THREE.Material[]; track?: number; seg?: number}) => {
  const F = font.data as unknown as {glyphs: Record<string, {ha: number}>; resolution: number}; const tr = o.track ?? 0.012; const adv = [...str].map((c) => (F.glyphs[c]?.ha ?? 300) / F.resolution + tr); const W = adv.reduce((a, b) => a + b, 0) - tr;
  const size = o.size ?? o.width! / W, g = new THREE.Group() as THREE.Group & {letters: Letter[]; size: number; w: number; cap: number}; g.letters = []; let x = 0; const b = o.bevel ?? 0.012;
  [...str].forEach((c, i) => { if (c !== ' ') { const t = new TextGeometry(c, {font, size, depth: (o.depth ?? 0.16) * size, curveSegments: o.seg ?? 10, bevelEnabled: b > 0, bevelThickness: b * size, bevelSize: b * size * 0.8, bevelOffset: -b * size * 0.8, bevelSegments: 3} as never); const m = new THREE.Mesh(t, o.mat) as unknown as Letter; m.position.x = x; m.x0 = x; g.letters.push(m); g.add(m); } x += adv[i] * size; });
  g.size = size; g.w = W * size; const hb = g.letters[0].geometry; hb.computeBoundingBox(); g.cap = hb.boundingBox!.max.y; return g;
};
export const dust = (n: number, box: [number, number, number], seed = 3, size = 0.03, tint = '#cfd3da') => {
  const r = rng(seed), p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p[i * 3] = (r() - 0.5) * box[0]; p[i * 3 + 1] = (r() - 0.5) * box[1]; p[i * 3 + 2] = (r() - 0.5) * box[2]; s[i] = 0.3 + r() ** 3 * 1.6; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {k: {value: 1}, t: {value: 0}, sz: {value: size}, c: {value: new THREE.Color(tint)}, H: {value: 1920}},
    vertexShader: 'attribute float s;uniform float t,sz,H;varying float a;void main(){vec3 p=position;p+=.18*sin(vec3(p.y,p.z,p.x)*2.3+t*vec3(.31,.23,.27));vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;float d=-q.z;gl_PointSize=min(H*.02,max(1.,sz*s*H*projectionMatrix[1][1]*.5/max(d,.1)));a=(.25+.4*s)*smoothstep(.3,1.6,d)*(.6+.4*sin(t*1.3+p.x*9.));}',
    fragmentShader: 'uniform float k;uniform vec3 c;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*a*k*pow(max(0.,1.-d),2.),1.);}'});
  const q = new THREE.Points(g, m); q.frustumCulled = false; return q as THREE.Points<THREE.BufferGeometry, THREE.ShaderMaterial>;
};
export const roundedRect = (w: number, h: number, r: number, seg = 10) => { const p: THREE.Vector3[] = []; const c: [number, number, number][] = [[w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, 1], [-w / 2 + r, -h / 2 + r, 2], [w / 2 - r, -h / 2 + r, 3]]; c.forEach(([x, y, q]) => { for (let i = 0; i <= seg; i++) { const a = ((q + i / seg) * Math.PI) / 2; p.push(new THREE.Vector3(x + Math.cos(a) * r, y + Math.sin(a) * r, 0)); } }); p.push(p[0].clone()); return p; };
/** Smoked-glass panel: tinted reflective sheet, machined silver edge, live canvas type. */
export const panel = (w: number, h: number, paint: (c: CanvasRenderingContext2D, W: number, H: number, k: number) => void, res = 420) => {
  const g = new THREE.Group() as THREE.Group & {set: (k: number, show: number) => void}; const P = roundedRect(w, h, 0.07);
  const glass = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(P.map((p) => new THREE.Vector2(p.x, p.y)))), new THREE.MeshStandardMaterial({color: '#101215', metalness: 0.5, roughness: 0.2, transparent: true, opacity: 0.66, envMapIntensity: 0.75, side: THREE.DoubleSide, depthWrite: false}));
  const edge = new THREE.Mesh(sweep(P, Z, round(0.0065, 6)), metal({brush: 0, roughness: 0.25})); const cv = document.createElement('canvas'); cv.width = Math.round(w * res); cv.height = Math.round(h * res); const x = cv.getContext('2d')!;
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; const im = new THREE.MeshBasicMaterial({map: tx, transparent: true, depthWrite: false}); const ink = new THREE.Mesh(new THREE.PlaneGeometry(w, h), im); ink.position.z = 0.035;
  glass.renderOrder = 1; ink.renderOrder = 2; g.add(glass, edge, ink); let last = -1;
  g.set = (k, show) => { g.visible = show > 0.002; (glass.material as THREE.MeshStandardMaterial).opacity = 0.66 * show; im.opacity = clamp(show * 1.6 - 0.6); draw(edge, show); const q = Math.round(k * 2000); if (q !== last) { last = q; x.clearRect(0, 0, cv.width, cv.height); const s = x.createLinearGradient(0, 0, cv.width * 0.8, cv.height); s.addColorStop(0, 'rgba(210,218,230,.17)'); s.addColorStop(0.42, 'rgba(210,218,230,.045)'); s.addColorStop(0.425, 'rgba(210,218,230,.018)'); s.addColorStop(1, 'rgba(210,218,230,.05)'); x.fillStyle = s; x.beginPath(); x.roundRect(4, 4, cv.width - 8, cv.height - 8, 0.066 * res); x.fill(); paint(x, cv.width, cv.height, q / 2000); tx.needsUpdate = true; } };
  return g;
};
/** smooth keyframes (monotone cubic per channel) */
export const track = (keys: [number, ...number[]][]) => { const n = keys.length, D = keys[0].length - 1; const m = Array.from({length: D}, (_, d) => { const dl = keys.slice(1).map((k, i) => (k[d + 1] - keys[i][d + 1]) / (k[0] - keys[i][0])); return keys.map((_, i) => (i === 0 || i === n - 1 ? 0 : dl[i - 1] * dl[i] <= 0 ? 0 : (2 * dl[i - 1] * dl[i]) / (dl[i - 1] + dl[i]))); });
  return (t: number) => { if (t <= keys[0][0]) return keys[0].slice(1); if (t >= keys[n - 1][0]) return keys[n - 1].slice(1); let i = 0; while (t > keys[i + 1][0]) i++; const h = keys[i + 1][0] - keys[i][0], s = (t - keys[i][0]) / h, a = s * s * (3 - 2 * s), b = s * (1 - s) ** 2 * h, c = -s * s * (1 - s) * h; return m.map((q, d) => keys[i][d + 1] * (1 - a) + keys[i + 1][d + 1] * a + q[i] * b + q[i + 1] * c); }; };
