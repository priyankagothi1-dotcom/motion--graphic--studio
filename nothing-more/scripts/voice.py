#!/usr/bin/env python3
"""Voice-only soundtrack: places each phrase of src/vo.json, cleans and levels it -> public/audio/mix.wav"""
import json,os,subprocess,numpy as np,soundfile as sf
T=os.environ.get("TMPDIR","/tmp"); SR=48000; N=int(44.8*SR); v=json.load(open("src/vo.json"))
# 1. speech-only denoise with DeepFilterNet (github.com/Rikorose/DeepFilterNet release binary, path in DEEP_FILTER)
# 2. soft gate so room tone does not rise between words, then a little warmth, presence and levelling; still her own voice
ff=["ffmpeg","-v","error","-y","-i"]; os.makedirs(f"{T}/dfo",exist_ok=True)
subprocess.run(ff+[v["file"],"-ac","1","-ar",str(SR),f"{T}/vin.wav"],check=True)
subprocess.run([os.environ["DEEP_FILTER"],"--pf","-o",f"{T}/dfo",f"{T}/vin.wav"],check=True,stderr=subprocess.DEVNULL)
subprocess.run(ff+[f"{T}/dfo/vin.wav","-af",
 "highpass=f=80,agate=threshold=-33dB:ratio=2.6:range=0.04:attack=3:release=140:knee=6:detection=rms,equalizer=f=190:t=q:w=1:g=1,equalizer=f=320:t=q:w=1.2:g=-1.5,equalizer=f=3600:t=q:w=1:g=1.5,deesser=i=0.25,acompressor=threshold=-20dB:ratio=1.8:attack=12:release=160:makeup=1.5",f"{T}/v.wav"],check=True)
x,_=sf.read(f"{T}/v.wav"); d,_=sf.read(f"{T}/vin.wav"); y,_=sf.read(f"{T}/dfo/vin.wav"); P=4*SR//10
k=2*SR; lag=int(np.argmax(np.abs(np.correlate(y[k-P:3*k+P:4],d[k:3*k:4],"valid"))))*4-P; print("denoiser latency",round(lag/48,1),"ms")
x=np.roll(x,-lag); o=np.zeros(N); f=int(.02*SR); g=int(.16*SR); end=0; ph=v["phrases"]
for n,p in enumerate(ph):
    room=min([.15]+([ph[n+1]["in"]-p["out"]-.02,ph[n+1]["at"]-p["at"]-(p["out"]-p["in"])-.01] if n+1<len(ph) else []))
    a=x[int(p["in"]*SR):int((p["out"]+max(0,room))*SR)].copy(); a[:f]*=np.linspace(0,1,f)**2; a[-g:]*=np.linspace(1,0,g)**1.5
    i=int(p["at"]*SR); assert i>=end,p["id"]; end=i+len(a); o[i:end]+=a
sf.write(f"{T}/m.wav",np.c_[o,o],SR,subtype="FLOAT")
m=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",f"{T}/m.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
L=float(m[m.rindex("I:")+2:].split()[0]); os.makedirs("public/audio",exist_ok=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{T}/m.wav","-af",f"volume={-14.5-L}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=0,aresample={SR}","-c:a","pcm_s24le","public/audio/mix.wav"],check=True)
