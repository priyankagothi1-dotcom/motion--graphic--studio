import {Easing, interpolate} from 'remotion';
export const C = {olive: '#626744', deep: '#323F25', oat: '#F1E8D8', coffee: '#634638', ivory: '#FAF6EF', cream: '#FCEFD2'};
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
/** eased 0..1 ramp between two times (seconds), at 30fps */
export const ramp = (frame: number, a: number, b: number, e = out) =>
  interpolate(frame, [a * 30, b * 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
