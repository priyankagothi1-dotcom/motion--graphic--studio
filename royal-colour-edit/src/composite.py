"""Places the original saree photographs into the rendered palace, per frame, at full output resolution.
usage: composite.py shot rendersdir cutoutsdir outdir W H start end [step]"""
import sys,os,importlib,cv2,OpenEXR,numpy as np
H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,H_+'/../scenes']
shot,rd,cd,od=sys.argv[1:5]; W,H,a,b=map(int,sys.argv[5:9]); st=int(sys.argv[9]) if len(sys.argv)>9 else 1
S=importlib.import_module(shot); cv2.setNumThreads(2)
NAMES=['01-bottle-green','02-deep-purple','03-wine-maroon','04-peacock-blue','05-lime-green','06-mustard-yellow','07-lavender','08-deep-teal']
PX,HEM,CX,CARD_Y,RELIEF=1.68/1373,1508,530,-.38,.11
K=3; cut={}
def card(i,sc):
    """cutout as premultiplied float, prefiltered to the size it is seen at"""
    lv=max(0,min(4,int(np.floor(np.log2(1/max(sc,1e-3))+.25))))
    if (i,lv) not in cut:
        if len(cut)>5: cut.clear()
        c=cv2.imread(f'{cd}/{NAMES[i]}_cut.png',-1).astype('f4')/255; c[...,:3]*=c[...,3:]
        if lv: c=cv2.resize(c,None,fx=.5**lv,fy=.5**lv,interpolation=cv2.INTER_AREA)
        d=cv2.imread(f'{H_}/../assets/depth-maps/{NAMES[i]}.png',-1).astype('f4')/65535-.5
        cut[i,lv]=(c,d)
    return cut[i,lv]+(K*.5**lv,)
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def place(i,q):
    cx,cy,cz=q['cam']; D=CARD_Y-cy; f=q['lens']/36*H; k=f/D
    X0=W/2+(i*S.BAY-cx)*k; Y0=H/2+(cz)*k+q['shift']*H          # screen position of the hem centre
    if X0+.7*k<0 or X0-.7*k>W: return None
    s=k*PX                                                    # output px per source px
    c,d,m=card(i,s/K)
    u=(xx-X0)/s+CX; v=(yy-Y0)/s+HEM
    tx,tz=(i*S.BAY-cx)/D,(0-cz+.9)/D                            # view slope -> parallax of the relief
    for _ in range(2):
        dd=cv2.remap(d,u,v,cv2.INTER_LINEAR,borderValue=0)*RELIEF/PX
        u=(xx-X0)/s+CX-dd*-tx; v=(yy-Y0)/s+HEM
    return cv2.remap(c,(u+.5)*m-.5,(v+.5)*m-.5,cv2.INTER_CUBIC if s/K*(K/m)>.9 else cv2.INTER_LINEAR,borderValue=0)
def read(p):
    im=cv2.imread(p,-1).astype('f4')/65535
    im[...,:3]*=im[...,3:]
    return cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1) if im.shape[1]!=W else im
KEY=S.KEY; kc={}
def key(k):
    if k not in kc:
        for o in [o for o in kc if abs(o-k)>KEY]: del kc[o]
        z=next(iter(OpenEXR.File(f'{rd}/BG_{k:04d}_z.exr').channels().values())).pixels; z=(z[...,0] if z.ndim>2 else z).astype('f4'); z=np.where(z>.05,z,50).astype('f4')
        kc[k]=(read(f'{rd}/BG_{k:04d}.png')[...,:3],cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST),S.state(k/S.FPS))
    return kc[k]
def warp(k,q):
    """see key k from camera q: exact depth reprojection (camera never rotates)"""
    c,z,p=key(k); f0,f1=p['lens']/36*H,q['lens']/36*H; dx,dy,dz=[a-b for a,b in zip(q['cam'],p['cam'])]
    U=(xx-W/2)/f1; V=(yy-H/2-q['shift']*H)/f1; Z=z
    for _ in range(5):
        Zs=Z+0; zt=Zs-dy                                  # depth from the new camera
        u=(U*zt+dx)/Zs*f0+W/2; v=(V*zt-dz)/Zs*f0+H/2+p['shift']*H
        Z=cv2.remap(z,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(c,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1),np.exp(-np.abs(Z-Zs)*12)[...,None]
def grade(c):   # architecture only: sandstone towards ivory/champagne. Never applied to the sarees.
    g=c@np.float32([.114,.587,.299]); return (g[...,None]+(c-g[...,None])*.95)*np.float32([1.035,1.005,.975])
def background(t):
    f=t*S.FPS; a=int(f//KEY)*KEY; w=min(1,max(0,(f-a)/KEY)); q=S.state(t)
    if w<1e-3: return warp(a,q)[0]
    A,ca=warp(a,q); B,cb=warp(a+KEY,q); wa,wb=(1-w)*(ca+.02),w*(cb+.02); return (A*wa+B*wb)/(wa+wb)
rng=np.random.default_rng(1); gr=[cv2.GaussianBlur(rng.standard_normal((H,W)).astype('f4'),(0,0),.6*H/1920+.1) for _ in range(6)]
r2=((xx/W-.5)*1.0)**2+((yy/H-.5)*1.05)**2; vig=(1-.34*np.clip(r2-.10,0,1))[...,None]
os.makedirs(od,exist_ok=True)
for f in range(a,b,st):
    op=f'{od}/{f:04d}.png'
    if os.path.exists(op): continue
    fg=read(f'{rd}/FG_{f:04d}.png')
    if f>S.FG_SOFT: fg=cv2.GaussianBlur(fg,(0,0),H/1920*5)
    q=S.state(f/S.FPS)
    v=[S.state((f+e)/S.FPS)['cam'][0] for e in(-.21,.21)]; n=1+min(8,int(abs(v[1]-v[0])*q['lens']/36*H/4.3/2))
    nb=min(n,5); out=sum(background(max(0,(f+(-.21+.42*(j+.5)/nb if nb>1 else 0))/S.FPS)) for j in range(nb))/nb; out=grade(out)
    for i in range(S.BAYS):
        L=None
        for j in range(n):
            e=(-.21+.42*(j+.5)/n) if n>1 else 0
            p=place(i,S.state((f+e)/S.FPS))
            if p is None: continue
            L=p/n if L is None else L+p/n
        if L is None: continue
        D=CARD_Y-q['cam'][1]; coc=(q['lens']/1000/q['fstop'])*abs(D-q['focus'])/D*(q['lens']/1000)/(q['focus'])/.036*H
        if coc>1.2: L=cv2.GaussianBlur(L,(0,0),coc/2.6)
        al=np.clip(L[...,3:],0,1); 
        # contact shadow where the hem meets the marble
        s=q['lens']/36*H/D*PX; y0=int(max(0,H/2+q['cam'][2]*s/PX+q['shift']*H-26*s)); z=al[...,0].copy(); z[:y0]=0
        sh=0
        for dy,sg_,w in((5,3.5,.50),(13,11,.34)):
            sh=np.maximum(sh,w*cv2.GaussianBlur(cv2.warpAffine(z,np.float32([[1,0,0],[0,1,dy*s]]),(W,H)),(0,0),sg_*s))
        out=out*(1-sh[...,None]*[.95,.90,.82][::1])
        # light wrap: the room's light just catches the outline, which seats the figure in the space
        sg=H/1920*7; e=cv2.GaussianBlur(1-al[...,0],(0,0),sg)[...,None]*al; amb=cv2.GaussianBlur(cv2.resize(out,(W//4,H//4)),(0,0),sg); amb=cv2.resize(amb,(W,H))
        rgb=np.clip(L[...,:3],0,1); out=out*(1-al)+rgb+e*.16*amb*al
    out=out*(1-fg[...,3:])+grade(fg[...,:3])
    sm=cv2.resize(out,(W//6,H//6),interpolation=cv2.INTER_AREA); hi=np.clip(sm-.80,0,1)*[.72,.88,1.]
    gl=cv2.GaussianBlur(hi.astype('f4'),(0,0),W/6*.018)+.8*cv2.GaussianBlur(hi.astype('f4'),(0,0),W/6*.06)
    out=out+cv2.resize(gl.astype('f4'),(W,H))*.55
    out=out*vig; lum=out.mean(2,keepdims=True); out=out+gr[f%6][...,None]*.0085*(1-.5*lum)
    fade=min(1,(f+1)/8); cv2.imwrite(op,(np.clip(out*fade,0,1)*255+.5).astype('u1'),[cv2.IMWRITE_PNG_COMPRESSION,1]); print(f,n,flush=True)
