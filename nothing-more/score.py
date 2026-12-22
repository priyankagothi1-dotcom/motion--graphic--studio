"""Original score + foley, synthesised from scratch (royalty-free). python3 score.py out.wav"""
import sys, numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt
SR=48000; DUR=18.75; N=int(SR*DUR); rng=np.random.default_rng(7); D=np.zeros((N+SR*4,2)); W=np.zeros_like(D)   # dry, reverb send
hz=lambda n:440*2**((n-69)/12)
def put(x,t,g=1,pan=0,wet=.4):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:len(D)-i]; st=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.414*g; D[i:i+len(x)]+=st; W[i:i+len(x)]+=st*wet
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def piano(n,L=4.5,v=1.):      # felted upright
    t=np.arange(int(L*SR))/SR; f=hz(n); x=0
    for k in range(1,9):
        fk=f*k*np.sqrt(1+.0004*k*k)
        for d in(-.35,.3): x=x+np.sin(2*np.pi*(fk+d*k*.4)*t+rng.uniform(0,6))*np.exp(-t*(.55+.38*k+f/900))*k**-(2.0-.5*v)*.5
    th=filt(rng.normal(size=len(t)),150,900)*np.exp(-t*55)*.10; return (x+th)*np.minimum(1,t/.006)*v
def pad(notes,L,a=1.3,r=1.8):
    t=np.arange(int((L+r)*SR))/SR; e=np.minimum(1,t/a)**1.5*np.clip((L+r-t)/r,0,1)**1.5; out=[]
    for ch in range(2):
        x=0
        for n in notes:
            for d in(-.09,.02,.10): 
                p=2*np.pi*hz(n+d*(1 if ch else -1))*t+rng.uniform(0,6); x=x+np.sin(p)+.28*np.sin(2*p)+.10*np.sin(3*p)
        out.append(filt(x,None,1500)*e/len(notes)/3)
    return np.stack(out,1)
def drop(f,L=.5): t=np.arange(int(L*SR))/SR; p=2*np.pi*np.cumsum(f*(1+.55*np.exp(-t*38)))/SR; return np.sin(p)*np.exp(-t*17)*np.minimum(1,t/.002)
def air(L,c0,c1,peak=.5):
    n=int(L*SR); x=rng.normal(size=n); t=np.linspace(0,1,n); e=np.where(t<peak,(t/peak)**2,((1-t)/(1-peak))**1.6)
    a=filt(x,c0*.6,c0*1.5); b=filt(x,c1*.6,c1*1.5); m=np.clip(t/peak,0,1); return (a*(1-m)+b*m)*e
B=.875
prog=[(0,[50,57,62,66],[74,69,66]),(3.5,[47,54,62,66],[74,66,69,71,74,78]),(7.0,[43,55,59,66],[71,74,78,74,71,69]),(10.5,[45,52,61,64],[73,76,78,81]),(14.25,[38,50,57,66],[78,81,86])]
for i,(t,ch,mel) in enumerate(prog):
    nx=prog[i+1][0] if i<4 else 18.0; p=pad(ch[1:]+[ch[1]+12],nx-t); k=int(t*SR); s=.17+.03*i; D[k:k+len(p)]+=p[:len(D)-k]*s; W[k:k+len(p)]+=p[:len(D)-k]*s*.6
    n=int((nx-t+.8)*SR); q=np.arange(n)/SR; put(np.sin(2*np.pi*hz(ch[0]-0 if ch[0]>40 else 38)*q)*np.minimum(1,q/.3)*np.clip((nx-t+.8-q)/.8,0,1),t,.10,0,.05)
    put(piano(ch[0],6,.8),t+.02,.26,-.15,.5); put(piano(ch[1],6,.6),t+.05,.18,.1,.5)
    step=[B,B/1.5,B/1.5,B*.9,.55][i]
    for j,m in enumerate(mel): put(piano(m,4.5,.62+.1*(j%2)),t+.45*(i==0)+j*step+rng.normal()*.008,.22,.25*np.sin(j*2+i),.65)
for m,t in((86,16.0),(90,16.6),(93,17.0)): put(piano(m,4,.45),t,.13,.2,.8)
# foley: oil droplets, ribbon air, whisk strokes, lid on wood, light shimmer
for t in np.r_[rng.uniform(.3,3,9),rng.uniform(3,6.6,15)]: put(drop(rng.uniform(620,1500)),t,rng.uniform(.018,.05),rng.uniform(-.7,.7),1.0)
put(air(2.8,260,900,.62),2.7,.055,-.3); put(air(2.2,300,1300,.72),5.35,.10,.2); put(air(1.3,400,900,.4),9.0,.04); put(air(1.9,300,1100,.6),11.2,.06,-.2); put(air(1.3,900,500,.55),13.1,.035,.2)
for j,t in enumerate(np.arange(7.05,9.1,.215)): put(filt(air(.24,900,1700,.45),500),t,.05*np.sin(np.pi*np.clip((t-6.8)/2.5,0,1))**.5,.5*np.sin(j*1.5),.35)
q=np.arange(int(.35*SR))/SR; tok=np.sin(2*np.pi*(188+60*np.exp(-q*60))*q)*np.exp(-q*28)+.5*np.sin(2*np.pi*522*q)*np.exp(-q*48)+filt(rng.normal(size=len(q)),400,2600)*np.exp(-q*120)*.4; put(tok,14.22,.30,0,.35)
q=np.arange(int(2.6*SR))/SR; put(sum(np.sin(2*np.pi*hz(n)*q+k)*(1+.4*np.sin(q*7+k)) for k,n in enumerate((98,102,105)))*np.sin(np.pi*np.clip(q/2.6,0,1))**2,15.0,.007,0,1)
L=int(3.4*SR); t=np.arange(L)/SR; ir=np.stack([filt(rng.normal(size=L)*np.exp(-t*2.1),180,4800) for _ in range(2)],1); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(W[:,c],ir[:,c])[:len(D)] for c in(0,1)],1); m=(D+.55*wet)[:N]; T=np.arange(N)/SR; m*=(np.minimum(1,T/.25)*np.clip((DUR-T)/1.3,0,1)**1.2)[:,None]
m=np.tanh(m/np.abs(m).max()*1.15)*.85
with wave.open(sys.argv[1],'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
