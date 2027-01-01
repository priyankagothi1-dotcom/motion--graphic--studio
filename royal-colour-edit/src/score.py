"""Original score + foley, synthesised from scratch (no samples => no licensing).
usage: score.py preview out.wav   |  Raga-flavoured (Yaman on D), 84 bpm, cues locked to the picture."""
import sys,numpy as np
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; rng=np.random.default_rng(11); shot,out=sys.argv[1:3]
DUR=38.0 if shot=='film' else 10.0; N=int(SR*(DUR+4)); L=np.zeros((N,2)); WET=np.zeros((N,2))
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
if shot!='film':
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
else:
    # ============ full film, 38 s. Beat grid passes through 25.0 (macro cuts) and 30.0 (hall)
    Q=60/84; G=lambda k: 25.0+k*Q
    amb=np.stack([lp(noise(DUR+1),600),lp(noise(DUR+1),600)],1); put(amb*env(len(amb),1,2)[:,None],0,.014,wet=.2)
    put(latch(),.18,.20,0,.6); put(creak(2.6),.38,.11,-.15,.5); put(creak(2.4),.5,.08,.25,.5); put(rumble(2.9),.35,.07,0,.4); put(boom(1,1.4,70,44),3.0,.10,0,.6)
    def bed(notes,t0,d,g,a=.9,r=1.4,br=2200):
        for n,o in notes: put(strings(hz(n,o),d,a,r,br),t0,g*(1. if o<0 else .8 if o<1 else .6),wet=.5)
    def bass(n,o,t0,d,g=.10): n_=int(SR*d); tt=np.arange(n_)/SR; f=hz(n,o); put((np.sin(2*np.pi*f*tt)+.25*np.sin(4*np.pi*f*tt))*env(n_,.12,.35),t0,g)
    def sarangi(seq,t0,g=.10):       # bowed lead: one gliding line with slow vibrato
        d=sum(x[2] for x in seq)+.5; n=int(SR*d); f=np.zeros(n); p=0
        for a,o,l in seq: f[int(p*SR):]=hz(a,o); p+=l
        k=int(.085*SR); w=np.hanning(k); f=np.convolve(np.pad(f,(k,k),'edge'),w/w.sum(),'same')[k:-k]; tt=np.arange(n)/SR
        f*=1+.006*np.sin(2*np.pi*5.3*tt)*np.clip(tt/.5,0,1); ph=np.cumsum(f)/SR; y=sum(np.sin(2*np.pi*ph*h)/h**.9*(1+1.6*np.exp(-((h*300-1150)/480)**2)) for h in range(1,15))
        y+=.10*bp(rng.standard_normal(n),1500,5000); put(lp(y,4200)*env(n,.25,.5)/5,t0,g,-.1,.75)
    def tabla(t0,t1,pat,g0,g1,div=2,bols=True):
        t=t0; i=0
        while t<t1-1e-3:
            g=g0+(g1-g0)*(t-t0)/(t1-t0); p=pat[i%len(pat)]; h=rng.normal(0,.004)
            if 'B' in p: put(bayan(.9,1.3),t+h,.34*g,-.15,.18)
            if 'n' in p: put(dayan(1,True),t+h,.17*g,.2,.28)
            if p=='t': put(dayan(.8,False),t+h,.13*g,.25,.2)
            if bols and i%4==3: put(dayan(.5,False),t+Q/div/2,.10*g,.25,.2)
            t+=Q/div; i+=1
    def hit(t,g,sh=.05): put(boom(1),t,g,0,.35); tarab(t-.02,3.5,sh)
    def line(L):
        for tt,n,o,m,*d in L: put(sitar(hz(n,o),d[0] if d else 1.9,1,m,.16),tt,.23,-.08,.5)
    for t0 in(0,11.5,23.): tanpura(t0,11.3 if t0<20 else 9)
    # I  entrance
    bed([('S',-1)],0,6.5,.10,2.2,2.5,900); bed([('P',-1)],.6,5.6,.07,2.4,2,1100)
    put(sitar(hz('N',0),1.5,.8,1.,.3),1.25,.20,-.1,.6); put(sitar(hz('R',1),1.6,.9,2,.35),2.05,.20,.05,.6)
    hit(3.57,.34,.06); line([(3.57,'S',1,0,3)]); bed([('S',0),('P',0),('G',1)],3.57,3.4,.09,.35,1.6)
    # II corridor of colours
    tabla(G(-29),13.0,['B','t','n','t','Bn','t','n','n'],.5,.95)
    bed([('D',-1),('R',0),('M',0)],5.1,2.4,.075); bed([('P',-1),('S',0),('G',0)],7.0,2.8,.075); bed([('M',-1),('D',-1),('R',0),('M',0)],9.1,2.8,.075); bed([('P',-1),('N',-1),('R',0),('P',0)],11.4,2.2,.08)
    for n,o,a,d in(('S',-2,4.3,2.1),('D',-2,6.43,2.1),('P',-2,8.57,2.1),('M',-2,10.7,1.4),('P',-2,12.1,1.3)): bass(n,o if n=='S' else o,a,d)
    line([(G(-28),'N',0,0),(G(-27.5),'R',1,0),(G(-27),'G',1,2),(G(-26),'P',1,0),(G(-25),'M',1,-2),(G(-24.5),'R',1,0),(G(-24),'G',1,0),(G(-23.5),'M',1,1),(G(-22),'D',1,0),(G(-21.5),'P',1,0),(G(-21),'M',1,-2),(G(-20),'G',1,0),(G(-19.5),'M',1,1),(G(-18),'D',1,2,2.6),(G(-17),'N',1,0)])
    for k in(-26,-22,-18): hit(G(k),.20,.04)
    # III golden courtyard: lighter, a bowed voice in the sunlight
    hit(G(-16.5),.16,.06); bed([('S',0),('G',0),('P',0),('S',1)],13.0,3.6,.075,.8,1.6,2700); bed([('M',-1),('D',-1),('R',0),('D',0)],16.2,3.3,.08,.8,1.4,2700)
    sarangi([('G',1,.9),('P',1,1.0),('M',1,.36),('G',1,.7),('R',1,.5),('M',1,.9),('D',1,1.1),('P',1,.45),('M',1,.5)],13.5,.12)
    tabla(G(-16),19.0,['B','n','t','n','B','t','n','t'],.45,.8); bass('S',-2,13.1,3.1); bass('M',-2,16.43,2.5); hit(G(-12),.24,.05)
    line([(G(-12),'D',1,0,2.4),(G(-11),'N',1,0),(G(-10),'D',1,0),(G(-9.5),'P',1,0),(G(-9),'M',1,1)])
    # IV living portraits
    bed([('D',-1),('S',0),('G',0),('D',0)],18.8,2.9,.08); bed([('P',-1),('R',0),('N',0),('R',1)],21.4,3.8,.085,1.2,.5,2900)
    bass('D',-2,18.9,2.5,.09); bass('P',-2,21.43,3.4,.11); hit(G(-6),.22,.06); hit(G(-2),.26,.06)
    sarangi([('S',1,.7),('G',1,1.1),('R',1,.5),('N',0,.9),('R',1,.7),('P',1,1.6)],19.3,.10)
    line([(G(-6),'G',1,0,2.2),(G(-5),'R',1,2),(G(-3.5),'P',1,0),(G(-2),'N',1,0),(G(-1),'D',1,1)]); tabla(G(-8),G(-1),['B','t','n','t','Bn','n','t','n'],.6,1.); tabla(G(-1),G(0),['n','n','Bn','n'],.9,1.2,4,False)
    # V  art of the weave: every cut is a stroke
    for k,(n,o) in enumerate((('S',1),('R',1),('G',1),('P',1),('D',1),('N',1))): put(sitar(hz(n,o),1.0,1),G(k*.5),.25,-.3+.12*k,.4); put(dayan(1,True),G(k*.5),.20,.2,.3); put(bangle(2),G(k*.5),.022,.3-.1*k,.4)
    for k,(n,o,m) in enumerate((('S',2,0),('N',1,0),('D',1,2),('R',2,0))): put(sitar(hz(n,o),1.6,1,m,.12),G(3+k),.25,-.1,.5); put(boom(1,1.2),G(3+k),.17,0,.3); put(cloth(.5,1.1),G(3+k)-.08,.045,(-.3,.3)[k%2],.3)
    tabla(G(0),G(6),['Bn','t','n','t'],.8,1.15); tabla(G(6),G(7),['n','t','n','n','Bn','t','n','n'],.9,1.35,8,False); put(bangle(7),G(5),.06,.1,.5)
    bed([('S',-1),('P',-1),('S',0)],25.0,2.3,.08,.2,.6); bed([('M',-1),('D',-1),('R',0),('M',0)],27.1,1.6,.09,.3,.4,2600); bed([('P',-1),('N',-1),('R',0),('P',0),('N',0)],28.5,1.7,.10,.5,.25,3200)
    bass('S',-2,25,2.1); bass('M',-2,27.14,1.4); bass('P',-2,28.57,1.4,.12)
    # VI collection reveal
    hit(30.0,.42,.08); bed([('S',-1),('S',0),('P',0),('G',1),('S',1)],30.0,2.7,.10,.12,.8,3000); bed([('D',-1),('S',0),('M',0),('D',0),('M',1)],32.5,2.2,.10,.4,.7,3100); bed([('P',-1),('R',0),('N',0),('R',1),('P',1)],34.3,1.9,.11,.5,.45,3500)
    for n,a,d in(('S',30,2.1),('D',32.14,2.1),('P',34.28,1.4)): bass(n,-2,a,d,.13)
    tabla(G(7),G(14),['Bn','t','n','n','Bn','t','n','t'],1.,1.25); tabla(G(14),G(15),['n','n','Bn','n','n','n','Bn','n'],1.,1.4,8,False)
    line([(G(7),'S',2,0,2.5),(G(8),'N',1,0),(G(8.5),'D',1,0),(G(9),'P',1,0),(G(10),'D',1,0),(G(10.5),'N',1,0),(G(11),'S',2,0),(G(12),'R',2,0),(G(13),'N',1,1),(G(14),'R',2,2)])
    F=G(15); hit(F,.5,.09); bed([('S',-1),('P',-1),('S',0),('G',0),('P',0),('S',1),('G',1),('P',1)],F,3.0,.095,.1,2.2,3600); line([(F,'S',2,0,3.2),(F+.03,'S',1,0,3.2),(F+Q*1.5,'G',2,0,2)]); bass('S',-2,F,2.5,.14)
    for tt,p in((4.75,-.5),(7.75,-.4),(10.6,-.4),(12.7,.3),(15.9,-.5),(18.8,.3),(22.0,-.2),(35.0,0)): put(cloth(1.,.8),tt,.040,p,.25)
    for tt,p in((3.75,.1),(6.5,.1),(9.35,.1),(12.1,.1),(16.6,.1),(21.,-.1),(23.8,.1)): put(bangle(),tt,.040,p,.5)
    for k,tt in enumerate((1.5,2.05,2.6,3.15,21.7,22.25,22.8,23.3)): put(step(),tt,.05*(1-.1*(k%4)),(-.12,.12)[k%2],.9)
# --- hall reverb
n=int(SR*2.8); t=np.arange(n)/SR; ir=np.stack([lp(rng.standard_normal(n),5200)*np.exp(-t*2.5)*np.clip(t/.018,0,1) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
mix=L+.55*np.stack([fftconvolve(WET[:,i],ir[:,i])[:N] for i in(0,1)],1)
mix=np.stack([hp(mix[:,i],28) for i in(0,1)],1)[:int(SR*DUR)]; t=np.arange(len(mix))/SR
mix*=(np.clip(t/.15,0,1)*np.clip((DUR-t)/(1.3 if shot=='film' else .7),0,1)**1.2)[:,None]
mix=np.tanh(mix/np.abs(mix).max()*1.5)/np.tanh(1.5)*.84
wavfile.write(out,SR,(mix*32767).astype('i2')); e=[20*np.log10(np.sqrt((mix[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9).round(1) for a in range(int(DUR))]; print('rms/s',*[round(float(x)) for x in e])
