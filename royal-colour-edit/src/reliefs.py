"""Procedural carved-relief height maps (tileable) for stone / wood carving."""
import numpy as np,os
from PIL import Image
from scipy.ndimage import gaussian_filter as G
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/textures')
N=1024
v,u=np.mgrid[0:N,0:N]/N
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def flower(cx,cy,R,n,rot=0,asp=1):
    dx=(u-cx+.5)%1-.5; dy=((v-cy+.5)%1-.5)/asp
    r=np.hypot(dx,dy)/R; th=np.arctan2(dy,dx)+rot
    p=np.abs(np.cos(n*th/2)); edge=.45+.55*p**.6
    h=st(edge+.03,edge-.14,r)*(.45+.55*np.sin(np.clip(r/edge,0,1)*np.pi))*(.65+.35*p)
    h-=.25*st(.06,0,np.abs(np.sin(n*th/2))*r)*(r<edge)
    return np.maximum(np.clip(h,0,1),st(.26,.14,r))
def line(d,w): return st(w,w*.3,np.abs(d))
def save(h,n,s=1.3):
    h=G(h,s,mode='wrap'); h=(h-h.min())/(h.max()-h.min()); Image.fromarray((h*65535).astype('u2')).save(f'{D}/{n}.png')
# jaal: ogee trellis with lotus medallions and leaves
h=np.zeros((N,N))
for s in(1,-1):
    for k in(-1,0,1):
        f=.25*(1+s*np.cos(2*np.pi*v))+(.5*k)
        h=np.maximum(h,.75*line(((u-f+.5)%1-.5)*.85,.022))
for c in((.5,.5),(0,0),(.5,0),(0,.5)):
    big=c in((.5,.5),(0,0)) 
    h=np.maximum(h,flower(*c,.15 if big else .085,8 if big else 6))
for c in((.25,.25),(.75,.75),(.25,.75),(.75,.25)):
    for r in(0,np.pi/4): h=np.maximum(h,.8*flower(*c,.07,4,r))
save(h,'jaal')
# scroll border (horizontal band)
h=np.zeros((N,N)); w=.5+.2*np.sin(2*np.pi*u)
h=np.maximum(h,.7*line(v-w,.03))
h=np.maximum(h,flower(.25,.36,.2,8)); h=np.maximum(h,flower(.75,.64,.2,8))
for cx,cy in((.02,.72),(.5,.25),(.48,.8),(.98,.22),(.12,.62),(.62,.38)): h=np.maximum(h,.75*flower(cx,cy,.1,5,.4))
for y in(.06,.94): h=np.maximum(h,line(v-y,.035))
b=(np.hypot(((u*16)%1-.5)/16,np.minimum(np.abs(v-.0),np.abs(v-1))-.0)); save(h,'border')
# rosette panel
h=np.maximum(flower(.5,.5,.33,12),.8*st(.05,.02,np.abs(np.hypot(u-.5,v-.5)-.38)))
for c in((.1,.1),(.9,.1),(.1,.9),(.9,.9)): h=np.maximum(h,flower(*c,.12,6))
h=np.maximum(h,.55*flower(.5,.5,.46,24)); save(h,'rosette')
