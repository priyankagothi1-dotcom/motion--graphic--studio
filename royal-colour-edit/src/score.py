"""Original score + foley, synthesised from scratch (no samples => no licensing).
usage: score.py preview out.wav   |  Raga-flavoured (Yaman on D), 84 bpm, cues locked to the picture."""
import sys,numpy as np
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(11); shot,out=sys.argv[1:3]
DUR=10.0; N=int(SR*(DUR+4)); L=np.zeros((N,2)); WET=np.zeros((N,2))
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def put(x,t,g=1,pan=0.,wet=.3):
    i=int(t*SR); x=x[:max(0,N-i)]; st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g if x.ndim==1 else x*g
    L[i:i+len(x)]+=st; WET[i:i+len(x)]+=st*wet
def env(n,a,r,p=1): t=np.arange(n)/SR; return np.clip(t/a,0,1)**p*np.clip((n/SR-t)/r,0,1)
D=146.83; SC={'S':0,'R':2,'G':4,'M':6,'P':7,'D':9,'N':11}
def hz(n,o=0): return D*2**((SC[n])/12+o)
def sitar(f,d=2.2,v=1.,meend=0,tm=.25):
    """waveguide string with the buzzing jawari bridge and a pitch bend (meend)"""
    n=int(SR*d); t=np.arange(n)/SR; b=2**(meend/12*np.clip((t-.10)/tm,0,1)**1.5*(1)); ph=np.cumsum(f*b)/SR
    y=np.zeros(n)
    for k in range(1,34):
        if f*k>9500: break
        pk=abs(np.sin(np.pi*k*.13))/k**.75
        swell=1+1.3*np.exp(-((k-4-11*np.exp(-t*2.2))/3.5)**2)     # jawari: a formant gliding down the partials
        y+=pk*swell*np.exp(-t*(1.1+.16*k))*np.sin(2*np.pi*ph*k*(1+.00006*k*k)+k*.7)
    pl=hp(rng.standard_normal(600),1500)*np.exp(-np.arange(600)/90); y[:600]+=pl*.5
    y*=np.clip(t/.002,0,1)*np.clip((d-t)/.15,0,1); return v*y/3.2
def tarab(t0,d=5,g=.05):   # sympathetic strings shimmer
    for j,(n,o) in enumerate([('S',1),('R',1),('G',1),('P',1),('D',1),('N',1),('S',2)]): put(sitar(hz(n,o),d,.5),t0+j*.045,g,-.5+j*.16,.8)
def strings(f,d,a=1.2,r=1.5,br=1800):
    n=int(SR*d); t=np.arange(n)/SR; y=np.zeros((n,2))
    for c in range(7):
        det=2**(rng.normal(0,5)/1200); vib=.0028*np.sin(2*np.pi*(4.7+rng.random())*t+rng.random()*6)*np.clip(t-.5,0,1)
        ph=np.cumsum(f*det*(1+vib))/SR+rng.random(); s=sum(np.sin(2*np.pi*ph*k)/k for k in range(1,16) if f*k<9000)
        p=rng.random(); y[:,0]+=s*(1-p); y[:,1]+=s*p
    y=np.stack([lp(y[:,i],br) for i in(0,1)],1); return y*env(n,a,r,1.5)[:,None]/7
def tanpura(t0,d):
    for i,f in enumerate([hz('P',-1),hz('S',0),hz('S',0)*1.0015,hz('S',-1)]*4):
        tt=t0+i*.72
        if tt<t0+d: put(sitar(f,3.6,.8),tt,.07,(-.3,.2,.3,-.1)[i%4],.5)
def dayan(v=1,tin=True,f=293.66):
    n=int(SR*(.55 if tin else .09)); t=np.arange(n)/SR
    y=sum(a*np.exp(-t*d)*np.sin(2*np.pi*f*r*t) for r,a,d in((1,.5,9),(2.0,.8,11),(3.0,.45,15),(4.02,.25,20),(5.05,.12,26))) if tin else 0
    nz=bp(rng.standard_normal(n),1500,7500)*np.exp(-t*220); return v*(y*.45+nz*.55)
def bayan(v=1,up=1.25,d=.6):
    n=int(SR*d); t=np.arange(n)/SR; f=78*(1+(up-1)*np.clip(t/.18,0,1)**1.5)*(1+.35*np.exp(-t*60)); return v*(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)+.12*bp(rng.standard_normal(n),200,1400)*np.exp(-t*90))
def boom(v=1,d=2.6,f0=62,f1=36):
    n=int(SR*d); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*9); return v*np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.0))*np.clip(t/.004,0,1)
# --- foley
def noise(d): return rng.standard_normal(int(SR*d))
def creak(d):   # stick-slip wood: irregular pulses through panel resonances
    n=int(SR*d); t=np.arange(n)/SR; rate=38+34*np.sin(2*np.pi*.33*t+.6)+np.cumsum(rng.normal(0,.012,n)); ph=np.cumsum(np.maximum(rate,9))/SR
    p=np.zeros(n); i=np.flatnonzero(np.diff(np.floor(ph))>0); p[i]=rng.uniform(.3,1,len(i))
    y=sum(a*bp(p,f*.94,f*1.06,1) for f,a in((210,1.),(365,.8),(610,.6),(980,.35),(1650,.18))); return y*env(n,.35,.6)*6
def rumble(d): return lp(noise(d),130)*env(int(SR*d),.5,.9)*3
def cloth(d=.7,f=1): x=bp(noise(d),900*f,6500*f); n=len(x); t=np.arange(n)/n; return x*np.sin(np.pi*t)**2*(.55+.45*lp(noise(d),14)*30).clip(.1,1.6)
def bangle(k=5):
    y=np.zeros(int(SR*1.0))
    for j in range(k):
        s=int(rng.uniform(0,.16)*SR); n=len(y)-s; t=np.arange(n)/SR; f=rng.uniform(3400,6800); y[s:]+=rng.uniform(.3,1)*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in((1,1,16),(1.51,.6,22),(2.3,.3,34)))
    return y/k
def step(): 
    n=int(SR*.16); t=np.arange(n)/SR; return bp(rng.standard_normal(n),250,2600)*np.exp(-t*60)*.6+np.sin(2*np.pi*120*t)*np.exp(-t*55)*.5
def latch():
    n=int(SR*.5); t=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in((196,1,26),(523,.5,20),(1310,.35,16),(2480,.2,22)))+bp(rng.standard_normal(n),300,3000)*np.exp(-t*80)
# ============ arrangement (beat = .7143 s ; picture hits: 0.35 doors, 3.6 reveal, 5.35 wipe, 6.35 purple, 8.15 wipe, 9.1 wine)
amb=np.stack([lp(noise(DUR+1),600),lp(noise(DUR+1),600)],1); put(amb*env(len(amb),1,1.5)[:,None],0,.016,wet=.2)
put(latch(),.18,.20,0,.6); put(creak(2.6),.38,.11,-.15,.5); put(creak(2.4),.5,.08,.25,.5); put(rumble(2.9),.35,.07,0,.4); put(boom(1,1.4,70,44),3.0,.10,0,.6)
tanpura(0,8.2)
put(strings(hz('S',-1),6.5,2.2,2.5,900),0,.10,wet=.5); put(strings(hz('P',-1),5.6,2.4,2.,1100),.6,.07,wet=.5)
put(sitar(hz('N',0),1.5,.8,1.,.3),1.25,.20,-.1,.6); put(sitar(hz('R',1),1.6,.9,2,.35),2.05,.20,.05,.6)
H=3.6; put(boom(1.1),H,.36,0,.35); tarab(H-.02,5,.06); put(sitar(hz('S',1),3,1.1),H,.30,-.05,.6); put(sitar(hz('S',0),3,1.),H,.18,.1,.5)
for n,o,g in(('S',0,.085),('P',0,.07),('G',1,.06),('S',1,.045)): put(strings(hz(n,o),3.6,.35,1.6,2300),H,g,wet=.5)
B=5.35-2*.45; q=.45    # tabla pulse, 8th = .225
pat=['B','t','n','t','Bn','t','n','n']; t=B; i=0
while t<9.0:
    g=min(1,.55+.5*(t-B)/3.5); p=pat[i%8]; h=rng.normal(0,.004)
    if 'B' in p: put(bayan(.9,1.3),t+h,.34*g,-.15,.18)
    if 'n' in p: put(dayan(1,True),t+h,.17*g,.2,.28)
    if p=='t': put(dayan(.8,False),t+h,.13*g,.25,.2)
    if i%4==3: put(dayan(.5,False),t+q/4,.10*g,.25,.2)
    t+=q/2; i+=1
for tt,n,o,m in((5.0,'N',0,0),(5.225,'R',1,0),(5.45,'G',1,2),(6.35,'P',1,0),(6.8,'M',1,-2),(7.25,'R',1,0),(7.475,'G',1,0),(7.7,'M',1,1),(8.15,'D',1,0),(8.375,'N',1,1),(9.1,'S',2,0)):
    put(sitar(hz(n,o),1.9 if tt<9 else 3.6,1,m,.16),tt,.24,-.08,.5)
for tt,ch in((5.35,(('D',-1),('R',0),('M',0),('D',0))),(7.2,(('P',-1),('N',-1),('R',0),('P',0),('N',0)))):
    for n,o in ch: put(strings(hz(n,o),2.5,.5,.9,2400),tt-.15,.062,wet=.5)
for n,o,g in(('S',-1,.09),('S',0,.08),('P',0,.07),('G',1,.06),('S',1,.05),('P',1,.03)): put(strings(hz(n,o),3.8,.3,2.6,2900),9.05,g,wet=.5)
for tt,g in((6.35,.20),(9.1,.38)): put(boom(1),tt,g,0,.35)
tarab(6.33,3,.035); tarab(9.08,4,.06)
put(np.sin(2*np.pi*hz('S',-2)*np.arange(int(SR*1.6))/SR)*env(int(SR*1.6),.3,.5),5.3,.10); put(np.sin(2*np.pi*hz('P',-2)*.5*2*np.arange(int(SR*1.7))/SR)*env(int(SR*1.7),.3,.4),7.2,.09)
for tt,p in((4.75,-.5),(7.75,-.4)): put(cloth(1.0,.8),tt,.040,p,.25)
for tt,p in((3.75,.1),(6.5,.1),(9.25,.1)): put(bangle(),tt,.040,p,.5)
for k,tt in enumerate((1.5,2.05,2.6,3.15)): put(step(),tt,.05*(1-.1*k),(-.12,.12)[k%2],.9)
# --- hall reverb
n=int(SR*2.8); t=np.arange(n)/SR; ir=np.stack([lp(rng.standard_normal(n),5200)*np.exp(-t*2.5)*np.clip(t/.018,0,1) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
mix=L+.55*np.stack([fftconvolve(WET[:,i],ir[:,i])[:N] for i in(0,1)],1)
mix=np.stack([hp(mix[:,i],28) for i in(0,1)],1)[:int(SR*DUR)]; t=np.arange(len(mix))/SR
mix*=(np.clip(t/.15,0,1)*np.clip((DUR-t)/.7,0,1)**1.2)[:,None]
mix=np.tanh(mix/np.abs(mix).max()*1.5)/np.tanh(1.5)*.84
wavfile.write(out,SR,(mix*32767).astype('i2')); e=[20*np.log10(np.sqrt((mix[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9).round(1) for a in range(10)]; print('rms/s',e)
