"""NOTHING MORE - compositor.  python3 04_comp.py --w 540 --out ../previews/x.mp4 [--t0 0 --t1 44.5] [--still 3.2,8]"""
import sys,os,argparse,subprocess,json,time
from multiprocessing import Pool
from gfx import *; from timeline import *
C=ROOT+'/cache/'
# ------------------------------------------------------------------ look
GR={ # exposure, wb(r,g,b), contrast, green-to-olive strength
 'A':(1.03,(1.03,1,.95),.9,.42),'B':(1.02,(1.05,1,.92),.95,.45),'C':(1.02,(1.05,1,.92),.95,.45),'D':(1.06,(1.05,1,.93),.9,.5),'E':(1.05,(1.045,1,.93),.9,.55),'F':(1.05,(1.045,1,.93),.9,.55),
 'P':(.98,(1.05,1,.86),1.0,0),'Q':(1.12,(1.16,1.0,.60),1.0,0),'R':(1.55,(1.0,1,.95),.9,.35),
 'G':(1.14,(1.03,1,.94),.85,.45),'J':(.86,(1.05,1,.97),1.0,.80),'K':(.94,(1.04,1,.99),1.0,.78),'L':(1.07,(1.045,1,.93),.9,.55),'M':(.92,(1.03,1,.97),1.0,.78)}
LW=np.array([.2627,.678,.0593],np.float32)
def grade(x,s):
    ex,wb,ct,gs=GR[s]; x=x*(np.array(wb,np.float32)*ex); L=(x@LW)[...,None]
    r,g,b=x[...,0],x[...,1],x[...,2]; w=np.clip((g-np.maximum(r*.97,b))*6,0,1)*np.clip((g-b)*4,0,1)     # foliage only; skin (r>g) untouched
    sage=L*np.array([1.03,1.035,.74],np.float32); x=x+(sage-x)*(w*gs)[...,None]
    L=(x@LW)[...,None]; x=L+(x-L)*.94
    x=np.clip(x,0,1.4); y=x+ct*.55*x*(1-x)*(x-.44)*np.where(x<1,1,0)*1.3                                   # gentle S
    y=1-np.exp(-y*1.02-.62*y**3); y=y/0.84; y=np.where(y>.82,.82+(y-.82)/(1+2.2*(y-.82)),y)
    h=ss(.55,1.0,L); y=y*(1-h*np.array([0,.022,.085],np.float32)); return y*.985+np.array([.014,.016,.011],np.float32)
def smooth_bg_blur(x,keep,sig):
    """lens-style background blur with no subject halo: normalised blur of background pixels only."""
    q=2; h,w=x.shape[:2]; X=cv2.resize(x,(w//q,h//q),interpolation=cv2.INTER_AREA); K=cv2.resize(keep,(w//q,h//q),interpolation=cv2.INTER_AREA); wt=(1-K)+1e-3
    hl=1+2.5*ss(.75,1,X.max(2)); wt=wt*hl; n=cv2.GaussianBlur(X*wt[...,None],(0,0),sig/q); d=cv2.GaussianBlur(wt,(0,0),sig/q)[...,None]; return cv2.resize(n/d,(w,h),interpolation=cv2.INTER_LINEAR)
class Shot:
    def __init__(S,s): S.s=s; S.n=nframes(s); S.keys=mkeys(s); S.mc={}
    def _m(S,i):
        if i not in S.mc:
            if len(S.mc)>6: S.mc.clear()
            S.mc[i]=cv2.imread(f'{C}{S.s}_m/{i:04d}.png')[...,1:].astype(np.float32)/255
        return S.mc[i]
    def matte(S,i):
        if S.s in 'PQRJ': return np.zeros((1280,720,2),np.float32)
        a=max(k for k in S.keys if k<=i); b=min(k for k in S.keys if k>=i)
        if a==b: return S._m(a)
        g=lambda j:cv2.imread(f'{C}{S.s}/{j:04d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4); r=lambda j:cv2.resize(g(j),(360,640),interpolation=cv2.INTER_AREA); gi=r(i); f=(i-a)/(b-a); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); G=np.dstack(np.meshgrid(np.arange(720,dtype=np.float32),np.arange(1280,dtype=np.float32)))
        w=lambda j:cv2.remap(S._m(j),G+2*cv2.resize(cv2.GaussianBlur(D.calc(gi,r(j),None),(0,0),1),(720,1280)),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)   # flow-propagated roto keys
        return w(a)*(1-f)+w(b)*f
    def plate(S,i,W,dof=0,ext=1.0):
        i=min(max(i,0),S.n-1); im=cv2.imread(f'{C}{S.s}/{i:04d}.jpg')[...,::-1]; pw=min(im.shape[1],int(W*1.5)); 
        if pw<im.shape[1]: im=cv2.resize(im,(pw,pw*16//9),interpolation=cv2.INTER_AREA)
        x=im.astype(np.float32)/255; m=S.matte(i); x=grade(x,S.s)
        if dof:
            h,w=x.shape[:2]; sub=m[...,1]; d=m[...,0]; ref=np.average(d,weights=sub+1e-4); far=ss(.10,.38,ref-d); keep=np.clip(np.maximum(sub*1.15-.05,1-far),0,1); keep=cv2.resize(keep,(w,h),interpolation=cv2.INTER_LINEAR)
            bl=smooth_bg_blur(x,cv2.dilate(keep,np.ones((3,3))),dof*w/1080); x=bl+(x-bl)*keep[...,None]
        return x,m
def view(x,W,H,z,cx,cy,interp=cv2.INTER_LANCZOS4):
    h,w=x.shape[:2]; hz=.5/z; cx=min(max(cx,hz),1-hz); cy=min(max(cy,hz),1-hz); s=z*W/w; M=np.array([[s,0,W/2-cx*w*s+ (s-1)/2],[0,s,H/2-cy*h*s+(s-1)/2]]); return cv2.warpAffine(x,M,(W,H),flags=interp,borderMode=cv2.BORDER_REPLICATE)
def vT(z,cx,cy):   # plate-normalised(1080x1920) -> design space
    hz=.5/z; cx=min(max(cx,hz),1-hz); cy=min(max(cy,hz),1-hz); return np.array([[z,0,540-cx*1080*z],[0,z,960-cy*1920*z]])
def crisp(img,s,amt=1.0):
    """two-band luma detail recovery matched to the enlargement (s = output px per plate px); soft-limited so edges do not halo. No generated detail."""
    L=img@LW; a=L-cv2.GaussianBlur(L,(0,0),max(.7,.85*s)); b=L-cv2.GaussianBlur(L,(0,0),2.4*s); core=lambda d:np.sign(d)*np.maximum(np.abs(d)-.004,0)
    d=amt*(1.25*core(a)+.55*core(b)); img+=(.085*np.tanh(d/.085))[...,None]; return img
SHARP={s:(.45 if s in 'JKPQR' else 1.0) for s in GR}
# ------------------------------------------------------------------ camera tracking (background features only)
def track(s):
    p=f'{C}{s}_track.npy'
    if os.path.exists(p): return np.load(p)
    S=Shot(s); T=[np.eye(3)]; prev=None
    for i in range(S.n):
        g=cv2.imread(f'{C}{s}/{i:04d}.jpg',0); g=cv2.resize(g,(540,960),interpolation=cv2.INTER_AREA)
        if prev is not None:
            m=S.matte(i)[...,1]; bg=np.uint8(cv2.resize(cv2.dilate(m,np.ones((25,25))),(540,960))<.3)*255; 
            if s=='A': bg[:330]=0
            P=cv2.goodFeaturesToTrack(prev,400,.01,9,mask=bg); Q,ok,_=cv2.calcOpticalFlowPyrLK(prev,g,P,None,winSize=(25,25)); ok=ok.ravel()==1; M,_=cv2.estimateAffinePartial2D(P[ok],Q[ok],ransacReprojThreshold=1.0); T.append(np.vstack([M,[0,0,1]])@T[-1])
        prev=g
    T=np.array(T); D=np.diag([2,2,1.]); T=D@T@np.linalg.inv(D); k=np.hanning(9); k/=k.sum()
    Tp=np.pad(T,((4,4),(0,0),(0,0)),'edge'); T=np.stack([np.tensordot(k,Tp[i:i+9],1) for i in range(len(T))]); np.save(p,T); return T
# ------------------------------------------------------------------ light
@lru_cache(None)
def _ray(): 
    r=np.random.default_rng(5); a=r.normal(0,1,90).astype(np.float32); a=np.interp(np.linspace(0,89,900),np.arange(90),a); return cv2.GaussianBlur(a[None].astype(np.float32),(0,0),9).ravel()
@lru_cache(None)
def _polar(w,h,ox,oy): X,Y=np.meshgrid(np.arange(w)/w,np.arange(h)/w); dx,dy=X-ox,Y-oy; return np.arctan2(dy,dx).astype(np.float32),np.hypot(dx,dy).astype(np.float32)
def sun(img,t,amt,ox=-.15,oy=-.2,col=(1,.86,.62)):
    H,W=img.shape[:2]; w,h=180,320; a,r=_polar(w,h,ox,oy); R=_ray(); u=(a+1.2)*190+t*5; v=(a+1.2)*310-t*4; s=np.interp(u%899,np.arange(900),R)+.7*np.interp(v%899,np.arange(900),R); g=np.exp(-r*1.05)*(.85+.55*np.clip(s*1.5,-.9,1.2)); g=cv2.resize(cv2.GaussianBlur(g.astype(np.float32),(0,0),2),(W,H),interpolation=cv2.INTER_LINEAR)
    img+= (1-np.clip(img,0,1))*(g*amt*.42)[...,None]*np.array(col,np.float32)
def gobo(W,H,t,k,seeds=(0,1),sig=7):
    """moving shadow cast by the real palm silhouette, 0..1"""
    q=4; w,h=W//q,H//q; kk=k/q; o=np.zeros((h,w),np.float32); sw=1.6*np.sin(t*.9)+.8*np.sin(t*2.1+1)
    for (cx,cy,an,sc,fl) in ((1250,-80,-14,1.5,0),(-170,1120,10,1.3,1)): o=np.maximum(o,place(palm_blur(fl,sig)[...,3],w,h,cx+6*np.sin(t*.7),cy,an+sw,sc*1.5,kk,(.9,.2) if not fl else (.1,.2)))
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
def over(img,rgba): a=rgba[...,3:]; img*=1-a; img+=rgba[...,:3]
def fg_palm(img,t,k,spec,sig=9,dark=1.0):
    H,W=img.shape[:2]; q=4; sh=np.zeros((H//q,W//q,4),np.float32)
    for fl,cx,cy,an,sc in spec: r=place(palm_blur(fl,sig),W//q,H//q,cx,cy,an+1.2*np.sin(t*1.2+fl),sc*1.5,k/q,(.9,.2) if not fl else (.1,.2)); sh=sh*(1-r[...,3:])+r
    sh[...,:3]*=dark; over(img,cv2.resize(sh,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1))
def wall(img,p,k):
    """leaf-wipe: blades travel lower-left -> upper-right with real shutter blur"""
    H,W=img.shape[:2]; q=2; w,h=W//q,H//q; L=leafwall(); n=L.shape[0]; sc=2350/n*k/q; a=np.radians(-58); c,s=np.cos(a)*sc,np.sin(a)*sc; acc=np.zeros((h,w,4),np.float32); N=9
    for j in range(N):
        d=(-3150+(p+(j/N-.5)*.035)*6300)*k/q; cx,cy=w/2+np.cos(a)*d,h/2+np.sin(a)*d; acc+=cv2.warpAffine(L,np.array([[c,-s,cx-c*n*.75+s*n/2],[s,c,cy-s*n*.75-c*n/2]]),(w,h))/N
    over(img,cv2.resize(acc,(W,H),interpolation=cv2.INTER_LINEAR))
def ink(img,a,col=IVORY,shadow=.35,k=1):
    """set type into the picture: soft contact shadow, slight pick-up of scene light"""
    if a.max()<=0: return
    H,W=a.shape
    if shadow: q=4; s=cv2.GaussianBlur(cv2.resize(a,(W//q,H//q),interpolation=cv2.INTER_AREA),(0,0),9*k/q*1.6); img*=1-np.clip(cv2.resize(s,(W,H))*shadow*1.8,0,.55)[...,None]
    img*=(1-a*.97)[...,None]; img+=(a*.97)[...,None]*col
def lower(img,amt,y0=.64):
    H=img.shape[0]; g=ss(y0,.80,np.arange(H,dtype=np.float32)/H)*amt; img*=(1-g[:,None,None]*np.array([.92,.88,1.0],np.float32))
def sheen(img,mask,p,k,amt=.35):
    if not 0<p<1: return
    H,W=img.shape[:2]; X,Y=np.meshgrid(np.arange(W,dtype=np.float32)/k,np.arange(H,dtype=np.float32)/k); d=X+.45*Y; c=300+p*2000; img+=(np.exp(-((d-c)/85)**2)*mask*amt)[...,None]*np.array([1,.93,.78],np.float32)*np.clip(img+.15,0,1)
@lru_cache(None)
def grain(W,H):
    r=np.random.default_rng(9); k=W/1080; g=cv2.GaussianBlur(r.normal(0,1,(H+256,W+256)).astype(np.float32),(0,0),max(.5,.62*k)); return g/g.std()
def finish(img,i,vig=.20):
    H,W=img.shape[:2]; k=W/1080; q=8; s=cv2.resize(img,(W//q,H//q),interpolation=cv2.INTER_AREA); hl=np.clip(s-.68,0,1); b=cv2.GaussianBlur(hl,(0,0),16*k/q*1.5)*.6+cv2.GaussianBlur(hl,(0,0),60*k/q)*.6; b=b*np.array([1.05,.97,.82],np.float32)
    img+=(1-np.clip(img,0,1))*cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*.22
    y=np.linspace(-1,1,H,dtype=np.float32)[:,None]; x=np.linspace(-1,1,W,dtype=np.float32)[None]; img*=(1-vig*ss(.55,1.45,np.sqrt(x*x*.9+y*y*.85)))[...,None]
    r=np.random.default_rng(i); ox,oy=r.integers(0,256,2); g=grain(W,H)[oy:oy+H,ox:ox+W]; l=img.mean(2); img+=(g*.0125*(1-.6*np.clip(l,0,1)))[...,None]; return np.clip(img,0,1)
# ------------------------------------------------------------------ cameras: zoom, cx, cy over shot progress
def lerp(a,b,u): return a+(b-a)*u
CAM={'A':lambda u:(lerp(1.0,1.14,eio(u)*.5+u*.5),lerp(.48,.47,u),lerp(.55,.60,u)),'B':lambda u:(lerp(1.02,1.08,u),.50,.60),'C':lambda u:(lerp(1.08,1.14,u),.50,.64),'D':lambda u:(lerp(1.03,1.09,u),.53,.58),
 'E':lambda u:(lerp(1.10,1.20,u),.44,.68),'F':lambda u:(lerp(1.10,1.19,u),.50,.70),'G':lambda u:(lerp(1.02,1.10,u),.47,.55),'J':lambda u:(lerp(1.0,1.30,eio(u)),lerp(.5,.50,u),lerp(.5,.62,u)),
 'K':lambda u:(lerp(1.02,1.07,u),.50,.52),'L':lambda u:(lerp(1.22,1.28,u),.42,.69),'M':lambda u:(1.0,.5,.5),
 'P':lambda u:(lerp(1.0,1.07,u),.5,.5),'Q':lambda u:(lerp(1.0,1.07,u),.5,.45),'R':lambda u:(lerp(1.02,1.12,u),.5,.5)}
DOF=dict.fromkeys(SHOTS,0)          # no artificial background blur: the 720p sources need every pixel of real detail
SH={}; TR={}
def shot(s): 
    if s not in SH: SH[s]=Shot(s)
    return SH[s]
def base(s,t,W,H):
    d=SHOTS[s]; i=int(round((t-d['a'])*FPS)); u=np.clip((t-d['a'])/(d['b']-d['a']),0,1.07); x,m=shot(s).plate(i,W,DOF[s]); z,cx,cy=CAM[s](u); return crisp(view(x,W,H,z,cx,cy),z*W/x.shape[1],SHARP[s]).clip(0,None),view(m,W,H,z,cx,cy,cv2.INTER_LINEAR),vT(z,cx,cy),min(max(i,0),shot(s).n-1)
def tT(s,i,V):   # track in plate space then camera
    if s not in TR: TR[s]=track(s)
    return (np.vstack([V,[0,0,1]])@TR[s][i])[:2]
# ------------------------------------------------------------------ scenes
def sc_A(t,W,H,k):
    img,m,V,i=base('A',t,W,H); sun(img,t,.20); a=np.zeros((H,W),np.float32); T=tT('A',i,V)
    text(a,k,'It started',440,822,138,SERIFM,t,.75,4.55,tr=(-.02,.015),T=T,stag=.055,d=1.0); text(a,k,'with her.',560,934,138,ITAL,t,1.35,4.55,tr=(-.02,.015),T=T,stag=.055,d=1.0)
    occ=np.clip(m[...,1]*1.1,0,1); ink(img,a*(1-occ)*.93,OLIVE*.9,0,k)         # type sits on the garden wall, behind mother & daughter
    return img
def cap(img,k,t,lines,y,t0,t1,size=70,lh=76,f=SERIFM,stag=.022,gap=.35):
    a=np.zeros(img.shape[:2],np.float32)
    for j,l in enumerate(lines): text(a,k,l[0],540,y+j*lh,l[2] if len(l)>2 else size,l[1] if len(l)>1 and l[1] else f,t,t0+j*gap,t1,tr=(.0,.012),stag=stag,d=.75)
    ink(img,a,shadow=.55,k=k)
def sc_B(t,W,H,k):
    img,m,V,i=base('B',t,W,H); sun(img,t,.24,ox=.2); lower(img,.55*ss(5.0,5.5,t)); cap(img,k,t,[('Nothing More didn’t begin',),('with a business idea.',)],1498,5.1,7.25); return img
def sc_C(t,W,H,k):
    img,m,V,i=base('C',t,W,H); sun(img,t,.24,ox=.2); lower(img,.55*(1-.0*t)); cap(img,k,t,[('Nothing More didn’t begin',),('with a business idea.',)],1498,5.1,7.25); cap(img,k,t,[('It began with her.',ITAL,92)],1540,7.95,11.5); return img
def sc_D(t,W,H,k):
    img,m,V,i=base('D',t,W,H); sun(img,t,.26); lower(img,.55); cap(img,k,t,[('It began with her.',ITAL,92)],1540,7.95,11.5); return img
def sc_E(t,W,H,k):
    img,m,V,i=base('E',t,W,H); sun(img,t,.26); lower(img,.62); cap(img,k,t,[('Every time her skin felt dry,',),('I would moisturise it.',)],1498,12.3,15.35); return img
def sc_F(t,W,H,k):
    img,m,V,i=base('F',t,W,H); sun(img,t,.20); lower(img,.62); cap(img,k,t,[('But a few hours later,',),('the dryness would return.',)],1498,15.8,17.75); a=np.zeros((H,W),np.float32)
    hand(a,k,'A mother wanted',490,1462,164,t,18.0,20.3,1.0); hand(a,k,'something different.',580,1580,164,t,18.75,20.3,1.15); ink(img,a,shadow=.55,k=k); return img
def sc_G(t,W,H,k):
    img,m,V,i=base('G',t,W,H); sun(img,t,.30,ox=.9); lower(img,.60); cap(img,k,t,[('So, in my own little kitchen,',),('I started creating.',ITAL,78)],1498,20.3,22.5); return img
def zero_geom(k):
    px=int(round(900*k)); g,pad,bs=glyph(LIGHT,px,'0'); return g,pad,bs,px
@lru_cache(None)
def zero_counter(px):
    g,pad,bs=glyph(LIGHT,px,'0'); b=np.uint8(g>.5); ff=b.copy(); mk=np.zeros((b.shape[0]+2,b.shape[1]+2),np.uint8); cv2.floodFill(ff,mk,(0,0),1); hole=(1-ff).astype(np.float32); ys,xs=np.where(hole>0); return hole,(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,np.ptp(xs)/2,np.ptp(ys)/2
def ingr(s,l1,l2,t0,t1,y):
    def f(t,W,H,k):
        img,m,V,i=base(s,t,W,H); d=SHOTS[s]; sun(img,t,.10 if s!='R' else .22,ox=1.1,oy=-.1,col=(1,.84,.55)); lower(img,.35,.50); a=np.zeros((H,W),np.float32)
        text(a,k,l1,540,y,112,SERIF,t,d['a']+.02,d['b']-.02,tr=(0,.016),stag=.016,d=.5,out=.3); text(a,k,l2,540,y+112,128,ITAL,t,d['a']+.14,d['b']-.02,tr=(0,.016),stag=.02,d=.5,out=.3); ink(img,a,shadow=.35,k=k); return img
    return f
sc_P=ingr('P','Nourishing','butters',0,0,1400); sc_Q=ingr('Q','Natural','oils',0,0,1400); sc_R=ingr('R','Botanical','herbs',0,0,1400)
def sc_H(t,W,H,k):
    """0% ADDED WATER: the zero is an in-focus window in a defocused wall of the real plant -> push through it"""
    push=eio(np.clip((t-28.72)/1.25,0,1)); z=np.exp(push*np.log(15.)); j=sc_J(max(t,27.0),W,H,k,False)
    q=8; s=cv2.resize(j,(W//q,H//q),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),26*k/q*2); bg=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC); L=(bg@LW)[...,None]; img=L*OLIVE*1.75+OLIVE*.45
    g=gobo(W,H,t,k); img*=1-(g*.35)[...,None]; sun(img,t,.16,ox=1.1,oy=-.1)
    gl,pad,bs,px=zero_geom(k); hole,hx,hy,rx,ry=zero_counter(px); cx,cy=395*k,800*k
    X,Y=cx+(W/2-cx)*push,cy+(H/2-cy)*push; M=np.array([[z,0,X-hx*z],[0,z,Y-hy*z]]); yy,xx=np.mgrid[0:gl.shape[0],0:gl.shape[1]].astype(np.float32)
    op=eo((t-27.05)/1.15)
    if op>0:
        e=np.hypot((xx-hx)/(rx*1.05),(yy-hy)/(ry*1.02)); hm=hole if op>=1 else hole*np.clip((op*1.08-e)*30,0,1); hm=cv2.dilate(hm,np.ones((3,3))); mk=cv2.warpAffine(hm,M,(W,H),flags=cv2.INTER_LINEAR)[...,None]
        sh=cv2.resize(cv2.warpAffine(cv2.GaussianBlur(cv2.resize(hm,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),4*k),np.array([[z,0,(X-hx*z)/4-3*k*z],[0,z,(Y-hy*z)/4-3*k*z]]),(W//4,H//4)),(W,H)); jj=j*(1.06-.0*z)*(.5+.5*np.maximum(sh,ss(.1,.6,push)))[...,None]; img=img*(1-mk)+jj*mk
    ang=eio((t-26.60)/1.15); th=(np.arctan2(xx-hx,-(yy-hy))/(2*np.pi))%1; r0=gl*np.clip((ang*1.06-th)/.06,0,1); a=cv2.warpAffine(r0.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR)     # light travels round the 0
    b=np.zeros((H,W),np.float32); S2=np.array([[z,0,(X/k)-395*z],[0,z,(Y/k)-800*z]])
    text(b,k,'%',815,1000,500,LIGHT,t,26.95,99,T=S2,d=1.0); text(b,k,'ADDED WATER',540,1290,112,SERIF,t,27.15,99,tr=(.02,.13),trd=1.9,T=S2,stag=.04)
    fade=1-ss(.35,.8,push); al=np.maximum(a,b*fade); ink(img,al,IVORY,.30*(1-push),k); sheen(img,al,(t-27.6)/1.3,k,.5); return img.astype(np.float32)
def sc_J(t,W,H,k,txt=True):
    img,m,V,i=base('J',t,W,H); sun(img,t,.30,ox=1.1,oy=-.15); 
    top=1-ss(.18,.60,np.arange(H,dtype=np.float32)/H); img*=(1-.50*top[:,None,None]*ss(29.3,30.1,t))
    if txt: a=np.zeros((H,W),np.float32); text(a,k,'What I once made',540,420,96,SERIF,t,29.55,31.95,tr=(0,.012),stag=.018,d=.6); text(a,k,'for my little girl,',540,522,96,ITAL,t,29.8,31.95,tr=(0,.012),stag=.018,d=.6); text(a,k,'I’m now sharing with you.',540,640,76,SERIF,t,30.5,31.95,tr=(0,.012),stag=.018,d=.6); ink(img,a,shadow=.5,k=k)
    return img
def sc_K(t,W,H,k):
    img,m,V,i=base('K',t,W,H); d=m[...,0]; jar=m[...,1]; 
    top=1-ss(.22,.52,np.arange(H,dtype=np.float32)/H); g=gobo(W,H,t,k); bgk=1-ss(.30,.55,d)
    img*=(1-(.50*top[:,None]*(.35+.65*bgk))[...,None]); img*=1-(g*.20*(1-.6*jar))[...,None]; sun(img,t,.34,ox=1.15,oy=-.15)
    T=tT('K',i,V); fr=np.clip(ss(.35,.41,d)+jar,0,1)                # foreground blades + jar occlude the name
    a=np.zeros((H,W),np.float32); text(a,k,'Introducing',540,388,72,ITAL,t,32.55,34.35,tr=(.0,.05)); text(a,k,'Waterless Whipped Body Lotion',540,335,70,SERIF,t,34.75,99,tr=(-.01,.010),stag=.018); text(a,k,'FOR DRY SKIN',540,396,31,SANS,t,35.3,99,tr=(.12,.34),trd=1.6); ink(img,a,shadow=.4,k=k)
    w=eio((t-32.95)/1.5); a=np.zeros((H,W),np.float32)
    if w>0: logo_stamp(a,k,'word',540,452+14*(1-w),960,1,w); ink(img,a*(1-fr*.96),shadow=.55,k=k)
    img*=1+(.05*jar*ss(32.3,33.6,t))[...,None]; sheen(img,jar,(t-33.5)/1.7,k,.24); sheen(img,a*(1-fr),(t-34.3)/1.5,k,.5)
    return img
def sc_L(t,W,H,k):
    img,m,V,i=base('L',t,W,H); sun(img,t,.36); lower(img,.62); cap(img,k,t,[('“How does it feel?”',ITAL,80)],1498,37.25,38.55,stag=.02); cap(img,k,t,[('“Soft.”',ITAL,118)],1540,38.78,99,stag=.03); return img
HERO='K'      # end card uses the true-4K product clip (played in reverse for a fresh camera move); set to 'M' for the 720p granite clip
def hero_plate(f,W):
    """fractional-frame plate: optical-flow retime between two real 4K frames"""
    i=int(f); r=f-i; S=shot(HERO); x0,m0=S.plate(i,W,0)
    if r<.03: return x0,m0
    x1,m1=S.plate(i+1,W,0); h,w=x0.shape[:2]; g=lambda x:cv2.cvtColor((cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA).clip(0,1)*255).astype(np.uint8),cv2.COLOR_RGB2GRAY); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); A,B=g(x0),g(x1)
    G=np.dstack(np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))); up=lambda fl:cv2.resize(cv2.GaussianBlur(fl,(0,0),2.5),(w,h))*(w/540)
    q=lambda x,fl:cv2.remap(x,G+fl,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return q(x0,r*up(D.calc(B,A,None)))*(1-r)+q(x1,(1-r)*up(D.calc(A,B,None)))*r,m0*(1-r)+m1*r
_jb=None
def jarbox():
    """smoothed jar+lid bounding box over the shot (plate-normalised): centre-x, bottom-y"""
    global _jb
    if _jb is None:
        S=shot(HERO); P=[]
        for i in S.keys: m=np.uint8(S._m(i)[...,1]>.5); n,lb,st,_=cv2.connectedComponentsWithStats(m); b=st[1+np.argmax(st[1:,4])]; P.append(((b[0]+b[2]/2)/720,(b[1]+b[3])/1280))
        P=np.array(P); _jb=[np.polyfit(S.keys,P[:,j],3) for j in (0,1)]
    return _jb
def sc_M(t,W,H,k):
    d=SHOTS['M']; i=int(round((t-d['a'])*FPS)); i=154-min(i,153)*104/153 if HERO=='K' else i; x,m=hero_plate(i,W); u=(t-d['a'])/5.05; z=lerp(1.20,1.27,eo(u)); jx,jy=[float(np.polyval(c,min(i,shot(HERO).n-1))) for c in jarbox()]; h,w=x.shape[:2]
    def V(a,f): h,w=a.shape[:2]; s=z*W/w; return cv2.warpAffine(a,np.array([[s,0,W*.50-jx*w*s],[0,s,H*.772-jy*h*s]]),(W,H),flags=f,borderMode=cv2.BORDER_REFLECT_101)
    img=crisp(V(x,cv2.INTER_LANCZOS4),z*W/w,.5 if HERO=='K' else 1.0).clip(0,None); M_=V(m,cv2.INTER_LINEAR); jar=np.clip(M_[...,1]*1.12-.06,0,1)*(np.arange(H)/H<.80)[:,None].astype(np.float32); img*=(1-.75*ss(.80,.97,np.arange(H,dtype=np.float32)/H))[:,None,None]; p=eio((t-39.75)/1.5)
    L=(img@LW)[...,None]; yy=(np.arange(H,dtype=np.float32)/H)[:,None]; xx=(np.arange(W,dtype=np.float32)/W)[None]; glow=np.exp(-(((xx-.5)/.42)**2+((yy-.60)/.20)**2))
    topk=1-ss(.38,.60,yy); tgt=OLIVE*(1+ .95*glow)[...,None]+ (L-.35)*OLIVE*(.95*(1-.85*topk))[...,None]; stone=(ss(.60,.68,yy)*(1-ss(.84,1.0,yy)))*(0 if HERO=='K' else 1); tgt=tgt*(1-.75*stone[...,None])+img*np.array([.46,.50,.36],np.float32)*.75*stone[...,None]   # keep the real granite, shadow and reflection under the jar
    tgt*=(1-.45*ss(.80,1.0,yy))[...,None]; tgt=tgt+(tgt.mean(2,keepdims=True)*np.array([1.03,1.10,.80],np.float32)-tgt)*.35
    sunny=img.copy(); sun(sunny,t,.30,ox=1.1); jl=img*(1-.0*p); sheenm=jar; out_=sunny*(1-p)+tgt*p; out_=out_*(1-jar[...,None])+(sunny*(1-.55*p)+jl*.55*p)*jar[...,None]; img=out_.astype(np.float32)
    g=gobo(W,H,t,k); img*=1-(g*.22*(1-.55*jar))[...,None]; sheen(img,jar,(t-41.2)/1.8,k,.22)
    a=np.zeros((H,W),np.float32); q=eo((t-40.15)/1.0); w_=eio((t-40.3)/1.25)
    if q>0: logo_stamp(a,k,'leaf',540,268+10*(1-q),760,float(q))
    if w_>0: logo_stamp(a,k,'word',540,268+163*760/680,760,1,w_)
    r=eio((t-41.0)/1.1)
    if r>0: logo_stamp(a,k,'tag',540,268+255*760/680,760,.92,r)
    text(a,k,'Waterless Whipped Body Lotion',540,672,58,SERIF,t,41.35,99,tr=(0,.014),stag=.018); text(a,k,'Made with love. Nothing More.',540,752,58,ITAL,t,41.85,99,tr=(0,.014),stag=.018); text(a,k,'NOW LIVE',540,1586,42,SANS,t,42.45,99,tr=(.18,.42),trd=1.5); ink(img,a,shadow=.15,k=k)
    ln=eo((t-42.4)/1.0); 
    if ln>0: y=int(1522*k); x0,x1=int((540-60*ln)*k),int((540+60*ln)*k); img[y:y+max(1,int(1.6*k)),x0:x1]=TERRA
    return img
ORD=[('A',sc_A,0),('B',sc_B,.30),('C',sc_C,.20),('D',sc_D,.30),('E',sc_E,.33),('F',sc_F,.33),('G',sc_G,.33),('P',sc_P,0),('Q',sc_Q,.16),('R',sc_R,.16),('H',sc_H,.30),('J',sc_J,0),('K',sc_K,.33),('L',sc_L,.33),('M',sc_M,.30)]
ST={s:SHOTS[s]['a'] for s in SHOTS}; ST['H']=26.565; ST['J']=29.97
def frame(i,W):
    H=W*16//9; k=W/1080; t=i/FPS; j=max(n for n,(s,_,_) in enumerate(ORD) if ST[s]<=t+1e-6); s,fn,xf=ORD[j]; img=fn(t,W,H,k)
    if xf and t<ST[s]+xf: p=float(ss(0,1,(t-ST[s]+1/FPS)/(xf+1/FPS))); prev=ORD[j-1][1](t,W,H,k); img=np.sqrt(np.clip(prev,0,None)**2*(1-p)+np.clip(img,0,None)**2*p)   # film-style (energy) dissolve
    if s=='K' : img+= (1-np.clip(img,0,1))*.34*np.exp(-((t-32.33)/.20)**2)*np.array([1,.90,.70],np.float32)
    wp=(t-22.0)/1.08
    if 0<wp<1: wall(img,wp,k)
    return finish(img.astype(np.float32),i,.20)
def enc(path,W,crf,pre): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le' if crf<12 else 'rgb24','-s',f'{W}x{W*16//9}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','2','-preset',pre,'-crf',str(crf),'-pix_fmt','yuv420p10le' if crf<12 else 'yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',path],stdin=subprocess.PIPE)
def seg(a):
    f0,f1,W,path,hq=a
    if os.path.exists(path): return path
    p=enc(path+'.tmp.mkv',W,8 if hq else 17,'veryfast')
    for i in range(f0,f1): im=frame(i,W); p.stdin.write(((im*65535).astype(np.uint16) if hq else (im*255+.5).astype(np.uint8)).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(path+'.tmp.mkv',path); return path
if __name__=='__main__':
    A=argparse.ArgumentParser(); A.add_argument('--w',type=int,default=540); A.add_argument('--out'); A.add_argument('--t0',type=float,default=0); A.add_argument('--t1',type=float,default=DUR); A.add_argument('--still'); A.add_argument('--segdir'); A.add_argument('--hq',type=int,default=0); A.add_argument('--j',type=int,default=4); A=A.parse_args()
    for s in 'AK':
        if not A.still: TR[s]=track(s)
    if A.still:
        ts=[float(x) for x in A.still.split(',')]
        with Pool(A.j) as p: fs=p.starmap(frame,[(int(round(x*FPS)),A.w) for x in ts],chunksize=1)
        for x,f in zip(ts,fs): cv2.imwrite(f'{A.out}_{x:05.2f}.png',(f[...,::-1]*255+.5).astype(np.uint8))
        sys.exit()
    f0,f1=int(round(A.t0*FPS)),int(round(A.t1*FPS)); sd=A.segdir or C+f'seg_{A.w}'; os.makedirs(sd,exist_ok=True); n=30; J=[(i,min(i+n,f1),A.w,f'{sd}/{i:05d}.mkv',A.hq) for i in range(f0,f1,n)]; t=time.time()
    with Pool(A.j) as p:
        for q,_ in enumerate(p.imap(seg,J)): print(q+1,'/',len(J),round(time.time()-t),flush=True)
    open(sd+'/list.txt','w').write(''.join(f"file '{os.path.abspath(j[3])}'\n" for j in J))
