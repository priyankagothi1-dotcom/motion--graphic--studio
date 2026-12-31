import sys,cv2,numpy as np,onnxruntime as ort,os,time
n,model,ds=sys.argv[1],sys.argv[2],float(sys.argv[3]); mx=int(sys.argv[4]) if len(sys.argv)>4 else 9999
o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get("T","2"))
s=ort.InferenceSession(model,o,providers=["CPUExecutionProvider"])
c=cv2.VideoCapture(f"prox/{n}.mov"); r=[np.zeros((1,1,1,1),np.float32)]*4
os.makedirs(f"matte/{n}",exist_ok=True); fr=[]
while True:
    ok,f=c.read()
    if not ok or len(fr)>=mx: break
    fr.append(f)
t=time.time()
def step(f,r):
    x=(f[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
    out=s.run(None,{"src":x,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([ds],np.float32)})
    return out[0],out[1],out[2:]
for f in fr[8:0:-1]: _,_,r=step(f,r)   # warm up the recurrent state so frame 0 is stable
for i,f in enumerate(fr):
    fg,a,r=step(f,r)
    cv2.imwrite(f"matte/{n}/{i:04d}.png",(a[0,0]*255).round().astype(np.uint8))
print(n,len(fr),"fps",len(fr)/(time.time()-t),flush=True)
