import json,subprocess,numpy as np,glob,os
SR=48000; st=json.load(open('aud/starts.json')); END=st['s11']+92/24; TOT=END+42/24; N=int(TOT*SR)
def load(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
sf={os.path.basename(p)[:-4]:load(p) for p in glob.glob('mk/s/*.mp3')}
info={}
for k,a in sf.items():
    m=np.abs(a).max(1); e=np.convolve(m,np.ones(480)/480,'same'); on=np.argmax(e>.08*e.max()); a=a[on:]; e=e[on:]; pk=int(np.argmax(e[:int(4*SR)])); sf[k]=a/np.abs(a).max(); info[k]=(pk/SR,len(a)/SR)
print({k:(round(a,2),round(b,2)) for k,(a,b) in info.items()})
fx=np.zeros((N+SR*4,2),np.float32)
def put(shot,t,k,db,peak=True,maxlen=None,rate=1.,fade=.12,pan=0):
    a=sf[k]; T=(END if shot=='end' else st[shot])+t; pk=info[k][0]
    if rate!=1: x=np.arange(0,len(a)-1,rate); a=np.stack([np.interp(x,np.arange(len(a)),a[:,c]) for c in (0,1)],1); pk/=rate
    lead=.45
    if peak and pk>lead: c=int((pk-lead)*SR); a=a[c:].copy(); r=int(.12*SR); a[:r]*=np.linspace(0,1,r)[:,None]; pk=lead
    if maxlen: a=a[:int(maxlen*SR)].copy(); f=min(int(fade*SR),len(a)); a[-f:]*=np.linspace(1,0,f)[:,None]
    i=int((T-(pk if peak else 0))*SR); 
    if i<0: a=a[-i:]; i=0
    a=a[:len(fx)-i]; fx[i:i+len(a)]+=a*10**(db/20)*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
IMP,BIG,WH,WH2,AIR,POP,SH,SLIDE,RIP,PEN,CLK,SW,PAP='1143','788','1492','1490','1489','3005','1133','1530','2384','2998','1113','2585','2380'
def synth_sub(shot,t,db,f0=95,f1=38,d=.55):
    n=int(d*SR); x=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-x*16); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*6)*np.minimum(1,x*400); i=int(((END if shot=='end' else st[shot])+t)*SR); fx[i:i+n]+=(s*10**(db/20))[:,None].astype(np.float32)
# hook
synth_sub('s1',0,-7); put('s1',.02,'772',-13,maxlen=1.2); put('s1',.7,IMP,-9,maxlen=1.6,fade=.6); synth_sub('s1',.7,-6); put('s1',.95,'784',-24,maxlen=1.0,fade=.4); put('s1',1.42,WH2,-20); put('s1',1.6,PEN,-17,peak=False,maxlen=.35)
put('s2',0,WH,-14); put('s2',.94,CLK,-13); put('s2',1.0,POP,-15); put('s2',1.42,CLK,-13); put('s2',1.95,AIR,-21,maxlen=1.1); put('s2',2.42,CLK,-13)
put('s3',.42,RIP,-10); put('s3',.44,PAP,-13,peak=False); 
for t,g in ((.42,-10),(1.12,-9),(1.9,-7)): put('s3',t,'2182' if '2182' in sf else IMP,g-2,maxlen=.7,fade=.3); synth_sub('s3',t,g+1)
put('s3',3.3,RIP,-9); put('s3',3.25,SLIDE,-12,peak=False)
put('s4',0,WH2,-15); [put('s4',t,POP,-17,rate=r) for t,r in ((.55,.9),(.7,1.),(.85,1.15))]; put('s4',1.0,PAP,-19,peak=False,maxlen=.5); put('s4',1.5,'2350',-24,maxlen=1.0,fade=.5)
put('s5',0,WH,-15); [put('s5',.14+i*.06,POP,-20,rate=.85+.08*i) for i in range(5)]; put('s5',1.14,IMP,-13,maxlen=1.,fade=.5); synth_sub('s5',1.14,-9); put('s5',2.62,PEN,-13,peak=False,maxlen=.5)
put('s6',0,'772',-13,maxlen=.9); synth_sub('s6',0,-9); put('s6',1.14,BIG,-9,maxlen=1.0,fade=.4); synth_sub('s6',1.14,-5); put('s6',1.6,SH,-11); put('s6',2.29,WH2,-16); put('s6',3.25,'2350',-23,maxlen=.5,fade=.2); put('s6',3.56,PEN,-11,peak=False,maxlen=.16,fade=.04); put('s6',3.67,PEN,-10,peak=False,maxlen=.16,fade=.04)
put('s7',0,WH,-14); put('s7',.62,AIR,-17,pan=-.5,maxlen=1.); put('s7',.7,POP,-15); put('s7',1.58,AIR,-17,pan=.5,maxlen=1.); put('s7',1.66,POP,-15); put('s7',3.3,IMP,-12,maxlen=1.2,fade=.5); synth_sub('s7',3.3,-8); put('s7',5.02,POP,-16,rate=.8); put('s7',5.3,PEN,-16,peak=False,maxlen=.3)
put('s8',0,WH2,-15); put('s8',.55,IMP,-10,maxlen=.9,fade=.4); synth_sub('s8',.55,-6); put('s8',.72,PEN,-13,peak=False,maxlen=.25)
put('s9',0,WH2,-16); put('s9',.98,'1486' if '1486' in sf else WH,-12); synth_sub('s9',1.0,-6,70,32,.8); [put('s9',t,PAP,-15,peak=False,pan=p,maxlen=.7) for t,p in ((.9,.5),(1.15,-.4),(1.4,.4))]; put('s9',2.52,WH,-12); put('s9',2.86,POP,-15); put('s9',4.56,IMP,-13,maxlen=.8,fade=.4); synth_sub('s9',4.56,-9)
put('s10',0,WH2,-16); put('s10',.6,SH,-10); synth_sub('s10',.64,-9); put('s10',1.25,WH,-17); [put('s10',2.14+i*.06,POP,-19,rate=.8+.1*i) for i in range(6)]; put('s10',2.75,AIR,-19,maxlen=.9); put('s10',2.98,CLK,-14)
put('s10',3.34,WH2,-14); put('s10',3.5,RIP,-10); put('s10',4.32,WH,-14); put('s10',4.55,BIG,-7,maxlen=1.6,fade=.7); synth_sub('s10',4.55,-4); put('s10',5.8,WH,-10)
put('s11',1.62,SW,-9); put('s11',1.82,'2596',-24,maxlen=.8,fade=.4); synth_sub('s11',1.62,-10); put('s11',2.55,PEN,-14,peak=False,maxlen=.38)
put('end',.02,IMP,-9,maxlen=1.7,fade=.9); synth_sub('end',0,-5); put('end',.26,SW,-13)
fx=fx[:N]
# music: hits full on "RUDE", muffles for the "no logo" letterbox, opens again on "Your brand"
m=load('mk/m/738.mp3'); mono=m[:SR*30].mean(1); h=480; en=np.sqrt(np.convolve(mono**2,np.ones(h)/h,'same')[::h]); lowm=np.abs(np.diff(en,prepend=0)).clip(0); per=60/97
don=np.maximum(np.diff(en,prepend=0),0); ph=max(np.arange(.03,per+.03,.01),key=lambda p: sum(don[int((p+k*per)*100)-1:int((p+k*per)*100)+2].max() for k in range(32)))
off=ph+per*32-.70; print('beat phase',round(ph,2)); mu=m[int(off*SR):int(off*SR)+N].copy()
mu/=np.sqrt((mu**2).mean()); t=np.arange(N)/SR
def lp(a,f):
    X=np.fft.rfft(a,axis=0); q=np.fft.rfftfreq(len(a),1/SR); return np.fft.irfft(X/(1+(q/f)**4)[:,None],n=len(a),axis=0).astype(np.float32)
mul=lp(mu,380); ramp=lambda a,b,d=.06: np.clip((t-a)/d,0,1)*np.clip((b-t)/d,0,1)
s9=st['s9']; muf=np.maximum(ramp(s9+.95,s9+2.55),ramp(st['s6']+.8,st['s6']+1.12)*.9)[:,None]; mu=mu*(1-muf)+mul*muf*1.25
g=np.clip((t-.66)/.03,0,1)*np.clip((TOT-.1-t)/1.2,0,1); mu*=g[:,None]
v=load('aud/voice.wav',1)[:,0]; v=np.pad(v,(0,max(0,N-len(v))))[:N]; vr=np.sqrt((v[np.abs(v)>.02]**2).mean()); v*=.16/vr
env=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,'same')); duck=1-.45*np.clip(env/.09,0,1); k=int(.12*SR); duck=np.convolve(duck,np.ones(k)/k,'same')
mu*=(.052*duck)[:,None]; fxd=fx*(.62*(1-.25*np.clip(env/.12,0,1)))[:,None]
mix=v[:,None]+mu+fxd; mix/=max(1,np.abs(mix).max()/.95) if False else 1
import wave
def w(p,a): f=wave.open(p,'wb'); f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR); i=(np.clip(a,-1,1)*8388607).astype('<i4'); f.writeframes(i.reshape(-1,1).view(np.uint8).reshape(-1,4)[:,:3].tobytes()); f.close()
w('aud/mix0.wav',mix*.8); db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9); vi=env>.05; print('voice %.1f music-under-voice %.1f fx %.1f dB'%(db(v[vi]),db(mu[vi]),db(fxd[vi])))
subprocess.run(['ffmpeg','-v','error','-y','-i','aud/mix0.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000','-c:a','pcm_s24le','aud/master.wav'],check=True)
