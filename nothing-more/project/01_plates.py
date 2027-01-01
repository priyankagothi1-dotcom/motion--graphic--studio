"""Restoration plates. 720p clips: multi-frame super-resolution (flow-aligned temporal fusion of REAL
neighbouring frames -> 1440x2560, nothing hallucinated). 4K HDR clips: HLG->SDR tonemap + flow retime."""
import sys,os,subprocess,numpy as np,cv2
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(__file__)); from timeline import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); cv2.setNumThreads(1)
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=pc,format=rgb24"
def probe(c):
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,nb_frames','-of','csv=p=0',f'{ROOT}/raw/{c}'],capture_output=True,text=True).stdout.strip().split(',')
    n,d=o[0].split('/'); return float(n)/float(d),int(o[1])
def decode(c,t0,n,hdr,crop=None):
    fps,N=probe(c); s=max(0,int(round(t0*fps)))
    w,h=(2160,3840) if hdr else (720,1280)
    if crop is not None:
        iw,ih=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f'{ROOT}/raw/{c}'],capture_output=True,text=True).stdout.strip().strip(',').split(','))
        h=ih; w=ih*9//16//2*2; x=int(min(max(crop*iw-w/2,0),iw-w))
    vf=f"select='gte(n\\,{s})',setpts=N/{fps}/TB"+(f',crop={w}:{h}:{x}:0,format=rgb24' if crop is not None else ','+TM if hdr else ',format=rgb24')
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{ROOT}/raw/{c}','-vf',vf,'-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3),fps,s
def dis(p=cv2.DISOPTICAL_FLOW_PRESET_MEDIUM): return cv2.DISOpticalFlow_create(p)
def grid(h,w): return np.dstack(np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)))
def sr(frames,i,rad):
    g=lambda f:cv2.cvtColor(f,cv2.COLOR_RGB2GRAY); D=dis(); base=frames[i]; h,w=base.shape[:2]; W,H=2*w,2*h
    ref=cv2.resize(base,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); acc=ref.copy(); ws=np.ones((H,W),np.float32)
    G=grid(h,w); rb=cv2.GaussianBlur(base,(0,0),1.3).astype(np.float32); g0=g(base); D=dis(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    GH=(grid(H,W)+.5)/2-.5
    for k in range(-rad,rad+1):
        j=i+k
        if k==0 or j<0 or j>=len(frames): continue
        fl=D.calc(g0,g(frames[j]),None)
        lo=cv2.remap(frames[j],G+fl,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)   # consistency test at native res
        d=np.abs(cv2.GaussianBlur(lo,(0,0),1.3).astype(np.float32)-rb).max(2)
        wt=cv2.resize(np.exp(-(d/7.0)**2)*float(np.exp(-(k/(rad*.8))**2)),(W,H),interpolation=cv2.INTER_LINEAR)
        nb=cv2.remap(frames[j],GH+cv2.resize(fl,(W,H),interpolation=cv2.INTER_LINEAR),None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        acc+=nb.astype(np.float32)*wt[...,None]; ws+=wt
    ws=ws[...,None]
    o=acc/ws
    # deconvolution-style two-band detail recovery, clamped so edges do not ring
    o2=o+0.65*(o-cv2.GaussianBlur(o,(0,0),1.5))+0.30*(o-cv2.GaussianBlur(o,(0,0),4))
    k=np.ones((3,3),np.uint8); lo=cv2.erode(o,k,iterations=2)-5; hi=cv2.dilate(o,k,iterations=2)+5
    return np.clip(np.minimum(np.maximum(o2,lo),hi),0,255).astype(np.uint8)
def interp(a,b,f):
    if f<.02: return a
    if f>.98: return b
    h,w=a.shape[:2]; s=4; q=lambda x:cv2.cvtColor(cv2.resize(x,(w//s,h//s),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY)
    D=dis(); A,B=q(a),q(b); up=lambda fl:cv2.resize(cv2.GaussianBlur(fl,(0,0),1.5),(w,h))*s
    ab,ba=up(D.calc(A,B,None)),up(D.calc(B,A,None)); G=grid(h,w)
    # bidirectional splat approximation
    wa=cv2.remap(a,G+f*((1-f)*ba-f*ab) if False else G+f*ba,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    wb=cv2.remap(b,G+(1-f)*ab,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return np.clip(wa*(1-f)+wb*f,0,255).astype(np.uint8)
def job(a):
    s,lo,hi=a; d=SHOTS[s]; crop=d.get('crop'); hdr=d['clip'].endswith('.mov') or crop is not None; fps,N=probe(d['clip']); out=f'{ROOT}/cache/{s}'; os.makedirs(out,exist_ok=True)
    todo=[i for i in range(lo,hi) if not os.path.exists(f'{out}/{i:04d}.jpg')]
    if not todo: return
    pos=lambda i:min((d['t']+i/FPS*d['speed'])*fps,N-1.01); rad=0 if hdr else 3
    s0=max(0,int(pos(todo[0]))-rad); n=int(pos(todo[-1]))+rad+3-s0
    F,_,s0=decode(d['clip'],s0/fps+1e-6,n,hdr,crop)
    memo={}
    for i in todo:
        p=pos(i)-s0; p=min(p,len(F)-1)
        if hdr: im=interp(F[int(p)],F[min(int(p)+1,len(F)-1)],p-int(p))
        elif fps<100:   # 60fps hero: SR both neighbours, then retime
            a0=int(p); b0=min(a0+1,len(F)-1)
            for q in (a0,b0):
                if q not in memo: memo[q]=sr(F,q,rad)
            for q in list(memo):
                if q<a0: del memo[q]
            im=interp(memo[a0],memo[b0],p-a0)
        else: im=sr(F,int(round(p)),rad)
        cv2.imwrite(f'{out}/{i:04d}.jpg',im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])
if __name__=='__main__':
    sel=sys.argv[1] if len(sys.argv)>1 else ''.join(SHOTS); J=[]
    for s in sel:
        c=10 if SHOTS[s]['clip'].endswith('.mov') else 18; n=nframes(s)
        J+=[(s,i,min(i+c,n)) for i in range(0,n,c)]
    with Pool(4) as p:
        for k,_ in enumerate(p.imap_unordered(job,J)): print(k+1,'/',len(J),flush=True)
