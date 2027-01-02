#!/usr/bin/env python3
"""Voice-only soundtrack: places each phrase of src/vo.json, cleans and levels it -> public/audio/mix.wav"""
import json,os,subprocess,numpy as np,soundfile as sf
T=os.environ.get("TMPDIR","/tmp"); SR=48000; N=int(44.8*SR); v=json.load(open("src/vo.json"))
# rumble out, light hiss reduction, a little warmth and presence, gentle levelling; still her own voice
subprocess.run(["ffmpeg","-v","error","-y","-i",v["file"],"-ac","1","-ar",str(SR),"-af",
 "highpass=f=80,afftdn=nr=8:nf=-52,equalizer=f=190:t=q:w=1:g=1,equalizer=f=320:t=q:w=1.2:g=-1.5,equalizer=f=3600:t=q:w=1:g=1.5,deesser=i=0.25,acompressor=threshold=-22dB:ratio=2.5:attack=12:release=160:makeup=2",f"{T}/v.wav"],check=True)
x,_=sf.read(f"{T}/v.wav"); o=np.zeros(N); f=int(.03*SR); end=0
for p in v["phrases"]:
    a=x[int(p["in"]*SR):int(p["out"]*SR)].copy(); a[:f]*=np.linspace(0,1,f)**2; a[-f:]*=np.linspace(1,0,f)**2
    i=int(p["at"]*SR); assert i>=end,p["id"]; end=i+len(a); o[i:end]+=a
sf.write(f"{T}/m.wav",np.c_[o,o],SR,subtype="FLOAT")
m=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",f"{T}/m.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
L=float(m[m.rindex("I:")+2:].split()[0]); os.makedirs("public/audio",exist_ok=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{T}/m.wav","-af",f"volume={-14.5-L}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=0,aresample={SR}","-c:a","pcm_s24le","public/audio/mix.wav"],check=True)
