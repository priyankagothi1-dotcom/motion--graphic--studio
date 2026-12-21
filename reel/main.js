// Motion Graphic Studio — 3D reel (1080x1920, 18s).
// Every frame is a pure function of time t, so frames can be rendered in any
// order (and in parallel) by render.js through window.__render(t).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

const W = 1080, H = 1920, FPS = 30, DUR = 18;
const BEAT = 0.5;                       // 120 BPM
const CUTS = [3, 6, 9, 12, 15];
const CLEAN = new URLSearchParams(location.search).has('clean');   // raw B-roll: no text, HUD or transition FX

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const easeOutExpo = x => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const easeOutCubic = x => 1 - Math.pow(1 - x, 3);
const easeInCubic = x => x * x * x;
const easeInOutCubic = x => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOutBack = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const C = { magenta: 0xff2d95, violet: 0x7b5cff, cyan: 0x22e4ff, orange: 0xff8a3d, lime: 0xc6ff3d, bg: 0x05040a };

// ---------- renderer & post ----------
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.prepend(renderer.domElement);

const pmrem = new THREE.PMREMGenerator(renderer);
function makeEnv() {
  const s = new THREE.Scene();
  s.background = new THREE.Color(C.bg);
  const g = new THREE.PlaneGeometry(1, 1);
  const add = (color, k, p, sc) => {
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...p); m.scale.set(...sc); m.lookAt(0, 0, 0); s.add(m);
  };
  add(C.magenta, 2.2, [-6, 1, 0], [4, 12, 1]);
  add(C.cyan, 2.2, [6, 0, 1], [4, 12, 1]);
  add(0xffffff, 3, [0, 7, 0], [12, 2, 1]);
  add(C.violet, 1.4, [0, -6, 2], [12, 3, 1]);
  add(0xffffff, 1.6, [3.5, 4, 6], [2.5, 0.6, 1]);
  add(C.orange, 1.5, [2, 2, -6], [5, 5, 1]);
  return pmrem.fromScene(s, 0.02).texture;
}
const env = makeEnv();

const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
const renderPass = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
composer.addPass(renderPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.5, 0.45, 0.9);
composer.addPass(bloom);
composer.addPass(new OutputPass());
const fx = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uFlash: { value: 0 }, uRGB: { value: 0 }, uZoom: { value: 0 },
              uTime: { value: 0 }, uFade: { value: 0 }, uVig: { value: 0.55 }, uGrain: { value: 0.05 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uFlash, uRGB, uZoom, uTime, uFade, uVig, uGrain; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
    vec3 rgb(vec2 uv){ vec2 c = uv - 0.5; vec2 d = c * uRGB * (0.6 + length(c));
      return vec3(texture2D(tDiffuse, uv + d).r, texture2D(tDiffuse, uv).g, texture2D(tDiffuse, uv - d).b); }
    void main(){
      vec3 col;
      if (uZoom < 0.002) { col = rgb(vUv); }
      else { col = vec3(0.0); for (int i = 0; i < 10; i++) { float s = 1.0 - uZoom * float(i) / 9.0; col += rgb(0.5 + (vUv - 0.5) * s); } col /= 10.0; }
      float d = length((vUv - 0.5) * vec2(1.0, 1.3));
      col *= 1.0 - uVig * smoothstep(0.35, 0.95, d);
      col += uFlash;
      col += (hash(vUv * vec2(1080.0, 1920.0) + fract(uTime) * 91.0) - 0.5) * uGrain;
      col *= 1.0 - uFade;
      gl_FragColor = vec4(col, 1.0);
    }`,
});
composer.addPass(fx);

function spriteTex(inner = 'rgba(255,255,255,1)', outer = 'rgba(255,255,255,0)', size = 128) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'); const gr = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  gr.addColorStop(0, inner); gr.addColorStop(0.35, inner.replace(/[\d.]+\)$/, '0.45)')); gr.addColorStop(1, outer);
  g.fillStyle = gr; g.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const dotTex = spriteTex();
const chrome = (extra = {}) => new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05, envMap: env, ...extra });

function starfield(n, r0, r1, seed, size = 0.06, opacity = 0.7) {
  const R = rng(seed), p = new Float32Array(n * 3), col = new Float32Array(n * 3);
  const pal = [new THREE.Color(C.magenta), new THREE.Color(C.cyan), new THREE.Color(0xffffff), new THREE.Color(C.violet)];
  for (let i = 0; i < n; i++) {
    const u = R() * 2 - 1, th = R() * Math.PI * 2, r = lerp(r0, r1, R()), s = Math.sqrt(1 - u * u);
    p.set([r * s * Math.cos(th), r * u, r * s * Math.sin(th)], i * 3);
    pal[i % 4].toArray(col, i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return new THREE.Points(g, new THREE.PointsMaterial({ size, map: dotTex, vertexColors: true, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending }));
}

// ---------- SCENE 1: ORIGIN — particles converge into a chrome knot ----------
function sceneOrigin() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg);
  const cam = new THREE.PerspectiveCamera(40, W / H, 0.1, 500);
  const group = new THREE.Group(); scene.add(group);
  const knotGeo = new THREE.TorusKnotGeometry(1.55, 0.5, 400, 64, 2, 3);
  const knot = new THREE.Mesh(knotGeo, chrome({ iridescence: 0.9, iridescenceIOR: 1.6 }));
  group.add(knot);

  const N = 9000, R = rng(7);
  const start = new Float32Array(N * 3), target = new Float32Array(N * 3), pos = new Float32Array(N * 3), col = new Float32Array(N * 3), rnd = new Float32Array(N);
  const kp = knotGeo.attributes.position, kn = knotGeo.attributes.normal;
  const cA = new THREE.Color(C.magenta), cB = new THREE.Color(C.cyan), tmp = new THREE.Color();
  for (let i = 0; i < N; i++) {
    const v = Math.floor(R() * kp.count), off = 0.02 + R() * 0.12;
    target[i * 3] = kp.getX(v) + kn.getX(v) * off; target[i * 3 + 1] = kp.getY(v) + kn.getY(v) * off; target[i * 3 + 2] = kp.getZ(v) + kn.getZ(v) * off;
    const u = R() * 2 - 1, th = R() * Math.PI * 2, r = 18 + R() * 30, s = Math.sqrt(1 - u * u);
    start[i * 3] = r * s * Math.cos(th); start[i * 3 + 1] = r * u; start[i * 3 + 2] = r * s * Math.sin(th);
    rnd[i] = R();
    tmp.copy(cA).lerp(cB, R()).multiplyScalar(0.7).toArray(col, i * 3);
  }
  const pg = new THREE.BufferGeometry();
  pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const pm = new THREE.PointsMaterial({ size: 0.075, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const pts = new THREE.Points(pg, pm); group.add(pts);

  const halo = new THREE.Mesh(new THREE.TorusGeometry(3.4, 0.018, 8, 200), new THREE.MeshBasicMaterial({ color: new THREE.Color(C.violet).multiplyScalar(1.8) }));
  halo.position.z = -3; scene.add(halo);
  const halo2 = new THREE.Mesh(new THREE.TorusGeometry(4.1, 0.008, 8, 200), new THREE.MeshBasicMaterial({ color: new THREE.Color(C.cyan).multiplyScalar(2.5) }));
  halo2.position.z = -3.5; scene.add(halo2);
  scene.add(starfield(1500, 30, 80, 3, 0.18, 0.55));

  return {
    scene, cam, label: '01 — ORIGIN',
    update(lt) {
      const prog = clamp(lt / 1.7);
      for (let i = 0; i < N; i++) {
        const k = easeOutCubic(clamp((prog * 1.4 - rnd[i] * 0.4)));
        const sw = (1 - k) * (2.5 + rnd[i] * 2), cs = Math.cos(sw), sn = Math.sin(sw);
        const x = lerp(start[i * 3], target[i * 3], k), y = lerp(start[i * 3 + 1], target[i * 3 + 1], k), z = lerp(start[i * 3 + 2], target[i * 3 + 2], k);
        pos[i * 3] = x * cs - z * sn; pos[i * 3 + 1] = y; pos[i * 3 + 2] = x * sn + z * cs;
      }
      pg.attributes.position.needsUpdate = true;
      const kIn = easeOutBack(clamp((lt - 1.25) / 0.75));
      knot.scale.setScalar(Math.max(0.0001, kIn));
      pm.opacity = 1 - 0.8 * clamp((lt - 1.4) / 0.6);
      group.rotation.set(0.35 + lt * 0.25, lt * 0.6, 0); group.scale.setScalar(0.78); group.position.y = 0.9;
      halo.rotation.z = lt * 0.3; halo2.rotation.z = -lt * 0.2;
      halo.scale.setScalar(0.6 + 0.4 * easeOutExpo(clamp((lt - 1.2) / 1.2)));
      cam.position.set(Math.sin(lt * 0.4) * 1.2, 0.6 - lt * 0.15, 15 - easeOutCubic(clamp(lt / 3)) * 3);
      cam.lookAt(0, 0.2, 0);
    },
  };
}

// ---------- SCENE 2: TUNNEL — fly through neon rings ----------
function sceneTunnel() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg);
  scene.fog = new THREE.Fog(C.bg, 8, 85);
  const cam = new THREE.PerspectiveCamera(70, W / H, 0.1, 400);
  const circle = new THREE.TorusGeometry(3.2, 0.045, 8, 140), square = new THREE.TorusGeometry(3.6, 0.07, 6, 4);
  const rings = [];
  for (let i = 0; i < 80; i++) {
    const c = new THREE.Color().setHSL(lerp(0.93, 0.52, (i % 20) / 19), 1, 0.55).multiplyScalar(i % 2 ? 1.3 : 1.7);
    const m = new THREE.Mesh(i % 2 ? square : circle, new THREE.MeshBasicMaterial({ color: c }));
    m.position.z = -i * 2.8; m.rotation.z = i * 0.14 + (i % 2 ? Math.PI / 4 : 0);
    scene.add(m); rings.push(m);
  }
  const NS = 500, R = rng(11);
  const streaks = new THREE.InstancedMesh(new THREE.BoxGeometry(0.025, 0.025, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }), NS);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), s1 = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3();
  for (let i = 0; i < NS; i++) {
    const a = R() * Math.PI * 2, r = 1.3 + R() * 1.6;
    M.compose(v.set(Math.cos(a) * r, Math.sin(a) * r, -R() * 220), q, s1); streaks.setMatrixAt(i, M);
    streaks.setColorAt(i, new THREE.Color(R() > 0.5 ? C.cyan : C.magenta).multiplyScalar(1.3));
  }
  scene.add(streaks);
  const core = new THREE.Mesh(new THREE.SphereGeometry(4, 32, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffffff).multiplyScalar(3), fog: false }));
  core.position.z = -232; scene.add(core);
  return {
    scene, cam, label: '02 — VELOCITY',
    update(lt, t) {
      const z = 4 - (lt * 20 + lt * lt * 8);
      cam.position.set(Math.sin(lt * 1.7) * 0.35, Math.cos(lt * 1.3) * 0.3, z);
      cam.rotation.set(0, 0, lt * 0.55 + Math.sin(lt * 2.2) * 0.08);
      const beat = t >= 3 ? Math.exp(-((t % BEAT) / BEAT) * 5) : 0;
      rings.forEach((m, i) => m.scale.setScalar(1 + 0.06 * beat + 0.04 * Math.sin(i * 0.7 + lt * 6)));
    },
  };
}

// ---------- SCENE 3: WAVEFORM — instanced block grid ----------
function sceneGrid() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg);
  scene.fog = new THREE.Fog(C.bg, 22, 60);
  scene.environment = env;
  const cam = new THREE.PerspectiveCamera(48, W / H, 0.1, 300);
  const n = 30, mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(0.84, 1, 0.84), new THREE.MeshStandardMaterial({ metalness: 0.3, roughness: 0.25, envMapIntensity: 0.6 }), n * n);
  scene.add(mesh);
  const dl = new THREE.DirectionalLight(0xffffff, 1.0); dl.position.set(5, 12, 6); scene.add(dl);
  const pl = new THREE.PointLight(C.magenta, 25, 30); pl.position.set(-6, 6, -4); scene.add(pl);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(), col = new THREE.Color();
  const cLow = new THREE.Color(C.violet), cMid = new THREE.Color(C.cyan), cHi = new THREE.Color(C.lime);
  return {
    scene, cam, label: '03 — WAVEFORM',
    update(lt) {
      let i = 0;
      for (let x = 0; x < n; x++) for (let z = 0; z < n; z++) {
        const gx = x - n / 2 + 0.5, gz = z - n / 2 + 0.5, d = Math.hypot(gx, gz);
        const w = 0.5 + 0.5 * Math.sin(d * 0.55 - lt * 4.4);
        const h = 0.2 + 3.4 * w * w * (1 + 0.25 * Math.sin(gx * 0.35 + lt * 1.5)) * clamp(1.3 - d / 22);
        M.compose(v.set(gx, h / 2, gz), q, s.set(1, Math.max(0.05, h), 1)); mesh.setMatrixAt(i, M);
        const k = clamp(h / 3.6);
        if (k < 0.5) col.copy(cLow).lerp(cMid, k * 2); else col.copy(cMid).lerp(cHi, (k - 0.5) * 2);
        col.multiplyScalar(0.35 + k * 0.75); mesh.setColorAt(i, col); i++;
      }
      mesh.instanceMatrix.needsUpdate = true; mesh.instanceColor.needsUpdate = true;
      const a = 0.5 + lt * 0.4, r = 25 - lt * 2.2;
      cam.position.set(Math.cos(a) * r, 15 - lt * 1.6, Math.sin(a) * r);
      cam.lookAt(0, 0.5, 0);
    },
  };
}

// ---------- SCENE 4: LIQUID — morphing iridescent chrome blob ----------
function sceneBlob() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg);
  const cam = new THREE.PerspectiveCamera(40, W / H, 0.1, 200);
  const geo = mergeVertices(new THREE.IcosahedronGeometry(1.75, 56).deleteAttribute('normal').deleteAttribute('uv'));
  const base = geo.attributes.position.array.slice(), P = geo.attributes.position.array;
  const blob = new THREE.Mesh(geo, chrome({ roughness: 0.04, iridescence: 1, iridescenceIOR: 1.8, iridescenceThicknessRange: [180, 900] }));
  scene.add(blob);
  const glowTex = spriteTex('rgba(255,110,70,1)', 'rgba(120,20,90,0)', 256);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false }));
  glow.scale.set(13, 13, 1); glow.position.z = -5; scene.add(glow);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.9, 0.014, 8, 240), new THREE.MeshBasicMaterial({ color: new THREE.Color(C.orange).multiplyScalar(1.8) }));
  scene.add(ring);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(3.35, 0.01, 8, 240), new THREE.MeshBasicMaterial({ color: new THREE.Color(C.magenta).multiplyScalar(1.8) }));
  scene.add(ring2);
  const R = rng(21), moons = [];
  for (let i = 0; i < 8; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.1 + R() * 0.18, 32, 16), chrome({ iridescence: 0.5 }));
    m.userData = { r: 2.5 + R() * 1.3, sp: 0.6 + R() * 0.9, ph: R() * 6.28, tilt: (R() - 0.5) * 1.6 };
    scene.add(m); moons.push(m);
  }
  scene.add(starfield(900, 20, 60, 5, 0.16, 0.5));
  return {
    scene, cam, label: '04 — LIQUID',
    update(lt, t) {
      const beat = Math.exp(-((t % BEAT) / BEAT) * 6);
      for (let i = 0; i < P.length; i += 3) {
        const x = base[i], y = base[i + 1], z = base[i + 2];
        const d = 0.17 * Math.sin(2.1 * x + lt * 2.2) * Math.sin(1.9 * y + lt * 1.7) * Math.sin(2.3 * z - lt * 1.9)
                + 0.07 * Math.sin(4.6 * x - lt * 3.1) * Math.sin(4.2 * y + lt * 2.6) + 0.03 * beat;
        const k = 1 + d * 1.4;
        P[i] = x * k; P[i + 1] = y * k; P[i + 2] = z * k;
      }
      geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
      blob.rotation.set(lt * 0.2, lt * 0.35, 0);
      blob.scale.setScalar(0.85 + 0.15 * easeOutExpo(clamp(lt / 0.8)));
      ring.rotation.set(1.15 + Math.sin(lt) * 0.1, 0.3, lt * 0.6); ring2.rotation.set(1.35, -0.4 + Math.sin(lt * 0.7) * 0.1, -lt * 0.4);
      moons.forEach(m => { const u = m.userData, a = u.ph + lt * u.sp; m.position.set(Math.cos(a) * u.r, Math.sin(a) * u.r * Math.sin(u.tilt), Math.sin(a) * u.r * Math.cos(u.tilt)); });
      glow.material.opacity = 0.28 + 0.12 * beat;
      cam.position.set(Math.sin(lt * 0.35) * 1.5, 0.3, 11 - easeOutCubic(clamp(lt / 3)) * 1.8);
      cam.lookAt(0, 0, 0);
    },
  };
}

// ---------- SCENE 5: LOGO — shards assemble, 3D logotype, CTA ----------
function sceneLogo(font) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg);
  const cam = new THREE.PerspectiveCamera(40, W / H, 0.1, 300);
  const tg = new TextGeometry('SP', { font, size: 1.45, depth: 0.55, curveSegments: 12, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.045, bevelSegments: 6 });
  tg.center();
  const logo = new THREE.Mesh(tg, chrome({ iridescence: 0.5, iridescenceIOR: 1.4 }));
  const logoGroup = new THREE.Group(); logoGroup.add(logo); scene.add(logoGroup);

  const NS = 520, R = rng(33);
  const shards = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(0.09), new THREE.MeshBasicMaterial({ color: 0xffffff }), NS);
  const sd = [];
  for (let i = 0; i < NS; i++) {
    const u = R() * 2 - 1, th = R() * Math.PI * 2, r = 9 + R() * 16, s = Math.sqrt(1 - u * u);
    sd.push({ sx: r * s * Math.cos(th), sy: r * u, sz: r * s * Math.sin(th), a: R() * Math.PI * 2, rr: 2.45 + R() * 0.7, zz: (R() - 0.5) * 0.5, delay: R() * 0.2, spin: R() * 6, out: 0.6 + R() });
    shards.setColorAt(i, new THREE.Color().setHSL(lerp(0.52, 0.93, R()), 1, 0.6).multiplyScalar(1.4));
  }
  scene.add(shards);
  const waves = [0, 1, 2, 3].map(i => {
    const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.012, 8, 200), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 2 ? C.cyan : C.magenta).multiplyScalar(1.8), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    scene.add(m); return m;
  });
  scene.add(starfield(1400, 25, 80, 9, 0.18, 0.6));
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  return {
    scene, cam, label: '05 — IDENTITY',
    update(lt, t) {
      const burst = easeOutExpo(clamp((lt - 3) / 1.4));
      const lift = easeInOutCubic(clamp((lt - 3) / 0.9));
      for (let i = 0; i < NS; i++) {
        const d = sd[i], k = easeOutExpo(clamp((lt - d.delay) / 1.1));
        const a = d.a + lt * 0.35, rr = d.rr + burst * 10 * d.out;
        const tx = Math.cos(a) * rr, ty = Math.sin(a) * rr * 0.98 + lift * 2.1, tz = d.zz + Math.sin(a * 3 + lt) * 0.15;
        v.set(lerp(d.sx, tx, k), lerp(d.sy, ty, k), lerp(d.sz, tz, k));
        e.set(d.spin + lt * 2, d.spin * 0.5 + lt * 1.5, 0); q.setFromEuler(e);
        const s = (1 - burst * 0.9) * (0.7 + (1 - k) * 0.8);
        M.compose(v, q, sc.set(s, s, s)); shards.setMatrixAt(i, M);
      }
      shards.instanceMatrix.needsUpdate = true;
      const lIn = clamp((lt - 0.6) / 1.0);
      logoGroup.scale.setScalar(Math.max(0.0001, easeOutBack(lIn)));
      logoGroup.rotation.y = -(1 - easeOutCubic(lIn)) * Math.PI * 1.5 + Math.sin(lt * 1.1) * 0.18 * clamp(lt - 1.6) + lift * Math.PI * 2;
      logoGroup.rotation.x = Math.sin(lt * 0.8) * 0.08;
      logoGroup.position.y = 0.25 + lift * 2.1;
      waves.forEach((m, i) => {
        const p = clamp((lt - 3 - i * BEAT) / 1.1);
        m.visible = p > 0 && p < 1; m.position.y = lift * 2.1;
        m.scale.setScalar(0.5 + easeOutExpo(p) * 7); m.material.opacity = (1 - p) * 0.9;
      });
      const shake = t >= 15 ? Math.exp(-(t - 15) * 6) * 0.15 : 0;
      cam.position.set(Math.sin(lt * 0.5) * 0.8 + Math.sin(t * 60) * shake, 0.2 + Math.cos(t * 53) * shake, 16 - easeOutCubic(clamp(lt / 1.8)) * 5.2 + lift * 0.6);
      cam.lookAt(0, 0.1 + lift * 0.9, 0);
    },
  };
}

// ---------- kinetic typography ----------
const ui = document.getElementById('ui');
const words = [];
function word(text, o) {
  const opt = { size: 160, anim: 'rise', color: '#fff', glow: 'rgba(255,45,149,0.55)', spacing: '-0.035em', stagger: 0.035, dur: 0.6, outDur: 0.3, gradient: null, font: null, weight: 900, ...o };
  const el = document.createElement('div'); el.className = 'word';
  el.style.top = opt.y + 'px'; el.style.fontSize = opt.size + 'px'; el.style.letterSpacing = opt.spacing; el.style.fontWeight = opt.weight;
  if (opt.font) el.style.fontFamily = opt.font;
  if (opt.lower) el.style.textTransform = 'none';
  const line = document.createElement('span'); line.className = 'line'; el.appendChild(line);
  const chars = [...text].map(ch => {
    const s = document.createElement('span'); s.className = 'ch'; s.textContent = ch === ' ' ? '\u00a0' : ch;
    if (opt.gradient) { s.style.backgroundImage = opt.gradient; s.style.webkitBackgroundClip = 'text'; s.style.backgroundClip = 'text'; s.style.color = 'transparent'; s.style.filter = `drop-shadow(0 0 30px ${opt.glow})`; }
    else { s.style.color = opt.color; s.style.textShadow = `0 0 40px ${opt.glow}, 0 0 4px rgba(255,255,255,0.4)`; }
    line.appendChild(s); return s;
  });
  ui.appendChild(el);
  words.push({ el, chars, opt });
}
function updateWords(t) {
  for (const { el, chars, opt } of words) {
    const vis = t >= opt.t0 && t <= opt.t1; el.style.display = vis ? 'block' : 'none'; if (!vis) continue;
    const a = t - opt.t0, outStart = opt.t1 - opt.outDur;
    el.style.transform = 'translateY(-50%)';
    if (opt.anim === 'rise') {
      chars.forEach((s, i) => {
        const p = easeOutExpo(clamp((a - i * opt.stagger) / opt.dur));
        const o = easeInCubic(clamp((t - outStart - i * opt.stagger * 0.4) / (opt.outDur * 0.8)));
        s.style.transform = `translateY(${(1 - p) * 115 - o * 115}%) rotate(${(1 - p) * 8}deg)`;
      });
    } else if (opt.anim === 'slam') {
      const p = clamp(a / 0.32), o = clamp((t - outStart) / opt.outDur);
      const sc = (1 + 1.4 * (1 - easeOutExpo(p))) * (1 - 0.12 * o);
      el.style.transform = `translateY(-50%) scale(${sc})`;
      el.style.opacity = clamp(p * 3) * (1 - o);
      el.style.filter = `blur(${(1 - p) * 18 + o * 12}px)`;
    } else if (opt.anim === 'track') {
      const p = easeOutCubic(clamp(a / 0.9)), o = clamp((t - outStart) / opt.outDur);
      el.style.letterSpacing = `${lerp(0.9, parseFloat(opt.spacing), p) + o * 0.3}em`;
      el.style.opacity = p * (1 - o);
      el.style.filter = `blur(${(1 - p) * 10 + o * 8}px)`;
    }
  }
}
const GRAD_HOT = 'linear-gradient(90deg,#ff2d95,#ff8a3d)';
const GRAD_COOL = 'linear-gradient(90deg,#22e4ff,#7b5cff,#ff2d95)';
const MONO = "'JetBrains Mono', monospace";
// Scene 1
word('A NEW DIMENSION OF', { t0: 0.35, t1: 2.9, y: 360, size: 34, anim: 'track', font: MONO, weight: 700, spacing: '0.32em', glow: 'rgba(34,228,255,0.6)' });
word('MOTION', { t0: 1.05, t1: 2.95, y: 1360, size: 230, stagger: 0.05, gradient: GRAD_COOL, glow: 'rgba(123,92,255,0.7)' });
// Scene 2
word('IDEAS', { t0: 3.0, t1: 4.45, y: 900, size: 260, anim: 'slam', outDur: 0.2 });
word('IN MOTION', { t0: 4.5, t1: 5.95, y: 900, size: 170, anim: 'slam', gradient: GRAD_HOT, glow: 'rgba(255,45,149,0.8)', outDur: 0.2 });
// Scene 3
word('[ OUR PROCESS ]', { t0: 6.0, t1: 8.95, y: 360, size: 32, anim: 'track', font: MONO, weight: 700, spacing: '0.3em', glow: 'rgba(198,255,61,0.6)' });
word('DESIGN', { t0: 6.0, t1: 7.0, y: 520, size: 200, dur: 0.45, outDur: 0.22 });
word('ANIMATE', { t0: 7.0, t1: 8.0, y: 520, size: 190, dur: 0.45, outDur: 0.22, gradient: GRAD_COOL, glow: 'rgba(34,228,255,0.7)' });
word('RENDER', { t0: 8.0, t1: 8.98, y: 520, size: 200, dur: 0.45, outDur: 0.22 });
// Scene 4
word('3D THAT', { t0: 9.1, t1: 11.9, y: 420, size: 160, stagger: 0.045 });
word('STOPS THE', { t0: 9.6, t1: 11.92, y: 1360, size: 120, stagger: 0.04 });
word('SCROLL', { t0: 10.0, t1: 11.95, y: 1490, size: 170, stagger: 0.05, gradient: GRAD_HOT, glow: 'rgba(255,138,61,0.8)' });
// Scene 5 / CTA
word('SOCIAL', { t0: 13.0, t1: 14.9, y: 1255, size: 96, anim: 'track', spacing: '0.12em', weight: 900 });
word('PRIYANKA', { t0: 13.3, t1: 14.9, y: 1355, size: 96, anim: 'track', spacing: '0.12em', weight: 900, gradient: GRAD_COOL, glow: 'rgba(34,228,255,0.7)' });
word('FOLLOW', { t0: 15.05, t1: 17.9, y: 1030, size: 210, anim: 'slam', outDur: 0.4 });
word('FOR MORE', { t0: 15.55, t1: 17.9, y: 1190, size: 130, anim: 'slam', gradient: GRAD_HOT, glow: 'rgba(255,45,149,0.8)', outDur: 0.4 });

word('@social.priyanka', { t0: 15.9, t1: 17.9, y: 1305, size: 56, anim: 'track', font: MONO, weight: 800, spacing: '0.04em', lower: true, gradient: GRAD_COOL, glow: 'rgba(34,228,255,0.7)', outDur: 0.4 });

// ---------- HUD ----------
function el(tag, cls, css, html = '') { const e = document.createElement(tag); if (cls) e.className = cls; Object.assign(e.style, css); e.innerHTML = html; ui.appendChild(e); return e; }
const hudBrand = el('div', 'hud', { left: '80px', top: '150px', textTransform: 'none' }, '@social.priyanka');
const hudTC = el('div', 'hud', { right: '80px', top: '150px' });
const hudRec = el('div', 'hud', { right: '80px', top: '195px', fontSize: '20px' }, '<span style="color:#ff2d55">●</span> REC 4K');
const hudLabel = el('div', 'hud', { left: '80px', top: '1600px' });
const hudFps = el('div', 'hud', { right: '80px', top: '1600px' }, '30 FPS · 9:16');
const bar = el('div', '', {}); bar.id = 'bar'; bar.style.top = '1655px';
const barFill = document.createElement('div'); barFill.id = 'barfill'; bar.appendChild(barFill);
const corners = [[60, 100, 'Top', 'Left'], [60, 100, 'Top', 'Right'], [60, 1700, 'Bottom', 'Left'], [60, 1700, 'Bottom', 'Right']].map(([x, y, v, h]) => {
  const c = el('div', 'corner', { [h.toLowerCase()]: x + 'px', top: (v === 'Top' ? y : y - 56) + 'px' });
  c.style[`border${v}Width`] = '4px'; c.style[`border${h}Width`] = '4px'; return c;
});
const pill = el('div', 'pill', { top: '1380px' }, 'LIKE · SAVE · SHARE');
const hudEls = [hudBrand, hudTC, hudRec, hudLabel, hudFps, bar, ...corners];

function updateHud(t, label) {
  const f = Math.round(t * FPS), ss = Math.floor(f / FPS), ff = f % FPS;
  hudTC.textContent = `00:00:${String(ss).padStart(2, '0')}:${String(ff).padStart(2, '0')}`;
  hudLabel.textContent = label;
  barFill.style.width = `${(t / DUR) * 100}%`;
  hudRec.style.opacity = Math.floor(t * 2) % 2 ? 0.35 : 1;
  const intro = easeOutExpo(clamp(t / 0.6));
  corners.forEach((c, i) => { const dx = (i % 2 ? 1 : -1) * (1 - intro) * 60, dy = (i < 2 ? -1 : 1) * (1 - intro) * 60; c.style.transform = `translate(${dx}px,${dy}px)`; c.style.opacity = intro; });
  const hudOp = intro * (1 - clamp((t - 17.3) / 0.5));
  hudEls.forEach(e => { if (!corners.includes(e)) e.style.opacity = hudOp * (e === hudRec ? (Math.floor(t * 2) % 2 ? 0.35 : 1) : 1); });
  const pIn = easeOutBack(clamp((t - 16.1) / 0.5)), pOut = clamp((t - 17.5) / 0.35);
  pill.style.display = t > 16.1 ? 'block' : 'none';
  pill.style.transform = `translateX(-50%) scale(${Math.max(0, pIn) * (1 - pOut * 0.1)})`;
  pill.style.opacity = clamp(pIn) * (1 - pOut);
  const glowK = 0.5 + 0.5 * Math.exp(-((t % BEAT) / BEAT) * 5);
  pill.style.boxShadow = `0 0 ${20 + 30 * glowK}px rgba(255,45,149,${0.4 + 0.4 * glowK}), inset 0 0 20px rgba(34,228,255,0.3)`;
}

// ---------- timeline ----------
const font = await new FontLoader().loadAsync('./node_modules/three/examples/fonts/helvetiker_bold.typeface.json');
await document.fonts.load('900 100px "Inter Display"');
await document.fonts.load('700 30px "JetBrains Mono"');
const scenes = [
  { t0: 0, t1: 3, s: sceneOrigin() },
  { t0: 3, t1: 6, s: sceneTunnel() },
  { t0: 6, t1: 9, s: sceneGrid() },
  { t0: 9, t1: 12, s: sceneBlob() },
  { t0: 12, t1: 18, s: sceneLogo(font) },
];

window.__render = (t) => {
  const cur = scenes.find(s => t >= s.t0 && t < s.t1) || scenes[scenes.length - 1];
  cur.s.update(t - cur.t0, t);
  renderPass.scene = cur.s.scene; renderPass.camera = cur.s.cam;
  // transitions: whip zoom + flash + RGB split around every cut, pulse on the beat
  let flash = 0, zoom = 0, rgbAmt = 0.0025;
  for (const c of CUTS) {
    const after = t - c, before = c - t;
    if (after >= 0) { flash += 0.55 * Math.exp(-after * 16); zoom += 0.14 * Math.exp(-after * 9); rgbAmt += 0.03 * Math.exp(-after * 8); }
    if (before > 0 && before < 0.3) { const k = 1 - before / 0.3; zoom += 0.1 * k * k; rgbAmt += 0.012 * k * k; }
  }
  const beat = t >= 3 ? Math.exp(-((t % BEAT) / BEAT) * 5) : 0;
  rgbAmt += 0.003 * beat;
  bloom.strength = 0.5 + 0.15 * beat + flash * 0.3;
  fx.uniforms.uFlash.value = flash + 0.5 * Math.exp(-t * 6);   // opening flash
  fx.uniforms.uZoom.value = zoom;
  fx.uniforms.uRGB.value = rgbAmt;
  fx.uniforms.uTime.value = t;
  fx.uniforms.uFade.value = clamp((t - 17.4) / 0.55) + (1 - clamp(t / 0.25)) * 0.6;
  if (CLEAN) {
    fx.uniforms.uFlash.value = 0; fx.uniforms.uZoom.value = 0; fx.uniforms.uRGB.value = 0.0015;
    fx.uniforms.uFade.value = 0; fx.uniforms.uGrain.value = 0; fx.uniforms.uVig.value = 0.35;
    bloom.strength = 0.5 + 0.15 * beat;
    ui.style.display = 'none';
  } else {
    updateWords(t);
    updateHud(t, cur.s.label);
  }
  composer.render();
};
// warm up every scene once so shaders compile before frame capture
for (const s of scenes) window.__render(s.t0 + 0.5);
window.__ready = true;
