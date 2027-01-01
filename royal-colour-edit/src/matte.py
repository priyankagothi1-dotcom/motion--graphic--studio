"""BiRefNet portrait matting. usage: matte.py model.onnx in.png... -> assets/model-masks/<name>.png"""
import sys,os,numpy as np,onnxruntime as ort
from PIL import Image
o=ort.SessionOptions();o.intra_op_num_threads=4;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(sys.argv[1],o)
M,S=np.array([.485,.456,.406]),np.array([.229,.224,.225])
out=os.path.join(os.path.dirname(__file__),'../assets/model-masks')
for f in sys.argv[2:]:
    im=Image.open(f).convert('RGB');x=(np.asarray(im.resize((1024,1024),3))/255-M)/S
    y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f4')})[-1][0,0]
    y=1/(1+np.exp(-y)) if y.min()<-.01 or y.max()>1.01 else y
    Image.fromarray((y*255).clip(0,255).astype('u1')).resize(im.size,3).save(f'{out}/{os.path.basename(f)}');print(f,flush=True)
