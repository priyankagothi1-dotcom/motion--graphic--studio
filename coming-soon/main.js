// Nothing More — "coming soon" teaser reel (1080x1920, 30 fps, 14.4 s, 100 BPM).
// Every frame is a pure function of time t, so render.js can render frames in any
// order and in parallel through window.__render(t).
//
// Layers, back to front:
//   3D scene  — its backdrop is a camera-locked plane painted from a 2D canvas (brand
//               colour + big words), so the ingredients float in front of the words.
//   front 2D canvas — small words, the logo sequence, colour wipes, grain and vignette.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { BRAND } from './brand.js';

const W = 1080, H = 1920, FPS = 30, BEAT = 0.6, BAR = 4 * BEAT;   // 100 BPM
const CUTS = [2.4, 4.8, 7.2, 9.6];
const DUR = 14.4;
const P = BRAND.palette, COPY = BRAND.copy;

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const easeOutCubic = x => 1 - Math.pow(1 - clamp(x), 3);
const easeInOutCubic = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const easeOutExpo = x => { x = clamp(x); return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x); };
const easeOutBack = (x, s = 1.70158) => { x = clamp(x); const c3 = s + 1; return 1 + c3 * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); };
const easeInCubic = x => Math.pow(clamp(x), 3);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const col = c => new THREE.Color(c);

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const front = document.createElement('canvas'); front.width = W; front.height = H;
document.body.appendChild(front);
const fx = front.getContext('2d');

const pmrem = new THREE.PMREMGenerator(renderer);
const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---------- brand images ----------
async function loadImg(src) { const i = new Image(); i.src = src; await i.decode(); return i; }
function tint(img, color) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0);
  g.globalCompositeOperation = 'source-in'; g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  return c;
}
const [leafImg, wordImg, tagImg] = await Promise.all([BRAND.logo.leaf, BRAND.logo.wordmark, BRAND.logo.tagline].map(loadImg));
await Promise.all(['600 100px Fredoka', '500 100px Fredoka', '400 40px Kalam', '600 30px "DM Sans"'].map(f => document.fonts.load(f)));
const LOGO = {
  cream: { leaf: tint(leafImg, P.cream), word: tint(wordImg, P.cream), tag: tint(tagImg, P.cream) },
  brown: { leaf: tint(leafImg, P.brown), word: tint(wordImg, P.brown), tag: tint(tagImg, P.brown) },
  steel: { leaf: tint(leafImg, '#8e9196'), word: tint(wordImg, '#8e9196'), tag: tint(tagImg, '#8e9196') },
};

// Product label: kraft band with the logo repeated so it reads from any angle.
function labelTexture(bg, ink, repeats = 2, w = 2048, h = 700) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
  // paper fibre
  const R = rng(5); g.globalAlpha = 0.06;
  for (let i = 0; i < 2500; i++) { g.fillStyle = R() > 0.5 ? '#000' : '#fff'; g.fillRect(R() * w, R() * h, 1 + R() * 3, 1); }
  g.globalAlpha = 1;
  const L = LOGO[ink];
  for (let r = 0; r < repeats; r++) {
    const cx = (r + 0.5) * w / repeats, ww = w / repeats * 0.7, s = ww / L.word.width;
    const lw = L.leaf.width * s * 0.9, lh = L.leaf.height * s * 0.9;
    g.drawImage(L.leaf, cx - lw / 2, h * 0.14, lw, lh);
    g.drawImage(L.word, cx - ww / 2, h * 0.14 + lh + 18, ww, L.word.height * s);
    const tw = L.tag.width * s; g.drawImage(L.tag, cx - tw / 2, h * 0.14 + lh + 30 + L.word.height * s, tw, L.tag.height * s);
    g.fillStyle = ink === 'brown' ? P.brown : P.cream; g.font = `600 ${Math.round(28)}px "DM Sans"`; g.textAlign = 'center';
    g.letterSpacing = '6px'; g.fillText('NATURAL FAMILY CARE', cx, h * 0.9);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function lidTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d'); g.fillStyle = '#e4e5e7'; g.fillRect(0, 0, 1024, 1024);
  const L = LOGO.steel, ww = 560, s = ww / L.word.width;
  g.drawImage(L.leaf, 512 - 70, 300, 140, 140 * L.leaf.height / L.leaf.width);
  g.drawImage(L.word, 512 - ww / 2, 480, ww, L.word.height * s);
  g.drawImage(L.tag, 512 - L.tag.width * s / 2, 480 + L.word.height * s + 10, L.tag.width * s, L.tag.height * s);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---------- geometry ----------
function displace(geo, amp, freq, seed = 1) {
  const p = geo.attributes.position, v = new THREE.Vector3(), n = new THREE.Vector3();
  geo.computeVertexNormals(); const nr = geo.attributes.normal;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); n.fromBufferAttribute(nr, i);
    const d = Math.sin(v.x * freq + seed) * Math.sin(v.y * freq * 1.31 + seed * 2.1) * Math.sin(v.z * freq * 0.87 + seed * 3.3)
            + 0.5 * Math.sin(v.x * freq * 2.3 + seed * 5) * Math.sin(v.y * freq * 2.1 + seed) * Math.sin(v.z * freq * 2.7 + seed * 1.7);
    v.addScaledVector(n, d * amp); p.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals(); return geo;
}
// teardrop, round at the bottom, pointed at the top (y from -1 to +len)
function teardropGeo(len = 1.6, seg = 64) {
  const pts = [];
  for (let i = 0; i <= 40; i++) {
    const s = i / 40, th = s * Math.PI;
    const r = Math.sin(th) * Math.pow(1 - s * 0.5, 1.6) * (s < 0.5 ? 1 : 1);
    const y = -Math.cos(th);
    pts.push(new THREE.Vector2(Math.max(r, 1e-4), y < 0 ? y : y * len));
  }
  pts[0].x = 1e-4; pts[pts.length - 1].x = 1e-4;
  return new THREE.LatheGeometry(pts, seg);
}
function leafGeo(len = 1, wid = 0.42, curl = 0.18, Nu = 28, Nv = 10) {
  const pos = [], idx = [];
  for (let i = 0; i <= Nu; i++) {
    const u = i / Nu, w = wid * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.8)), 0.85);
    for (let j = 0; j <= Nv; j++) {
      const v = j / Nv * 2 - 1, x = v * w;
      const z = -curl * len * u * u + 0.22 * Math.abs(v) * w + 0.03 * Math.sin(u * 9) * w;
      pos.push(x, u * len - len * 0.15, z);
    }
  }
  for (let i = 0; i < Nu; i++) for (let j = 0; j < Nv; j++) {
    const a = i * (Nv + 1) + j, b = a + Nv + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ---------- materials ----------
const M = {
  shell: new THREE.MeshPhysicalMaterial({ color: '#5a3820', roughness: 0.95 }),
  flesh: new THREE.MeshPhysicalMaterial({ color: '#fbf6ea', roughness: 0.5, side: THREE.BackSide }),
  rim: new THREE.MeshPhysicalMaterial({ color: '#fffaf0', roughness: 0.5, side: THREE.DoubleSide }),
  almond: new THREE.MeshPhysicalMaterial({ color: '#a7653a', roughness: 0.75 }),
  shea: new THREE.MeshPhysicalMaterial({ color: '#6f4727', roughness: 0.42, clearcoat: 0.3 }),
  butter: new THREE.MeshPhysicalMaterial({ color: P.butter, roughness: 0.42, sheen: 0.6, sheenColor: col('#fff7da'), clearcoat: 0.15 }),
  oil: new THREE.MeshPhysicalMaterial({ color: '#f0b340', roughness: 0.03, transmission: 0.75, thickness: 0.9, ior: 1.47,
    attenuationColor: col('#d17d10'), attenuationDistance: 0.7, clearcoat: 1, envMapIntensity: 1.4 }),
  pool: new THREE.MeshPhysicalMaterial({ color: '#e3a92f', roughness: 0.06, metalness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 1.3 }),
  glass: new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0.08, transmission: 1, thickness: 0.08, ior: 1.45, envMapIntensity: 1.2, side: THREE.DoubleSide }),
  amber: new THREE.MeshPhysicalMaterial({ color: '#c46b1e', roughness: 0.06, transmission: 0.6, thickness: 1.0, ior: 1.5,
    attenuationColor: col('#6b2f05'), attenuationDistance: 0.9, clearcoat: 1, envMapIntensity: 1.3 }),
  cap: new THREE.MeshPhysicalMaterial({ color: '#2a1a10', roughness: 0.45, clearcoat: 0.4 }),
  metal: new THREE.MeshPhysicalMaterial({ color: '#d4d6da', metalness: 1, roughness: 0.28, envMapIntensity: 1.2 }),
  stem: new THREE.MeshPhysicalMaterial({ color: '#6b7d48', roughness: 0.6 }),
  lav: new THREE.MeshPhysicalMaterial({ color: '#8b73c4', roughness: 0.55 }),
  petal: new THREE.MeshPhysicalMaterial({ color: '#fdfaf2', roughness: 0.5, sheen: 0.5 }),
  yolk: new THREE.MeshPhysicalMaterial({ color: '#efb52c', roughness: 0.7 }),
};
const leafMats = ['#5c7a2e', '#7a9440', '#46602a', '#8a8a34'].map(c => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.5, clearcoat: 0.25, side: THREE.DoubleSide }));
const creamLeafMat = new THREE.MeshPhysicalMaterial({ color: '#efe2c2', roughness: 0.6, side: THREE.DoubleSide });

function shadowy(o) { o.traverse(m => { if (m.isMesh) { m.castShadow = true; } }); return o; }

// ---------- props ----------
function coconutHalf() {
  const g = new THREE.Group();
  const outer = displace(new THREE.SphereGeometry(1, 72, 36, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), 0.025, 22, 3);
  g.add(new THREE.Mesh(outer, M.shell));
  g.add(new THREE.Mesh(new THREE.SphereGeometry(0.86, 72, 36, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), M.flesh));
  const rim = new THREE.Mesh(new THREE.RingGeometry(0.86, 1.0, 72), M.rim); rim.rotation.x = -Math.PI / 2; g.add(rim);
  return shadowy(g);
}
const almondGeo = (() => { const g = teardropGeo(0.75, 48); g.scale(0.36, 0.62, 0.22); return displace(g, 0.012, 14, 2); })();
const almond = () => shadowy(new THREE.Mesh(almondGeo, M.almond));
const sheaGeo = (() => { const g = new THREE.SphereGeometry(0.5, 48, 32); g.scale(1, 0.84, 0.78); return displace(g, 0.025, 6, 4); })();
const sheaNut = () => shadowy(new THREE.Mesh(sheaGeo, M.shea));
const chunkGeos = [1, 2, 3].map(s => displace(new THREE.IcosahedronGeometry(0.42, 5), 0.07, 3.2, s * 7));
const butterChunk = (k = 0) => shadowy(new THREE.Mesh(chunkGeos[k % 3], M.butter));
const leafGeos = [leafGeo(1, 0.4, 0.2), leafGeo(1.1, 0.3, 0.25), leafGeo(0.9, 0.48, 0.12)];
const leaf = (k = 0, mat) => shadowy(new THREE.Mesh(leafGeos[k % 3], mat || leafMats[k % leafMats.length]));
const dropGeo = teardropGeo(1.5);
const oilDrop = () => shadowy(new THREE.Mesh(dropGeo, M.oil));
function lavender(seed = 1) {
  const g = new THREE.Group(), R = rng(seed);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.02, 1.7, 8), M.stem); stem.position.y = 0.85; g.add(stem);
  const bud = new THREE.SphereGeometry(0.05, 12, 8); bud.scale(1, 1.7, 1);
  const n = 44, inst = new THREE.InstancedMesh(bud, M.lav, n), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < n; i++) {
    const s = i / n, a = i * 2.4, r = 0.045 * (1 - s * 0.4);
    e.set((R() - 0.5) * 0.6, a, Math.cos(a) * 0.5); q.setFromEuler(e);
    const sc = 0.75 + 0.5 * (1 - s) * R();
    m4.compose(new THREE.Vector3(Math.cos(a) * r, 1.05 + s * 0.62, Math.sin(a) * r), q, new THREE.Vector3(sc, sc, sc)); inst.setMatrixAt(i, m4);
    inst.setColorAt(i, col('#8b73c4').offsetHSL((R() - 0.5) * 0.04, 0, (R() - 0.5) * 0.12));
  }
  g.add(inst); g.position.y = -0.9; const w = new THREE.Group(); w.add(g); return shadowy(w);
}
function chamomile() {
  const g = new THREE.Group();
  const c = new THREE.Mesh(new THREE.SphereGeometry(0.17, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), M.yolk); c.scale.y = 0.8; g.add(c);
  const pg = new THREE.SphereGeometry(0.1, 20, 10); pg.scale(0.65, 0.18, 2.4); pg.translate(0, 0, 0.36);
  for (let i = 0; i < 16; i++) { const p = new THREE.Mesh(pg, M.petal); p.rotation.y = i / 16 * Math.PI * 2; p.rotation.x = -0.12; g.add(p); }
  return shadowy(g);
}
function jar() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1.5, 128, 1, true), M.glass); g.add(body);
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(1, 96), M.glass); bottom.rotation.x = Math.PI / 2; bottom.position.y = -0.75; g.add(bottom);
  const fill = new THREE.Mesh(new THREE.CylinderGeometry(0.965, 0.965, 1.3, 128), M.butter); fill.position.y = -0.09; g.add(fill);
  // whipped swirl: a tapering tube spiralling up to a soft peak
  const pts = [], turns = 3.2, N = 220;
  for (let i = 0; i <= N; i++) { const s = i / N, a = s * turns * Math.PI * 2, r = 0.72 * (1 - s) + 0.03; pts.push(new THREE.Vector3(Math.cos(a) * r, 0.56 + s * 0.62, Math.sin(a) * r)); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.TubeGeometry(curve, 400, 1, 24, false);
  const tp = tube.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < tp.count; i++) {   // taper the tube radius along its length
    const seg = Math.floor(i / 25) / 400, c = curve.getPointAt(Math.min(1, seg));
    v.fromBufferAttribute(tp, i).sub(c).multiplyScalar(0.26 * (1 - seg * 0.75)).add(c); tp.setXYZ(i, v.x, v.y, v.z);
  }
  tube.computeVertexNormals(); g.add(new THREE.Mesh(tube, M.butter));
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16), M.butter); tip.position.copy(pts[N]); g.add(tip);
  const base = new THREE.Mesh(new THREE.SphereGeometry(0.95, 64, 24, 0, Math.PI * 2, 0, Math.PI / 2), M.butter); base.scale.y = 0.18; base.position.y = 0.56; g.add(base);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 0.16, 96, 1, true), M.glass); neck.position.y = 0.83; g.add(neck);
  const label = new THREE.Mesh(new THREE.CylinderGeometry(1.012, 1.012, 0.82, 160, 1, true),
    new THREE.MeshPhysicalMaterial({ map: labelTexture(P.kraft, 'brown', 2), roughness: 0.8 }));
  label.position.y = -0.12; g.add(label);
  return shadowy(g);
}
function lid() {
  const g = new THREE.Group();
  const side = new THREE.CylinderGeometry(1.05, 1.05, 0.3, 360, 1, true), p = side.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), a = Math.atan2(z, x), k = 1 + 0.006 * Math.cos(a * 140); p.setX(i, x * k); p.setZ(i, z * k); }
  side.computeVertexNormals(); g.add(new THREE.Mesh(side, M.metal));
  const top = new THREE.Mesh(new THREE.CircleGeometry(1.0, 128), new THREE.MeshPhysicalMaterial({ map: lidTexture(), metalness: 1, roughness: 0.3, envMapIntensity: 1.2 }));
  top.rotation.x = -Math.PI / 2; top.position.y = 0.15; g.add(top);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.02, 0.035, 12, 128), M.metal); rim.rotation.x = Math.PI / 2; rim.position.y = 0.145; g.add(rim);
  const under = new THREE.Mesh(new THREE.CircleGeometry(1.04, 64), M.metal); under.rotation.x = Math.PI / 2; under.position.y = -0.14; g.add(under);
  return g;   // no shadow: it would darken the butter below it
}
function bottle() {
  const g = new THREE.Group();
  const prof = [[0, -1], [0.5, -1], [0.58, -0.96], [0.6, -0.86], [0.6, 0.42], [0.57, 0.6], [0.45, 0.76], [0.28, 0.86], [0.23, 0.92], [0.23, 1.06], [0, 1.06]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  g.add(new THREE.Mesh(new THREE.LatheGeometry(prof, 96), M.amber));
  const oil = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1.3, 64), new THREE.MeshPhysicalMaterial({ color: '#e7a63b', roughness: 0.2, transmission: 0.4, thickness: 1 }));
  oil.position.y = -0.3; g.add(oil);
  const capGeo = new THREE.CylinderGeometry(0.3, 0.3, 0.42, 120), cp = capGeo.attributes.position;
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), z = cp.getZ(i), r = Math.hypot(x, z); if (r > 0.29) { const a = Math.atan2(z, x), k = 1 + 0.025 * Math.max(0, Math.cos(a * 30)); cp.setX(i, x * k); cp.setZ(i, z * k); } }
  capGeo.computeVertexNormals();
  const cap = new THREE.Mesh(capGeo, M.cap); cap.position.y = 1.25; g.add(cap);
  const bulb = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [0.2, 0], [0.22, 0.12], [0.2, 0.32], [0.13, 0.45], [0, 0.48]].map(([x, y]) => new THREE.Vector2(x, y)), 48),
    new THREE.MeshPhysicalMaterial({ color: P.brown, roughness: 0.6 }));
  bulb.position.y = 1.46; g.add(bulb);
  const label = new THREE.Mesh(new THREE.CylinderGeometry(0.612, 0.612, 0.95, 128, 1, true),
    new THREE.MeshPhysicalMaterial({ map: labelTexture(P.cream, 'brown', 2, 2048, 760), roughness: 0.75 }));
  label.position.y = -0.22; g.add(label);
  return shadowy(g);
}

// ---------- backdrop (2D canvas mapped onto a camera-locked plane) ----------
function makeStage(bg, { camPos = [0, 0, 10], fov = 38 } = {}) {
  const scene = new THREE.Scene();
  scene.environment = env;
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.1, 100);
  cam.position.set(...camPos); scene.add(cam);
  const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext('2d');
  const tex = new THREE.CanvasTexture(canvas); tex.colorSpace = THREE.SRGBColorSpace;
  const D = 16;
  const back = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, depthWrite: true }));
  back.position.z = -D; cam.add(back);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ opacity: 0.22, color: col('#000000') }));
  shadow.position.z = -D + 0.3; shadow.receiveShadow = true; cam.add(shadow);

  scene.add(new THREE.HemisphereLight('#fff6e6', bg, 0.9));
  const key = new THREE.DirectionalLight('#fff0db', 2.6);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 8; key.shadow.bias = -0.0004;
  Object.assign(key.shadow.camera, { left: -12, right: 12, top: 14, bottom: -14, near: 0.5, far: 60 });
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight('#ffffff', 1.4); scene.add(rim, rim.target);
  const fill = new THREE.DirectionalLight('#ffe7c4', 0.5); scene.add(fill, fill.target);

  return {
    scene, cam, ctx, bg,
    sync() {   // keep backdrop filling the frame, lights relative to the camera
      const h = 2 * D * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
      back.scale.set(h * W / H, h, 1); shadow.scale.set(h * W / H * 1.3, h * 1.3, 1);
      cam.updateMatrixWorld();
      const to = v => v.applyMatrix4(cam.matrixWorld);
      key.position.copy(to(new THREE.Vector3(-6, 9, 2))); key.target.position.copy(to(new THREE.Vector3(0, 0, -D)));
      rim.position.copy(to(new THREE.Vector3(7, 4, -18))); rim.target.position.copy(to(new THREE.Vector3(0, 0, -8)));
      fill.position.copy(to(new THREE.Vector3(6, -3, 4))); fill.target.position.copy(to(new THREE.Vector3(0, 0, -10)));
      key.target.updateMatrixWorld(); rim.target.updateMatrixWorld(); fill.target.updateMatrixWorld();
      tex.needsUpdate = true;
    },
    clear() { ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); },
  };
}

// ---------- kinetic type on a 2D context ----------
// anim: 'rise' (letters slide up from a mask), 'pop' (scale up with overshoot), 'fade'
function drawWord(g, t, text, o) {
  const { t0, t1 = 99, y, size, color, font = 'Fredoka', weight = 600, spacing = 0, stagger = 0.035, dur = 0.5, anim = 'rise',
          outDur = 0.25, x = W / 2, align = 'center', alpha = 1, shadow = null } = o;
  if (t < t0 || t > t1 + outDur + stagger * text.length) return;
  g.save();
  g.font = `${weight} ${size}px ${font.includes(' ') ? `"${font}"` : font}`;
  g.textBaseline = 'alphabetic';
  const chars = [...text], ws = chars.map(c => g.measureText(c).width + spacing);
  const total = ws.reduce((a, b) => a + b, 0) - spacing;
  let cx = align === 'center' ? x - total / 2 : x;
  if (anim === 'rise') { g.beginPath(); g.rect(0, y - size * 1.05, W, size * 1.4); g.clip(); }
  g.fillStyle = color;
  if (shadow) { g.shadowColor = shadow; g.shadowBlur = 30; g.shadowOffsetY = 8; }
  chars.forEach((c, i) => {
    const k = (t - t0 - i * stagger) / dur;
    const kOut = (t - t1 - i * stagger * 0.5) / outDur;
    if (k > 0 && kOut < 1) {
      g.save();
      let dy = 0, sc = 1, a = alpha;
      if (anim === 'rise') dy = (1 - easeOutExpo(k)) * size * 1.1;
      if (anim === 'pop') { sc = easeOutBack(k, 2.2); a *= clamp(k * 3); }
      if (anim === 'fade') { a *= easeOutCubic(k); dy = (1 - easeOutCubic(k)) * size * 0.3; }
      if (kOut > 0) { dy -= easeInCubic(kOut) * size * 1.1; if (anim !== 'rise') a *= 1 - kOut; }
      g.globalAlpha = clamp(a);
      g.translate(cx + ws[i] / 2, y - size * 0.35 + dy); g.scale(sc, sc);
      g.fillText(c, -(ws[i] - spacing) / 2, size * 0.35);
      g.restore();
    }
    cx += ws[i];
  });
  g.restore();
}

// ---------- SCENE 1: HOMEMADE — ingredients drop in and settle, floating ----------
function sceneHomemade() {
  const st = makeStage(P.kraft);
  const R = rng(21);
  const items = [
    [coconutHalf(), 0.62, [-1.25, 2.3, -0.5], 0.0], [almond(), 0.9, [1.3, 2.75, 0.6], 0.08], [leaf(0), 0.95, [0.45, 3.05, -1.2], 0.14],
    [sheaNut(), 0.75, [-0.35, 1.6, 1.4], 0.2], [oilDrop(), 0.2, [1.35, 1.25, 0.2], 0.26], [chamomile(), 1.0, [-1.55, 0.35, 0.9], 0.3],
    [butterChunk(0), 0.8, [1.45, -0.6, -0.4], 0.34], [lavender(3), 1.0, [-0.9, -1.0, 0.3], 0.38], [leaf(1), 0.9, [0.6, -1.55, 1.0], 0.44],
    [coconutHalf(), 0.5, [1.0, -2.55, -0.8], 0.5], [almond(), 0.85, [-1.35, -2.25, 1.2], 0.54], [butterChunk(1), 0.6, [-0.2, -2.9, 0.2], 0.6],
    [leaf(2), 0.8, [-0.4, 2.55, 1.9], 0.64], [oilDrop(), 0.15, [-1.6, 1.4, -1.5], 0.68], [sheaNut(), 0.55, [0.25, -0.35, 2.2], 0.72],
    [chamomile(), 0.8, [1.65, 0.45, 1.6], 0.76], [leaf(3), 0.8, [1.7, -1.9, 1.5], 0.8], [almond(), 0.7, [-0.9, 0.95, 2.4], 0.84],
  ].map(([obj, s, rest, delay]) => {
    obj.scale.setScalar(s); st.scene.add(obj);
    const rot0 = [R() * 6, R() * 6, R() * 6], spin = [(R() - 0.5) * 7, (R() - 0.5) * 7, (R() - 0.5) * 5];
    if (obj.geometry === dropGeo) rot0[0] = rot0[2] = 0;
    return { obj, rest, delay, rot0, spin, ph: R() * 6, fromY: rest[1] + 4.5 + R() * 1.5 };
  });
  return {
    st, label: 'homemade',
    update(lt) {
      for (const it of items) {
        const k = easeOutCubic((lt - it.delay * 0.7) / 1.1);
        const bob = Math.sin(lt * 2 + it.ph) * 0.05;
        it.obj.position.set(it.rest[0], lerp(it.fromY, it.rest[1], k) + bob, it.rest[2]);
        const decay = 1 - k * 0.92;
        const isDrop = it.obj.geometry === dropGeo;
        it.obj.rotation.set(isDrop ? 0 : it.rot0[0] + it.spin[0] * decay + lt * 0.15, it.rot0[1] + it.spin[1] * decay + lt * 0.3, isDrop ? 0 : it.rot0[2] + it.spin[2] * decay);
      }
      const c = st.cam; c.fov = 38 - 3 * easeOutCubic(lt / 2.4); c.position.set(0, 0, 10); c.lookAt(0, 0, 0); c.updateProjectionMatrix();
      st.clear();
      drawWord(st.ctx, lt, COPY.s1Big, { t0: 0.45, t1: 2.15, y: 1030, size: 172, color: P.forest, stagger: 0.04, dur: 0.6 });
    },
    front(g, lt) {
      drawWord(g, lt, COPY.s1Small, { t0: 0.9, t1: 2.15, y: 1180, size: 58, color: P.brown, font: 'Kalam', weight: 400, anim: 'fade', stagger: 0.012 });
    },
  };
}

// ---------- SCENE 2: PURE OILS — a golden drop falls and splashes ----------
function sceneOil() {
  const st = makeStage(P.forest, { fov: 34 });
  const POOL_Y = -1.4;
  const poolGeo = new THREE.PlaneGeometry(26, 26, 200, 200); poolGeo.rotateX(-Math.PI / 2);
  const base = Float32Array.from(poolGeo.attributes.position.array);
  const pool = new THREE.Mesh(poolGeo, M.pool); pool.position.y = POOL_Y; pool.receiveShadow = true; st.scene.add(pool);
  const drop = oilDrop(); drop.scale.setScalar(0.32); st.scene.add(drop);
  const drop2 = oilDrop(); drop2.scale.setScalar(0.22); st.scene.add(drop2);
  const R = rng(9), NS = 16;
  const spikes = [...Array(NS)].map((_, i) => { const m = new THREE.Mesh(dropGeo, M.oil); st.scene.add(m); return { m, a: i / NS * Math.PI * 2 + R() * 0.2, h: 0.8 + R() * 0.5 }; });
  const beads = [...Array(26)].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), M.oil); m.castShadow = true; st.scene.add(m);
    return { m, a: R() * Math.PI * 2, v: 1.6 + R() * 1.6, up: 2.4 + R() * 2.2, s: 0.025 + R() * 0.05 }; });
  const jet = new THREE.Mesh(dropGeo, M.oil); st.scene.add(jet);
  const jetBead = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), M.oil); st.scene.add(jetBead);
  const T_HIT = 0.7, T_HIT2 = 1.75;
  const R2 = rng(4), botanics = [leaf(0), leaf(1), almond(), leaf(2)].map((o, i) => { o.scale.setScalar(i === 2 ? 0.7 : 0.75); st.scene.add(o); return { o, x: [-1.7, 1.75, 1.5, -1.6][i], z: [-1, -1.4, 0.4, 0.6][i], ph: R2() * 6 }; });

  return {
    st, label: 'oils',
    update(lt) {
      // falling drops (gravity, slight stretch)
      const fall = (d, tHit, x) => {
        const k = clamp(lt / tHit), y = lerp(4.6, POOL_Y + 0.25, k * k);
        d.visible = lt < tHit; d.position.set(x, y, 0); d.scale.set(0.3 * (1 - 0.1 * k), 0.3 * (1 + 0.25 * k), 0.3 * (1 - 0.1 * k));
      };
      fall(drop, T_HIT, 0);
      { const k = clamp((lt - 1.0) / (T_HIT2 - 1.0)); drop2.visible = lt > 1.0 && lt < T_HIT2; drop2.position.set(0.15, lerp(4.6, POOL_Y + 0.2, k * k), 0.1); drop2.scale.setScalar(0.2); }
      // ripples
      const p = poolGeo.attributes.position;
      const wave = (r, tau, amp) => tau <= 0 ? 0 : amp * Math.exp(-tau * 1.1) * Math.exp(-Math.pow((r - tau * 2.4) * 1.3, 2)) * Math.sin(r * 9 - tau * 22);
      for (let i = 0; i < p.count; i++) {
        const x = base[i * 3], z = base[i * 3 + 2], r = Math.hypot(x, z), r2 = Math.hypot(x - 0.15, z - 0.1);
        let h = wave(r, lt - T_HIT, 0.16) + wave(r2, lt - T_HIT2, 0.09);
        const tau = lt - T_HIT; if (tau > 0 && tau < 0.5) h -= 0.35 * Math.exp(-r * r * 6) * Math.sin(Math.PI * tau / 0.5);
        p.setY(i, h);
      }
      p.needsUpdate = true; poolGeo.computeVertexNormals();
      // crown splash
      const tau = lt - T_HIT, kc = clamp(tau / 1.0);
      spikes.forEach(s => {
        const on = tau > 0 && tau < 1.0; s.m.visible = on; if (!on) return;
        const r = 0.22 + 0.7 * Math.sqrt(kc), h = s.h * Math.sin(Math.PI * Math.min(1, kc * 1.15)) * 0.55;
        s.m.position.set(Math.cos(s.a) * r, POOL_Y + h * 0.35, Math.sin(s.a) * r);
        s.m.scale.set(0.11 * (1 - kc * 0.45), Math.max(0.001, h * 0.36), 0.11 * (1 - kc * 0.45));
        s.m.rotation.set(0, -s.a, -0.35 * kc); s.m.rotation.order = 'YXZ'; s.m.rotation.x = 0;
        s.m.rotation.z = 0; s.m.lookAt(Math.cos(s.a) * (r + 2), POOL_Y + 4, Math.sin(s.a) * (r + 2)); s.m.rotateX(Math.PI / 2);
      });
      beads.forEach(b => {
        const on = tau > 0.08 && tau < 1.5; b.m.visible = on; if (!on) return;
        const tt = tau - 0.08, r = 0.3 + b.v * tt, y = POOL_Y + 0.2 + b.up * tt - 4.9 * tt * tt;
        b.m.visible = y > POOL_Y; b.m.position.set(Math.cos(b.a) * r, y, Math.sin(b.a) * r); b.m.scale.setScalar(b.s);
      });
      const tj = tau - 0.35, kj = clamp(tj / 0.9);
      jet.visible = tj > 0 && tj < 0.9; jet.position.set(0, POOL_Y, 0); jet.scale.set(0.09, Math.max(0.001, Math.sin(Math.PI * kj) * 0.75), 0.09);
      const by = POOL_Y + 0.15 + Math.sin(Math.PI * kj) * 1.25 + (kj > 0.5 ? (kj - 0.5) * 0.3 : 0);
      jetBead.visible = tj > 0.1 && tj < 1.05; jetBead.position.set(0, by + 0.12, 0); jetBead.scale.setScalar(0.08);
      botanics.forEach((b, i) => { b.o.position.set(b.x, 1.1 + Math.sin(lt * 1.4 + b.ph) * 0.12 + (i % 2) * -1.3, b.z); b.o.rotation.set(0.8 + lt * 0.2, lt * 0.4 + b.ph, 0.4); });
      const c = st.cam; c.fov = 34 - 4 * easeInOutCubic(lt / 2.4);
      c.position.set(Math.sin(lt * 0.3) * 0.4, 1.9 - lt * 0.15, 8); c.lookAt(0, POOL_Y + 1.5, 0); c.updateProjectionMatrix();
      st.clear();
      drawWord(st.ctx, lt, COPY.s2Big[0], { t0: 0.15, t1: 2.15, y: 470, size: 230, color: P.cream, stagger: 0.05 });
      drawWord(st.ctx, lt, COPY.s2Big[1], { t0: 0.3, t1: 2.15, y: 690, size: 230, color: P.oil, stagger: 0.05 });
    },
    front(g, lt) {
      drawWord(g, lt, COPY.s2Small, { t0: 0.9, t1: 2.15, y: 1700, size: 40, color: P.brown, font: 'DM Sans', anim: 'fade', stagger: 0.01, spacing: 2 });
    },
  };
}

// ---------- SCENE 3: WHIPPED BUTTERS — lid lifts off a jar of whipped butter ----------
function sceneButter() {
  const st = makeStage(P.olive, { fov: 34 });
  const j = jar(); st.scene.add(j); const l = lid(); st.scene.add(l);
  const R = rng(33);
  const around = [
    [butterChunk(0), 0.75, [-1.55, 1.9, 0.2]], [sheaNut(), 0.7, [1.6, 1.4, 0.5]], [almond(), 0.8, [-1.7, -1.3, 0.8]],
    [butterChunk(1), 0.55, [1.5, -1.7, 1.0]], [leaf(0), 0.8, [1.2, 2.6, -0.8]], [sheaNut(), 0.55, [-1.1, -2.6, 0.4]],
    [leaf(1), 0.75, [-1.5, 0.2, -1.2]], [butterChunk(2), 0.4, [0.9, -2.5, 1.6]],
  ].map(([o, s, p]) => { o.scale.setScalar(s); st.scene.add(o); return { o, p, ph: R() * 6, r0: [R() * 6, R() * 6, R() * 6] }; });
  return {
    st, label: 'butters',
    update(lt) {
      const pop = easeOutBack(lt / 0.55, 1.4);
      j.scale.setScalar(0.78 * Math.max(0.001, pop)); j.position.set(0, -0.25, 0); j.rotation.set(0.32, lt * 0.55 - 0.4, 0);
      const up = easeInOutCubic((lt - 0.35) / 1.1);
      l.scale.copy(j.scale);
      l.position.set(0.95 * up, -0.25 + (0.97 + 1.05 * up) * Math.cos(0.32) * 0.78, -0.6 * up + 0.97 * Math.sin(0.32) * -0.78 * (1 - up));
      l.rotation.set(0.32 + 0.35 * up, lt * 0.55 - 0.4 + up * 2.2, -0.25 * up);
      around.forEach(a => {
        const k = easeOutBack((lt - 0.15) / 0.7, 1.3);
        a.o.position.set(a.p[0] * lerp(1.6, 1, clamp(k)), a.p[1] + Math.sin(lt * 1.8 + a.ph) * 0.1, a.p[2]);
        a.o.rotation.set(a.r0[0] + lt * 0.4, a.r0[1] + lt * 0.6, a.r0[2]);
        a.o.visible = lt > 0.15;
      });
      const c = st.cam; c.fov = 34 - 3 * easeOutCubic(lt / 2.4);
      c.position.set(Math.sin(lt * 0.4) * 0.6, 1.2, 9.5); c.lookAt(0, 0.15, 0); c.updateProjectionMatrix();
      st.clear();
      drawWord(st.ctx, lt, COPY.s3Big[0], { t0: 0.1, t1: 2.15, y: 360, size: 175, color: P.cream, stagger: 0.035 });
      drawWord(st.ctx, lt, COPY.s3Big[1], { t0: 0.25, t1: 2.15, y: 1620, size: 175, color: P.butter, stagger: 0.035 });
    },
    front(g, lt) {
      drawWord(g, lt, COPY.s3Small, { t0: 0.8, t1: 2.15, y: 1730, size: 38, color: P.cream, font: 'DM Sans', anim: 'fade', stagger: 0.01, spacing: 2 });
    },
  };
}

// ---------- SCENE 4: 100% ORGANIC — botanicals orbit a dropper bottle ----------
function sceneOrganic() {
  const st = makeStage(P.brown, { fov: 34 });
  const b = bottle(); st.scene.add(b);
  const R = rng(77);
  const ring = [leaf(0), chamomile(), almond(), lavender(5), oilDrop(), leaf(1), coconutHalf(), chamomile(), leaf(2), sheaNut(), oilDrop(), leaf(3)]
    .map((o, i, arr) => {
      const isDrop = o.geometry === dropGeo, isCoco = o.children?.length === 3 && o.children[0].material === M.shell;
      o.scale.setScalar(isDrop ? 0.15 : isCoco ? 0.42 : o.isGroup && o.children.length > 10 ? 0.9 : 0.75);
      st.scene.add(o);
      return { o, a0: i / arr.length * Math.PI * 2, r: 1.7 + R() * 0.3, y: (R() - 0.5) * 0.7, r0: [R() * 6, R() * 6, R() * 6], isDrop };
    });
  return {
    st, label: 'organic',
    update(lt) {
      const pop = easeOutBack(lt / 0.55, 1.5);
      b.scale.setScalar(1.0 * Math.max(0.001, pop)); b.position.set(0, -0.2, 0); b.rotation.set(0.12, lt * 0.7 + 0.3, -0.06);
      const open = easeOutCubic(lt / 0.8);
      ring.forEach(it => {
        const a = it.a0 + lt * 0.85 + (1 - open) * 2, r = it.r * lerp(0.3, 1, open);
        const x = Math.cos(a) * r, z = Math.sin(a) * r;
        it.o.position.set(x, -0.2 + it.y + z * -0.28 + Math.sin(lt * 2 + it.a0) * 0.08, z);
        it.o.rotation.set(it.isDrop ? 0 : it.r0[0] + lt * 0.5, it.r0[1] + lt * 0.8, it.isDrop ? 0 : it.r0[2]);
        it.o.visible = lt > 0.05;
      });
      const c = st.cam; c.fov = 34 - 3 * easeOutCubic(lt / 2.4);
      c.position.set(0, 1.0, 10.5); c.lookAt(0, 0.1, 0); c.updateProjectionMatrix();
      st.clear();
      drawWord(st.ctx, lt, COPY.s4Big[0], { t0: 0.1, t1: 2.15, y: 400, size: 210, color: P.cream, stagger: 0.05, anim: 'pop', dur: 0.45 });
      drawWord(st.ctx, lt, COPY.s4Big[1], { t0: 0.3, t1: 2.15, y: 1650, size: 170, color: '#9DB36A', stagger: 0.035 });
    },
    front(g, lt) {
      drawWord(g, lt, COPY.s4Small, { t0: 0.85, t1: 2.15, y: 1760, size: 54, color: P.cream, font: 'Kalam', weight: 400, anim: 'fade', stagger: 0.012 });
    },
  };
}

// ---------- SCENE 5: LOGO + COMING SOON ----------
function sceneLogo() {
  const st = makeStage(P.forest);
  const R = rng(101);
  const drift = [...Array(16)].map((_, i) => {
    const o = i % 5 === 4 ? oilDrop() : i % 5 === 3 ? chamomile() : leaf(i, i % 2 ? creamLeafMat : leafMats[(i >> 1) % 4]);
    const isDrop = o.geometry === dropGeo;
    o.scale.setScalar(isDrop ? 0.13 : 0.55 + R() * 0.25); st.scene.add(o);
    const a = R() * Math.PI * 2;
    return { o, dir: [Math.cos(a), Math.sin(a)], dist: 2.9 + R() * 1.6, z: -3 - R() * 3, r0: [R() * 6, R() * 6, R() * 6], sp: 0.3 + R() * 0.6, isDrop };
  });
  return {
    st, label: 'logo',
    update(lt) {
      const burst = easeOutExpo(lt / 1.4);
      drift.forEach((d, i) => {
        const r = d.dist * burst + lt * 0.08;
        d.o.position.set(d.dir[0] * r * 0.9, d.dir[1] * r * 1.5 - lt * 0.12, d.z);
        d.o.rotation.set(d.isDrop ? 0 : d.r0[0] + lt * d.sp, d.r0[1] + lt * d.sp * 1.3, d.isDrop ? 0 : d.r0[2]);
        d.o.visible = true;
      });
      const c = st.cam; c.fov = 40 - 3 * easeOutCubic(lt / 4.8);
      c.position.set(0, 0, 10); c.lookAt(0, 0, 0); c.updateProjectionMatrix();
      st.clear();
      // soft light pool behind the logo
      const gr = st.ctx.createRadialGradient(W / 2, 820, 0, W / 2, 820, 900);
      gr.addColorStop(0, 'rgba(120,140,80,0.35)'); gr.addColorStop(1, 'rgba(51,63,37,0)');
      st.ctx.fillStyle = gr; st.ctx.fillRect(0, 0, W, H);
    },
    front(g, lt) {
      const L = LOGO.cream, ww = 930, s = ww / L.word.width;
      // leaf mark: grows and settles with a little spin
      const kl = (lt - 0.15) / 0.75;
      if (kl > 0) {
        const lw = L.leaf.width * s * 1.15, lh = L.leaf.height * s * 1.15, sc = easeOutBack(kl, 2.0);
        g.save(); g.translate(W / 2, 560 + lh / 2); g.rotate((1 - easeOutCubic(kl)) * -0.6); g.scale(sc, sc);
        g.globalAlpha = clamp(kl * 3); g.drawImage(L.leaf, -lw / 2, -lh / 2, lw, lh); g.restore();
      }
      // wordmark: rises out of a mask
      const kw = easeOutExpo((lt - 0.5) / 0.8), wh = L.word.height * s, wy = 800;
      if (kw > 0) { g.save(); g.beginPath(); g.rect(0, wy - 10, W, wh + 20); g.clip(); g.drawImage(L.word, W / 2 - ww / 2, wy + (1 - kw) * (wh + 20), ww, wh); g.restore(); }
      // tagline: hand-written wipe left to right
      const kt = easeInOutCubic((lt - 1.1) / 0.9), tw = L.tag.width * s, th = L.tag.height * s, ty = wy + wh + 22;
      if (kt > 0) { g.save(); g.beginPath(); g.rect(W / 2 - tw / 2 - 10, ty - 10, (tw + 20) * kt, th + 30); g.clip(); g.drawImage(L.tag, W / 2 - tw / 2, ty, tw, th); g.restore(); }
      // divider line
      const kd = easeOutCubic((lt - 1.7) / 0.6);
      if (kd > 0) { g.save(); g.strokeStyle = 'rgba(251,241,218,0.5)'; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2 - 160 * kd, 1110); g.lineTo(W / 2 + 160 * kd, 1110); g.stroke(); g.restore(); }
      drawWord(g, lt, COPY.end[0], { t0: 1.85, y: 1300, size: 175, color: P.cream, stagger: 0.045, dur: 0.55 });
      drawWord(g, lt, COPY.end[1], { t0: 2.1, y: 1475, size: 175, color: '#B9C98A', stagger: 0.06, dur: 0.55, anim: 'pop' });
      drawWord(g, lt, COPY.endSmall, { t0: 2.7, y: 1585, size: 34, color: 'rgba(251,241,218,0.85)', font: 'DM Sans', anim: 'fade', stagger: 0.02, spacing: 9 });
    },
  };
}

// ---------- film finish: grain + vignette ----------
const grains = [0, 1, 2, 3].map(s => {
  const c = document.createElement('canvas'); c.width = W / 2; c.height = H / 2;
  const g = c.getContext('2d'), d = g.createImageData(c.width, c.height), R = rng(s + 50);
  for (let i = 0; i < d.data.length; i += 4) { const v = R() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0); return c;
});
const vignette = (() => {
  const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  const gr = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.72);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(20,12,5,0.38)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); return c;
})();

// organic colour wipe: a wobbly blob of the next scene's colour grows from a point
function wipe(g, k, color, cx, cy, seed) {
  if (k <= 0) return;
  const r = easeInCubic(k) * 1.25 * Math.hypot(W, H) * 0.62 + 1;
  g.save(); g.fillStyle = color; g.beginPath();
  for (let i = 0; i <= 96; i++) {
    const a = i / 96 * Math.PI * 2, rr = r * (1 + 0.06 * Math.sin(a * 3 + seed) + 0.04 * Math.sin(a * 5 - seed * 2 + k * 4));
    const x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr; i ? g.lineTo(x, y) : g.moveTo(x, y);
  }
  g.fill(); g.restore();
}

// ---------- timeline ----------
const scenes = [
  { t0: 0, t1: 2.4, s: sceneHomemade() },
  { t0: 2.4, t1: 4.8, s: sceneOil() },
  { t0: 4.8, t1: 7.2, s: sceneButter() },
  { t0: 7.2, t1: 9.6, s: sceneOrganic() },
  { t0: 9.6, t1: DUR + 1, s: sceneLogo() },
];
const WIPE = 0.38;
const wipeFrom = [[W * 0.5, H * 0.3], [W * 0.5, H * 0.75], [W * 0.5, H * 0.45], [W * 0.5, H * 0.45]];

window.__render = (t) => {
  const i = scenes.findIndex(s => t >= s.t0 && t < s.t1), cur = scenes[i < 0 ? scenes.length - 1 : i];
  const lt = t - cur.t0, s = cur.s;
  s.update(lt); s.st.sync();
  renderer.render(s.st.scene, s.st.cam);
  fx.clearRect(0, 0, W, H);
  s.front(fx, lt);
  // wipe into the next scene's colour just before each cut
  CUTS.forEach((c, n) => { const k = (t - (c - WIPE)) / WIPE; if (k > 0 && k < 1) wipe(fx, k, scenes[n + 1].s.st.bg, ...wipeFrom[n], n * 1.7); });
  // opening: fade up from the brand green
  if (t < 0.3) { fx.save(); fx.globalAlpha = 1 - easeOutCubic(t / 0.3); fx.fillStyle = P.forest; fx.fillRect(0, 0, W, H); fx.restore(); }
  fx.drawImage(vignette, 0, 0);
  fx.save(); fx.globalAlpha = 0.07; fx.globalCompositeOperation = 'overlay'; fx.drawImage(grains[Math.floor(t * FPS) % 4], 0, 0, W, H); fx.restore();
};
// warm up every scene once so shaders compile before frame capture
for (const s of scenes) window.__render(s.t0 + 1.2);
window.__ready = true;
