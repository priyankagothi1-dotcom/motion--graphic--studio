"""Resolution-independent motion-graphics toolkit. Design space 1080x1920; k = output width/1080."""
import os,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD=ROOT+'/assets/fonts/'
IVORY=np.array([253,240,208],np.float32)/255; OLIVE=np.array([50,62,38],np.float32)/255     # sampled from the logo file
SAGE=np.array([150,163,128],np.float32)/255; TERRA=np.array([186,112,82],np.float32)/255; PAPER=np.array([243,234,214],np.float32)/255
SERIF='CormorantGaramond-400.ttf'; SERIFM='CormorantGaramond-500.ttf'; ITAL='CormorantGaramond-400i.ttf'; LIGHT='CormorantGaramond-300.ttf'; SANS='DMSans-400.ttf'; HAND='Allison-400.ttf'
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def eo(x): x=np.clip(x,0,1); return 1-(1-x)**3
def eio(x): x=np.clip(x,0,1); return np.where(x<.5,4*x**3,1-(-2*x+2)**3/2)
@lru_cache(None)
def font(f,px): return ImageFont.truetype(FD+f,px)
@lru_cache(None)
def glyph(f,px,ch):
    F=font(f,px); pad=int(px*.45); w=int(F.getlength(ch))+2*pad; h=int(px*1.5)+2*pad
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((pad,pad+px),ch,font=F,fill=255,anchor='ls',features=['lnum'])
    return np.asarray(im,np.float32)/255,pad,pad+px
def advances(f,px,text):   # kerned
    F=font(f,px); return [F.getlength(text[:i],features=['lnum'])for i in range(len(text)+1)]
def stamp(layer,g,M,op):
    """warp small raster g into layer (max blend) through affine M, touching only its bounding box."""
    h,w=g.shape; H,W=layer.shape; c=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]],np.float32)@M.T
    x0,y0=np.floor(c.min(0)).astype(int)-1; x1,y1=np.ceil(c.max(0)).astype(int)+2
    x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0: return
    N=M.copy(); N[0,2]-=x0; N[1,2]-=y0
    r=cv2.warpAffine(g,N,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR); np.maximum(layer[y0:y1,x0:x1],r*op,out=layer[y0:y1,x0:x1])
def text(layer,k,s,x,y,size,f=SERIF,t=0,t0=0,t1=1e9,tr=(0,0),trd=2.5,stag=.035,d=.8,out=.45,anchor='m',T=None,rise=.22):
    """character-by-character soft reveal + tracking expansion. x,y: design-space baseline. T: 2x3 tracking transform (design space)."""
    if t<t0 or t>t1+out: return
    px=int(round(size*k)); adv=np.array(advances(f,px,s))/k; n=len(s); e=eo((t-t0)/trd); trk=(tr[0]+(tr[1]-tr[0])*e)*size
    xs=adv[:-1]+trk*np.arange(n); wid=adv[-1]+trk*(n-1); x-= {'m':wid/2,'l':0,'r':wid}[anchor]; fo=1-ss(t1,t1+out,t)
    for i,ch in enumerate(s):
        if ch==' ': continue
        p=eo((t-t0-i*stag)/d)
        if p<=0: continue
        g,pad,base=glyph(f,px,ch)
        b=(1-p)*px*.09
        if b>.6: g=cv2.GaussianBlur(g,(0,0),b)
        gx,gy=x+xs[i],y+(1-p)*size*rise-(1-fo)*size*.10
        A=np.array([[1/k,0,gx-pad/k],[0,1/k,gy-base/k],[0,0,1]],np.float64); TT=np.vstack([T if T is not None else np.eye(3)[:2],[0,0,1]])
        M=np.diag([k,k,1.])@TT@A; stamp(layer,g,M[:2],p*fo)
@lru_cache(None)
def _hand(s,px):
    F=font(HAND,px); pad=px//2; w=int(F.getlength(s))+2*pad; im=Image.new('L',(w,int(px*1.9)),0); ImageDraw.Draw(im).text((pad,int(px*1.2)),s,font=F,fill=255,anchor='ls'); return np.asarray(im,np.float32)/255,pad,int(px*1.2)
def hand(layer,k,s,x,y,size,t,t0,t1,dur=1.5,out=.4):
    if t<t0 or t>t1+out: return
    px=int(size*k); g,pad,base=_hand(s,px); h,w=g.shape; u=(t-t0)/dur; u=u+.03*np.sin(u*40)*(u<1)   # pen speed varies
    X=np.arange(w,dtype=np.float32)[None]-.28*(base-np.arange(h,dtype=np.float32)[:,None]); edge=u*(w+px)-px*.3
    m=np.clip((edge-X)/(px*.22),0,1); M=np.array([[1,0,(x-w/k/2)*k],[0,1,(y-base/k)*k]]); stamp(layer,g*m,M,float(1-ss(t1,t1+out,t)))
# ---- the real logo, keyed from the supplied artwork (never redrawn)
@lru_cache(None)
def logo(part,scale):
    im=np.asarray(Image.open(ROOT+'/assets/logo_original.png').convert('RGB'),np.float32)/255
    a=((im-OLIVE)@(IVORY-OLIVE))/((IVORY-OLIVE)@(IVORY-OLIVE)); y0,y1={'leaf':(846,996),'word':(1009,1100),'tag':(1101,1140),'all':(846,1140)}[part]
    a=np.clip(a[y0:y1,200:880],0,1)
    if scale>1:
        up=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC); up=cv2.GaussianBlur(up,(0,0),scale*.35); q=.5/max(scale*.55,1); a=np.clip((up-.5)/(2*q)*1.0+.5,0,1) if part!='tag' else np.clip(up*1.05,0,1)
    return a.astype(np.float32)
def logo_stamp(layer,k,part,x,y,width,p=1,wipe=None,T=None):
    """x centre, y top, width in design units of the 680px-wide logo canvas."""
    sc=max(1,int(np.ceil(width*k/680))); a=logo(part,sc); h,w=a.shape
    if wipe is not None: X=np.arange(w,dtype=np.float32)/w; a=a*np.clip((wipe*1.35-X)/.35,0,1)[None]
    r=width/w; TT=np.vstack([T if T is not None else np.eye(3)[:2],[0,0,1]]); A=np.array([[r,0,x-width/2],[0,r,y],[0,0,1]]); stamp(layer,a,(np.diag([k,k,1.])@TT@A)[:2],p)
# ---- foliage: REAL leaves only, keyed from the family's own footage
@lru_cache(None)
def palm():
    """the garden palm from IMG_7785, luminance/colour keyed off the bright sky. Root at upper right."""
    im=cv2.imread(ROOT+'/cache/A/0000.jpg')[:860,140:,::-1].astype(np.float32)/255; L=im@np.array([.3,.59,.11],np.float32); r,g,b=im[...,0],im[...,1],im[...,2]
    a=np.clip((.60-L)/.16,0,1)*np.clip((g-np.maximum(r,b*.96)+.012)/.03,0,1); m=cv2.morphologyEx(np.uint8(a>.5),cv2.MORPH_OPEN,np.ones((9,9))); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((13,13))); n,lb,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); a*=cv2.GaussianBlur(cv2.dilate(np.float32(lb==k),np.ones((9,9))),(0,0),3)
    a=np.maximum(a,cv2.GaussianBlur(cv2.erode(np.float32(lb==k),np.ones((5,5))),(0,0),2));
    h,w=a.shape; P=np.array([(50,300),(60,200),(230,165),(370,98),(600,104),(680,75),(900,30),(900,600),(700,600),(700,440),(640,420),(560,520),(350,555),(250,545),(262,500),(190,425),(140,360)],float)*[w/900,h/600]; pm=np.zeros_like(a); cv2.fillPoly(pm,[np.int32(P)],1); a=a*cv2.GaussianBlur(pm,(0,0),3)
    return np.dstack([im*np.array([.86,.90,.72],np.float32)*a[...,None],a]).astype(np.float32)
@lru_cache(None)
def leafwall(n=1500):
    """leaf-wipe: photographed blades from IMG_5644, with overlapping leaf-tip edges. Travel axis = +x."""
    im=cv2.imread(ROOT+'/cache/K/0000.jpg')[3190:3830,:,::-1]; w=int(n*1.5); im=cv2.resize(im[:,:960],(w,n),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; L=im.mean(2,keepdims=True); im=im+(L*np.array([1.03,1.035,.72],np.float32)-im)*.55; im*=.72
    r=np.random.default_rng(4); X,Y=np.meshgrid(np.arange(w,dtype=np.float32)/w,np.arange(n,dtype=np.float32)/n); al=np.zeros((n,w),np.float32)
    for j in range(15):
        yc=(j+.5)/15+r.uniform(-.02,.02); a,b=r.uniform(0,.18),1-r.uniform(0,.18); hw=.078*r.uniform(1,1.35); be=r.uniform(-.06,.06); u=np.clip((X-a)/(b-a),0,1); pr=hw*np.maximum(np.sin(np.pi*u),0)**.95*((X>a)&(X<b)); al=np.maximum(al,np.clip((pr-np.abs(Y-yc-be*(u-.5)**2*2))*n/2.5,0,1))
    return cv2.GaussianBlur(np.dstack([im*al[...,None],al]).astype(np.float32),(0,0),7)     # premultiplied, thrown out of focus
def place(rgba,W,H,cx,cy,ang,sc,k,org=(.02,.5)):
    h,w=rgba.shape[:2]; a=np.radians(ang); c,s=np.cos(a)*sc*k,np.sin(a)*sc*k; ox,oy=org[0]*w,org[1]*h
    return cv2.warpAffine(rgba,np.array([[c,-s,cx*k-c*ox+s*oy],[s,c,cy*k-s*ox-c*oy]]),(W,H),flags=cv2.INTER_LINEAR)
@lru_cache(None)
def palm_blur(flip,sig):
    p=cv2.resize(palm(),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); p=cv2.copyMakeBorder(p,80,80,80,80,cv2.BORDER_CONSTANT,value=0); p=p[:,::-1] if flip else p; return cv2.GaussianBlur(p,(0,0),sig)
