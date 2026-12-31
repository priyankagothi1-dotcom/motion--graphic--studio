"""Cinematic grade that mirrors the reference: teal-leaning shadows, warm protected skin, halation glow,
gobo window light on the background only, soft DOF fall-off. Works per frame with the subject matte."""
import cv2,numpy as np
W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def lum(x): return x@np.array([.2126,.7152,.0722],np.float32)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gobo(phase=0.,ang=-.32,period=330,seed=0):
    u=(yy*np.cos(ang)+xx*np.sin(ang))/period+phase
    s=.5+.5*np.sin(u*2*np.pi); s=smooth(.38,.72,s)
    v=(xx*np.cos(ang)-yy*np.sin(ang))/900+.3+seed
    m=smooth(.05,.3,.5+.5*np.sin(v*2*np.pi)) # mullion breaks
    return cv2.GaussianBlur((s*m).astype(np.float32),(0,0),16)
_v=np.clip(1-(((xx-W/2)/(W*.86))**2+((yy-H*.46)/(H*.72))**2)*.62,.32,1)[...,None]
def curve(x,pts):
    p=np.array(pts,np.float32); return np.interp(x,p[:,0],p[:,1]).astype(np.float32)
def grade(bgr,a,G,cfg):
    x=bgr[:,:,::-1].astype(np.float32)/255; a=a.astype(np.float32)/255
    a3=a[...,None]
    x=x*np.array(cfg.get('wb',(1,1,1)),np.float32)*cfg.get('ev',1.)
    # background: optical-looking defocus using a subject-free fill to avoid halos
    b=cfg.get('blur',7)
    inv=1-a; sm=lambda i,s:cv2.GaussianBlur(i,(0,0),s)
    hb=cv2.resize(x*inv[...,None],(W//2,H//2),interpolation=cv2.INTER_AREA); hi=cv2.resize(inv,(W//2,H//2),interpolation=cv2.INTER_AREA)
    nb=sm(hb,b/2)/(sm(hi,b/2)[...,None]+1e-3); wide=sm(hb,30)/(sm(hi,30)[...,None]+1e-3)
    k=smooth(.02,.35,sm(hi,b/2))[...,None]; nb=nb*k+wide*(1-k)
    bg=cv2.resize(nb,(W,H),interpolation=cv2.INTER_LINEAR)
    # rebuild the scene light: ambient drops, window slats lift it back
    amb=cfg.get('amb',.42); key=cfg.get('key',.62)
    L=(amb+key*G)[...,None]*np.array([1,1,1],np.float32)
    tint=np.array(cfg.get('shadow',(.80,.95,1.08)),np.float32)*(1-G[...,None])+np.array(cfg.get('light',(1.10,1.0,.84)),np.float32)*G[...,None]
    bg=np.clip(bg,0,1.2)**1.12*L*tint
    # subject: gentle S-curve, compressed highlights, slight slat spill
    fg=curve(np.clip(x,0,1.3),[(0,0),(.1,.055),(.3,.25),(.55,.53),(.8,.76),(1,.88),(1.3,.93)])*cfg.get('fg',.96)
    fg*=(.90+.14*G)[...,None]
    out=bg*(1-a3)+fg*a3
    # tone colour split
    l=lum(out)[...,None]; sh=1-smooth(0,.45,l); hl=smooth(.5,1,l)
    out=out+sh*np.array([-.012,.004,.016],np.float32)+hl*np.array([.02,.004,-.024],np.float32)
    # cobalt: keep hue, deepen; skin untouched
    sat=out.max(2)-out.min(2); blue=smooth(.05,.25,out[...,2]-np.maximum(out[...,0],out[...,1]))[...,None]*a3
    out=out*(1-blue)+blue*np.clip(out*np.array([.80,.92,1.0],np.float32),0,1)
    # halation / promist
    q=cv2.resize(out,(W//4,H//4),interpolation=cv2.INTER_AREA); h=q*smooth(.55,.95,lum(q))[...,None]
    h=sm(h,9)*np.array([1.05,.92,.80],np.float32)*.30+sm(h,34)*np.array([1.1,.86,.7],np.float32)*.26
    out=1-(1-np.clip(out,0,1))*(1-np.clip(cv2.resize(h,(W,H)),0,.8))
    out=out*_v
    return np.clip(out,0,1)
