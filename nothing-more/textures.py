"""Builds label / lid / logo textures from the brand's own artwork (assets/)."""
import numpy as np, cv2
from pathlib import Path
R=Path(__file__).parent; T=R/'tex'; T.mkdir(exist_ok=True)
K=2                                    # working scale on top of the 3x crop
ref=cv2.imread(str(R/'assets/jar-reference.png')).astype(np.float32)/255
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
crop=ref[50:610,180:700]
im=np.clip(cv2.resize(crop,(1560*K,1680*K),interpolation=cv2.INTER_LANCZOS4),0,1)
H,W=im.shape[:2]
def rect(m,x0,y0,x1,y1,v=1): m[int(y0*K):int(y1*K),int(x0*K):int(x1*K)]=v
# --- even out the photograph's lighting so only the printed ink is left
art=np.zeros((H,W),np.float32)
nut=np.array([[88,1050],[215,1050],[262,1125],[345,1195],[395,1300],[455,1400],[455,1500],[330,1503],[95,1450],[80,1220]])
mas=np.array([[1090,1100],[1110,970],[1225,965],[1435,890],[1462,1250],[1512,1270],[1512,1450],[1440,1540],[930,1540],[935,1505],[1205,1390],[1185,1345],[1090,1280]])
for p in(nut,mas): cv2.fillPoly(art,[(p*K).astype(np.int32)],1.)
txt=np.zeros_like(art)
for r in[(385,1005,1050,1255),(462,1262,1032,1345),(490,1368,1080,1425),(655,1455,910,1512)]: rect(txt,*r)
logo_area=np.zeros_like(art); rect(logo_area,430,635,1150,975)
L=lin(im)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx/W*2-1; Y=yy/H*2-1
fit=np.zeros_like(art); rect(fit,70,660,1500,1500)
bad=cv2.dilate(np.maximum(np.maximum(art,txt),logo_area),np.ones((25,25)))
sel=(fit>0)&(bad==0); idx=np.flatnonzero(sel)[::97]
P=lambda X,Y:np.stack([X**i*Y**j for i in range(5) for j in range(4) if i+j<=5],-1)
A=P(X.ravel()[idx],Y.ravel()[idx]); B=P(X[::8,::8],Y[::8,::8])
ill=np.stack([cv2.resize((B@np.linalg.lstsq(A,L[...,c].ravel()[idx],rcond=None)[0]).astype(np.float32),(W,H)) for c in range(3)],-1)
ratio=np.clip(L/np.maximum(ill,.05),0,1.12)
bl=cv2.GaussianBlur(ratio,(0,0),2.2*K); sharp=np.clip(ratio+.55*(ratio-bl),0,1.12)
out=np.ones_like(ratio)
# cut the drawings out of the paper: flood in from the mask edge over near-paper pixels
q=cv2.GaussianBlur(ratio,(0,0),1.0*K)
hi,lo=q.max(-1),q.min(-1); g_=np.abs(cv2.Laplacian(cv2.GaussianBlur(lum0:=ratio.mean(-1),(0,0),1.5*K),cv2.CV_32F))
near=((lo>.80)&(hi-lo<.17)).astype(np.uint8)
near[int(1500*K):, int(925*K):][q[int(1500*K):, int(925*K):].mean(-1)>.60]=1
near[int(1525*K):,int(900*K):int(1210*K)]=1
lab=cv2.connectedComponents(((near>0)|(art==0)).astype(np.uint8),connectivity=4)[1]
outside=(lab==lab[5,5])
m=cv2.morphologyEx((~outside).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3*K,3*K)))
m=cv2.erode(m,np.ones((2*K+1,2*K+1))).astype(np.float32)
m=cv2.GaussianBlur(m,(0,0),1.1*K)[...,None]
out=out*(1-m)+sharp*m
# --- text: rebuild crisp edges from the photo's own letter shapes
lum=ratio.mean(-1)
def crisp(r,ink,lo,hi):
    x0,y0,x1,y1=[int(v*K) for v in r]
    a=1-lum[y0:y1,x0:x1]; a=cv2.GaussianBlur(a,(0,0),1.0*K); a=ss(lo,hi,a)[...,None]
    out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-a)+np.array(ink)[::-1]*a
brown=(.045,.018,.010); dark=(.030,.028,.018); green=(.019,.040,.012)
crisp((385,1005,1050,1255),brown,.34,.62)
crisp((490,1368,1080,1425),dark,.30,.58); crisp((655,1455,910,1512),dark,.30,.58)
# pill
x0,y0,x1,y1=[int(v*K) for v in(462,1262,1032,1345)]
pill=np.zeros((y1-y0,x1-x0),np.float32); pr=34*K; cyp=int((1303-1262)*K)
cv2.rectangle(pill,(int(9*K)+pr,cyp-pr),(int(562*K)-pr,cyp+pr),1.,-1); cv2.circle(pill,(int(9*K)+pr,cyp),pr,1.,-1); cv2.circle(pill,(int(562*K)-pr,cyp),pr,1.,-1)
pill=cv2.GaussianBlur(pill,(0,0),1.2*K)[...,None]
let=cv2.GaussianBlur(lum[y0:y1,x0:x1],(0,0),.9*K); core=cv2.erode(pill[...,0],np.ones((9*K,9*K)))
let=(ss(.38,.66,let)*(core>.9))[...,None]
g=np.array((.125,.185,.055))[::-1]
out[y0:y1,x0:x1]=1-pill+pill*(g*(1-let)+1.0*let)
# --- brand logo from the original file, each part placed where the jar has it
lg=cv2.imread(str(R/'assets/logo.jpg')).astype(np.float32)/255
lm=lg.mean(-1); lm=np.clip((lm-.22)/(.93-.22),0,1); f=2080/1932
def part(x0,y0,x1,y1): return lm[int(y0*f):int(y1*f),int(x0*f):int(x1*f)]
def tight(a):
    ys,xs=np.where(a>.5); return a[ys.min()-2:ys.max()+3,xs.min()-2:xs.max()+3]
leaf,word,script=[tight(part(*r)) for r in((840,750,1090,1035),(350,1045,1580,1215),(500,1221,1430,1300))]
def stamp(a,x0,y0,x1,y1):
    w,h=int((x1-x0)*K),int((y1-y0)*K); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)[...,None]
    s=out[int(y0*K):int(y0*K)+h,int(x0*K):int(x0*K)+w]; s[:]=s*(1-a)+np.array(green)[::-1]*a
stamp(leaf,716,648,842,806); stamp(word,450,816,1133,897); stamp(script,470,918,1138,960)
cv2.imwrite(str(T/'label.png'),(np.clip(srgb(np.clip(out,0,1)),0,1)*65535).astype(np.uint16))
for n,a in(('leaf',leaf),('word',word)):
    a=np.pad(a,24); cv2.imwrite(str(T/f'{n}.png'),(a*255).astype(np.uint8))
# --- bamboo lid edge, unrolled from the photo (front +-66deg), flattened lighting
th=np.linspace(-1.15,1.15,3000); v=np.linspace(0,1,460)
TH,V=np.meshgrid(th,v); s=np.sin(np.radians(7))
mx=775+665*np.sin(TH); my=132+V*262+665*s*np.cos(TH)-6
side=cv2.remap(im,(mx*K).astype(np.float32),(my*K).astype(np.float32),cv2.INTER_LANCZOS4)
sl=lin(np.clip(side,0,1)); low=cv2.GaussianBlur(sl,(0,0),160); sl=sl/low*low.reshape(-1,3).mean(0)
cv2.imwrite(str(T/'lidside.png'),(np.clip(srgb(sl),0,1)*255).astype(np.uint8))


