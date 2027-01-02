import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C} from './theme';
import {Grain} from './Launch';

// All text sits between y=240 and y=1680, the part Instagram keeps in the 3:4 profile grid.
export const Cover = () => (
  <AbsoluteFill style={{background: C.deep}}>
    <Img src={staticFile('cover_jar.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(36,44,26,.96) 0%, rgba(36,44,26,.92) 40%, rgba(36,44,26,.7) 53%, rgba(36,44,26,.12) 64%, rgba(36,44,26,0) 70%, rgba(20,22,16,0) 86%, rgba(20,22,16,.6) 100%)'}} />
    <Img src={staticFile('logo_word.png')} style={{position: 'absolute', top: 300, left: 330, width: 420}} />
    <div style={{position: 'absolute', top: 430, width: '100%', textAlign: 'center', color: C.ivory, fontFamily: 'Cormorant', fontWeight: 500, lineHeight: 0.92, letterSpacing: '-0.02em'}}>
      <div style={{fontSize: 124}}>We’re open for</div>
      <div style={{fontSize: 208, fontStyle: 'italic', color: C.cream}}>pre-orders.</div>
    </div>
    <div style={{position: 'absolute', top: 800, width: '100%', textAlign: 'center', color: C.ivory, fontFamily: 'Manrope', fontWeight: 500, fontSize: 36}}>Waterless Whipped Body Lotion</div>
    <div style={{position: 'absolute', top: 905, width: '100%', display: 'flex', justifyContent: 'center'}}>
      <div style={{background: C.cream, color: '#2A3320', borderRadius: 80, padding: '24px 58px 30px', fontFamily: 'Manrope', fontWeight: 700, fontSize: 50, letterSpacing: '-0.01em', whiteSpace: 'nowrap'}}>
        DM <span style={{fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 500, fontSize: 76, lineHeight: 0.8, marginRight: 12}}>“pure”</span> to pre-order
      </div>
    </div>
    <Grain />
  </AbsoluteFill>
);
