"""Bakes the expensive procedural stone/marble/wood noise to tileable image maps (fast path tracing)."""
import numpy as np,os
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/textures'); N=2048
rng=np.random.default_rng(7); f=np.fft.fftfreq(N)*N; fx,fy=np.meshgrid(f,f)
def fbm(beta,lo=1,hi=N/2,ax=1,ay=1,seed=None):
    r=np.hypot(fx*ax,fy*ay); a=np.where((r>=lo)&(r<=hi),1/np.maximum(r,1)**beta,0)
    h=np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*a)); return (h-h.mean())/h.std()
def warp(h,dx,dy):
    from scipy.ndimage import map_coordinates as mc
    y,x=np.mgrid[0:N,0:N]; return mc(h,[y+dy,x+dx],order=1,mode='grid-wrap')
def save(a,n): Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(f'{D}/{n}.png')
cl=fbm(1.9,1,90); grain=fbm(.5,120,900); pits=np.clip(fbm(.7,60,500)-1.5,0,2)
strata=warp(fbm(1.5,2,300,.18,1),cl*25,cl*14)
save(.5+.16*cl+.09*strata+.035*grain-.10*pits,'stone_tone'); save(.55+.12*strata+.09*grain+.1*cl-.28*pits,'stone_bump')
b=fbm(1.8,1,200); w1,w2=fbm(2.2,1,40),fbm(2.2,1,40)
v=np.abs(warp(fbm(1.9,1,120),w1*60,w2*60)); v2=np.abs(warp(fbm(1.8,3,200),w2*40,w1*40))
vein=np.exp(-(v/.022)**1.1)*np.clip(.6+.5*b,0,1)+.35*np.exp(-(v2/.03)**1.1)*np.clip(.3+.5*w1,0,1)
save(np.dstack([.5+.17*b,np.clip(vein,0,1),.5+.15*fbm(1.5,3,300)]),'marble')
g=warp(fbm(1.35,3,700,1,.055),w1*18,w2*40); save(.5+.17*g+.05*b,'wood_grain')
