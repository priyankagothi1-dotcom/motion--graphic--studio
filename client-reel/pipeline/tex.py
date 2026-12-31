import numpy as np,cv2,sys; P=sys.argv[1]+'/tex/'; rng=np.random.default_rng(7)
def fbm(h,w,o=6,base=4):
    s=np.zeros((h,w),np.float32); amp=1
    for k in range(o):
        g=rng.standard_normal((max(2,h*base*2**k//max(h,w)+2),max(2,w*base*2**k//max(h,w)+2))).astype(np.float32)
        s+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); amp*=.55
    return (s-s.min())/(s.max()-s.min())
def paper(h,w):
    f=fbm(h,w,7,3); g=rng.standard_normal((h,w)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.8)
    dx=cv2.Sobel(cv2.GaussianBlur(f,(0,0),3),cv2.CV_32F,1,1)
    return np.clip(.93+.10*(f-.5)+.02*g+dx*2.2,0,1)
def edge(w,amp,rough):
    x=fbm(3,w,9,3)[1]*amp; return x+rng.standard_normal(w)*rough
# torn strip: printed face + fibrous white torn lip, RGBA
def strip(h,w,name,col=(238,243,247),lip=26,amp=70):
    p=paper(h,w); yy=np.arange(h)[:,None]
    t=30+edge(w,amp,1.2); b=h-30-edge(w,amp,1.2); lt=lip*(.5+fbm(3,w,7,6)[1]); lb=lip*(.5+fbm(3,w,7,6)[1])
    a=np.clip(yy-t,0,1)*np.clip(b-yy,0,1); face=np.clip((yy-(t+lt))/2,0,1)*np.clip(((b-lb)-yy)/2,0,1)
    fib=np.clip(p+.05*rng.standard_normal((h,w)),0,1)[...,None]*np.array([250,252,253])
    img=face[...,None]*p[...,None]*np.array(col)+(1-face[...,None])*fib
    cv2.imwrite(P+name,np.dstack([img,a*255]).clip(0,255).astype(np.uint8)); 
    cv2.imwrite(P+name.replace('.png','_mask.png'),np.dstack([np.full((h,w,3),255),face*255]).astype(np.uint8))
strip(420,1400,'strip1.png'); strip(620,1400,'strip2.png',lip=34,amp=90); strip(300,1300,'strip3.png',lip=20,amp=46)
red=paper(1920,1080)[...,None]*np.array([16,12,150]); 
yy,xx=np.mgrid[0:1920,0:1080]; v=1-.55*(((xx-540)/760)**2+((yy-800)/1300)**2); red=red*v[...,None].clip(.25,1)
cv2.imwrite(P+'red.jpg',red.clip(0,255).astype(np.uint8),[1,92])
cv2.imwrite(P+'paper.jpg',(paper(900,1400)[...,None]*np.array([236,242,247])).astype(np.uint8),[1,92])
d=np.zeros((12,12,4),np.uint8); cv2.circle(d,(6,6),2,(0,0,0,255),-1,cv2.LINE_AA); cv2.imwrite(P+'dot.png',d)
