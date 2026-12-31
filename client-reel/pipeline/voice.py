import json,subprocess,numpy as np,wave
SR=48000; SH=json.load(open('scripts/shots.json')); order=['s1','s2','s3','s4','s5','s6','s7','s8','s9','s10','s11']
# speech windows inside each source so room noise / the dropped "Okay" never leak
win={'s1':(1.30,2.95),'s4':(0,2.44),'s5':(2.70,6.12),'s7':(.33,6.08),'s8':(6.30,7.46),'s9':(1.05,6.40),'s10':(1.35,6.45),'s11':(.38,3.5)}
def af(n):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"prox/{n.rstrip('c')}.mov",'-af',
     'highpass=f=85,afftdn=nr=14:nf=-48:tn=1,anequalizer=c0 f=260 w=160 g=-2.5 t=1|c0 f=3400 w=1800 g=2.5 t=1|c0 f=10500 w=5000 g=2 t=1,deesser=i=0.35:m=0.5:f=0.5',
     '-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
out=[];pos=0;st={}
for s in order:
    d=SH[s]; n=round((d['out']-d['in'])*24)*2000; a=af(d['src']); i=round(d['in']*24)*2000; x=np.zeros(n,np.float32); y=a[i:i+n]; x[:len(y)]=y
    lo,hi=win.get(s,(d['in'],d['out'])); t=np.arange(n)/SR+round(d['in']*24)/24
    x=x*np.clip((t-lo)/.02+.0,0,1)*np.clip((hi-t)/.06,0,1)
    r=x[np.abs(x)>.02]; r=np.sqrt((r**2).mean()); x=x*(.13/r)   # match level clip to clip
    st[s]=pos/SR; out.append(x); pos+=n
v=np.concatenate(out); print(st,len(v)/SR); json.dump(st,open('aud/starts.json','w'))
wave_=wave.open('aud/v0.wav','wb'); wave_.setnchannels(1); wave_.setsampwidth(2); wave_.setframerate(SR); wave_.writeframes((np.clip(v,-1,1)*32767).astype('<i2').tobytes()); wave_.close()
subprocess.run(['ffmpeg','-v','error','-y','-i','aud/v0.wav','-af','acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4dB,acompressor=threshold=-12dB:ratio=4:attack=2:release=60,alimiter=limit=0.85','aud/voice.wav'],check=True)
