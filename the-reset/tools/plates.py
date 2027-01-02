"""Builds graded, reframed, speed-ramped plates from source/ using edl.json.
   python3 tools/plates.py [id ...]"""
import cv2, json, sys, os, subprocess, numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); M=os.environ.get('MODELS','models')
edl=json.load(open(R+'/tools/edl.json')); FPS=edl['fps']; cv2.setNumThreads(2)
W,H=1440,2560

# ---- grade -------------------------------------------------------------
GR={'run':dict(exp=.96,con=1.16,sat=.84,green=.62,shad=(.985,1.0,1.045),hi=(1.01,1.0,.985),roll=.90),
    'path':dict(wb=(.98,1.0,1.13),exp=1.22,con=1.10,sat=.66,green=.42,shad=(.97,1.0,1.08),hi=(.99,1.0,1.03),roll=.92),
    'drink':dict(exp=.90,con=1.14,sat=.80,green=.84,shad=(.98,1.0,1.05),hi=(1.01,1.0,.985),roll=.90),
    'elevator':dict(exp=1.02,con=1.12,sat=.82,green=.8,shad=(.97,1.0,1.06),hi=(1.0,1.0,1.0),roll=1.02)}
def grade_fn(rgb,g):
    x=np.clip(rgb*g['exp']*np.array(g.get('wb',(1,1,1))),0,1.2); L=(x*[.2126,.7152,.0722]).sum(-1,keepdims=True)
    hue_g=np.clip((x[...,1:2]-np.maximum(x[...,0:1],x[...,2:3]))*6,0,1)      # only true greens
    yel=np.clip((np.minimum(x[...,0:1],x[...,1:2])-x[...,2:3]-.18)*3,0,1)*np.clip(1-(x[...,0:1]-x[...,1:2])*9,0,1)
    k=np.maximum(hue_g,yel*.8); s=g['sat']*(1-k)+g['green']*k
    skin=np.clip((x[...,0:1]-x[...,1:2])*7,0,1)*np.clip((x[...,1:2]-x[...,2:3])*12,0,1); s=s*(1-skin)+(.97 if 'wb' not in g else .5)*skin
    x=L+(x-L)*s
    y=np.clip(x,0,None); piv=.40; y=piv*(y/piv)**g['con']                     # contrast about mid grey
    t=.62; over=np.clip(y-t,0,None); m=g['roll']-t; y=np.where(y>t,t+m*(1-np.exp(-over/m)),y)
    L2=np.clip((y*[.2126,.7152,.0722]).sum(-1,keepdims=True),0,1)
    y=y*(np.array(g['shad'])*(1-L2)+np.array(g['hi'])*L2)
    return np.clip(y,0,1)
_L={}
def lut(name):
    if name not in _L:
        n=33;a=np.linspace(0,1,n);b,gg,r=np.meshgrid(a,a,a,indexing='ij');c=grade_fn(np.stack([r,gg,b],-1),GR[name])
        p=f'{R}/tools/luts';os.makedirs(p,exist_ok=True)
        with open(f'{p}/{name}.cube','w') as f:
            f.write(f'TITLE "THE RESET {name}"\nLUT_3D_SIZE {n}\n');np.savetxt(f,c.reshape(-1,3),'%.5f')
        _L[name]=1
    return lambda bgr: (grade_fn(bgr[...,::-1].astype(np.float32)/255,GR[name])[...,::-1]*255).astype(np.float32)

# ---- footage -----------------------------------------------------------
class Clip:
    def __init__(s,p,rot,t0,t1):
        c=cv2.VideoCapture(f'{R}/source/{p}'); s.fps=c.get(5); s.i0=max(0,int(t0*s.fps)-16); i1=int(t1*s.fps)+18
        s.f=[];i=0
        while i<i1:
            ok,f=c.read()
            if not ok:break
            if i>=s.i0: s.f.append(cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE) if rot=='cw' else f)
            i+=1
        s.dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.fl={}
    def flow(s,i):
        if i not in s.fl:
            h,w=s.f[i].shape[:2]; a,b=[cv2.resize(cv2.cvtColor(s.f[k],6),(w//2,h//2),interpolation=3) for k in (i,i+1)]
            s.fl[i]=[cv2.resize(s.dis.calc(*p,None),(w,h))*2 for p in ((a,b),(b,a))]
            for k in [k for k in s.fl if k<i-20]: del s.fl[k]
        return s.fl[i]
    def at(s,t):
        x=min(max(t*s.fps-s.i0,0),len(s.f)-1.001); i=int(x); a=x-i
        if a<.03: return s.f[i].astype(np.float32)
        if a>.97: return s.f[i+1].astype(np.float32)
        f,b=s.flow(i); h,w=s.f[i].shape[:2]; gy,gx=np.mgrid[0:h,0:w].astype(np.float32)
        A=cv2.remap(s.f[i],gx-f[...,0]*a,gy-f[...,1]*a,1,borderMode=1); B=cv2.remap(s.f[i+1],gx-b[...,0]*(1-a),gy-b[...,1]*(1-a),1,borderMode=1)
        return A.astype(np.float32)*(1-a)+B.astype(np.float32)*a
def faces(clip):
    d=cv2.FaceDetectorYN.create(M+'/yunet.onnx','',(960,540),.5);P=[]
    for f in clip.f:
        _,r=d.detect(cv2.resize(f,(960,540)))
        P.append([np.nan]*2 if r is None else [2*(lambda b:b[0]+b[2]/2)(max(r,key=lambda q:q[2]*q[3])),2*(lambda b:b[1]+b[3]/2)(max(r,key=lambda q:q[2]*q[3]))])
    P=np.array(P,float);n=np.arange(len(P))
    for k in (0,1): o=~np.isnan(P[:,k]); P[:,k]=gaussian_filter1d(np.interp(n,n[o],P[o,k]),3.2)
    return P
def build(p):
    ks=np.array(p['keys'],float); T=PchipInterpolator(ks[:,0],ks[:,1]); c=Clip(p['src'],p.get('rotate'),ks[0,1],ks[-1,1]); g=lut(p['lut'])
    fh,fw=c.f[0].shape[:2]; full=p['crop']=='full'; asp=p.get('aspect',9/16); ow,oh=(1620,912) if full else (W,int(round(W/asp/2))*2)
    F=faces(c) if p['crop']=='face' else None
    out=f"{R}/public/plates/{p['id']}.mp4"
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','13','-preset','fast','-pix_fmt','yuv420p','-g','10','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    frames=[]
    for n in range(p['frames']):
        t=float(T(min(n,ks[-1,0]))); dt=float(T(min(n+1,ks[-1,0])))-t; span=dt*.5; k=max(1,min(9,int(round(span*c.fps*2.2)))) if dt*FPS>1.15 else 1
        im=sum(c.at(t+span*j/k) for j in range(k))/k
        if full: im=cv2.resize(im,(ow,oh),interpolation=cv2.INTER_LANCZOS4)
        else:
            ch=fh/p['zoom']; cw=ch*asp
            if cw>fw: cw=fw/p['zoom'];ch=cw/asp
            cx,cy=p.get('cx',.5)*fw,fh/2
            if F is not None:
                x=min(max(t*c.fps-c.i0,0),len(F)-1); cx=np.interp(x,np.arange(len(F)),F[:,0])+(.5-p['faceX'])*cw; cy=np.interp(x,np.arange(len(F)),F[:,1])+.06*ch
            cx=np.clip(cx,cw/2,fw-cw/2);cy=np.clip(cy,ch/2,fh-ch/2); s=ow/cw
            im=cv2.warpAffine(im,np.float32([[s,0,(cw/2-cx)*s],[0,s,(ch/2-cy)*s]]),(ow,oh),flags=cv2.INTER_LANCZOS4,borderMode=1)
        im=np.clip(im,0,255); im=g(im); im=im+.45*(im-cv2.GaussianBlur(im,(0,0),2.6)); im=np.clip(im,0,255).astype(np.uint8)
        ff.stdin.write(im.tobytes()); 
        if p.get('matte'): frames.append(im)
    ff.stdin.close();ff.wait();print(p['id'],'ok',flush=True)
    if p.get('matte'): matte(p['id'],frames)
def birefnet():
    import onnxruntime as o; so=o.SessionOptions(); so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False; s=o.InferenceSession(M+'/birefnet.onnx',so); n=s.get_inputs()[0].name
    def f(bgr):
        x=cv2.resize(bgr,(1024,1024),interpolation=3)[...,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
        y=s.run(None,{n:x})[-1][0,0]
        if y.min()<-.01 or y.max()>1.01: y=1/(1+np.exp(-y))
        return cv2.resize(y,bgr.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
    return f
def matte(pid,fr):
    m=birefnet(); A=np.stack([cv2.resize(m(cv2.resize(f,(720,1280),interpolation=3)),(720,1280)).astype(np.float16) for f in fr]).astype(np.float32); d=f'{R}/public/plates/{pid}_subject'; os.makedirs(d,exist_ok=True)
    A=gaussian_filter1d(A,.6,axis=0)
    for i,(f,a) in enumerate(zip(fr,A)):
        a=np.clip((cv2.resize(a,(W,H),interpolation=2)-.08)/.84,0,1); cv2.imwrite(f'{d}/{i:03d}.webp',np.dstack([f,(a*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,92])
    print(pid,'matte ok',flush=True)
if __name__=='__main__':
    for p in edl['plates']:
        if len(sys.argv)<2 or p['id'] in sys.argv[1:]: build(p)
