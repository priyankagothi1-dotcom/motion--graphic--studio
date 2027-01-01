"""Upscale + cut out one photo. Real-ESRGAN x4 detail, colour locked to the original low frequencies, edge de-spill.
usage: prep.py name esr.onnx depth.onnx workdir"""
import sys,os,cv2,numpy as np,onnxruntime as ort
n,esr,dm,W=sys.argv[1:]; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
o=ort.SessionOptions();o.intra_op_num_threads=2;o.enable_cpu_mem_arena=False
im=cv2.imread(f'{R}/assets/original-sarees/{n}.png')[...,::-1].astype('f4')/255; H,Wd=im.shape[:2]
s=ort.InferenceSession(esr,o); inp=s.get_inputs()[0]
T,P=96,16; X0,X1=224,832; up=np.zeros((H*4,Wd*4,3),'f4'); ip=np.pad(im,((P,P+T),(P,P+T),(0,0)),'reflect')
for y in range(0,H,T):
    for x in range(X0,X1,T):
        t=ip[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1)[None]
        r=s.run(None,{inp.name:t})[0][0].transpose(1,2,0)[P*4:(P+T)*4,P*4:(P+T)*4]
        hh,ww=min(H*4-y*4,T*4),min(Wd*4-x*4,T*4); up[y*4:y*4+hh,x*4:x*4+ww]=r[:hh,:ww]
S=3; sz=(Wd*S,H*S); up=cv2.resize(up,sz,interpolation=cv2.INTER_AREA); la=cv2.resize(im,sz,interpolation=cv2.INTER_LANCZOS4)
# product lock: 60% recovered detail / 40% pure resample, low frequencies forced to the original photograph
yy=np.arange(sz[1])[:,None,None]/S; g=.12+.48*np.clip((yy-330)/60,0,1)   # faces stay the original photograph
mix=g*up+(1-g)*la; mix[:,:X0*S]=la[:,:X0*S]; mix[:,X1*S:]=la[:,X1*S:]; mix+=cv2.GaussianBlur(la-mix,(0,0),4); 
a=cv2.imread(f'{R}/assets/model-masks/{n}.png',0).astype('f4')/255
a=cv2.resize(a,sz,interpolation=cv2.INTER_CUBIC); a=np.clip((cv2.GaussianBlur(a,(0,0),1.2)-.12)/.8,0,1)
cv2.imwrite(f'{W}/{n}_full.png',(np.clip(mix,0,1)[...,::-1]*255+.5).astype('u1'))   # for the macro montage
# keep only the largest component
k,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype('u1')); m=l==1+np.argmax(st[1:,4]); a*=cv2.dilate(m.astype('u1'),np.ones((25,25)))
# edge colour: pull foreground colour outward so no beige wall is carried in the soft edge
core=(a>.97).astype('f4')[...,None]; c,w=mix*core,core.copy()
fill=np.zeros_like(mix);fw=np.zeros_like(core)
for sg in(3,8,20):
    bb=cv2.GaussianBlur(c,(0,0),sg);ww=cv2.GaussianBlur(w[...,0],(0,0),sg)[...,None]; z=(fw<.01)&(ww>.02)
    fill=np.where(z,bb/np.maximum(ww,1e-4),fill);fw=np.where(z,1,fw)
k=np.clip((.97-a)/.5,0,1)[...,None]*fw*.85; rgb=np.clip(mix*(1-k)+fill*k,0,1)
cv2.imwrite(f'{W}/{n}_cut.png',(np.dstack([rgb[...,::-1],a])*255+.5).astype('u1'))
# depth relief inside the figure
d=ort.InferenceSession(dm,o); x=(cv2.resize(im,(518,784))-[.485,.456,.406])/np.array([.229,.224,.225])
d=d.run(None,{d.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f4')})[0][0]
d=cv2.resize(d,(Wd,H)); am=cv2.resize(a,(Wd,H)); g=d[am>.9]; d=np.clip((d-np.percentile(g,2))/np.ptp(np.percentile(g,[2,98])),0,1)
ms=(am>.9).astype('f4'); row=(d*ms).sum(1)/np.maximum(ms.sum(1),1); row=cv2.GaussianBlur(row[:,None],(0,0),60); d=np.clip(.5+(d-row)*1.6,0,1)   # local relief only
d=cv2.GaussianBlur(d*ms,(0,0),9)/np.maximum(cv2.GaussianBlur(ms,(0,0),9),1e-3); d=cv2.GaussianBlur(np.clip(d,0,1),(0,0),6)
d=np.where(ms.sum(1,keepdims=True)>0,d,.5); d=.5+(d-.5)*cv2.GaussianBlur(ms,(0,0),10)
cv2.imwrite(f'{R}/assets/depth-maps/{n}.png',(d*65535).astype('u2')); print(n,'ok',am.max())
