import {AbsoluteFill, Img, OffthreadVideo, staticFile} from 'remotion';
import {C} from './theme';
import {Grain} from './Launch';
export const Cover = () => (
  <AbsoluteFill style={{background: C.deep}}>
    <OffthreadVideo muted src={staticFile('shots/R2.mp4')} trimBefore={4} style={{position: 'absolute', top: -90, width: 1080, height: 1920, scale: '1.12', transformOrigin: '50% 82%'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(36,44,26,.94) 0%, rgba(36,44,26,.84) 36%, rgba(36,44,26,.25) 58%, rgba(0,0,0,0) 68%, rgba(20,22,16,.0) 84%, rgba(20,22,16,1) 97%)'}} />
    <Img src={staticFile('logo_leaf.png')} style={{position: 'absolute', top: 300, left: 495, width: 90}} />
    <div style={{position: 'absolute', top: 470, width: '100%', textAlign: 'center', color: C.ivory, fontFamily: 'Cormorant', fontWeight: 500, fontSize: 158, lineHeight: 0.94, letterSpacing: '-0.02em'}}>
      It took us<br /><span style={{fontStyle: 'italic', color: C.cream}}>five tries.</span>
    </div>
    <Img src={staticFile('logo_word.png')} style={{position: 'absolute', top: 845, left: 360, width: 360}} />
    <Grain />
  </AbsoluteFill>
);
