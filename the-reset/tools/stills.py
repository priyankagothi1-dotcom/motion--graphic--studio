"""Elevator layers (subject cut-out, clean background), moon plate and Strava route trace."""
import cv2, json, sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import plates as P
R=P.R; I=f'{R}/public/img'
# elevator
e=cv2.imread(R+'/source/elevator.jpg'); a=P.birefnet()(e)
g=P.lut('elevator')(e).astype(np.uint8)
m=(cv2.dilate((a>.06).astype(np.uint8),np.ones((3,3)),iterations=9))
m[1745:]=0; small=cv2.inpaint(cv2.resize(g,(540,960),interpolation=3),cv2.resize(m,(540,960),interpolation=0),9,cv2.INPAINT_TELEA)
fill=cv2.GaussianBlur(cv2.resize(small,(1080,1920),interpolation=2),(0,0),5); k=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)[...,None].clip(0,1)
bg=g*(1-k)+fill*k
bg[1736:]=bg[1736-np.arange(1,185)]          # remove the handrail from the clean plate
gr=cv2.cvtColor(e,6).astype(np.float32); gr=cv2.GaussianBlur(gr,(0,0),3); ed=np.argmax(np.gradient(gr[1738:1812],axis=0),0)+1738.
from scipy.ndimage import median_filter, gaussian_filter1d as G0
ed=G0(median_filter(ed,61),8); a=np.maximum(a,np.clip((np.arange(1920)[:,None]-ed[None]+4)/4,0,1))   # handrail travels with the foreground layer
up=lambda x:cv2.resize(x,(2160,3840),interpolation=cv2.INTER_LANCZOS4)
U=up(g).astype(np.float32); U=np.clip(U+.5*(U-cv2.GaussianBlur(U,(0,0),2.2)),0,255)
cv2.imwrite(I+'/elevator_bg.jpg',up(bg.astype(np.uint8)),[1,94])
al=np.clip((up(a)-.1)/.8,0,1); cv2.imwrite(I+'/elevator_subject.webp',np.dstack([U,al*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,94])
cv2.imwrite(I+'/elevator_full.jpg',U.astype(np.uint8),[1,94])
# moon: 1024px tile around the crescent, black point pulled so it sits in space
mo=cv2.imread(R+'/source/moon.jpg').astype(np.float32); G=mo.sum(2); G=cv2.GaussianBlur(G,(0,0),2); _,_,_,(x,y)=cv2.minMaxLoc(G)
ys,xs=np.where(G>G.max()*.4); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; d=max(np.ptp(xs),np.ptp(ys)); print('moon',cx,cy,d)
s=1024*.46/d; t=cv2.warpAffine(mo,np.float32([[s,0,512-cx*s],[0,s,512-cy*s]]),(1024,1024),flags=cv2.INTER_CUBIC)
t=cv2.GaussianBlur(t,(0,0),1.6); t=t+1.1*(t-cv2.GaussianBlur(t,(0,0),6)); t=np.clip((t-26)/(t.max()-26),0,1)**.92
L=t.mean(2,keepdims=True); t=L*.78+t*.22
yy,xx=np.mgrid[0:1024,0:1024]; t*=np.clip((500-np.hypot(xx-512,yy-512))/120,0,1)[...,None]
cv2.imwrite(I+'/moon.png',(t*255).astype(np.uint8))
# route: measure the left/right extents of the stroke perpendicular to its axis, inset by the pen radius
st=cv2.imread(R+'/source/strava.png',-1).astype(int); o=(st[...,3]>128)&(st[...,2]>200)&(st[...,0]<90)
o=cv2.morphologyEx(o.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((31,31)))
A=np.array([248.,1424]);B=np.array([832.,495]);u=(B-A)/np.linalg.norm(B-A);n=np.array([-u[1],u[0]])
ys,xs=np.where(o); q=np.stack([xs,ys],1)-A; al_,pe=q@u,q@n; r=10; Ls,Rs=[],[]
sp=(pe>18)&(al_>430)&(al_<640)   # the short spur mid-route
for s0 in np.arange(0,np.linalg.norm(B-A)+1,9):
    w=pe[(abs(al_-s0)<4)&~sp]
    if len(w)<4: continue
    lo,hi=w.min()+r,w.max()-r
    if lo>hi: lo=hi=(lo+hi)/2
    if 440<s0<630: hi=lo            # spur bridges the gap here; the main line is a single track
    Ls.append((s0,lo));Rs.append((s0,hi))
from scipy.ndimage import gaussian_filter1d as G1
def pts(Z): Z=np.array(Z);Z[:,1]=G1(Z[:,1],.8);return A+Z[:,:1]*u+Z[:,1:]*n
Lp,Rp=pts(Ls),pts(Rs); j=np.argmin(np.hypot(*(Lp-[572,912]).T))
spur=np.array([[571,915],[567,950],[563,980],[559,1009]],float)
path=np.vstack([Lp,Rp[::-1][:len(Rp)-j],spur,spur[::-1],Rp[:j+1][::-1]])
json.dump({'source':'strava.png','note':'traced from the original pixels (1080x1920 space)','points':np.round(path,1).tolist()},open(R+'/src/route.json','w'))
v=cv2.cvtColor(o*90,8); cv2.polylines(v,[path.astype(np.int32)],False,(0,255,255),2); cv2.imwrite(R+'/out/check_route.png',v[440:1480,200:880])
cv2.imwrite(R+'/out/check_elevator.jpg',np.hstack([cv2.resize(bg,(540,960)),cv2.resize(a*255,(540,960))[...,None].repeat(3,2),cv2.resize(t*255,(960,960))]))
