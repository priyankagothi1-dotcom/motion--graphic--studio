/** Small offline renderer around three.js.
 *  Every output frame averages N sub-frames, each with its own shutter time, lens position and
 *  sub-pixel offset. That one loop gives true motion blur, depth of field and anti-aliasing. */
import * as THREE from 'three';

export type World = {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  /** t in seconds, local to the scene */
  update: (t: number) => void;
  /** focus distance + lens radius at time t */
  lens?: (t: number) => {focus: number; aperture: number};
  /** filmic: tone-map the 3D light. none: leave photographs untouched */
  tone?: 'filmic' | 'none';
  bloom?: number | ((t: number) => number);
  vignette?: number;
  /** sub-frame multiplier for very fast moves */
  boost?: (t: number) => number;
  /** master fade 0..1 */
  fade?: (t: number) => number;
};

const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const pass = (fs: string, u: Record<string, unknown>, add = false) =>
  new THREE.ShaderMaterial({
    vertexShader: VS, fragmentShader: 'varying vec2 v;' + fs, depthTest: false, depthWrite: false,
    uniforms: Object.fromEntries(Object.entries(u).map(([k, x]) => [k, {value: x}])),
    ...(add ? {blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true} : {}),
  });
const halton = (i: number, b: number) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

export class Engine {
  r: THREE.WebGLRenderer;
  private one: THREE.WebGLRenderTarget; private acc: THREE.WebGLRenderTarget; private mips: THREE.WebGLRenderTarget[] = [];
  private quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private qs = new THREE.Scene(); private qc = new THREE.Camera();
  private mAdd = pass('uniform sampler2D t;uniform float w;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(40.))*w,1.);}', {t: null, w: 1}, true);
  private mDown = pass(`uniform sampler2D t;uniform vec2 px;uniform float th;void main(){vec3 c=vec3(0.);float s=0.;
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){float w=(2.-abs(float(x)))*(2.-abs(float(y)));c+=w*texture2D(t,v+vec2(x,y)*px).rgb;s+=w;}
    c/=s;float l=max(c.r,max(c.g,c.b));c*=th>0.?smoothstep(th,th*2.2,l):1.;gl_FragColor=vec4(c,1.);}`, {t: null, px: new THREE.Vector2(), th: 0});
  private mUp = pass(`uniform sampler2D t;uniform vec2 px;uniform float w;void main(){vec3 c=vec3(0.);float s=0.;
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){float k=(2.-abs(float(x)))*(2.-abs(float(y)));c+=k*texture2D(t,v+vec2(x,y)*px*1.2).rgb;s+=k;}
    gl_FragColor=vec4(c/s*w,1.);}`, {t: null, px: new THREE.Vector2(), w: 1}, true);
  private mOut = pass(`uniform sampler2D t,b;uniform float bl,vg,fd,film,seed;
    float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    vec3 f(vec3 x){x*=.82;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
    vec3 s(vec3 c){return mix(12.92*c,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));}
    void main(){vec3 c=texture2D(t,v).rgb+texture2D(b,v).rgb*bl;c=mix(clamp(c,0.,1.),f(c),film);
    vec2 d=(v-.5)*vec2(.95,1.05);c*=1.-vg*smoothstep(.16,.62,length(d));c*=fd;c=s(c);
    float n=h(gl_FragCoord.xy+seed*17.3)+h(gl_FragCoord.yx*1.37+seed*9.1)-1.;c+=n*(1.6/255.+.012*sqrt(max(c.g,0.))*(1.-c.g));
    gl_FragColor=vec4(c,1.);}`, {t: null, b: null, bl: 0, vg: 0, fd: 1, film: 1, seed: 0});

  constructor(canvas: HTMLCanvasElement, public w: number, public h: number) {
    this.r = new THREE.WebGLRenderer({canvas, antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
    this.r.setPixelRatio(1); this.r.setSize(w, h, false); this.r.localClippingEnabled = true;
    this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.toneMapping = THREE.NoToneMapping;
    const o = {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false};
    this.one = new THREE.WebGLRenderTarget(w, h, {...o, depthBuffer: true});
    this.acc = new THREE.WebGLRenderTarget(w, h, {...o, type: THREE.FloatType, depthBuffer: false});
    const k = h / 1920; // bloom radius stays the same at every resolution
    for (let i = 0; i < 6; i++) this.mips.push(new THREE.WebGLRenderTarget(Math.max(4, Math.round((w / k) / 2 ** (i + 1))), Math.max(4, Math.round(1920 / 2 ** (i + 1))), {...o, depthBuffer: false}));
    this.quad.frustumCulled = false; this.qs.add(this.quad);
  }
  private blit(m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) { this.quad.material = m; this.r.setRenderTarget(to); this.r.render(this.qs, this.qc); }

  render(world: World, t: number, fps: number, samples: number, shutter = 0.5) {
    const {r, w, h} = this; const cam = world.camera;
    samples = Math.round(samples * (world.boost?.(t) ?? 1)); r.autoClear = false; r.setClearColor(0, 1); r.setRenderTarget(this.acc); r.clear();
    const fwd = new THREE.Vector3(), right = new THREE.Vector3(), up = new THREE.Vector3(), base = new THREE.Vector3(), q = new THREE.Quaternion(), tgt = new THREE.Vector3();
    for (let i = 0; i < samples; i++) {
      const ts = t + ((i + 0.5) / samples - 0.5) * shutter / fps;
      world.update(ts); 
      const P = cam.projectionMatrix.clone(), Pi = cam.projectionMatrixInverse.clone();
      const L = world.lens?.(ts);
      base.copy(cam.position); q.copy(cam.quaternion);
      if (L && L.aperture > 0) {
        const a = i * 2.39996, rad = Math.sqrt((i + 0.5) / samples) * L.aperture;
        cam.updateMatrixWorld(); cam.matrixWorld.extractBasis(right, up, fwd); fwd.negate();
        tgt.copy(base).addScaledVector(fwd, L.focus);
        cam.position.addScaledVector(right, Math.cos(a) * rad).addScaledVector(up, Math.sin(a) * rad);
        cam.up.copy(up); cam.lookAt(tgt);
      }
      cam.projectionMatrix.elements[8] += (halton(i + 1, 2) - 0.5) * 2.2 / w; cam.projectionMatrix.elements[9] += (halton(i + 1, 3) - 0.5) * 2.2 / h;
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      r.setRenderTarget(this.one); r.clear(); r.render(world.scene, cam);
      cam.position.copy(base); cam.quaternion.copy(q); cam.up.set(0, 1, 0); cam.projectionMatrix.copy(P); cam.projectionMatrixInverse.copy(Pi);
      this.mAdd.uniforms.t.value = this.one.texture; this.mAdd.uniforms.w.value = 1 / samples; this.blit(this.mAdd, this.acc);
    }
    const B = typeof world.bloom === 'function' ? world.bloom(t) : world.bloom ?? 0.5;
    let src = this.acc; const film = world.tone !== 'none';
    for (let i = 0; i < 6; i++) { this.mDown.uniforms.t.value = src.texture; this.mDown.uniforms.px.value.set(1 / src.width, 1 / src.height).multiplyScalar(i ? 1 : h / 1920); this.mDown.uniforms.th.value = i ? 0 : (film ? 0.55 : 0.8); this.blit(this.mDown, this.mips[i]); src = this.mips[i]; }
    for (let i = 5; i > 0; i--) { this.mUp.uniforms.t.value = this.mips[i].texture; this.mUp.uniforms.px.value.set(1 / this.mips[i].width, 1 / this.mips[i].height); this.mUp.uniforms.w.value = 0.85; this.blit(this.mUp, this.mips[i - 1]); }
    const o = this.mOut.uniforms; o.t.value = this.acc.texture; o.b.value = this.mips[0].texture; o.bl.value = B * 0.28; o.vg.value = world.vignette ?? 0; o.fd.value = world.fade?.(t) ?? 1; o.film.value = film ? 1 : 0; o.seed.value = Math.round(t * fps) % 97;
    this.blit(this.mOut, null); r.getContext().finish();
  }
  dispose() { [this.one, this.acc, ...this.mips].forEach((x) => x.dispose()); this.r.dispose(); this.r.forceContextLoss(); }
}
