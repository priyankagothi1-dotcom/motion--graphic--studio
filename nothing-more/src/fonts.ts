import {continueRender, delayRender, staticFile} from 'remotion';
const h = delayRender('fonts');
const f = (n: string, file: string, d: FontFaceDescriptors = {}) =>
  new FontFace(n, `url(${staticFile('fonts/' + file)}) format('woff2')`, d).load().then((x) => document.fonts.add(x));
Promise.all([
  f('Cormorant', 'Cormorant.woff2', {weight: '300 700'}),
  f('Cormorant', 'CormorantItalic.woff2', {weight: '500', style: 'italic'}),
  f('Manrope', 'Manrope.woff2', {weight: '200 800'}),
  f('Caveat', 'Caveat.woff2', {weight: '400 700'}),
]).then(() => continueRender(h));
