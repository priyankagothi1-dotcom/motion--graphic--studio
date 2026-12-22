"""Dissolves, grade, end-card type and encode. python3 finish.py FRAMES_DIR score.wav out.mp4 [--stills f,f dir]"""
import sys, subprocess, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
from film import SHOTS,FPS,ss,s5,HERE
W,H=1080,1920; src,wav,out=sys.argv[1:4]; TOTAL=SHOTS[-1][2]; GREEN=np.array((0x26,0x3D,0x32),np.float32)/255   # BGR of brand green 323D26
rng=np.random.default_rng(1); GR=[cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),.7) for _ in range(6)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=1-.16*ss(.55,1.25,np.hypot((xx/W-.5)*1.5,(yy/H-.5)*1.6))[...,None].astype(np.float32)
def glide(a,k):   # end of shot D: drift the settled jar onto shot E's framing (k 0..1) with a slight turn, so the dissolve shows one jar
    h,w=a.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); c=X-w/2; turn=np.clip(1-(c/(.312*w))**6,0,1)      # measured from D_0355 / E_0351 at 724x1286
    x=(c-k*w*(.0018-.0318*turn))/(1+.0145*k)+w/2; y=(Y-k*(h*.1135+.03*c*turn))/(1+.013*k)
    return cv2.remap(a,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
GLIDE=(326,351)
def load(n,f):
    a=cv2.imread(f'{src}/{n}_{f:04d}.png',-1).astype(np.float32)/65535
    if n=='D' and f>GLIDE[0]: a=glide(a[...,:3],float(s5(*GLIDE,f)))
    a=cv2.resize(a[...,:3],(W,H),interpolation=cv2.INTER_LANCZOS4); return np.clip(a+.45*(a-cv2.GaussianBlur(a,(0,0),1.3)),0,1)
def grade(a,f):
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(a-.72,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),12),(W,H)); a=a+b*.45      # soft bloom
    l=a.mean(-1,keepdims=True); a=l+(a-l)*1.13; a=a*np.array((.975,1.,1.018),np.float32); a=np.clip(a,0,1); a=a+.10*(a*a*(3-2*a)-a); a=a*VIG
    return a+GR[f%6][...,None]*.0085
# --- type: the brand's own logo artwork; tagline in Fraunces
def fit(n,w): a=cv2.imread(f'{HERE}/tex/{n}.png',0).astype(np.float32)/255; return cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)
def lay(a,cx,y): m=np.zeros((H,W),np.float32); h,w=a.shape; x=int(cx-w/2); m[y:y+h,x:x+w]=a; return m
def line(t,size,y):
    fo=ImageFont.truetype(f'{HERE}/assets/Fraunces.ttf',size); ax=fo.get_variation_axes(); fo.set_variation_by_axes([{'Weight':380,'Optical Size':60,'Softness':60}.get(a['name'].decode() if isinstance(a['name'],bytes) else a['name'],a['minimum']) for a in ax])
    im=Image.new('L',(W,H)); ImageDraw.Draw(im).text((W/2,y),t,font=fo,fill=255,anchor='mm'); return np.asarray(im,np.float32)/255
LEAF,WORD,TAG=lay(fit('leaf',150),W/2,266),lay(fit('word',800),W/2,448),line('Rooted in care. Made from scratch.',48,622)
def reveal(m,t,t0,d,soft=.35): k=s5(t0,t0+d,t)*(1+soft); return m*ss(0,1,np.clip((k-xx/W)/soft,0,1)).astype(np.float32)
def frame(f):
    act=[(n,a,b) for n,a,b in SHOTS if a<=f<b]; im=load(act[0][0],f)
    if len(act)==2: k=float(ss(0,1,(f-act[1][1]+.5)/(act[0][2]-act[1][1]))); im=im*(1-k)+load(act[1][0],f)*k
    im=grade(im,f); t=(f-SHOTS[-1][1])/FPS
    if t>.7:
        m=np.maximum(np.maximum(reveal(LEAF,t,.75,1.2),reveal(WORD,t,.95,1.3)),reveal(TAG,t,1.75,1.3))[...,None]; im=im*(1-m)+GREEN*m
    im=im*float(ss(-1,10,f)); return (np.clip(im,0,1)*255+rng.random((H,W,1))).clip(0,255).astype(np.uint8)
if '--stills' in sys.argv:
    i=sys.argv.index('--stills'); os.makedirs(sys.argv[i+2],exist_ok=True)
    for f in map(int,sys.argv[i+1].split(',')): cv2.imwrite(f'{sys.argv[i+2]}/s_{f:04d}.png',frame(f))
    sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','15','-maxrate','25M','-bufsize','40M','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af','loudnorm=I=-15:TP=-1.2:LRA=11,aresample=48000','-c:a','aac','-b:a','256k','-t',str(TOTAL/FPS),'-movflags','+faststart',out],stdin=subprocess.PIPE)
for f in range(TOTAL): p.stdin.write(frame(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
