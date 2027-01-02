/** Scene 07: one orbit that never closes. */
import * as THREE from 'three';
import type {BuildWorld} from './Stage';
import {C, dust, ease, headline, lin, loadFont, metal, mix, ring, studio} from './kit';

export const endingWorld = (title: string, still = false): BuildWorld => async (r, aspect) => {
  const font = await loadFont(); const scene = new THREE.Scene(); scene.background = new THREE.Color(0.0014, 0.0014, 0.0016); scene.environment = studio(r); const camera = new THREE.PerspectiveCamera(36, aspect, 0.05, 100);
  const body = metal({roughness: 0.3}); const g = new THREE.Group(); g.position.y = 0.25; scene.add(g); const ARC = Math.PI * 1.78;
  const a = ring({r: 1.62, w: 0.016, d: 0.04, arc: ARC, mat: body, ticks: 150, track: true, dot: 0.042, trail: 1.5}); const b = ring({r: 1.84, tube: 0.005, arc: ARC * 0.94, mat: body}); g.add(a, b);
  const t3 = headline(font, title, {width: 2.62, mat: [metal({color: '#e0e2e5', roughness: 0.36, envMapIntensity: 1.6}), metal({color: '#85878b', roughness: 0.26, brush: 0.3})], depth: 0.26, bevel: 0.016, track: 0.022}); t3.position.set(-1.31, -t3.size * 0.43, 0); g.add(t3);
  const dd = dust(380, [6, 9, 9], 44, 0.02); scene.add(dd); const key = new THREE.DirectionalLight('#fff', 2); key.position.set(-3, 5, 6); scene.add(key); void still;
  return {scene, camera, bloom: 0.6, vignette: 0.55, lens: () => ({focus: camera.position.z, aperture: 0.03}), fade: (t) => 1 - ease.sine(lin(t, 4.35, 4.92)),
    update: (t) => {
      camera.position.set(mix(0.5, -0.3, lin(t, 0, 5)), mix(-0.35, 0.1, lin(t, 0, 5)), mix(10.9, 9.9, ease.sine(lin(t, 0, 5)))); camera.lookAt(0, 0.05, 0); dd.material.uniforms.t.value = t;
      const k = ease.io(lin(t, 0.1, 2.3)); a.reveal(k); b.reveal(ease.io(lin(t, 0.5, 2.8))); a.spin(ARC * k * 0.985 + 0.03 * Math.max(0, t - 2.3)); a.rotation.z = b.rotation.z = Math.PI * 0.62; b.rotation.z += 0.1 * t;
      g.rotation.set(mix(-1.15, -0.16, ease.io(lin(t, 0.9, 2.35))), mix(0.35, 0.12, lin(t, 0, 4)), 0); t3.rotation.set(-g.rotation.x * 0.0, 0, 0);
      t3.visible = t > 2.0; scene.environmentRotation.set(0, mix(-1.3, 0.5, ease.out3(lin(t, 1.6, 4))), 0); key.intensity = 4.2 * ease.sine(lin(t, 2.0, 2.8));
      t3.letters.forEach((m, i) => { const q = ease.out(lin(t, 2.0 + i * 0.04, 2.95 + i * 0.04)); m.position.z = (1 - q) * -2.2; m.rotation.y = (1 - q) * -0.8; (m as THREE.Object3D).visible = q > 0.02; }); void C;
    }};
};
