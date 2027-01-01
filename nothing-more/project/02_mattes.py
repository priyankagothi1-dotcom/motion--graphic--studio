"""Rotoscoping: BiRefNet subject matte + Depth-Anything depth per plate (every 2nd frame, interpolated), ONNX CPU."""
import sys,os,numpy as np,cv2,onnxruntime as ort
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from timeline import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MD=os.environ.get('MODELS',ROOT+'/cache/models')
so=ort.SessionOptions(); so.intra_op_num_threads=int(os.environ.get('TH','4')); so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
B=ort.InferenceSession(MD+'/biref.onnx',so); D=ort.InferenceSession(MD+'/depth.onnx',so)
mean=np.array([.485,.456,.406],np.float32); std=np.array([.229,.224,.225],np.float32)
def pre(im,w,h): x=(cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255-mean)/std; return x.transpose(2,0,1)[None]
def sig(x): return 1/(1+np.exp(-x))
R=int(os.environ.get('RES','1024')); PART=int(os.environ.get('PART','0')); NP=int(os.environ.get('NP','1'))
for s in sys.argv[1]:
    o=f'{ROOT}/cache/{s}_m'; os.makedirs(o,exist_ok=True); n=nframes(s)
    for c,i in enumerate(mkeys(s)):
        if c%NP!=PART: continue
        if os.path.exists(f'{o}/{i:04d}.png'): continue
        im=cv2.imread(f'{ROOT}/cache/{s}/{i:04d}.jpg')[...,::-1]
        a=B.run(None,{B.get_inputs()[0].name:pre(im,R,R)})[0].squeeze(); a=a if a.min()>=0 and a.max()<=1 else sig(a)
        d=D.run(None,{D.get_inputs()[0].name:pre(im,392,700)})[0].squeeze(); d=(d-d.min())/(d.max()-d.min()+1e-6)
        a=cv2.resize(a,(720,1280)); d=cv2.resize(d,(720,1280),interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f'{o}/{i:04d}.png',np.dstack([np.zeros_like(a),d.clip(0,1)*255,a*255]).astype(np.uint8))
    print(s,n,flush=True)
