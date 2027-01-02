"""Original score + sound design, synthesised from nothing (no samples, so royalty-free). Writes public/audio/music.wav and sfx.wav.
Event times are frame numbers from src/chapter.ts and the scene files. 120 BPM grid."""
import numpy as np, os
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; D=35.0; N=int(SR*D); R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); rng=np.random.default_rng(27); F=lambda f:f/30
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
T=lambda d:np.arange(int(d*SR))/SR
def put(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i>=len(b): return
    x=x[:len(b)-i]; x=x if x.ndim==2 else np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    b[i:i+len(x)]+=x*g
def noise(d): return rng.normal(0,.3,int(d*SR))
def swell(x,a,p=2): n=len(x);k=int(a*SR); e=np.ones(n); e[:k]=np.linspace(0,1,k)**p; return x*e
def decay(x,tau,att=.002): t=np.arange(len(x))/SR; return x*np.exp(-t/tau)*np.minimum(1,t/att)
def verb(x,tau=1.9,pre=.02,lo=180,hi=5200):
    d=tau*3.2; ir=np.stack([noise(d),noise(d)],1)*np.exp(-T(d)/tau*1.15)[:,None]; ir=filt(ir,lo,hi); ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1); return np.roll(w,int(pre*SR),0)
hz=lambda m:440*2**((m-69)/12)
def env(pts): p=np.array(pts,float); return np.interp(np.arange(N)/SR,p[:,0],p[:,1])[:,None]
# ------------------------------------------------------------------ music
dry,wet=np.zeros((N,2)),np.zeros((N,2)); t=T(D)
drone=np.sin(2*np.pi*36.71*t)*.5+np.sin(2*np.pi*73.42*t+.4*np.sin(t*.7))*.28+np.sin(2*np.pi*110*t)*.07*(1+np.sin(t*.9)); dry+=np.stack([drone,drone],1)*env([(0,0),(2.5,.16),(4.2,.26),(8,.15),(12,.22),(19,.24),(25.5,.24),(26.4,.05),(30,.10),(33.5,.14),(34.9,0)])
def pad(ms,a,b,g,br=900):
    d=b-a+1.6; x=np.zeros((int(d*SR),2)); tt=T(d)
    for m in ms:
        for k,dt in enumerate((-.07,-.02,.03,.08)):
            f=hz(m+dt); s=sum(np.sin(2*np.pi*f*h*tt+rng.uniform(0,6.28))/h**1.25 for h in range(1,9)); p=(-.7,.35,-.35,.7)[k]; x+=np.stack([s*(1-p)/2,s*(1+p)/2],1)
    lo,hi=filt(x,110,br*.55),filt(x,110,br*1.9); m=(.5-.5*np.cos(2*np.pi*tt/max(4,d)))[:,None]; x=lo*(1-m)+hi*m; e=np.minimum(1,tt/1.5)**1.4*np.minimum(1,np.maximum(0,(d-tt)/1.6))**1.3; put(wet,x*e[:,None]/len(ms),a,g); put(dry,x*e[:,None]/len(ms),a,g*.35)
for c in [((50,57,62,65),.3,4.2,.10,600),((38,50,57,64,65),4.1,8,.15,1000),((46,53,58,62,69),8,12,.13,900),((50,57,62,65,69),12,14,.13,1100),((53,57,60,65,72),14,15.5,.13,1200),((48,55,60,64,67),15.5,17.5,.14,1300),((43,55,58,62,70),17.5,19,.15,1400),((46,53,58,62,65,74),19,21.5,.16,1500),((48,55,60,64,67,76),21.5,23.5,.17,1700),((50,57,62,65,69,76),23.5,26,.16,1500),((53,60,64,69),26,30,.10,1000),((43,50,57,60,62),30,32,.11,800),((45,52,57,62,64),32,34.2,.12,900)]: pad(*c)
def felt(m,at,g,pan=0):
    f=hz(m); tt=T(3.6); s=sum(np.sin(2*np.pi*f*h*(1+.00035*h*h)*tt)*np.exp(-tt*(.75+.55*h))/h**1.5 for h in range(1,8)); s=s*np.minimum(1,tt/.006)+filt(noise(3.6),300,1500)*np.exp(-tt/.02)*.12; put(dry,s,at,g*.6,pan); put(wet,s,at,g*.9,pan)
for m,a,g in [(74,.67,.10),(69,1.5,.07),(77,2.5,.09),(76,3.25,.06),(62,8.6,.08),(69,9.25,.07),(74,10.5,.08),(72,26.3,.13),(69,27,.10),(77,27.75,.11),(76,28.6,.12),(69,29.25,.08),(67,29.7,.07),(74,30.5,.09),(69,31.25,.07),(76,32.1,.10),(74,33.2,.08),(70,33.85,.085)]: felt(m,a,g,rng.uniform(-.35,.35))   # last note leaves the phrase open
def heart(at,g):
    for o,k in((0,1),(.235,.62)): tt=T(.5); put(dry,decay(np.sin(2*np.pi*(44*tt+26*.035*(1-np.exp(-tt/.035)))),.13,.004),at+o,g*k)
for b in np.arange(4.5,8,1): heart(b,.30)
for b in np.arange(9,12,1): heart(b,.24)
for b in np.arange(12,19,.5): heart(b,.36) if b%1==0 else None
for b in np.arange(19,26,1): heart(b,.38)
for b in (30,31.2,32.5,33.9): heart(b,.25)
def tom(at,f,g,pan): tt=T(.7); x=decay(np.sin(2*np.pi*(f*tt+f*.5*.05*(1-np.exp(-tt/.05)))),.17); put(dry,x,at,g,pan); put(wet,x,at,g*.5,pan)
def tickm(at,g,pan): x=filt(decay(noise(.08),.012),3500,11000); put(dry,x,at,g,pan); put(wet,x,at,g*.4,pan)
for i,b in enumerate(np.arange(12,19,.25)):
    tickm(b,(.16,.06,.10,.06)[i%4],.35*(-1)**i)
    if i%8 in(3,6): tom(b,(92,73)[i%8==6],.17,-.25)
for i,b in enumerate(np.arange(19.5,25.5,.25)): tickm(b,(.10,.04)[i%2],.4*(-1)**i)
arp=[62,69,74,77,76,74,69,65]
for i,b in enumerate(np.arange(19,25.75,.25)):
    f=hz(arp[i%8]+(0 if b<21.5 else -2 if b<23.5 else 0)); tt=T(.9); s=decay(sum(np.sin(2*np.pi*f*h*tt)*np.exp(-tt*h*3)/h**1.3 for h in range(1,6)),.22,.004); g=.055*np.sin(np.pi*np.clip((b-18.6)/7.4,0,1)); put(wet,s,b,g*1.4,.5*np.sin(i)); put(dry,s,b,g*.6,.5*np.sin(i))
music=dry+verb(wet,2.3)*.85
voice=filt(music,900,3800,1); music-=voice*.34                    # leave a pocket for the voiceover
music*=env([(0,.85),(3.9,.85),(4.2,.9),(7.6,.8),(8.1,.5),(11.5,.62),(12,.85),(18.8,1),(19,.95),(21.7,1.2),(25.7,1.2),(26.3,.62),(29.8,.6),(30.2,.66),(34.0,.7),(34.95,0),(35,0)])
# ------------------------------------------------------------------ sound design
sd,sw=np.zeros((N,2)),np.zeros((N,2))
def add(x,at,g,pan=0,w=.5): put(sd,x,at,g,pan); put(sw,x,at,g*w,pan)
air=filt(np.stack([noise(D),noise(D)],1),120,700); sd+=air*env([(0,0),(1,.07),(3.6,.08),(4.3,.04),(8,.03),(12,.02),(19,.04),(26,.0),(30,.05),(34,.05),(34.9,0)])
room=filt(np.stack([noise(D),noise(D)],1),60,260)+.05*np.stack([np.sin(2*np.pi*100*t)]*2,1); sd+=room*env([(7.95,0),(8.05,.10),(11.9,.10),(12,0)])           # lift hum
out=filt(np.stack([noise(D),noise(D)],1),300,2600,1)*(1+.5*np.sin(2*np.pi*.23*t))[:,None]; sd+=out*env([(11.98,0),(12.05,.05),(18.8,.05),(19,0),(25.9,0),(27,.045),(29.4,.045),(30.1,0)])   # outdoor air
def metalhit(f,tau,bright=1): tt=T(tau*4); return sum(np.sin(2*np.pi*f*r*tt+rng.uniform(0,6))*np.exp(-tt/tau*(1+.45*i*bright))*a for i,(r,a) in enumerate([(1,1),(2.76,.6),(5.4,.35),(8.93,.2),(13.3,.1)]))*np.minimum(1,tt/.003)
def orbit(a,b,f,g,rate):
    d=b-a; tt=T(d); s=sum(np.sin(2*np.pi*f*r*(tt+.0012*np.sin(2*np.pi*rate*tt)))*q*(.55+.45*np.sin(2*np.pi*rate*tt+i)) for i,(r,q) in enumerate([(1,.5),(1.503,.35),(2.76,.22),(4.07,.12)])); s+=filt(noise(d),2500,7000)*.16*(.5+.5*np.sin(2*np.pi*rate*tt)); e=np.sin(np.pi*tt/d)**1.2; p=np.sin(2*np.pi*rate*tt); put(sd,np.stack([s*e*(1-p*.6),s*e*(1+p*.6)],1),a,g); put(sw,np.stack([s*e,s*e],1),a,g*.9)
orbit(.3,4.1,294,.022,.5); orbit(4.6,7.9,220,.026,.45); orbit(20.2,23.9,262,.022,.6); orbit(30.1,34.8,294,.02,.33)
def click(at,g=.1,f=2600,pan=0): x=filt(decay(noise(.05),.004),f*.6,f*2.4)+.35*decay(np.sin(2*np.pi*f*T(.05)),.006); add(x,at,g,pan,.25)
for i in range(10): click(F(20)+i/27,.05+.012*(i%3),3000,-.1)
for i in range(10): click(F(162)+i/27,.045,3000,.1)
for i in range(13): click(F(34+i*1.1),.03,1500,(i-6)/12)
def rise(a,b,g,lo=300,hi=3500):
    d=b-a; x=noise(d); k=8; o=np.zeros_like(x); e=np.linspace(0,1,len(x))
    for i in range(k): fc=lo*(hi/lo)**(i/(k-1)); o+=filt(x,fc*.7,fc*1.4)*np.exp(-((e*(k-1)-i)/1.1)**2)
    add(o*e**2.2,a,g,0,.6)
def boom(at,g,f=38): tt=T(2.6); x=np.sin(2*np.pi*(f*tt+f*1.4*.09*(1-np.exp(-tt/.09))))*np.exp(-tt/.62)*np.minimum(1,tt/.004)+filt(noise(2.6),None,240)*np.exp(-tt/.25)*.9; add(x,at,g,0,.45)
rise(2.7,4.0,.55); boom(4.1,.62); add(metalhit(98,1.1),4.25,.10,0,.9); add(metalhit(147,.8),4.5,.05,.3,.9); add(filt(noise(1.2),800,5000)*np.exp(-T(1.2)/.35)*np.minimum(1,T(1.2)/.12),3.55,.16,0,.8)
rise(6.9,7.95,.30,500,6000)
def lamp(at,d,g): tt=T(d); add((np.sign(np.sin(2*np.pi*100*tt))*.25+filt(noise(d),3000,9000)*.5)*np.exp(-tt/(d*.5)),at,g,0,.3)
lamp(7.97,.5,.10); click(7.97,.22,1900); lamp(8.3,.07,.16); click(8.37,.18,2200); boom(8.1,.22,46)
def thud(at,g,pan=0): tt=T(.5); add(np.sin(2*np.pi*62*tt)*np.exp(-tt/.07)+filt(noise(.5),200,1600)*np.exp(-tt/.02)*.5,at,g,pan,.4)
for i in range(5): thud(8.95+i*.05,.10,(i-2)/4)
for i in range(13): click(9.4+i*.024,.05,1300,(i-6)/9)
def shutter(at,g):
    for o,k,f in((0,1,2400),(.018,.5,4200),(.062,.8,1700),(.075,.4,3100)): x=filt(decay(noise(.09),.009),f*.5,f*2.6); add(x,at+o,g*k,0,.3)
    thud(at,g*.35)
shutter(10.0,.50); shutter(F(507),.46)
boom(12.0,.42,44)
for f,g in((405,.24),(420,.28),(465,.30),(525,.24),(545,.2)): thud(F(f),g); add(filt(noise(.35),500,3500)*np.exp(-T(.35)/.07),F(f),g*.35,0,.4)
def step(at,g,pan): tt=T(.2); x=filt(noise(.2),90,420)*np.exp(-tt/.03)*1.5+filt(noise(.2),900,3800)*np.exp(-np.maximum(0,tt-.012)/.035)*.3; add(x,at,g,pan,.12)
for i,a in enumerate(np.arange(12.16,15.45,.345)): step(a+rng.normal(0,.006),.17+.03*(i%2),(-.22,.22)[i%2])
for i,a in enumerate(np.arange(15.6,18.95,.345)): step(a+rng.normal(0,.006),.15+.03*(i%2),(-.22,.22)[i%2])
rise(18.3,19.0,.28,400,4000)
# the route draws: a rising filament, counter ticks slow down as 3.00 approaches
d=2.7; tt=T(d); k=.55*(.5-.5*np.cos(np.pi*tt/d))+.45*(1-(1-tt/d)**3); ph=2*np.pi*np.cumsum(110+330*k)/SR; add((np.sin(ph)*.5+np.sin(2*ph)*.2+filt(noise(d),2500,8000)*.12)*np.sin(np.pi*tt/d)**.6,19.05,.045,0,.9); last=-1
for i in range(0,len(k),60):
    q=int(k[i]*75)
    if q!=last: last=q; click(19.05+i/SR,.035+.02*(q%5==0),3300,.5*np.sin(q*.7))
rise(20.0,20.75,.22); boom(20.8,.34,42); add(metalhit(131,.9),21.75,.12,0,.9); thud(21.75,.34)
add(filt(noise(1.1),300,2600)*np.sin(np.pi*T(1.1)/1.1)**2,22.65,.26,-.1,.6)
for i in range(4): add(metalhit(880*(1,1.125,1.333,1.5)[i],.35,.6),23.1+.16*i,.022,(-.3,.3,-.5,.5)[i],1.2); click(23.55+.16*i,.10,2100,(-.3,.3,-.5,.5)[i])
for i in range(24): click(23.3+i*.045+.0009*i*i,.028,3500,.4*np.sin(i))
add(filt(noise(.9),150,1200)*np.linspace(0,1,int(.9*SR))**2,25.1,.22,0,.6); thud(26.02,.14)
boom(30.0,.30,36); add(metalhit(73.4,1.6,.6),32.15,.10,0,1.1); boom(32.1,.26,40)
for i in range(20): click(F(986+i/1.5),.03,3000,.1)
tt=T(3); add((np.sin(2*np.pi*hz(81)*tt)+.6*np.sin(2*np.pi*hz(82)*tt*1.0006))*np.sin(np.pi*tt/3)**2,31.95,.012,.2,1.2)   # a semitone that never resolves
sfx=sd+verb(sw,1.5)*.6; sfx*=env([(0,1),(34.2,1),(34.95,0),(35,0)])
def lim(x,c=.84): e=np.abs(x).max(1); k=int(.005*SR); from_=np.maximum.reduce([np.roll(e,s) for s in range(-k,k,24)]); g=np.minimum(1,c/np.maximum(from_,1e-6)); g=fftconvolve(g,np.hanning(2*k)/np.hanning(2*k).sum(),'same'); return x*g[:,None]
os.makedirs(R+'/public/audio',exist_ok=True)
for n,x,g in(('music',music,.95),('sfx',sfx,1.5)): x=lim(filt(x,24)*g,.7); wavfile.write(f'{R}/public/audio/{n}.wav',SR,(x*32767).astype(np.int16)); print(n,'peak',abs(x).max(),'rms',20*np.log10(np.sqrt((x**2).mean())))
