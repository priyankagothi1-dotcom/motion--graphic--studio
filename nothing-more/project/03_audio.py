"""Original score + sound design. Piano: Salamander Grand (CC-BY, A. Holm). Strings/harp: FluidR3 GM (MIT).
Ambience + dialogue: the family's own location sound. Everything else is synthesised here."""
import os,sys,subprocess,numpy as np,mido
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from timeline import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=48000; N=int((DUR+4)*SR); rng=np.random.default_rng(7)
B=BEAT; BAR=4*B
N2={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def m(n): return N2[n[:-1]]+12*(int(n[-1])+1)
def load(p,ch=2,sr=SR): 
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch)
def bq(x,f,t,o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
# ---------- piano sampler
ZN=['A0','C1','D#1','F#1','A1','C2','D#2','F#2','A2','C3','D#3','F#3','A3','C4','D#4','F#4','A4','C5','D#5','F#5','A5','C6','D#6','F#6','A6','C7']
ZM=np.array([m(z) for z in ZN]); _c={}
def smp(z,v):
    if (z,v) not in _c: _c[z,v]=load(f'{ROOT}/cache/v{v}/package/audio/{z}v{v}.ogg')
    return _c[z,v]
pno=np.zeros((N,2),np.float32)
def note(t,n,vel,dur):
    """vel 0..1; picks a real velocity layer, resamples to pitch, releases with a soft damper."""
    k=m(n) if isinstance(n,str) else n; i=int(np.argmin(abs(ZM-k))); v=3 if vel<.38 else 5 if vel<.55 else 7 if vel<.75 else 9
    s=smp(ZN[i],v); r=2**((k-ZM[i])/12); L=int(min((dur+1.2)*SR,len(s)/r-2)); x=np.arange(L)*r; j=x.astype(int); f=(x-j)[:,None]
    y=s[j]*(1-f)+s[j+1]*f; e=np.ones(L); d=int(dur*SR)
    if d<L: e[d:]=np.exp(-np.arange(L-d)/(SR*.22))
    a=int((t+rng.normal(0,.007))*SR); a=max(a,0); b=min(N,a+L); pno[a:b]+=(y*e[:,None])[:b-a]*(0.45+vel)
# chords per bar: (left-hand pattern in 8ths)
bars=[
 (['D2','A2','F#3','A3','E4',None,'A3',None],.34),
 (['C#2','A2','E3','A3','E4',None,'A3',None],.36),
 (['B1','F#2','D3','F#3','C#4','F#3','D3',None],.40),
 (['G1','D2','B2','F#3','A3','F#3','D3',None],.40),
 (['B1','F#2','D3','E3','F#3',None,'D3',None],.33),
 (['E2','B2','G3','B3','D4',None,'B3',None],.33),
 (['G1','D2','B2','D3','A3',None,None,None],.36),
 (['D2','A2','F#3','A3','D4','A3','F#3','A3'],.44),
 (['C#2','A2','E3','A3','C#4','A3','E3','A3'],.47),
 (['G1','D2','G2','B3','A1','E2','A2','C#4'],.52),
 (['D2','A2','D3','F#3','A3','F#3','D3','A2'],.68),
 (['B1','F#2','D3','F#3','G1','D2','B2','D3'],.60),
 (['G1','D2','B2',None,'A1','E2','A2',None],.42),
 (['D2','A2','F#3','A3','D4',None,'E4',None],.34)]
for b,(p,v) in enumerate(bars):
    for i,n in enumerate(p):
        if n and not (b==12 and False): note(b*BAR+i*B/2, n, v*(1 if i==0 else .84)+(.03 if i==4 else 0), BAR-i*B/2+.15)
# "her" theme: F#-E-D-A, a falling child's-call answered upward
mel=[(1,'F#5',.42,1.5),(2.5,'E5',.36,.5),(3,'D5',.40,2),
 (5,'E5',.42,1),(6,'A4',.38,2),
 (8,'F#5',.48,1.5),(9.5,'E5',.42,.5),(10,'D5',.46,1),(11,'F#5',.48,1),(12,'A5',.54,2),(14,'F#5',.44,1),(15,'E5',.42,1),
 (16,'D5',.38,3),(19.5,'C#5',.32,.5),(20,'B4',.36,3),(23,'D5',.36,1),(24,'A4',.38,3),(27,'B4',.36,.5),(27.5,'C#5',.40,.5),
 (28,'D5',.48,1),(29,'F#5',.50,1),(30,'A5',.52,2),(32,'E5',.50,1),(33,'A5',.54,1),(34,'B5',.56,1.5),(35.5,'A5',.52,.5),
 (36,'G5',.56,1),(37,'A5',.60,1),(38,'B5',.64,1),(39,'C#6',.68,1),
 (40,'D6',.80,1),(40,'F#5',.72,2),(41,'C#6',.70,1),(42,'A5',.72,2),(44,'F#5',.62,1),(44,'D5',.5,1),(45,'A5',.62,1),(46,'B5',.46,2),(48,'A5',.36,1),
 (49,'F#5',.44,1.5),(50.5,'E5',.38,.5),(51,'D5',.42,1),(52,'A4',.40,1.5),(53.5,'E5',.32,.5),(54,'D5',.36,2)]
for b,n,v,d in mel: note(b*B,n,v,d*B+.5)
pno=bq(pno,5200,'low',1); pno=bq(pno,45,'high')      # felted tone
# ---------- strings / harp through fluidsynth
mid=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=int(B*1e6)))
ev=[]
for ch,pr in ((0,49),(1,42),(2,46),(3,48)): ev.append((0,mido.Message('program_change',channel=ch,program=pr)))
def st(ch,b,n,d,v=70): ev.extend([(b,mido.Message('note_on',channel=ch,note=m(n),velocity=v)),(b+d,mido.Message('note_off',channel=ch,note=m(n),velocity=0))])
def cc(ch,pts):
    for (b0,v0),(b1,v1) in zip(pts,pts[1:]):
        for k in np.linspace(0,1,max(2,int((b1-b0)*8)),endpoint=False): ev.append((b0+k*(b1-b0),mido.Message('control_change',channel=ch,control=11,value=int(v0+k*(v1-v0)))))
pads=[(8,['D4','F#4'],4),(12,['B3','F#4'],4),(16,['B3','D4','F#4'],4),(20,['B3','E4','G4'],4),(24,['B3','D4','G4'],4),(28,['A3','D4','F#4'],4),(32,['A3','C#4','E4'],4),
 (36,['B3','D4','G4'],2),(38,['C#4','E4','A4'],2),(40,['D4','F#4','A4','D5'],4),(44,['D4','F#4','B4'],2),(46,['D4','G4','B4'],3),(49,['C#4','E4','A4'],3),(52,['D4','F#4','A4'],6)]
for b,ns,d in pads:
    for n in ns: st(0,b,n,d+.12)
    if b>=36:
        for n in ns[-2:]: st(3,b,n,d+.1,60)
for b,n,d in [(16,'B2',4),(20,'E3',4),(24,'G2',4),(28,'D3',4),(32,'C#3',4),(36,'G2',2),(38,'A2',2),(40,'D3',2),(42,'F#3',2),(44,'B2',2),(46,'G2',3),(49,'A2',3),(52,'D3',6)]: st(1,b,n,d+.05,72)
cc(0,[(0,0),(8,18),(12,42),(16,40),(24,48),(28,62),(36,78),(40,122),(43,112),(46,62),(49,58),(53,42),(56.5,0),(58,0)]); cc(3,[(0,0),(36,40),(40,118),(44,100),(47,45),(58,0)]); cc(1,[(0,0),(16,45),(28,66),(36,84),(40,118),(46,64),(52,52),(57,0)])
for b,ns in [(27.5,['A4','D5','F#5','A5']),(39.25,['D4','F#4','A4','D5','F#5','A5'])]:
    for i,n in enumerate(ns): st(2,b+i*.125,n,3,62)
t=0
for b,e in sorted(ev,key=lambda x:x[0]): k=int(b*480); e.time=k-t; t=k; tr.append(e)
mid.save(ROOT+'/audio/score_strings.mid')
subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-R','0','-C','0','-r',str(SR),'-F',ROOT+'/cache/str.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',ROOT+'/audio/score_strings.mid'],stdout=subprocess.DEVNULL)
s=load(ROOT+'/cache/str.wav')[:N]; strg=np.zeros((N,2),np.float32); strg[:len(s)]=s; strg=bq(bq(strg,4200,'low',1),90,'high')
# ---------- hall reverb (decorrelated, darkening tail)
L=int(3.4*SR); tt=np.arange(L)/SR; ir=rng.normal(0,1,(L,2))*np.exp(-tt/.62)[:,None]; ir=.55*bq(ir,2600,'low')+.45*bq(ir,1100,'low')*np.exp(-tt/1.5)[:,None]; ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in (0,1)],1)
nz=lambda x:x/np.abs(x).max()
pno=nz(pno); strg=nz(strg)
music=pno*.62+rev(pno)*.20+strg*.34+rev(strg)*.20
# ---------- natural world
def env(pts,n=N): p=np.array(pts); return np.interp(np.arange(n)/SR,p[:,0],p[:,1])[:,None]
def loc(c,a,b): 
    x=load(f'{ROOT}/raw/{c}.mp4')[int(a*SR):int(b*SR)]; return bq(bq(x,320,'high',4),9000,'low')
amb=np.zeros((N,2),np.float32); pos=0; src=[loc('IMG_7785',0,2.85),loc('IMG_7783',.6,6),loc('IMG_7787',2.6,6.85)]; k=0; xf=int(.5*SR)
while pos<N-1:      # crossfaded bed of the real garden
    x=src[k%3].copy(); x*=.02/np.sqrt((x**2).mean()); w=np.ones(len(x)); w[:xf]=np.sin(np.linspace(0,np.pi/2,xf)); w[-xf:]=np.cos(np.linspace(0,np.pi/2,xf)); e=min(N,pos+len(x)); amb[pos:e]+=(x*w[:,None])[:e-pos]; pos+=len(x)-xf; k+=1
def put(buf,x,t,g=1,pan=0): a=int(t*SR); e=min(N,a+len(x)); x=x if x.ndim==2 else np.stack([x*(1-max(pan,0)),x*(1+min(pan,0))],1); buf[a:e]+=x[:e-a]*g
birds=np.zeros((N,2),np.float32)
def chirp(f0,f1,d,wob=0):
    n=int(d*SR); u=np.linspace(0,1,n); f=f0+(f1-f0)*u+wob*np.sin(2*np.pi*u*3); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.12*np.sin(2*ph))*np.sin(np.pi*u)**1.4
def phrase(t,base,g,pan):
    for i in range(rng.integers(2,5)): put(birds,chirp(base*rng.uniform(.95,1.1),base*rng.uniform(.8,1.25),rng.uniform(.05,.13),rng.uniform(0,250)),t,g*rng.uniform(.6,1),pan); t+=rng.uniform(.10,.2)
for t,b,g,p in [(.35,3900,.5,-.6),(1.7,3100,.35,.7),(3.6,4300,.4,.3),(6.1,3500,.3,-.7),(8.6,4100,.35,.5),(11.2,3300,.3,-.4),(14.5,4000,.22,.6),(18.8,3600,.2,-.6),(20.7,4200,.34,.5),(22.0,3200,.3,-.5),(29.6,4000,.25,.6),(35.4,3700,.2,-.6),(41.3,3900,.3,.5),(43.0,3300,.22,-.5)]: phrase(t,b,g,p)
birds=.35*birds+rev(birds)*.9
fx=np.zeros((N,2),np.float32)
def rustle(d,peak=.4,lo=1400,hi=7500):
    n=int(d*SR); u=np.linspace(0,1,n); g=np.interp(np.arange(n),np.linspace(0,n,int(d*55)),rng.gamma(1.1,1,int(d*55))); x=rng.normal(0,1,(n,2))*g[:,None]; e=np.where(u<peak,(u/peak)**2,((1-u)/(1-peak))**1.6); return bq(bq(x,lo,'high'),hi,'low')*e[:,None]*.1
def air(d,peak=.6,f=700): n=int(d*SR); u=np.linspace(0,1,n); e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**2); return bq(bq(rng.normal(0,1,(n,2)),f*1.6,'low'),f*.35,'high')*e[:,None]*.2
put(fx,rustle(2.4,.35),.05,.75); put(fx,rustle(1.3,.5),4.3,.3); put(fx,rustle(1.5,.45),21.85,1.0); put(fx,air(1.5,.5,500),21.85,.45)
put(fx,air(1.9,.75,420),27.5,.55); put(fx,air(2.6,.97,900),29.75,.42); put(fx,rustle(1.6,.4),31.7,.45); put(fx,rustle(1.2),39.2,.3)
n=int(1.25*SR); z=bq(rng.normal(0,1,(n,2))*np.interp(np.arange(n),np.linspace(0,n,70),rng.gamma(.5,1,70))[:,None],2600,'high'); put(fx,z*np.hanning(n)[:,None]*.05,22.5,.35)   # soft melt sizzle
u=np.arange(int(1.2*SR))/SR; w=sum(np.sin(2*np.pi*(f0*u+30*np.sin(2*np.pi*r_*u)/r_/6))*a_ for f0,r_,a_ in ((520,7,.5),(760,9,.35),(1040,11,.2))); put(fx,bq(w[:,None].repeat(2,1),1600,'low')*np.hanning(len(u))[:,None]*.05,23.78,.30)   # oil pour
put(fx,rustle(1.1,.35,2200,8000),25.0,.30)   # herbs brushed
n=int(2.2*SR); u=np.arange(n)/SR; put(fx,np.sin(2*np.pi*(36.7+14*np.exp(-u*9))*u)*np.exp(-u/.55)*np.minimum(u/.02,1),32.2,.20)  # felt low bloom
# ---------- the real voices: "How does it feel?" - "Soft."
x=load(ROOT+'/raw/IMG_7796.mp4')[int(2.80*SR):int(5.05*SR)]; x=bq(bq(x,130,'high',4),9500,'low'); u=2.80+np.arange(len(x))/SR
g=np.interp(u,[2.8,2.86,4.36,4.44,4.95,5.05],[0,.50,.50,1.9,1.9,0]); x=x*g[:,None]; x=np.tanh(x*1.5)/1.5; dia=np.zeros((N,2),np.float32); DT=37.20; put(dia,x,DT,.62); dia=dia+rev(dia)*.10
laugh=np.zeros((N,2),np.float32); y=loc('IMG_7787',.05,2.55); y*=env([(0,0),(.3,1),(2,1),(2.5,0)],len(y)); put(laugh,y,4.85,1); laugh*= .16/max(np.abs(laugh).max(),1e-6)
amb*=env([(0,0),(.25,1),(4.5,1),(12,.7),(20,.6),(22.3,.9),(23,.22),(28.5,.22),(30,.5),(37,.4),(39.4,.55),(43.6,.4),(44.45,0),(99,0)])
duck=env([(0,1),(37.0,1),(37.25,.42),(39.1,.42),(39.6,1),(99,1)])
end=env([(0,0),(.02,1),(43.0,1),(44.45,0),(99,0)])
vo=ROOT+'/audio/voiceover.wav'; VO=None
if os.path.exists(vo):      # founder VO: drop a 44.5 s file here and re-run; music ducks automatically
    v=load(vo)[:N]; VO=np.zeros((N,2),np.float32); VO[:len(v)]=v; VO*=.5/np.abs(VO).max(); e=sosfiltfilt(butter(1,2.2,fs=SR,output='sos'),np.abs(VO).max(1)); duck=duck*(1-.55*np.clip(e/.05,0,1))[:,None]
mus=nz(music)*.80
full=mus*duck*.9+amb*.55+birds*.045+fx*.55+dia+laugh+(VO if VO is not None else 0)
def out(name,x):
    x=(x*end)[:int(DUR*SR)]; wavfile.write(f'{ROOT}/cache/{name}.wav',SR,(x/max(1,np.abs(x).max()/.98)).astype(np.float32))
    a=f'{ROOT}/cache/{name}.wav'; q=subprocess.run(['ffmpeg','-hide_banner','-i',a,'-af','loudnorm=I=-15:TP=-1.5:LRA=14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; import json; j=json.loads(q[q.rindex('{'):])
    g=min(-15-float(j['input_i']),30); subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-af',f'volume={g}dB,alimiter=limit=0.80:level=false:attack=8:release=120','-ar',str(SR),'-c:a','pcm_s24le',f'{ROOT}/audio/{name}.wav']); print(name,j['input_i'],j['input_lra'],'gain',round(g,1))
out('mix_full',full); out('mix_music_only',mus)
for n_,b_ in (('stem_piano_strings',mus),('stem_nature_fx',amb*.55+birds*.045+fx*.55),('stem_dialogue',dia)): wavfile.write(f'{ROOT}/audio/{n_}.wav',SR,(np.clip(b_*end,-1,1)[:int(DUR*SR)]*32767).astype(np.int16))
