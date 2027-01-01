"""Repair K roto keys where the matting model dropped the jar: rigidly track the jar from the good keys either side."""
import cv2,numpy as np
from timeline import *
D='../cache/K/%04d.jpg'; M='../cache/K_m/%04d.png'; bad=[108,112,116,120,124]; A,B=104,128
g=lambda i:cv2.resize(cv2.imread(D%i,0),(720,1280),interpolation=cv2.INTER_AREA)
def chase(src,dst):
    """frame-by-frame LK on the product only -> affine src->dst"""
    m=cv2.imread(M%src)[...,2]; P=cv2.goodFeaturesToTrack(g(src),500,.005,5,mask=np.uint8(cv2.erode(m,np.ones((7,7)))>200)*255); P0=P.copy(); prev=g(src); st=1 if dst>src else -1
    for i in range(src+st,dst+st,st):
        n=g(i); P,ok,_=cv2.calcOpticalFlowPyrLK(prev,n,P,None,winSize=(21,21)); k=ok.ravel()==1; P,P0=P[k],P0[k]; prev=n
    T,inl=cv2.estimateAffine2D(P0,P,ransacReprojThreshold=1.0); print(src,'->',dst,'inliers',int(inl.sum()),'/',len(P)); return cv2.warpAffine(m,T,(720,1280)).astype(np.float32)
for i in bad:
    f=(i-A)/(B-A); s=chase(A,i)*(1-f)+chase(B,i)*f; im=cv2.imread(M%i); im[...,2]=np.clip(s,0,255).astype(np.uint8); cv2.imwrite(M%i,im)
