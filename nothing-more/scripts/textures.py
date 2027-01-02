#!/usr/bin/env python3
"""Procedural leaf shadow + grain plates, and crops of the real feedback screenshots. usage: textures.py <uploads dir>"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
r=np.random.default_rng(3); U=sys.argv[1]
im=Image.new("L",(1400,2000),0); d=ImageDraw.Draw(im)
def frond(x,y,a,L,w):
    for i in range(26):
        t=i/25; cx=x+np.cos(a)*L*t; cy=y+np.sin(a)*L*t+90*t*t; l=w*np.sin(np.pi*(.12+.86*t))
        for s in(-1,1):
            b=a+s*(1.05-.5*t); ex,ey=cx+np.cos(b)*l,cy+np.sin(b)*l; nx,ny=-np.sin(b)*13,np.cos(b)*13; mx,my=cx+np.cos(b)*l*.45,cy+np.sin(b)*l*.45
            d.polygon([(cx,cy),(mx+nx,my+ny),(ex,ey),(mx-nx,my-ny)],fill=255)
frond(1420,-60,2.35,1150,360); frond(1450,500,2.75,900,300); frond(-60,1750,-.75,800,280); frond(700,-120,1.9,620,230)
im=im.filter(ImageFilter.GaussianBlur(17)); o=Image.new("RGBA",im.size,(70,58,38,0)); o.putalpha(im.point(lambda v:int(v*.62))); o.save("public/leafshadow.png")
g=r.normal(128,34,(640,640)); Image.fromarray(np.clip(g,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.45)).save("public/grain.png")
a=Image.open(f"{U}/90a412be-image.jpg"); b=Image.open(f"{U}/38c933f5-image.jpg")
def crop(i,box,n): c=i.crop(box); c.resize((c.width*2,c.height*2),Image.LANCZOS).save(n)
crop(a,(150,46,760,226),"public/fb_loved.png"); crop(a,(150,300,760,480),"public/fb_definitely.png"); crop(b,(40,158,980,302),"public/fb_awesome.png")

# brand logo -> transparent plates
a=np.asarray(Image.open(f"{U}/a9ac4238-image.jpg").convert("RGB")).astype(float); bg=a[100,100]; fg=np.array([252,239,210.])
al=np.clip(((a-bg)@(fg-bg))/((fg-bg)@(fg-bg)),0,1); al=np.where(al<.06,0,al)
for y0,y1,n in((815,1115,"leaf"),(1130,1310,"word")):
    q=al.copy(); q[:y0]=0; q[y1:]=0; q[:,:60]=0; q[:,-60:]=0; ys,xs=np.where(q>.3); c=q[ys.min()-4:ys.max()+5,xs.min()-4:xs.max()+5]
    o=np.zeros(c.shape+(4,),np.uint8); o[...,:3]=fg; o[...,3]=c*255; Image.fromarray(o).save(f"public/logo_{n}.png"); print(n,c.shape)

# first line only of the fourth message: the rest describes a baby's skin condition, which the brief rules out
c=Image.open(f"{U}/a7300893-image.jpg").crop((38,23,328,73)); c.resize((1160,200),Image.LANCZOS).save("public/fb_amazing.png")
