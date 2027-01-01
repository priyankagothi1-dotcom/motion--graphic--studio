"""Reel cover 1080x1920 (type inside the central 3:4 grid crop)."""
import importlib; m=importlib.import_module('04_comp'); from gfx import *
W,H=2160,3840; k=2.; x,mt=m.shot('A').plate(34,W,3.4); z,cx,cy=1.30,.47,.66
img=m.view(x,W,H,z,cx,cy).clip(0,None); mm=m.view(mt,W,H,z,cx,cy,cv2.INTER_LINEAR); m.sun(img,1.,.22)
a=np.zeros((H,W),np.float32); text(a,k,'It Started',490,505,196,SERIFM,99); text(a,k,'With Her.',570,682,196,ITAL,99); m.ink(img,a*(1-np.clip(mm[...,1]*1.1,0,1))*.95,OLIVE*.85,0,k)
m.fg_palm(img,1.,k,[(1,-330,1560,-14,1.7)],10,.8); m.lower(img,.55,.72); a=np.zeros((H,W),np.float32); logo_stamp(a,k,'leaf',540,1385,430); logo_stamp(a,k,'word',540,1385+163*430/680,430); m.ink(img,a,IVORY,.3,k)
f=m.finish(img.astype(np.float32),3); cv2.imwrite(ROOT+'/render/NOTHING_MORE_REEL_COVER_4K.png',(f[...,::-1]*255+.5).astype(np.uint8)); cv2.imwrite(ROOT+'/render/NOTHING_MORE_REEL_COVER.jpg',cv2.resize((f[...,::-1]*255+.5).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,96])
