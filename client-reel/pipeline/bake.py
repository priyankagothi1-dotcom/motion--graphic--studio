"""bake.py <shot> : graded background plate + graded subject cut-out + tracking for one shot."""
import sys,os,cv2,json,numpy as np; sys.path.insert(0,'scripts'); from grade import *
cv2.setNumThreads(1)
SH=json.load(open('scripts/shots.json')); PUB='/home/user/motion--graphic--studio/client-reel/public/seq'
import mediapipe as mp
from mediapipe.tasks import python as mpp; from mediapipe.tasks.python import vision as V
for sid in sys.argv[1:]:
    s=SH[sid]; src=s['src']; f0=round(s['in']*24); n=round((s['out']-s['in'])*24)
    face=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path='models/face.task'),running_mode=V.RunningMode.VIDEO))
    hand=V.HandLandmarker.create_from_options(V.HandLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path='models/hand.task'),running_mode=V.RunningMode.VIDEO,num_hands=2,min_hand_detection_confidence=.35))
    os.makedirs(f'{PUB}/{sid}',exist_ok=True); c=cv2.VideoCapture(f'prox/{src}.mov'); c.set(1,f0); tr=[]
    for i in range(n):
        ok,f=c.read()
        if not ok: print(sid,'short at',i); break
        a=cv2.imread(f'matte/{src}/{f0+i:04d}.png',0)
        g=(grade(f,a,gobo(phase=s.get('ph',0)+i*.0016),s.get('cfg',{}))*255).round().astype(np.uint8)[:,:,::-1]
        cv2.imwrite(f'{PUB}/{sid}/b{i:04d}.jpg',g,[1,93])
        al=np.clip((a.astype(np.float32)/255-.06)/.94,0,1); al=(al*255).astype(np.uint8)
        cv2.imwrite(f'{PUB}/{sid}/f{i:04d}.webp',np.dstack([g,al]),[cv2.IMWRITE_WEBP_QUALITY,92])
        im=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.resize(f,(540,960))[:,:,::-1].copy()); ms=int(i*1000/24)
        r=face.detect_for_video(im,ms); h=hand.detect_for_video(im,ms); d={}
        if r.face_landmarks:
            L=r.face_landmarks[0]; d['head']=[L[1].x*W,L[1].y*H]; d['top']=[L[10].x*W,L[10].y*H]; d['chin']=[L[152].x*W,L[152].y*H]
            d['mouth']=[L[13].x*W,L[13].y*H]; d['eyeL']=[L[159].x*W,L[159].y*H]; d['eyeR']=[L[386].x*W,L[386].y*H]
        d['hands']=[[q[9].x*W,q[9].y*H] for q in h.hand_landmarks]
        ys,xs=np.where(al>128); d['cx']=float(np.median(xs)); d['crown']=float(ys.min()) if len(ys) else 0
        tr.append(d)
    # smooth head track
    for k in ['head','top','chin','mouth','eyeL','eyeR']:
        v=np.array([t.get(k,[np.nan]*2) for t in tr]); 
        for j in (0,1):
            m=np.isnan(v[:,j]); 
            if m.all(): v[:,j]=0
            else: v[m,j]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),v[~m,j])
            p=np.pad(v[:,j],4,mode='edge'); w=np.hanning(9)+.05; v[:,j]=np.convolve(p,w/w.sum(),'valid')
        for t,x in zip(tr,v): t[k]=[round(float(x[0]),1),round(float(x[1]),1)]
    json.dump(tr,open(f'{PUB}/{sid}/track.json','w')); print(sid,n,flush=True)
