"""Final compositor: original saree photographs + path-traced palace + architectural wipes + macro montage.
usage: film.py workdir out.mp4 W H f0 f1 [crf]   |   film.py workdir stills:dir W H f f f ..."""
import sys,os,importlib,subprocess,cv2,OpenEXR,numpy as np
D_=os.path.dirname(os.path.abspath(__file__)); R_=D_+'/..'; sys.path[:0]=[D_,R_+'/scenes']
WD,OUT,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); cv2.setNumThreads(2)
NAMES=['01-bottle-green','02-deep-purple','03-wine-maroon','04-peacock-blue','05-lime-green','06-mustard-yellow','07-lavender','08-deep-teal']
PX,HEM,CX,RELIEF=1.68/1373,1508,530,.11; FPS=30; TOTAL=1140
BW,BH=min(W,1080),min(H,1920)            # palace layers are computed at HD and enlarged; the sarees are always native
U=H/1920
# ------------------------------------------------------------------ cutouts
cut={}
def card(i,sc):
    lv=max(0,min(4,int(np.floor(np.log2(1/max(sc,1e-3))+.25))))
    if (i,lv) not in cut:
        c=cv2.imread(f'{WD}/{NAMES[i]}_cut.png',-1); a=c[...,3:].astype('f4')/255; c[...,:3]=(c[...,:3]*a+.5).astype('u1')
        if lv: c=cv2.resize(c,None,fx=.5**lv,fy=.5**lv,interpolation=cv2.INTER_AREA)
        if len(cut)>9: cut.pop(next(iter(cut)))
        cut[i,lv]=c
    if ('d',i) not in dep: dep['d',i]=cv2.imread(f'{R_}/assets/depth-maps/{NAMES[i]}.png',-1).astype('f4')/65535-.5
    return cut[i,lv],dep['d',i],3*.5**lv
dep={}
def geom(c,q):
    i,x,y,z=c; cx,cy,cz=q['cam']; D=y-cy
    if D<.35: return None
    k=q['lens']/36*H/D; return W/2+(x-cx)*k,H/2+(cz-z)*k+q['shift']*H,k*PX,D
def place(c,q,roi):
    g=geom(c,q)
    if g is None: return None
    X0,Y0,s,D=g; x0,y0,x1,y1=roi; yy,xx=np.mgrid[y0:y1,x0:x1].astype('f4')
    im,d,m=card(c[0],s/3); u0=(xx-X0)/s+CX; v=(yy-Y0)/s+HEM; u=u0; tx=(c[1]-q['cam'][0])/D
    for _ in range(2): u=u0+cv2.remap(d,u,v,cv2.INTER_LINEAR)*(RELIEF/PX*tx)
    return cv2.remap(im,(u+.5)*m-.5,(v+.5)*m-.5,cv2.INTER_CUBIC if s/3*(3/m)>.9 else cv2.INTER_LINEAR).astype('f4')/255
# ------------------------------------------------------------------ palace
class Shot:
    def __init__(s,name,d):
        s.S=importlib.import_module(name); s.d=f'{WD}/{d}'; s.kc={}; s.T0=s.S.T0; s.cards=s.S.CARDS
        s.yy,s.xx=np.mgrid[0:BH,0:BW].astype('f4')
    def rd(s,p,wh=(BW,BH)):
        im=cv2.imread(p,-1); im=im.astype('f4')/65535
        if im.shape[2]==4: im[...,:3]*=im[...,3:]
        return cv2.resize(im,wh,interpolation=cv2.INTER_CUBIC).clip(0,1)
    def key(s,k):
        if k not in s.kc:
            for o in [o for o in s.kc if abs(o-k)>s.S.KEY]: del s.kc[o]
            z=next(iter(OpenEXR.File(f'{s.d}/BG_{k:04d}_z.exr').channels().values())).pixels; z=(z[...,0] if z.ndim>2 else z); z=np.where(z>.05,z,50).astype('f4')
            s.kc[k]=(s.rd(f'{s.d}/BG_{k:04d}.png')[...,:3],cv2.resize(z,(BW,BH),interpolation=cv2.INTER_NEAREST),s.S.state(k/FPS))
        return s.kc[k]
    def warp(s,k,q):
        c,z,p=s.key(k); f0,f1=p['lens']/36*BH,q['lens']/36*BH; dx,dy,dz=[a-b for a,b in zip(q['cam'],p['cam'])]
        X=(s.xx-BW/2)/f1; Y=(s.yy-BH/2-q['shift']*BH)/f1; Z=z
        for _ in range(5):
            Zs=Z; zt=Zs-dy; u=(X*zt+dx)/Zs*f0+BW/2; v=(Y*zt-dz)/Zs*f0+BH/2+p['shift']*BH
            Z=cv2.remap(z,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        inside=((u>-2)&(u<BW+1)&(v>-2)&(v<BH+1)).astype('f4')
        return cv2.remap(c,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1),(np.exp(-np.abs(Z-Zs)*12)*(.03+.97*inside))[...,None]
    def bg(s,t):
        K=s.S.KEY; f=max(0,t*FPS); a=int(f//K)*K; w=(f-a)/K; q=s.S.state(t)
        if w<1e-3: return s.warp(a,q)[0]
        A,ca=s.warp(a,q); B,cb=s.warp(a+K,q); wa,wb=(1-w)*(ca+.01),w*(cb+.01); return (A*wa+B*wb)/(wa+wb)
    def frame(s,g):                       # g = film frame
        S=s.S; f=g-round(s.T0*FPS); t=f/FPS; q=S.state(t); a,b=S.state(t-.21/FPS),S.state(t+.21/FPS)
        mv=np.hypot(a['cam'][0]-b['cam'][0],a['cam'][2]-b['cam'][2])+.3*abs(a['cam'][1]-b['cam'][1]); px=mv*q['lens']/36*1920/max(2,-.38-q['cam'][1] if S.__name__!='arches' else 4)
        nb=1+min(15,int(px/3)); sub=lambda n:[(-.21+.42*(j+.5)/n)/FPS if n>1 else 0 for j in range(n)]
        out=sum(s.bg(t+e) for e in sub(nb))/nb; out=grade(out)
        out=cv2.resize(out,(W,H),interpolation=cv2.INTER_CUBIC) if W!=BW else out
        amb=cv2.GaussianBlur(cv2.resize(out,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3)
        for c in s.cards:
            gg=geom(c,q)
            if gg is None: continue
            X0,Y0,sc,D=gg; A=q['lens']/1000; coc=A/q['fstop']*abs(D-q['focus'])/D*A/(q['focus']-A)/.036*H; sg=coc/2.6 if coc>1.2*U else 0
            m=int(px*U+3*sg+30*sc+4); roi=(max(0,int(X0-290*sc)-m),max(0,int(Y0-1400*sc)-m),min(W,int(X0+290*sc)+m),min(H,int(Y0+14*sc)+m))
            if roi[2]-roi[0]<4 or roi[3]-roi[1]<4: continue
            L=place(c,q,roi)
            if L is None: continue
            g0,g1=geom(c,S.state(t-.21/FPS)),geom(c,S.state(t+.21/FPS))
            if g0 and g1: L=streak(L,g1[0]-g0[0],g1[1]-g0[1])
            if sg: L=blur(L,sg)
            x0,y0,x1,y1=roi; o=out[y0:y1,x0:x1]; al=L[...,3:].clip(0,1)
            z=al[...,0].copy(); z[:max(0,int(Y0-26*sc)-y0)]=0; sh=0          # contact shadow on the marble
            for dy,sg_,w in((5,3.5,.50),(13,11,.34)): sh=np.maximum(sh,w*blur(cv2.warpAffine(z,np.float32([[1,0,0],[0,1,dy*sc]]),(x1-x0,y1-y0)),max(.5,sg_*sc+sg)))
            o=o*(1-sh[...,None]*np.float32([.95,.90,.82]))
            am=cv2.resize(amb,(W,H))[y0:y1,x0:x1] if 0 else cv2.remap(amb,(np.mgrid[y0:y1,x0:x1][1].astype('f4')+.5)/8-.5,(np.mgrid[y0:y1,x0:x1][0].astype('f4')+.5)/8-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            wr=blur(1-al[...,0],min(7*U,10*sc))[...,None]*al                 # light wrap
            out[y0:y1,x0:x1]=o*(1-al)+L[...,:3].clip(0,1)+wr*.16*am
        if S.FG_SOFT is not None:
            fg=s.rd(f'{s.d}/FG_{f:04d}.png')
            if f>S.FG_SOFT: fg=blur(fg,BH/1920*5 if S.__name__ in('corridor','court') else BH/1920*(1.5+3.5*min(1,max(0,f/50))))
            fg=cv2.resize(fg,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1) if W!=BW else fg; out=out*(1-fg[...,3:])+grade(fg[...,:3])
        return out
def streak(a,dx,dy):
    """continuous shutter blur along the card's screen motion (no discrete ghosts)"""
    l=np.hypot(dx,dy)
    if l<.6: return a
    r=int(l/2)+2; k=np.zeros((2*r+1,2*r+1),'f4'); n=int(l*4)+2
    for j in range(n):
        u=(j+.5)/n-.5; x,y=r+dx*u,r+dy*u; i,m=int(x),int(y); fx,fy=x-i,y-m
        k[m,i]+=(1-fx)*(1-fy); k[m,i+1]+=fx*(1-fy); k[m+1,i]+=(1-fx)*fy; k[m+1,i+1]+=fx*fy
    return cv2.filter2D(a,-1,k/k.sum(),borderType=cv2.BORDER_REPLICATE)
def blur(a,s):
    """gaussian, done on a reduced copy when wide"""
    if s<8: return cv2.GaussianBlur(a,(0,0),s)
    k=int(s//4); h,w=a.shape[:2]; r=cv2.GaussianBlur(cv2.resize(a,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA),(0,0),s/k); return cv2.resize(r,(w,h),interpolation=cv2.INTER_LINEAR)
def grade(c):     # architecture only, never the sarees
    g=c@np.float32([.114,.587,.299]); return (g[...,None]+(c-g[...,None])*.95)*np.float32([1.035,1.005,.975])
# ------------------------------------------------------------------ macro montage: real crops of the supplied photographs
B=60/84
# (start beat, beats, saree, centre x,y in the photograph, crop width, drift x,y px, zoom, kind)
MACRO=[(0,.5,0,550,985),(.5,.5,1,557,1017),(1,.5,2,552,991),(1.5,.5,5,555,985),(2,.5,6,554,984),(2.5,.5,7,551,985)]
MACRO=[(b,n,i,x,y,262,0,-9,1.05,'motif') for b,n,i,x,y in MACRO]+[
 (3,1,3,655,1120,380,14,-34,1.04,'pallu'),(4,1,0,405,1345,400,26,-10,1.05,'pleats'),(5,1,1,372,610,330,20,26,1.05,'bangles'),(6,1.02,7,505,330,330,-16,18,1.06,'jewel')]
mac={}
def macro(g):
    t=(g-750)/FPS/B
    b0,n,i,x,y,w,dx,dy,z,kind=[m for m in MACRO if m[0]<=t+1e-6][-1]; p=(t-b0)/n
    if i not in mac: mac.clear(); mac[i]=cv2.imread(f'{WD}/{NAMES[i]}_full.png').astype('f4')/255
    im=mac[i]; e=1-(1-p)**2; acc=None; k=11 if p*n*B*FPS<2.5 and b0>0 else 1      # a breath of motion blur on each cut
    for j in range(k):
        q=e-.01*j; s=W/(w/(1+(z-1)*q)); cx=x+dx*(q-.5)+(3-p*n*B*FPS)*j*.6*(k>1); cy=y+dy*(q-.5)
        hw,hh=W/2/s,H/2/s; cx=min(max(cx,hw+1),im.shape[1]/3-hw-1); cy=min(max(cy,hh+1),im.shape[0]/3-hh-1)      # never leave the photograph
        M=np.float32([[s/3,0,W/2-cx*s],[0,s/3,H/2-cy*s]]); r=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if s/3>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); acc=r if acc is None else acc+r
    o=(acc/k).clip(0,1); yy,xx=np.mgrid[0:H,0:W].astype('f4'); nx,ny=xx/W-.5,yy/H-.5
    m=np.clip((np.hypot(nx*.9,ny)-.30)/.34,0,1)[...,None]; o=o*(1-m)+blur(o,9*U)*m          # shallow 85 mm focus
    lum=o.max(2); gold=np.clip((o[...,2]-o[...,0]-.18)*4,0,1)*np.clip((lum-.45)*3,0,1)*np.clip((o[...,1]-o[...,0])*6,0,1)
    sw=np.exp(-((nx*.9+ny*.45-(-.75+1.5*p))/.16)**2); return o*(1+.30*(gold*sw)[...,None]+.05*sw[...,None])      # light glides over the zari
# ------------------------------------------------------------------ film
SH={k:Shot(k,d) for k,d in(('corridor','hq'),('court','hq_court'),('arches','hq_arches'),('hall','hq_hall'))}
WIPES=[(381,400,'corridor','court'),(561,580,'court','arches')]            # a carved pillar crosses the lens and hides the join
_p=None
def pillar():
    global _p
    if _p is None:
        im=SH['corridor'].rd(f'{WD}/hq/FG_{PILLAR:04d}.png'); im=blur(im,BH/1920*6); a=(im[...,3]>.5).mean(0); xs=np.flatnonzero(a>.3); _p=(im,(xs[0]+xs[-1])/2,xs[-1]-xs[0])
    return _p
PILLAR=0
def find():
    global PILLAR
    best=1e9
    for f in range(225,275):
        a=cv2.imread(f'{WD}/hq/FG_{f:04d}.png',-1)
        if a is None: continue
        a=a[...,3]/65535; xs=np.flatnonzero(a.mean(0)>.5)
        if len(xs) and abs(xs.mean()/a.shape[1]-.5)<best: best=abs(xs.mean()/a.shape[1]-.5); PILLAR=f
def base(g):
    for a,b,A,Bn in WIPES:
        if a<=g<b:
            p=(g-a+.5)/(b-a); e=p*p*(3-2*p)*.6+p*.4; im,c,wd=pillar(); X=(1+wd/BW*.9)*BW*(1-e)-wd*.45+0; out=None; n=4; sp=1.15*(BW+wd*.9)/(b-a)*.42
            cut_=X*W/BW
            o=np.zeros((H,W,3),'f4'); k=int(np.clip(cut_,0,W))
            if k>0: o[:,:k]=SH[A].frame(g)[:,:k]
            if k<W: o[:,k:]=SH[Bn].frame(g)[:,k:]
            P=sum(cv2.warpAffine(im,np.float32([[1.5,0,X-1.5*c+sp*(j/(n-1)-.5)],[0,1.5,-BH*.25]]),(BW,BH),borderMode=cv2.BORDER_CONSTANT) for j in range(n))/n
            P=cv2.resize(P,(W,H),interpolation=cv2.INTER_LINEAR); return o*(1-P[...,3:])+grade(P[...,:3])
    if g<400: return SH['corridor'].frame(g)
    if g<580: return SH['court'].frame(g)
    if g<750: return SH['arches'].frame(g)
    if g<900: return macro(g)
    return SH['hall'].frame(g)
rng=np.random.default_rng(1); gr=[rng.standard_normal((H//2,W//2)).astype('f4') for _ in range(5)] if H>2000 else [cv2.GaussianBlur(rng.standard_normal((H,W)).astype('f4'),(0,0),.7) for _ in range(5)]
yy,xx=np.mgrid[0:H,0:W].astype('f4'); vig=(1-.34*np.clip((xx/W-.5)**2+((yy/H-.5)*1.05)**2-.10,0,1))[...,None]; del yy,xx
def finish(o,g):
    sm=cv2.resize(o,(W*180//W,H*320//H),interpolation=cv2.INTER_AREA); hi=(np.clip(sm-.80,0,1)*np.float32([.72,.88,1.])).astype('f4')
    o=o+cv2.resize(cv2.GaussianBlur(hi,(0,0),3.2)+.8*cv2.GaussianBlur(hi,(0,0),10.8),(W,H))*(.55 if not 750<=g<900 else .2)
    o=o*vig; n=gr[g%5]; n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC) if n.shape[0]!=H else n; o=o+n[...,None]*.0075
    k=min(1,(g+1)/8); k*=np.clip((1138-g)/26,0,1)**1.3 if g>1110 else 1; return (np.clip(o*k,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    try: find()
    except TypeError: pass
    if OUT.startswith('stills:'):
        os.makedirs(OUT[7:],exist_ok=True)
        for g in map(int,sys.argv[5:]): cv2.imwrite(f'{OUT[7:]}/{g:04d}.png',finish(base(g),g))
    else:
        a,b=int(sys.argv[5]),int(sys.argv[6]); crf=sys.argv[7] if len(sys.argv)>7 else '9'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(30//int(os.environ.get('STEP','1'))),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',crf,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',OUT],stdin=subprocess.PIPE)
        st=int(os.environ.get('STEP','1'))
        for g in range(a,b,st): p.stdin.write(finish(base(g),g).tobytes()); print(g,flush=True)
        p.stdin.close(); sys.exit(p.wait())
