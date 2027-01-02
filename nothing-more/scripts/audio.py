#!/usr/bin/env python3
"""Original score (FluidR3 GM, MIT), natural sound from the client clips, designed SFX, VO edit, final mix.
usage: audio.py <uploads dir>      needs numpy scipy soundfile mido + fluidsynth"""
import glob,json,os,subprocess,sys
import numpy as np, soundfile as sf, mido
from scipy.signal import butter,sosfilt,fftconvolve
SRC=sys.argv[1]; SR=48000; DUR=44.8; N=int(DUR*SR); T=os.environ.get("TMPDIR","/tmp"); rng=np.random.default_rng(7)
SF="/usr/share/sounds/sf2/FluidR3_GM.sf2"
db=lambda x:10**(x/20)
def filt(x,f,t,o=2): return sosfilt(butter(o,f,t,fs=SR,output="sos"),x,axis=0)
# ---------------------------------------------------------------- score
note={n:i for i,n in enumerate("C C# D D# E F F# G G# A A# B".split())}
def p(s): return note[s[:-1]]+12*(int(s[-1])+1)
L={k:[] for k in("piano","guitar","strings","cello","pizz","harp","pad","timp","violin","bass")}
def n(t,names,d,v,l):
    for s in names.split(): L[l].append((t,d,p(s),int(v)))
# 0-7 felt piano
for t,c,m in[(0,"D3 A3","F#4"),(2,"B2 F#3","D4"),(4,"G2 D3","B3"),(6,"A2 E3","C#4")]:
    n(t,c,2.2,44,"piano"); n(t+.5,m,1.6,50,"piano"); n(t+1,["A4","F#4","D4","E4"][int(t/2)],1.2,46,"piano"); n(t+1.5,["E4","A4","A4","A3"][int(t/2)],1,38,"piano")
n(0,"D3 A3",4,30,"pad"); n(4,"G2 D3",3.5,34,"pad")
# 7-17.5 acoustic
prog=[(7.0,"D3 A3 D4 F#4"),(9.0,"B2 F#3 B3 D4"),(11.0,"G2 D3 B3 D4"),(13.0,"A2 E3 A3 C#4"),(15.0,"D3 A3 D4 F#4")]
for t,c in prog:
    a=c.split(); end=2 if t<15 else 2.25
    for i,k in enumerate([0,2,3,2,1,3,2,3,1]):
        if i*.25<end: n(t+i*.25,a[k],.9,56+(8 if i%4==0 else 0)+rng.integers(-4,4),"guitar")
    n(t,a[0]+" "+a[1],end+.2,40,"strings"); n(t,a[0],end,46,"cello")
    n(t,a[3],1.2,40,"piano")
for t in np.arange(9,17,1.0): n(t,"D2" if int(t)%4 else "A1",.4,30,"timp")
# 17.5-20 drop
n(17.5,"E3 B3",2.4,30,"pad"); n(18.0,"B4",2,34,"piano")
# 20-25.5 build
b=[(20,"E3 G3 B3"),(21,"F#3 A3 C#4"),(22,"G3 B3 D4"),(22.5,"G3 B3 D4"),(23,"A3 C#4 E4"),(23.5,"A3 C#4 E4"),(24,"D3 A3 D4 F#4")]
for i,(t,c) in enumerate(b):
    d=(b[i+1][0]-t) if i+1<len(b) else 1.5; n(t,c,d+.1,46+i*7,"strings"); a=c.split()
    for j,q in enumerate(np.arange(t,t+d-.01,.125 if t>=22 and t<24 else .25)): n(q,a[j%len(a)],.2,58+i*6,"pizz")
for i,t in enumerate([20,20.5,21,21.5]): n(t,"E2",.4,44+i*6,"timp")
for i,t in enumerate([22,22.5,23,23.5,24]): n(t,["G1","G1","A1","A1","D2"][i],.9,72+i*9,"timp"); n(t,["G2","G2","A2","A2","D2"][i],.6,66+i*6,"bass")
n(24,"D4 F#4 A4 D5",1.6,60,"piano")
# 25.5-31 uplift
for t,c,m in[(25.5,"G2 D3 B3 D4","B4"),(27,"F#2 D3 A3 D4","A4"),(28.5,"E3 B3 D4 G4","B4"),(30,"A2 E3 A3 C#4","C#5")]:
    a=c.split(); d=1.5 if t<30 else 1.0
    for i,k in enumerate([0,2,3,1,2,3]):
        if i*.25<d:n(t+i*.25,a[k],.9,62,"guitar")
    n(t,c,d+.15,44,"strings"); n(t,a[0],d,48,"cello"); n(t,m,1.2,52,"piano"); n(t+.75,a[3],.9,44,"piano"); n(t,a[0],d,40,"bass")
# 31-35 emotional strings
for t,c,m in[(31,"D3 A3 D4 F#4","A4"),(32,"B2 F#3 D4 F#4","F#5"),(33,"G2 D3 B3 G4","D5"),(34,"A2 E3 C#4 E4","C#5")]:
    n(t,c,1.15,66,"strings"); n(t,c.split()[0],1.1,64,"cello"); n(t,m,1.1,54,"violin"); n(t,m,1,50,"piano"); n(t+.5,c.split()[3],.8,44,"piano"); n(t,c.split()[0],1,44,"bass")
# 35-38.5 anticipation
for i,t in enumerate(np.arange(35,38.49,.25)): n(t,["A4","D5","E5","D5"][i%4],.5,38+i*1.6,"harp"); 
for i,t in enumerate(np.arange(35,38.49,.5)): n(t,["A3","E4"][i%2],.25,46+i*3,"pizz")
n(35,"A2 E3 A3",2,40,"strings"); n(37,"A2 E3 B3 D4",1.5,54,"strings")
# 38.5-44.8 resolution
n(38.5,"G2 D3 B3 D4",1.05,56,"strings"); n(38.5,"B4 D5",1,48,"piano")
n(39.5,"D2 A2 D3 A3 D4 F#4",3.2,62,"strings"); n(39.5,"D3 A3 D4 F#4 A4",3,64,"piano"); n(39.5,"D2",1.5,78,"timp"); n(39.5,"D2",3,58,"bass")
for i,s in enumerate("D4 F#4 A4 D5 F#5 A5".split()): n(39.5+i*.09,s,2,52,"harp")
n(41,"F#4",1,42,"piano"); n(41.5,"A4",1,42,"piano"); n(42.5,"G2 D3 B3 D4",1.2,44,"strings"); n(42.5,"B4",1,42,"piano"); n(43.5,"D3 A3 D4 F#4",1.1,40,"strings"); n(43.5,"D3 A3 D4 F#4",1.3,46,"piano"); n(43.9,"D5",.9,38,"piano")
PROG=dict(piano=0,guitar=24,strings=48,cello=42,pizz=45,harp=46,pad=89,timp=47,violin=40,bass=43)
GAIN=dict(piano=3,guitar=1,strings=-5,cello=-5,pizz=-3,harp=-3,pad=-9,timp=-3,violin=-8,bass=-5)
def render(l):
    ev=[]
    for t,d,k,v in L[l]:
        t=max(0,t+rng.normal(0,.006)) if l in("piano","guitar") else t
        ev+=[(t,1,k,min(118,max(1,v))),(t+d,0,k,0)]
    ev.sort(); m=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); m.tracks.append(tr)
    tr.append(mido.Message("program_change",program=PROG[l])); last=0
    for t,o,k,v in ev:
        tk=round(t*1920); tr.append(mido.Message("note_on" if o else "note_off",note=k,velocity=v,time=tk-last)); last=tk
    f=f"{T}/{l}"; m.save(f+".mid")
    subprocess.run(["fluidsynth","-ni","-q","-R","0","-C","0","-g","0.8","-r",str(SR),"-F",f+".wav",SF,f+".mid"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x,_=sf.read(f+".wav"); o=np.zeros((N,2)); q=min(N,len(x)); o[:q]=x[:q]; return o
ir=rng.normal(size=(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.6)[:,None]; ir=filt(filt(ir,4200,"low"),220,"high"); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x,w:x+w*fftconvolve(x,ir,axes=0)[:len(x)]
mus=np.zeros((N,2))
for l in L:
    x=render(l)
    if l=="piano": x=filt(x,1900,"low",1); x=filt(x,3800,"low"); hammer=filt(rng.normal(size=(N,2)),900,"low")*.0006; x+=hammer
    if l in("strings","cello","violin"): x=filt(x,3600,"low",1)
    if l=="guitar": x=filt(x,5200,"low",1)
    mus+=rev(x,dict(piano=.35,guitar=.22,pizz=.3,timp=.35,bass=.1).get(l,.45))*db(GAIN[l])
mus=filt(mus,38,"high")
auto=np.interp(np.arange(N)/SR,[0,2,7,9,17.2,17.5,19.9,20.1,24,25.5,31,33,35,37,39.4,39.6,42,43.9,44.8],[1.5,1.9,1.7,.95,.95,.6,.6,.5,.62,.95,1,1.15,1.35,1.5,1.5,1.5,1.3,1.1,0])
mus*=auto[:,None]; mus*=db(-20)/np.sqrt((mus**2).mean())
# ---------------------------------------------------------------- natural sound + sfx
fx=np.zeros((N,2))
def put(x,t,g,pan=0,fi=.03,fo=.06):
    if x.ndim==1: x=np.c_[x*(1-max(0,pan)),x*(1+min(0,pan))]
    x=x.copy(); a,b_=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b_:]*=np.linspace(1,0,b_)[:,None]
    i=int(t*SR); q=min(len(x),N-i); fx[i:i+q]+=x[:q]*db(g)
def clip(c,ss,d,speed=1):
    f=glob.glob(f"{SRC}/*IMG_{c}.*")[0]; o=f"{T}/n.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(d),"-i",f,"-map","0:a:0","-ac","2","-ar",str(SR),o],check=True); return sf.read(o)[0]
def norm(x,r=-24): return np.clip(x*db(r)/(np.sqrt((x**2).mean())+1e-9),-.7,.7)
# the real kitchen: every mixing shot keeps its own recorded sound
for t,c,ss,d,g in[(0,"7249",11.2,2.55,4),(2.5,"6611",.55,2,-3),(4.5,"6615",6.35,2,-3),(6.5,"7249",4.5,1.5,-3),(8,"6611",3.5,1,-4),(9,"6615",2.95,1,-4),(10,"6615",7.3,1,-1),(11,"6611",6,.75,-2),(11.75,"7249",14.35,.75,3),
  (20,"7249",6.7,2,-3),(22,"6611",1.3,.5,0),(22.5,"6615",8.4,.5,0),(23,"7249",2.4,.5,2),(23.5,"7249",9.25,.5,2),(24,"7249",12.5,1.5,0)]:
    put(norm(filt(clip(c,ss,d),110,"high")),t,g)
# fair: reversed + layered so it is crowd tone only, no intelligible speech or claims
w=clip("7303",0,9)[::-1]; w2=clip("7293",3,9)[::-1]; q=min(len(w),len(w2)); w=filt(norm(w[:q])*.7+norm(np.roll(w2[:q],SR*2,0))*.6,2600,"low"); put(w[:int(4.1*SR)],13.4,-1,fi=.5,fo=.5)
g=filt(clip("5647",0,4.8),900,"high"); put(norm(g[:int(4.1*SR)],-34),31,5,fi=.5,fo=.6)
tt=lambda d:np.arange(int(d*SR))/SR
def chirp(f0,f1,d): t=tt(d); return np.sin(2*np.pi*np.cumsum(np.interp(t,[0,d],[f0,f1]))/SR)*np.sin(np.pi*t/d)**2
for k in range(9): # sparse garden birds
    s=31.15+k*.43+rng.uniform(0,.2); f=rng.uniform(3200,4600)
    for j in range(rng.integers(2,4)): put(chirp(f,f*rng.uniform(.85,1.2),.07),s+j*.1,-37+rng.uniform(-3,2),rng.uniform(-.6,.6),.005,.01)
def ping(f): t=tt(1.1); return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22))
for t,f in[(26.8,880),(28.1,988),(29.5,1174.7)]: put(ping(f),t,-23,0,.002,.2); put(ping(f*1.5),t+.085,-26,0,.002,.2)
def whoosh(d,lo=500,hi=2600,pk=.6):
    x=rng.normal(size=int(d*SR)); t=tt(d)/d; y=filt(filt(x,hi,"low"),lo,"high"); return y/np.abs(y).max()*np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6)
for t,g_ in[(13.35,-25),(15.35,-25),(25.2,-22),(30.75,-23),(34.8,-26)]: put(whoosh(.55),t,g_)
put(whoosh(1.5,300,3200,.94),38.05,-24)
def knock(fs,dec,d=.25): t=tt(d); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*dec*(1+i*.4)) for i,(f,a) in enumerate(fs))+.5*filt(rng.normal(size=len(t)),3000,"low")*np.exp(-t*160)
glass=knock([(2150,.5),(3870,.3),(5420,.15)],26); wood=knock([(410,1),(930,.5),(1620,.25)],34)
for i,t in enumerate([22,22.5,23,23.5,24]): put(glass,t,-27,0,.001,.05); put(wood,t,-22+i,0,.001,.05)
def scribble(d): t=tt(d); return filt(filt(rng.normal(size=len(t)),5200,"low"),1500,"high")*(.35+.65*np.abs(np.sin(2*np.pi*7*t+np.sin(9*t))))
for t in[22.05,22.55,23.05,23.55,24.05]: put(scribble(.3)*.3,t,-26,.3)
# packaging ASMR
def stick(d): t=tt(d); return filt(rng.normal(size=len(t)),1800,"high")*(rng.random(len(t))>.985).astype(float)*np.linspace(.3,1,len(t))
put(filt(stick(.55),7000,"low")*2,35.25,-16); put(scribble(.35)*.3,36.15,-25); put(filt(stick(.35),7000,"low")*2,36.5,-18)
put(scribble(.28)*.35,37.1,-24); put(wood,37.5,-15,0,.001,.05); put(knock([(300,1),(760,.6),(1900,.2)],28),37.62,-15,0,.001,.05); put(glass,38.5,-24,0,.001,.05)
t=tt(2.6); boom=np.sin(2*np.pi*(46*t+10*(1-np.exp(-t*14))/14*3))*np.exp(-t*2.3); put(boom,39.5,-13,0,.004,.4); put(ping(1174.7)*.6,39.5,-24,0,.002,.2)
put(np.sin(2*np.pi*50*tt(.9))*np.exp(-tt(.9)*5),24.0,-16,0,.004,.2)
fx=rev(fx,.12)
# ---------------------------------------------------------------- voiceover edit
import json
V=json.load(open("src/vo.json")); raw=subprocess.run(["ffmpeg","-v","error","-i",V["file"],"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout; raw=np.frombuffer(raw,np.float32).astype(float)
vo=np.zeros(N)
for s in V["phrases"]:
    x=raw[int(s["in"]*SR):int(s["out"]*SR)].copy(); a=int(.012*SR); z=int(.05*SR); x[:a]*=np.linspace(0,1,a); x[-z:]*=np.linspace(1,0,z); i=int(s["at"]*SR); x=x[:N-i]; vo[i:i+len(x)]+=x
vo=filt(vo,75,"high"); vo+=.22*filt(vo,[2500,6500],"band",1)
def env(x,a,r):
    h=480; e=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),h))/h); o=np.zeros_like(e); y=0
    for i,v in enumerate(e): y+=(v-y)*(1-np.exp(-h/SR/(a if v>y else r))); o[i]=y
    return np.interp(np.arange(len(x)),np.arange(len(e))*h,o)
e=env(vo,.008,.12); thr=db(-24); vo*=np.where(e>thr,(np.maximum(e,1e-6)/thr)**(1/2.2-1),1)
act=env(vo,.005,.05)>db(-45); vo*=db(-17.5)/np.sqrt((vo[act]**2).mean()); vo=np.tanh(vo*1.05)/1.05
k=np.clip(env(vo,.05,.35)/db(-20),0,1); duck=10**(-(7.5*k)/20); dfx=10**(-(6*k)/20)
V2=rev(np.c_[vo,vo],.035)
me=mus*db(1.5)*duck[:,None]+fx*dfx[:,None]; full=me+V2
os.makedirs("public/audio",exist_ok=True); os.makedirs("audio/stems",exist_ok=True)
for nm,x in dict(vo=V2,music=mus,sfx=fx).items(): sf.write(f"audio/stems/{nm}.wav",np.clip(x,-1,1),SR,subtype="PCM_24")
sf.write("audio/stems/music_sfx_no_vo.wav",np.clip((mus*db(1.5)+fx)*.8,-1,1),SR,subtype="PCM_24")
sf.write(f"{T}/mix.wav",full*.5,SR,subtype="FLOAT")
def ln(extra=""):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",f"{T}/mix.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr; return json.loads(r[r.rindex("{"):])
m=ln(); gdb=-14-float(m["input_i"])
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{T}/mix.wav","-af",f"volume={gdb}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=0,aresample={SR},afade=t=out:st={DUR-.35}:d=0.35","-c:a","pcm_s24le","public/audio/mix.wav"],check=True)
r=subprocess.run(["ffmpeg","-hide_banner","-i","public/audio/mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; print(r[r.rindex("Summary"):])
for a_,b_ in[(0,2),(2,7),(7,12.5),(12.5,17.3),(17.3,20),(20,25.5),(25.5,31),(31,35),(35,38.5),(38.5,44.8)]:
    s=slice(int(a_*SR),int(b_*SR)); R=lambda x:round(20*np.log10(np.sqrt((x[s]**2).mean())+1e-9),1); print(f"{a_:5}-{b_:5} vo {R(V2)} music(ducked) {R(mus*db(1.5)*duck[:,None])} fx {R(fx*dfx[:,None])}")
